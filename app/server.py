"""Loopback HTTP entry point for the browser workspace."""
from dataclasses import dataclass, field
from email import policy
from email.parser import BytesParser
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import secrets
from threading import Lock
from time import monotonic
from urllib.parse import parse_qs, quote, urlsplit

from . import model as m, ui

STATIC_FILES = {"style.css": "text/css; charset=utf-8", "app.js": "application/javascript; charset=utf-8"}
SESSION_LIFESPAN = 12 * 3600
CASE_PATH = re.compile(r"/claims/([0-9]{1,10})(?:/(edit|review|notices/(?:decision|remittance)|attachments/[0-9]{1,10}))?")
CONTENT_POLICY = (
    "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
)


@dataclass
class Session:
    token: str
    actor: str = ""
    active_at: float = field(default_factory=monotonic)


class ClaimsServer(ThreadingHTTPServer):
    def __init__(self, address, db_path, rules):
        self.db_path = db_path
        self.rules = rules
        self.sessions = {}
        self.lock = Lock()
        self.static = Path(__file__).resolve().parent / "static"
        super().__init__(address, ClaimsHandler)

    def session(self, identifier, actor=None):
        now = monotonic()
        with self.lock:
            self.sessions = {
                key: value for key, value in self.sessions.items()
                if now - value.active_at < SESSION_LIFESPAN
            }
            value = self.sessions.get(identifier)
            if value is not None and actor is None:
                value.active_at = now
                return identifier, value, False
            if actor is not None:
                self.sessions.pop(identifier, None)
            identifier = secrets.token_urlsafe(24)
            value = Session(secrets.token_urlsafe(24), actor or "")
            self.sessions[identifier] = value
            return identifier, value, True


class ClaimsHandler(BaseHTTPRequestHandler):
    server_version = "HarborFernClaims"
    sys_version = ""

    def setup(self):
        super().setup()
        self.connection.settimeout(30)

    def do_GET(self):
        self.dispatch("GET")

    def do_POST(self):
        self.dispatch("POST")

    def dispatch(self, method):
        url = urlsplit(self.path)
        self.path_only, self.query = url.path, parse_qs(url.query)
        self.new_session = False
        if method == "GET" and self.path_only == "/healthz":
            self.respond(b'{"status":"ok"}\n', "application/json; charset=utf-8")
            return
        if method == "GET" and self.path_only.startswith("/static/"):
            name = self.path_only.removeprefix("/static/")
            if name in STATIC_FILES:
                self.respond((self.server.static / name).read_bytes(), STATIC_FILES[name])
            else:
                self.respond(b"File not found.\n", "text/plain; charset=utf-8", 404)
            return
        try:
            cookies = SimpleCookie(self.headers.get("Cookie", ""))
            identifier = cookies["hf_session"].value if "hf_session" in cookies else ""
        except CookieError:
            identifier = ""
        self.session_id, self.session, self.new_session = self.server.session(identifier)
        try:
            with m.connect(self.server.db_path) as db:
                if method == "POST":
                    fields, upload = self.read_post()
                    if not secrets.compare_digest(fields.get("csrf", "").encode(), self.session.token.encode()):
                        raise m.ClaimError("Open this page again and retry your action.", status=403)
                    self.post(db, fields, upload)
                else:
                    self.get(db)
        except m.ClaimError as error:
            with m.connect(self.server.db_path) as db:
                self.html(ui.error_page(error, self.session.token, self.session.actor, m.lab_date(db)), error.status)

    def read_post(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise m.ClaimError("The form was unreadable.", status=400) from None
        if not 0 < length <= m.MAX_FILE_BYTES + 64 * 1024:
            raise m.ClaimError("Choose a file up to 8 MB.", status=413)
        mime = self.headers.get("Content-Type", "")
        body = self.rfile.read(length)
        if mime.startswith("application/x-www-form-urlencoded"):
            values = parse_qs(body.decode("utf-8", "replace"), keep_blank_values=True)
            return {key: values[0] for key, values in values.items()}, None
        if mime.startswith("multipart/form-data;") and "\n" not in mime and "\r" not in mime:
            parts = BytesParser(policy=policy.default).parsebytes(f"Content-Type: {mime}\r\n\r\n".encode() + body)
            fields, upload = {}, None
            for part in parts.iter_parts():
                name = part.get_param("name", header="Content-Disposition")
                filename = part.get_filename()
                if not name:
                    continue
                data = part.get_payload(decode=True) or b""
                if filename and name == "file":
                    upload = filename, data
                elif not filename:
                    fields[name] = data.decode("utf-8", "replace")
            return fields, upload
        raise m.ClaimError("Use the browser form to submit this action.", status=415)

    def get(self, db):
        actor, token = self.session.actor, self.session.token
        today = m.lab_date(db)
        if self.path_only == "/login":
            self.html(ui.login(token))
            return
        if not actor:
            self.redirect("/login")
            return
        if self.path_only == "/":
            self.html(ui.dashboard(m.list_claims(db, actor), token, actor, today))
            return
        if self.path_only == "/claims/new" and actor != "tess":
            self.html(ui.cover_page(actor, token, today))
            return
        match = CASE_PATH.fullmatch(self.path_only)
        if not match:
            raise m.ClaimError("This page could not be found.", status=404)
        claim_id, target = int(match[1]), match[2]
        claim = m.load_claim(db, actor, claim_id)
        if target is None:
            result = self.query.get("result", [""])[0]
            messages = {
                "saved": ("Draft saved.",), "attached": ("Attachment uploaded.",),
                "removed": ("Attachment removed.",), "submitted": ("Claim submitted.",),
                "resubmitted": ("Claim resubmitted.",), "requested": ("Information request sent.",),
                "decided": ("Decision recorded.",),
            }
            self.render_claim(db, claim, flash=messages.get(result, ()))
        elif target.startswith("attachments/"):
            item = m.load_attachment(db, actor, claim_id, int(target.split("/")[1]))
            filename = quote(item["filename"], safe="")
            self.respond(item["file"], item["mime"], extra_headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{filename}"
            })
        elif target.startswith("notices/") and claim["decision"]:
            self.html(ui.notice(claim, token, actor, today, target.split("/")[1], self.server.rules))
        else:
            raise m.ClaimError("This page could not be found.", status=404)

    def post(self, db, fields, upload):
        actor, token = self.session.actor, self.session.token
        if self.path_only == "/login":
            chosen = fields.get("actor")
            if chosen not in m.ACTORS:
                raise m.ClaimError("Choose one of the listed lab accounts.")
            self.session_id, self.session, self.new_session = self.server.session(self.session_id, chosen)
            self.redirect("/")
            return
        if not actor:
            self.redirect("/login")
            return
        if self.path_only == "/date":
            m.set_lab_date(db, fields.get("lab_date", ""))
            return_to = fields.get("return_to", "/")
            if return_to not in ("/", "/claims/new") and not CASE_PATH.fullmatch(return_to):
                return_to = "/"
            db.commit()
            self.redirect(return_to)
            return
        if self.path_only in ("/claims/verify", "/claims/start") and actor != "tess":
            policy_number, patient = fields.get("policy_number", ""), fields.get("patient", "")
            try:
                if self.path_only == "/claims/verify":
                    verified = m.cover_for(actor, policy_number, patient)
                    self.html(ui.cover_page(actor, token, m.lab_date(db), fields, verified))
                else:
                    claim_id = m.start_claim(db, actor, policy_number, patient)
                    db.commit()
                    self.redirect(f"/claims/{claim_id}")
            except m.ClaimError as error:
                self.html(ui.cover_page(actor, token, m.lab_date(db), fields, errors=error.messages), error.status)
            return
        match = CASE_PATH.fullmatch(self.path_only)
        if not match or match[2] not in ("edit", "review"):
            raise m.ClaimError("This action could not be found.", status=404)
        claim_id, action = int(match[1]), match[2]
        result = {
            "save": "saved", "attach": "attached", "request": "requested", "decide": "decided"
        }.get(fields.get("action"), "removed")
        try:
            if action == "edit":
                status = m.save_editor(db, actor, claim_id, fields, upload, self.server.rules)
                if fields.get("action") == "submit":
                    result = status.lower()
            else:
                m.review_claim(db, actor, claim_id, fields, self.server.rules)
        except m.ClaimError as error:
            db.rollback()
            claim = m.load_claim(db, actor, claim_id)
            values = m.read_editor(fields) if action == "edit" and error.status == 422 else None
            self.render_claim(db, claim, errors=error.messages, values=values, status=error.status)
            return
        db.commit()
        section = "#evidence" if result in ("attached", "removed") else ""
        self.redirect(f"/claims/{claim_id}?result={result}{section}")

    def render_claim(self, db, claim, errors=(), flash=(), values=None, status=200):
        actor, token, claim_id = self.session.actor, self.session.token, claim["id"]
        revisions = m.list_revisions(db, claim_id)
        files = m.list_attachments(db, claim_id)
        if actor == "tess" and revisions:
            visible = set(m.submitted_attachment_ids(revisions))
            files = [item for item in files if item["id"] in visible]
        params = (
            claim, token, actor, m.lab_date(db), files, m.list_events(db, claim_id),
            revisions, self.server.rules,
        )
        if claim["actor"] == actor and claim["status"] in m.EDITABLE:
            self.html(ui.editor(*params, values=values, errors=errors, flash=flash), status)
        else:
            self.html(ui.view_claim(*params, errors=errors, flash=flash), status)

    def redirect(self, path):
        self.respond(b"", "text/plain; charset=utf-8", HTTPStatus.SEE_OTHER, {"Location": path})

    def html(self, page, status=200):
        self.respond(page.encode("utf-8"), "text/html; charset=utf-8", status)

    def respond(self, body, mime, status=200, extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", CONTENT_POLICY)
        self.send_header("Cache-Control", "no-store")
        if self.new_session:
            self.send_header("Set-Cookie", f"hf_session={self.session_id}; Path=/; HttpOnly; SameSite=Strict")
        for name, value in (extra_headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        if body:
            self.wfile.write(body)
