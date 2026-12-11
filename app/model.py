"""Claim persistence, workflow and validation."""
from contextlib import contextmanager
from datetime import date
from decimal import Decimal, InvalidOperation
import json
import re
import sqlite3

ACTORS = {
    "mara": {"name": "Mara Vale", "role": "Registered representative", "policy": "HF-2048"},
    "ellis": {"name": "Ellis Vale", "role": "Policyholder", "policy": "HF-2048"},
    "ivo": {"name": "Ivo Reed", "role": "Self-insured member", "policy": "HF-3091"},
    "tess": {"name": "Tess Park", "role": "Claims assessor", "policy": None},
}
POLICIES = {
    "HF-2048": {
        "insured": "Robin Vale", "holder": "Ellis Vale", "claimant": "mara",
        "payee": "Mara Vale", "relation": "Parent and registered representative",
    },
    "HF-3091": {
        "insured": "Ivo Reed", "holder": "Ivo Reed", "claimant": "ivo",
        "payee": "Ivo Reed", "relation": "Self",
    },
}
COVER_START = date(2026, 1, 1)
COVER_END = date(2026, 12, 31)
INITIAL_DATE = "2026-07-01"
INPATIENT_EVIDENCE_FROM = "2026-07-01"
ITEMISED_STATEMENT = "Other insurer itemised statement"
MEDICAL_DOCUMENT = "Medical document"
CATEGORIES = ("Inpatient", "Follow-up", "Companion")
KINDS = ("Receipt", "Other insurer summary", ITEMISED_STATEMENT, MEDICAL_DOCUMENT)
EDITABLE = ("Draft", "Information requested")
REVIEWABLE = ("Submitted", "Resubmitted")
DECIDED = ("Approved", "Partially approved", "Declined")
RECEIPT_MIME = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".txt": "text/plain",
}
MAX_FILE_BYTES = 8 * 1024 * 1024
EMPTY_LINE = dict.fromkeys(("category", "service_date", "provider", "reference", "amount", "other_paid"), "")


class ClaimError(Exception):
    def __init__(self, *messages, status=422):
        self.messages = messages
        self.status = status
        super().__init__(" ".join(messages))


@contextmanager
def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def initialize(path, reset=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with connect(path) as db:
        tables = {
            row["name"] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            )
        }
        if tables and (
            "lab_meta" not in tables
            or not db.execute("SELECT 1 FROM lab_meta WHERE key = 'schema' AND value = 'harbor-fern-1'").fetchone()
        ):
            raise ValueError("The database path already contains a different SQLite application.")
        db.executescript("""
            CREATE TABLE IF NOT EXISTS lab_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS claims (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor TEXT NOT NULL,
                policy TEXT NOT NULL,
                status TEXT NOT NULL,
                updated TEXT NOT NULL,
                revision INTEGER NOT NULL DEFAULT 0,
                version INTEGER NOT NULL DEFAULT 0,
                form TEXT NOT NULL,
                decision TEXT
            );
            CREATE TABLE IF NOT EXISTS attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id INTEGER NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
                filename TEXT NOT NULL,
                mime TEXT NOT NULL,
                kind TEXT NOT NULL,
                reference TEXT NOT NULL,
                file BLOB NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id INTEGER NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
                event TEXT NOT NULL,
                actor TEXT NOT NULL,
                business_date TEXT NOT NULL,
                note TEXT NOT NULL,
                revision INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS revisions (
                claim_id INTEGER NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
                number INTEGER NOT NULL,
                business_date TEXT NOT NULL,
                snapshot TEXT NOT NULL,
                PRIMARY KEY (claim_id, number)
            );
        """)
        db.execute("INSERT OR IGNORE INTO lab_meta VALUES ('schema', 'harbor-fern-1')")
        if reset:
            db.execute("DELETE FROM claims")
            db.execute("DELETE FROM sqlite_sequence WHERE name IN ('claims', 'attachments', 'events')")
            db.execute("DELETE FROM lab_meta WHERE key = 'date'")
        db.execute("INSERT OR IGNORE INTO lab_meta VALUES ('date', ?)", (INITIAL_DATE,))


def lab_date(db):
    return db.execute("SELECT value FROM lab_meta WHERE key = 'date'").fetchone()["value"]


def set_lab_date(db, value):
    parsed = parse_date(value)
    if parsed is None or not COVER_START <= parsed <= COVER_END:
        raise ClaimError("Choose a lab date in 2026.")
    db.execute("UPDATE lab_meta SET value = ? WHERE key = 'date'", (value,))


def parse_date(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def amount_in_cents(value):
    if not re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,2})?", value):
        raise InvalidOperation
    return int(Decimal(value) * 100)


def cover_for(actor, policy_number, patient):
    policy_number = policy_number.strip().upper()
    policy = POLICIES.get(policy_number)
    if (
        policy is None or ACTORS[actor]["policy"] != policy_number
        or patient.strip().casefold() != policy["insured"].casefold()
    ):
        raise ClaimError("We could not match those details to a policy available to this account.")
    return policy_number, policy


def add_event(db, claim, actor, action, note="", revision=None):
    current_date = lab_date(db)
    if current_date < claim["updated"]:
        raise ClaimError(f"Set the lab date to {claim['updated']} or later for this claim.")
    db.execute(
        "INSERT INTO events (claim_id, event, actor, business_date, note, revision) VALUES (?, ?, ?, ?, ?, ?)",
        (claim["id"], action, actor, current_date, note, claim["revision"] if revision is None else revision),
    )


def start_claim(db, actor, policy_number, patient):
    policy_number, policy = cover_for(actor, policy_number, patient)
    if policy["claimant"] != actor:
        raise ClaimError("Only the registered representative can file for this insured person.", status=403)
    form = {
        "admission": "", "discharge": "", "care_note": "", "other_insurance": "No",
        "other_total": "", "declaration": False, "lines": [EMPTY_LINE.copy()],
    }
    claim_id = db.execute(
        "INSERT INTO claims (actor, policy, status, updated, form) VALUES (?, ?, 'Draft', ?, ?)",
        (actor, policy_number, lab_date(db), json.dumps(form)),
    ).lastrowid
    row = load_claim(db, actor, claim_id)
    add_event(db, row, actor, "Draft created")
    return claim_id


def load_claim(db, actor, claim_id):
    row = db.execute("SELECT * FROM claims WHERE id = ?", (claim_id,)).fetchone()
    if not row or (actor != row["actor"] and (actor != "tess" or row["status"] == "Draft")):
        raise ClaimError("The claim is unavailable to this account.", status=404)
    return row


def list_claims(db, actor):
    if actor == "tess":
        return db.execute(
            """SELECT * FROM claims WHERE status != 'Draft'
               ORDER BY status IN ('Submitted', 'Resubmitted') DESC, id DESC"""
        ).fetchall()
    return db.execute("SELECT * FROM claims WHERE actor = ? ORDER BY id DESC", (actor,)).fetchall()


def list_attachments(db, claim_id):
    return db.execute(
        """SELECT id, filename, kind, reference, length(file) AS size
           FROM attachments WHERE claim_id = ? ORDER BY id""",
        (claim_id,),
    ).fetchall()


def list_events(db, claim_id):
    return db.execute("SELECT * FROM events WHERE claim_id = ? ORDER BY id DESC", (claim_id,)).fetchall()


def list_revisions(db, claim_id):
    return db.execute(
        "SELECT * FROM revisions WHERE claim_id = ? ORDER BY number DESC", (claim_id,)
    ).fetchall()


def submitted_attachment_ids(revisions):
    return json.loads(revisions[0]["snapshot"])["attachment_ids"]


def load_attachment(db, actor, claim_id, file_id):
    load_claim(db, actor, claim_id)
    attachment = db.execute(
        "SELECT * FROM attachments WHERE claim_id = ? AND id = ?", (claim_id, file_id)
    ).fetchone()
    if not attachment or (
        actor == "tess" and file_id not in submitted_attachment_ids(list_revisions(db, claim_id))
    ):
        raise ClaimError("This attachment could not be found.", status=404)
    return attachment


def store_attachment(db, claim_id, form, uploaded):
    if not uploaded:
        raise ClaimError("Choose a file to upload.")
    kind = form.get("attachment_kind", "")
    if kind not in KINDS:
        raise ClaimError("Choose an evidence type.")
    filename, data = uploaded
    filename = filename.replace("\\", "/").split("/")[-1]
    filename = "".join(character for character in filename if character.isprintable())[:150]
    extension = "." + filename.rsplit(".", 1)[-1].lower()
    if extension not in RECEIPT_MIME:
        raise ClaimError("Upload a PDF, PNG, JPEG or TXT file.")
    if not data or len(data) > MAX_FILE_BYTES:
        raise ClaimError("Choose a nonempty file up to 8 MB.")
    db.execute(
        """INSERT INTO attachments (claim_id, filename, mime, kind, reference, file)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (claim_id, filename, RECEIPT_MIME[extension], kind, form.get("attachment_reference", "")[:100], data),
    )


def read_editor(fields):
    values = {
        "admission": fields.get("admission", "")[:10],
        "discharge": fields.get("discharge", "")[:10],
        "care_note": fields.get("care_note", "").strip()[:2000],
        "other_insurance": fields.get("other_insurance", "No"),
        "other_total": fields.get("other_total", "").strip()[:20],
        "declaration": fields.get("declaration") == "yes",
    }
    indexes = sorted({
        int(part[1]) for key in fields if (part := re.fullmatch(r"line_(\d{1,3})_category", key))
    })
    values["lines"] = [
        {name: fields.get(f"line_{index}_{name}", "").strip()[:150] for name in EMPTY_LINE}
        for index in indexes
    ]
    return values


def validate_dates(form, business_date):
    errors = []
    admission, discharge = (parse_date(form[key]) for key in ("admission", "discharge"))
    if not admission:
        errors.append("Enter a valid admission date.")
    if not discharge:
        errors.append("Enter a valid discharge date.")
    if admission and discharge and admission > discharge:
        errors.append("Discharge date must be on or after admission.")
    if discharge and discharge > business_date:
        errors.append("Discharge date cannot be later than the lab date.")
    return admission, discharge, errors


def validate_lines(db, lines, admission, discharge, business_date, claim, rules):
    errors, cleaned = [], []
    existing = set()
    for position, line in enumerate(lines, 1):
        prefix = f"Expense {position}"
        category = line["category"]
        if category not in CATEGORIES:
            errors.append(f"{prefix}: choose an expense type.")
        service = parse_date(line["service_date"])
        if not service:
            errors.append(f"{prefix}: enter a valid service date.")
        elif not COVER_START <= service <= min(COVER_END, business_date):
            errors.append(f"{prefix}: service date must be within the cover period and on or before the lab date.")
        elif admission and discharge and category == "Inpatient" and not admission <= service <= discharge:
            errors.append(f"{prefix}: service date must be between admission and discharge.")
        if not line["provider"] or not line["reference"]:
            errors.append(f"{prefix}: enter a provider and receipt reference.")
        else:
            key = (line["provider"].casefold(), line["reference"].casefold())
            if key in existing:
                errors.append(f"{prefix}: this receipt is already listed on this claim.")
            existing.add(key)
        try:
            claimed = amount_in_cents(line["amount"])
            other = amount_in_cents(line["other_paid"] or "0")
        except InvalidOperation:
            errors.append(f"{prefix}: enter HKD amounts to two decimal places or fewer.")
            continue
        if claimed <= 0 or other > claimed:
            errors.append(f"{prefix}: claimed amount must be positive and other payment cannot exceed it.")
        cleaned.append({**line, "amount": claimed, "other_paid": other})
    if not lines:
        errors.append("Add at least one expense.")

    candidates = previous_receipts(db, claim)
    for position, line in enumerate(lines, 1):
        if rules.has_receipt(line, candidates):
            errors.append(f"Expense {position}: this receipt is already recorded on another claim.")
    return cleaned, errors


def previous_receipts(db, claim):
    insured = POLICIES[claim["policy"]]["insured"]
    rows = db.execute(
        """SELECT claims.policy, revisions.snapshot FROM revisions
            JOIN claims ON claims.id = revisions.claim_id AND claims.revision = revisions.number
           WHERE claims.id != ? AND claims.status != 'Draft'""",
        (claim["id"],),
    )
    return [
        line for row in rows if POLICIES[row["policy"]]["insured"] == insured
        for line in json.loads(row["snapshot"])["lines"]
    ]


def validate_submission(db, claim, form, rules):
    business_date = date.fromisoformat(lab_date(db))
    admission, discharge, errors = validate_dates(form, business_date)
    cleaned, expense_errors = validate_lines(db, form["lines"], admission, discharge, business_date, claim, rules)
    errors.extend(expense_errors)
    attachments = list_attachments(db, claim["id"])
    kinds = {file["kind"] for file in attachments}
    other = form["other_insurance"]
    try:
        declared = amount_in_cents(form["other_total"] or "0")
    except InvalidOperation:
        errors.append("Enter a valid total paid by other insurer.")
        declared = 0
    allocated = sum(line["other_paid"] for line in cleaned)
    if other == "No" and (declared or allocated):
        errors.append("Change Other insurance to Yes when recording a payment from another insurer.")
    elif other == "Yes":
        if not declared or declared != allocated:
            errors.append("Total paid by other insurer must match the payments allocated across expenses.")
        if not kinds & {"Other insurer summary", ITEMISED_STATEMENT}:
            errors.append("Upload the other insurer's summary or itemised statement.")
    elif other != "No":
        errors.append("Choose Yes or No for Other insurance.")
    if "Receipt" not in kinds:
        errors.append("Upload a receipt before submitting.")
    if not form["declaration"]:
        errors.append("Confirm the filing declaration before submitting.")

    revisions = list_revisions(db, claim["id"])
    received = revisions[-1]["business_date"] if revisions else business_date.isoformat()
    if received >= INPATIENT_EVIDENCE_FROM and MEDICAL_DOCUMENT not in kinds and any(
        line["category"] == "Inpatient" for line in cleaned
    ):
        errors.append("Upload a provider-issued medical document for the inpatient stay.")
    if claim["status"] == "Information requested" and revisions:
        prior_files = submitted_attachment_ids(revisions)
        required = db.execute(
            """SELECT note FROM events WHERE claim_id = ? AND event = 'Information requested'
               ORDER BY id DESC LIMIT 1""",
            (claim["id"],),
        ).fetchone()
        category = json.loads(required["note"])["evidence"]
        if category and not any(
            item["kind"] == category and item["id"] not in prior_files
            for item in attachments
        ):
            errors.append(f"Upload a new attachment under {category} to answer the request.")
    if errors:
        raise ClaimError(*errors)
    return {**form, "lines": cleaned, "other_total": declared, "attachment_ids": [f["id"] for f in attachments]}


def save_editor(db, actor, claim_id, fields, uploaded, rules):
    db.execute("BEGIN IMMEDIATE")
    claim = load_claim(db, actor, claim_id)
    if claim["actor"] != actor or claim["status"] not in EDITABLE:
        raise ClaimError("This claim is unavailable for editing.", status=409)
    if fields.get("version") != str(claim["version"]):
        raise ClaimError("This claim changed after you opened it. Reopen the claim to continue.", status=409)
    form = read_editor(fields)
    action = fields.get("action", "")
    if action == "attach":
        store_attachment(db, claim_id, fields, uploaded)
    elif action.startswith("remove-"):
        file_id = action.removeprefix("remove-")
        action = "remove_attachment"
        prior = list_revisions(db, claim_id)
        if any(str(identifier) == file_id for r in prior for identifier in json.loads(r["snapshot"])["attachment_ids"]):
            raise ClaimError("A previously submitted attachment stays with its revision.")
        db.execute("DELETE FROM attachments WHERE id = ? AND claim_id = ?", (file_id, claim_id))
    revision = claim["revision"]
    if action == "submit":
        submission = validate_submission(db, claim, form, rules)
        revision += 1
        status = "Submitted" if revision == 1 else "Resubmitted"
        add_event(db, claim, actor, status, revision=revision)
        db.execute(
            "INSERT INTO revisions (claim_id, number, snapshot, business_date) VALUES (?, ?, ?, ?)",
            (claim_id, revision, json.dumps(submission), lab_date(db)),
        )
    else:
        if action not in ("save", "attach", "remove_attachment"):
            raise ClaimError("Choose an available claim action.")
        status = claim["status"]
        if lab_date(db) < claim["updated"]:
            raise ClaimError(f"Set the lab date to {claim['updated']} or later for this claim.")
    db.execute(
        """UPDATE claims SET form = ?, revision = ?, status = ?, updated = ?, version = version + 1
           WHERE id = ?""",
        (json.dumps(form), revision, status, lab_date(db), claim_id),
    )
    return status


def review_claim(db, actor, claim_id, fields, rules):
    db.execute("BEGIN IMMEDIATE")
    claim = load_claim(db, actor, claim_id)
    if actor != "tess" or claim["status"] not in REVIEWABLE or fields.get("version") != str(claim["version"]):
        raise ClaimError("This claim is unavailable for review. Reopen it to check its status.", status=409)

    action = fields.get("action")
    decision = None
    if action == "request":
        request = fields.get("request_note", "").strip()
        evidence = fields.get("evidence_required", "")
        if not request or len(request) > 2000 or (evidence and evidence not in KINDS):
            raise ClaimError("Describe the information needed in 2,000 characters or fewer.")
        status = "Information requested"
        note = json.dumps({"request": request, "evidence": evidence})
    elif action == "decide":
        revisions = list_revisions(db, claim_id)
        latest = json.loads(revisions[0]["snapshot"])
        original = json.loads(revisions[-1]["snapshot"])
        if latest["other_insurance"] == "Yes":
            visible = set(submitted_attachment_ids(revisions))
            if not any(
                item["kind"] == ITEMISED_STATEMENT and item["id"] in visible
                for item in list_attachments(db, claim_id)
            ):
                raise ClaimError("Request the other insurer's itemised statement before finalizing the decision.")
            if fields.get("allocations_confirmed") != "yes":
                raise ClaimError("Confirm reconciliation against the current itemised statement before finalizing the decision.")
        note = fields.get("decision_note", "").strip()[:2000]
        decision = rules.settle(latest, original, note)
        sum_awarded = decision["total"]
        claimed_total = sum(line["amount"] for line in latest["lines"])
        status = "Approved" if sum_awarded == claimed_total else "Partially approved" if sum_awarded else "Declined"
    else:
        raise ClaimError("Choose an available review action.")
    add_event(db, claim, actor, status, note)
    db.execute(
        """UPDATE claims SET status = ?, decision = ?, updated = ?, version = version + 1 WHERE id = ?""",
        (status, json.dumps(decision) if decision else None, lab_date(db), claim_id),
    )
    return status
