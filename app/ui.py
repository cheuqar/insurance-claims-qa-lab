"""Server-rendered views. All claim text is escaped on output."""
from datetime import date
from html import escape
import json

from . import model as m


def e(value):
    return escape(str(value), quote=True)


def display_date(value):
    if not value:
        return "—"
    try:
        parsed = date.fromisoformat(value)
        return f"{parsed.day} {parsed:%b %Y}"
    except ValueError:
        return e(value)


def money(value):
    units, cents = divmod(value, 100)
    return f"HKD {units:,}.{cents:02d}"


def claim_number(claim_id):
    return f"HF-C{claim_id:05d}"


def csrf(token):
    return f'<input type="hidden" name="csrf" value="{e(token)}">'


def shield():
    return """<svg viewBox="0 0 28 28" fill="none" aria-hidden="true">
      <path d="M5.5 5.5c3.5-.4 5.8-1.4 8.5-3 2.7 1.6 5 2.6 8.5 3v7.2c0 5.2-3.3 9.2-8.5 12.1-5.2-2.9-8.5-6.9-8.5-12.1V5.5Z"
        stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>
      <path d="M9.5 13.6h9M14 9.1v9" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>
    </svg>"""


def frame(title, content, token, actor=None, today=None, path="/"):
    date_bar = ""
    account = ""
    if actor:
        initials = "".join(part[0] for part in m.ACTORS[actor]["name"].split())
        account = f"""<div class="account">
          <span class="avatar" aria-hidden="true">{e(initials)}</span>
          <div><strong>{e(m.ACTORS[actor]["name"])}</strong><small>{e(m.ACTORS[actor]["role"])}</small></div>
          <a class="switch" href="/login">Switch account</a>
        </div>"""
        date_bar = f"""<div class="context"><div class="wrap context-inner">
          <nav aria-label="Workspace"><a href="/">{'Review queue' if actor == 'tess' else 'My claims'}</a></nav>
          <form action="/date" method="post" class="clock">
            {csrf(token)}<input type="hidden" name="return_to" value="{e(path)}">
            <label for="lab_date">Lab date</label>
            <input id="lab_date" name="lab_date" type="date" value="{e(today)}" min="2026-01-01" max="2026-12-31" required>
            <button type="submit" class="button compact">Set date</button>
          </form>
        </div></div>"""
    return f"""<!doctype html>
    <html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{e(title)} | Harbor Fern Claims</title>
    <link rel="stylesheet" href="/static/style.css"><script src="/static/app.js" defer></script></head>
    <body><a class="skip" href="#main">Skip to main content</a>
    <header class="mast"><div class="wrap mast-inner">
      <a class="brand" href="/"><span class="mark">{shield()}</span><span>Harbor Fern<small>Claims workspace</small></span></a>
      {account}
    </div></header>{date_bar}
    <main class="wrap main" id="main">{content}</main>
    <footer class="wrap footer">Harbor Fern Claims <span>Local training environment · Fictional records</span></footer>
    </body></html>"""


def alert(messages, tone="error"):
    if not messages:
        return ""
    role = "alert" if tone == "error" else "status"
    return f'<div class="message {tone}" role="{role}">' + "".join(f"<p>{e(message)}</p>" for message in messages) + "</div>"


def login(token):
    accounts = "".join(
        f"""<form method="post" action="/login">{csrf(token)}
        <button class="account-choice" name="actor" value="{e(actor)}" aria-label="{e(info['name'])}">
          <span class="choice-initials" aria-hidden="true">{''.join(word[0] for word in info['name'].split())}</span>
          <span><strong>{e(info['name'])}</strong><small>{e(info['role'])}</small></span>
          <span class="choice-arrow" aria-hidden="true">→</span>
        </button></form>"""
        for actor, info in m.ACTORS.items()
    )
    content = f"""<section class="sign-in">
      <div class="login-intro"><h1>Choose a lab account</h1>
      <p>Use an applicant account to prepare and track a claim, or sign in as a claims assessor to review submitted claims.</p>
      <p>All policies, people and medical records in this workspace are fictional.</p></div>
      <div class="account-list">{accounts}</div>
    </section>"""
    return frame("Choose a lab account", content, token)


def badge(status):
    return f'<span class="badge {e(status.lower().replace(" ", "-"))}">{e(status)}</span>'


def identity(policy_number):
    policy = m.POLICIES[policy_number]
    return [
        ("Policy number", policy_number), ("Insured person", policy["insured"]),
        ("Policyholder", policy["holder"]), ("Applicant", m.ACTORS[policy["claimant"]]["name"]),
        ("Registered payee", policy["payee"]), ("Relationship", policy["relation"]),
    ]


def detail_grid(pairs):
    return '<dl class="details">' + "".join(
        f"<div><dt>{e(label)}</dt><dd>{e(value)}</dd></div>" for label, value in pairs
    ) + "</dl>"


def dashboard(rows, token, actor, today):
    assessor = actor == "tess"
    title = "Review queue" if assessor else "My claims"
    policy_text = "Open a claim to review the expenses, attachment history and decision." if assessor else (
        "Check your cover, prepare a claim and follow its progress."
    )
    controls = "" if assessor else '<a class="button primary" href="/claims/new">New claim</a>'
    if assessor:
        count = sum(row["status"] in m.REVIEWABLE for row in rows)
        summary = f"""<section class="cover-ledger" aria-label="Queue summary">
          <div><small>Work to review</small><strong>{count} {'claim' if count == 1 else 'claims'}</strong></div>
          <div><small>Assignment</small><strong>Medical claims</strong></div>
          <div><small>Business date</small><strong>{display_date(today)}</strong></div></section>"""
    else:
        policy_number = m.ACTORS[actor]["policy"]
        policy = m.POLICIES[policy_number]
        summary = f"""<section class="cover-ledger" aria-label="Your policy">
          <div><small>Current policy · {e(policy_number)}</small><strong>Harbor Fern Family Medical</strong></div>
          <div><small>Insured person</small><strong>{e(policy['insured'])}</strong></div>
          <div><small>Cover period</small><strong>1 Jan – 31 Dec 2026</strong></div></section>"""
    records = ""
    if rows:
        body = "".join(
            f"""<tr><th scope="row"><a href="/claims/{row['id']}">{claim_number(row['id'])}</a></th>
            <td>{e(m.POLICIES[row['policy']]['insured'])}<small class="table-sub">{e(row['policy'])}</small></td>
            <td>{badge(row['status'])}</td><td>{display_date(row['updated'])}</td></tr>"""
            for row in rows
        )
        records = f"""<div class="table-wrap"><table>
        <thead><tr><th>Claim reference</th><th>Insured person</th><th>Status</th><th>Last updated</th></tr></thead>
        <tbody>{body}</tbody></table></div>"""
    else:
        info = "Submitted and resubmitted claims will appear here for assessment." if assessor else (
            "Start with a cover check to open your first claim."
        )
        records = f"""<div class="empty"><strong>{'No claims in the queue' if assessor else 'No claims yet'}</strong>
            <p>{info}</p></div>"""
    content = f"""<div class="titlebar"><div><h1>{title}</h1><p>{policy_text}</p></div>{controls}</div>
      {summary}<section class="records"><div class="section-heading"><h2>Claim register</h2>
      <span>{len(rows)} {'record' if len(rows) == 1 else 'records'}</span></div>{records}</section>"""
    return frame(title, content, token, actor, today)


def options(values, selected, blank=None):
    rendered = f'<option value="">{e(blank)}</option>' if blank else ""
    return rendered + "".join(
        f'<option value="{e(value)}"{" selected" if value == selected else ""}>{e(value)}</option>'
        for value in values
    )


def field(name, label, value="", type_="text", attrs=""):
    return f"""<div class="field"><label for="{e(name)}">{e(label)}</label>
      <input id="{e(name)}" name="{e(name)}" type="{e(type_)}" value="{e(value)}" {attrs}></div>"""


def select(name, label, values, selected="", blank=None):
    return f"""<div class="field"><label for="{e(name)}">{e(label)}</label>
      <select id="{e(name)}" name="{e(name)}">{options(values, selected, blank)}</select></div>"""


def textarea(name, label, value="", required=False):
    return f"""<div class="field"><label for="{e(name)}">{e(label)}</label>
        <textarea id="{e(name)}" name="{e(name)}" rows="3" maxlength="2000" {"required" if required else ""}>{e(value)}</textarea></div>"""


def cover_page(actor, token, today, fields=None, verified=None, errors=()):
    values = fields or {}
    policy_fields = field("policy_number", "Policy number", values.get("policy_number", ""), attrs='required maxlength="32"')
    patient = field("patient", "Insured person", values.get("patient", ""), attrs='required maxlength="100"')
    if verified:
        policy_number, policy = verified
        can_file = policy["claimant"] == actor
        action = f"""<form method="post" action="/claims/start">
          {csrf(token)}
          <input type="hidden" name="policy_number" value="{e(policy_number)}">
          <input type="hidden" name="patient" value="{e(policy['insured'])}">
          <button class="button primary" type="submit">Start claim</button></form>""" if can_file else alert(
            ("Only the registered representative can file for this insured person.",), "notice"
        )
        body = f"""<section class="panel"><h2>Cover confirmed</h2>
            <p>Harbor Fern Family Medical · 1 Jan – 31 Dec 2026</p>
            {detail_grid(identity(policy_number))}{action}</section>"""
    else:
        body = f"""<form method="post" action="/claims/verify" class="panel">{csrf(token)}
          <h2>Policy details</h2>
          <div class="fields cols-2">{policy_fields}{patient}</div>
          <button class="button primary" type="submit">Confirm cover</button></form>"""
    return frame(
        "Check cover", f"""<a class="back" href="/">← Back to claims</a>
        <div class="titlebar"><div><h1>Check cover</h1>
        <p>Enter the policy number and the insured person's full name.</p></div></div>
        {alert(errors)}<div class="narrow">{body}</div>""", token, actor, today, "/claims/new"
    )


def line_editor(index, line, position):
    def fname(name):
        return f"line_{index}_{name}"

    expenses = select(fname("category"), "Expense type", m.CATEGORIES, line["category"], "Choose type")
    service = field(fname("service_date"), "Service date", line["service_date"], "date")
    provider = field(fname("provider"), "Provider", line["provider"], attrs='maxlength="150"')
    reference = field(fname("reference"), "Receipt reference", line["reference"], attrs='maxlength="150"')
    amount = field(fname("amount"), "Claimed amount", line["amount"], attrs='inputmode="decimal" maxlength="12"')
    other = field(fname("other_paid"), "Other insurer paid", line["other_paid"], attrs='inputmode="decimal" maxlength="12"')
    return f"""<fieldset class="expense" data-line><legend>Expense <span data-position>{e(position)}</span></legend>
      <div class="fields cols-2">{expenses}{service}{provider}{reference}{amount}{other}</div>
      <button type="button" class="button subtle compact" data-remove-line>Remove expense</button></fieldset>"""


def attachment_list(files, claim_id, editable=False, protected=frozenset()):
    if not files:
        return '<p class="small muted">No attachments uploaded.</p>'
    return '<ul class="attachments">' + "".join(
        f"""<li><div><a href="/claims/{claim_id}/attachments/{item['id']}">{e(item['filename'])}</a>
         <small>{e(item['kind'])}{' · ' + e(item['reference']) if item['reference'] else ''} · {max(1, (item['size'] + 1023) // 1024)} KB</small></div>
         {f'<button class="button subtle compact" name="action" value="remove-{item["id"]}" formnovalidate aria-label="Remove {e(item["filename"])}">Remove</button>' if editable and item['id'] not in protected else ''}</li>"""
        for item in files
    ) + "</ul>"


def request_info(events, status):
    if status != "Information requested":
        return ""
    event = next(item for item in events if item["event"] == status)
    details = json.loads(event["note"])
    required = f"<p>Requested attachment type: {e(details['evidence'])}</p>" if details["evidence"] else ""
    return f"""<div class="message notice"><h2>Information requested</h2>
      <p>{e(details['request'])}</p>{required}</div>"""


def editor(claim, token, actor, today, files, events, revisions, rules, values=None, errors=(), flash=()):
    claim_id = claim["id"]
    form = values if values is not None else json.loads(claim["form"])
    lines = "".join(line_editor(index, item, index + 1) for index, item in enumerate(form["lines"]))
    template = line_editor("__INDEX__", m.EMPTY_LINE, "__POSITION__")
    protected = {i for r in revisions for i in json.loads(r["snapshot"])["attachment_ids"]}
    submit = "Submit claim" if claim["status"] == "Draft" else "Resubmit claim"
    content = f"""<a class="back" href="/">← Back to claims</a>
    <div class="titlebar"><div><h1>{claim_number(claim_id)}</h1><p>Medical claim for {e(m.POLICIES[claim['policy']]['insured'])}</p></div>
      {badge(claim['status'])}</div>
    {alert(errors)}{alert(flash, "success")}{request_info(events, claim['status'])}
    <div class="case-layout">
      <aside class="case-index">
        <nav aria-label="Claim sections"><a href="#cover">Cover and identity</a><a href="#care">Care</a>
        <a href="#expenses">Expenses</a><a href="#evidence">Evidence</a><a href="#declaration-section">Declaration</a>
        <a href="#history">Claim history</a></nav>
      </aside>
      <div class="case-content">
        <section class="panel" id="cover"><h2>Cover and identity</h2>{detail_grid(identity(claim['policy']))}</section>
        <form method="post" action="/claims/{claim_id}/edit" enctype="multipart/form-data" id="claim-form">
          {csrf(token)}<input type="hidden" name="version" value="{claim['version']}">
          <section class="panel" id="care"><h2>Care</h2>
            <div class="fields cols-2">
              {field("admission", "Admission date", form["admission"], "date")}
              {field("discharge", "Discharge date", form["discharge"], "date")}
            </div>{textarea("care_note", "Care notes (optional)", form["care_note"])}</section>
          <section class="panel" id="expenses"><h2>Expenses</h2><p>Enter amounts in HKD. Add a separate expense for each receipt.</p>
            <div data-expense-lines>{lines}</div>
            <template data-expense-template>{template}</template>
            <button class="button" type="button" data-add-line>Add expense</button>
            <div class="fields cols-2 other-insurance">
              {select("other_insurance", "Other insurance", ("No", "Yes"), form["other_insurance"])}
              {field("other_total", "Total paid by other insurer", form["other_total"], attrs='inputmode="decimal" maxlength="12"')}
            </div></section>
          <section class="panel" id="evidence"><h2>Evidence</h2>
            {attachment_list(files, claim_id, True, protected)}
            <div class="upload">
              <div class="fields cols-2">
                {select("attachment_kind", "Evidence type", m.KINDS, blank="Choose type")}
                {field("attachment_reference", "Associated receipt reference (optional)", attrs='maxlength="100"')}
              </div>
              <div class="upload-file"><div class="field"><label for="file">Choose file</label>
                <input id="file" name="file" type="file" accept=".pdf,.png,.jpg,.jpeg,.txt" aria-describedby="file-help">
                <small id="file-help">PDF, PNG, JPEG or TXT up to 8 MB each.</small></div>
                <button class="button" name="action" value="attach" formnovalidate>Upload attachment</button></div>
            </div></section>
          <section class="panel" id="declaration-section"><h2>Declaration</h2>
            <label class="check"><input type="checkbox" name="declaration" value="yes" aria-label="Filing declaration" {"checked" if form['declaration'] else ""}>
            <span><strong>Filing declaration</strong><br>I confirm the expense and other insurance details are accurate and I am authorised to file this claim.</span></label></section>
          <div class="form-actions">
            <button class="button" name="action" value="save" formnovalidate>Save draft</button>
            <button class="button primary" name="action" value="submit" formnovalidate>{submit}</button>
          </div>
        </form>
        {history(events, revisions, actor, rules)}
      </div>
    </div>"""
    return frame(claim_number(claim_id), content, token, actor, today, f"/claims/{claim_id}")


def expense_table(lines, awarded=False, payment_detail=True):
    def row(line):
        claimed = line["amount"]
        other = line["other_paid"]
        claimed_display = money(claimed) if isinstance(claimed, int) else e(claimed)
        other_display = money(other) if isinstance(other, int) else e(other or "—")
        return f"""<tr><th scope="row">{e(line['reference'])}<small class="table-sub">{e(line['provider'])}</small></th>
           <td>{e(line['category'])}<small class="table-sub">{display_date(line['service_date'])}</small></td>
           <td class="numeric">{claimed_display}</td>
           {f'<td class="numeric">{other_display}</td>' if payment_detail else ''}
           {f'<td class="numeric">{money(line["approved"])}</td><td>{e(line["reason"])}</td>' if awarded else ''}</tr>"""

    return f"""<div class="table-wrap"><table class="expense-table">
      <thead><tr><th>Receipt</th><th>Expense</th><th class="numeric">Claimed</th>
      {'<th class="numeric">Other insurer paid</th>' if payment_detail else ''}
      {'<th class="numeric">Approved</th><th>Reason</th>' if awarded else ''}</tr></thead>
      <tbody>{''.join(row(line) for line in lines)}</tbody></table></div>"""


def history(events, revisions, actor, rules):
    def item(event):
        business_date = rules.event_date(event, revisions, actor == "tess") if rules else event["business_date"]
        version = f' · Revision {event["revision"]}' if event["revision"] else ""
        detail = e(event["note"])
        if event["event"] == "Information requested":
            detail = e(json.loads(event["note"])["request"])
        return f"""<li><div><strong>{e(event['event'])}</strong><small>{e(m.ACTORS[event['actor']]['name'])}{version}</small>
          {f'<p>{detail}</p>' if detail else ''}</div><time datetime="{e(business_date)}">{display_date(business_date)}</time></li>"""

    revision_rows = "".join(
        f"""<details class="revision"><summary>Revision {rev['number']} · {display_date(rev['business_date'])}</summary>
           {expense_table(json.loads(rev['snapshot'])['lines'])}</details>""" for rev in revisions
    ) if actor == "tess" else ""
    return f"""<section class="panel" id="history"><h2>Claim history</h2>
        <ol class="history">{''.join(item(event) for event in events)}</ol>{revision_rows}</section>"""


def view_claim(claim, token, actor, today, files, events, revisions, rules, errors=(), flash=()):
    claim_id = claim["id"]
    form = json.loads(revisions[0]["snapshot"]) if revisions else json.loads(claim["form"])
    decision = json.loads(claim["decision"]) if claim["decision"] else None
    bring_back = "Back to review queue" if actor == "tess" else "Back to claims"
    result = ""
    if decision:
        result = f"""<section class="panel" id="decision"><div class="section-heading">
          <h2>Decision</h2><strong class="total">{money(decision['total'])} approved</strong></div>
          {expense_table(decision['lines'], True)}
          {f'<p class="note">{e(decision["note"])}</p>' if decision['note'] else ''}
          <div class="inline-actions">
            <a class="button" href="/claims/{claim_id}/notices/decision">Decision letter</a>
            <a class="button" href="/claims/{claim_id}/notices/remittance">Remittance advice</a>
          </div></section>"""
    review = ""
    if actor == "tess" and claim["status"] in m.REVIEWABLE:
        reconcile = """<label class="check reconcile"><input type="checkbox" name="allocations_confirmed" value="yes"
           aria-label="Itemised allocations confirmed"><span><strong>Itemised allocations confirmed</strong><br>
           I checked each payment against the current itemised statement.</span></label>""" if form["other_insurance"] == "Yes" else ""
        review = f"""<section class="panel" id="assessment"><h2>Assessment</h2>
          <details class="review-form" {"open" if errors else ""}><summary>Request information</summary>
            <form method="post" action="/claims/{claim_id}/review">
              {csrf(token)}<input type="hidden" name="version" value="{claim['version']}">
              {textarea("request_note", "Information needed", required=True)}
              {select("evidence_required", "Requested evidence type", m.KINDS, blank="No specific attachment type")}
              <button class="button" name="action" value="request">Send request</button>
            </form>
          </details>
          <details class="review-form"><summary>Record decision</summary>
            <form method="post" action="/claims/{claim_id}/review">{csrf(token)}
              <input type="hidden" name="version" value="{claim['version']}">
              {textarea("decision_note", "Decision note (optional)")}
              {reconcile}
              <button class="button primary" name="action" value="decide">Finalize decision</button>
            </form>
          </details></section>"""
    content = f"""<a class="back" href="/">← {bring_back}</a>
      <div class="titlebar"><div><h1>{claim_number(claim_id)}</h1><p>Medical claim for {e(m.POLICIES[claim['policy']]['insured'])}</p></div>
        {badge(claim['status'])}</div>
      {alert(errors)}{alert(flash, "success")}{request_info(events, claim['status'])}
      {result}
      <section class="panel" id="cover"><h2>Cover and identity</h2>{detail_grid(identity(claim['policy']))}</section>
      <section class="panel" id="care"><h2>Care</h2>
         {detail_grid((("Admission date", display_date(form["admission"])), ("Discharge date", display_date(form["discharge"]))))}
         {f'<p class="note">{e(form["care_note"])}</p>' if form['care_note'] else ''}</section>
      <section class="panel" id="expenses"><h2>Submitted expenses</h2>{expense_table(form['lines'])}
         {detail_grid((("Other insurance", form['other_insurance']), ("Total paid by other insurer", money(form['other_total']))))}</section>
      <section class="panel" id="evidence"><h2>Evidence</h2>{attachment_list(files, claim_id)}</section>
      {review}{history(events, revisions, actor, rules)}"""
    return frame(claim_number(claim_id), content, token, actor, today, f"/claims/{claim_id}")


def notice(claim, token, actor, today, kind, rules):
    claim_id = claim["id"]
    policy = m.POLICIES[claim["policy"]]
    decision = json.loads(claim["decision"])
    title = "Decision letter" if kind == "decision" else "Remittance advice"
    payee = rules.notice_payee(policy, kind)
    lines = decision["lines"] if kind == "decision" else rules.remittance_lines(decision)
    payment = "Total approved" if kind == "decision" else "Payment amount"
    content = f"""<div class="notice-tools"><a class="back" href="/claims/{claim_id}">← Back to claim</a>
      <button type="button" class="button" data-print>Print {title.lower()}</button></div>
      <article class="panel printable">
        <div class="notice-mark">{shield()}<span>Harbor Fern Claims</span></div>
        <div class="titlebar"><div><h1>{title}</h1><p>Harbor Fern Family Medical</p></div>{badge(claim['status'])}</div>
        {detail_grid((("Claim reference", claim_number(claim_id)), ("Policy number", claim["policy"]),
            ("Insured person", policy["insured"]), ("Payee", payee), ("Decision date", display_date(claim["updated"]))))}
        <h2>Expense breakdown</h2>{expense_table(lines, True)}
        <p class="notice-total"><span>{payment}</span><strong>{money(decision['total'])}</strong></p>
        {f'<p class="note">{e(decision["note"])}</p>' if decision['note'] and kind == 'decision' else ''}
        <p class="small muted">Generated for a fictional claim in the Harbor Fern training environment.</p>
      </article>"""
    return frame(title, content, token, actor, today, f"/claims/{claim_id}/notices/{kind}")


def error_page(error, token, actor, today):
    content = f"""<div class="titlebar"><h1>We could not complete your request</h1></div>
      {alert(error.messages)}<a class="button" href="/">Return to workspace</a>"""
    return frame("Request unavailable", content, token, actor, today)
