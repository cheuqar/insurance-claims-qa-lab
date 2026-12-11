"""Settlement and notices for the claims team."""
from datetime import date

FOLLOW_UP_LIMIT = 60_000


def follow_up_day(line, discharge):
    return (date.fromisoformat(line["service_date"]) - date.fromisoformat(discharge)).days


def receipt_identity(line):
    return line["provider"].strip().casefold(), line["reference"].strip().casefold()


def eligible_payment(line, discharge):
    remaining = max(0, line["amount"] - line["other_paid"])
    if line["category"] == "Companion":
        return 0, "Companion charges are excluded."
    if line["category"] == "Follow-up":
        if not 1 <= follow_up_day(line, discharge) <= 30:
            return 0, "Treatment falls outside the discharge follow-up period."
        if remaining > FOLLOW_UP_LIMIT:
            return FOLLOW_UP_LIMIT, "Eligible balance reduced to the follow-up visit limit."
    if not remaining:
        return 0, "No eligible balance remains after the other insurer's payment."
    if line["other_paid"]:
        return remaining, "Eligible balance after the other insurer's payment."
    return remaining, "Eligible expense."


def has_receipt(line, candidates):
    return any(receipt_identity(item) == receipt_identity(line) for item in candidates)


def settle(latest, original, note):
    lines = []
    for line in latest["lines"]:
        approved, reason = eligible_payment(line, latest["discharge"])
        lines.append({**line, "approved": approved, "reason": reason})
    return {"lines": lines, "total": sum(line["approved"] for line in lines), "note": note}


def notice_payee(policy, notice):
    return policy["payee"]


def remittance_lines(decision):
    return decision["lines"]


def event_date(event, revisions, assessor):
    return event["business_date"]
