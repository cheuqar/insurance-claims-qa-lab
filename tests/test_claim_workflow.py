"""Integration checks for the baseline SQLite claim workflow."""
from pathlib import Path
import json
import tempfile
import unittest

from app import model as m, settlement, ui


class ClaimWorkflowTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "lab.sqlite3"
        m.initialize(self.path)

    def start(self, actor="mara"):
        number = m.ACTORS[actor]["policy"]
        with m.connect(self.path) as db:
            return m.start_claim(db, actor, number, m.POLICIES[number]["insured"])

    def form(self, reference="H-610", service_date="2026-06-10"):
        return {
            "admission": "2026-06-10", "discharge": "2026-06-12", "declaration": "yes",
            "other_insurance": "No",
            "line_0_category": "Inpatient", "line_0_provider": "Fernbridge Children's Centre",
            "line_0_reference": reference, "line_0_service_date": service_date,
            "line_0_amount": "12000", "line_0_other_paid": "0",
        }

    def add_line(self, form, index, category, service, reference, amount, payment="0"):
        fields = {"category": category, "service_date": service, "reference": reference, "amount": amount,
                  "provider": "Fernbridge Children's Centre", "other_paid": payment}
        form.update({f"line_{index}_{name}": value for name, value in fields.items()})

    def edit(self, claim_id, form, action, payload=None, actor="mara", version=None):
        with m.connect(self.path) as db:
            claim = m.load_claim(db, actor, claim_id)
            fields = {**form, "action": action, "version": str(claim["version"] if version is None else version)}
            return m.save_editor(db, actor, claim_id, fields, payload, settlement)

    def attach(self, claim_id, form, kind, actor="mara"):
        self.edit(claim_id, {**form, "attachment_kind": kind}, "attach", ("fixture.txt", b"sample"), actor)

    def row(self, claim_id, actor="mara"):
        with m.connect(self.path) as db:
            return m.load_claim(db, actor, claim_id)

    def clock(self, value):
        with m.connect(self.path) as db:
            m.set_lab_date(db, value)

    def assess(self, claim_id, action, **values):
        with m.connect(self.path) as db:
            claim = m.load_claim(db, "tess", claim_id)
            return m.review_claim(db, "tess", claim_id, {
                "action": action, "version": str(claim["version"]), **values,
            }, settlement)

    def test_intake_requirements_and_file_visibility_through_correction(self):
        claim_id = self.start()
        form = self.form()
        form.update({"other_insurance": "Yes", "other_total": "7000", "line_0_other_paid": "6700"})
        self.add_line(form, 1, "Follow-up", "2026-06-20", "F-620", "900", "300")
        self.add_line(form, 2, "Companion", "2026-06-12", "C-612", "400")
        self.attach(claim_id, form, "Receipt")
        self.attach(claim_id, form, "Other insurer summary")
        with self.assertRaisesRegex(m.ClaimError, "provider-issued medical document"):
            self.edit(claim_id, form, "submit")
        self.assertEqual(self.row(claim_id)["status"], "Draft")
        self.attach(claim_id, form, m.MEDICAL_DOCUMENT)
        self.edit(claim_id, form, "save")
        self.assertEqual(json.loads(self.row(claim_id)["form"])["lines"][0]["other_paid"], "6700")
        self.assertEqual(self.edit(claim_id, form, "submit"), "Submitted")
        with self.assertRaisesRegex(m.ClaimError, "itemised statement"):
            self.assess(claim_id, "decide", allocations_confirmed="yes")

        self.clock("2026-07-02")
        self.assess(claim_id, "request", request_note="Please add the confirmed itemised statement.",
                    evidence_required=m.ITEMISED_STATEMENT)
        form.update({"line_0_other_paid": "7000", "line_1_other_paid": "0"})
        with self.assertRaisesRegex(m.ClaimError, "Upload a new attachment"):
            self.edit(claim_id, form, "submit")
        self.attach(claim_id, form, m.ITEMISED_STATEMENT)
        with m.connect(self.path) as db:
            files = m.list_attachments(db, claim_id)
            self.assertEqual(files[-1]["kind"], m.ITEMISED_STATEMENT)
            file_id = files[-1]["id"]
            with self.assertRaisesRegex(m.ClaimError, "could not be found"):
                m.load_attachment(db, "tess", claim_id, file_id)
        self.clock("2026-07-03")
        self.assertEqual(self.edit(claim_id, form, "submit"), "Resubmitted")
        with m.connect(self.path) as db:
            self.assertEqual(m.load_attachment(db, "tess", claim_id, file_id)["file"], b"sample")
        with self.assertRaisesRegex(m.ClaimError, "Confirm reconciliation"):
            self.assess(claim_id, "decide")
        self.assertEqual(self.assess(claim_id, "decide", allocations_confirmed="yes"), "Partially approved")
        claim = self.row(claim_id)
        decision = json.loads(claim["decision"])
        self.assertEqual(decision["total"], 560_000)
        self.assertEqual([line["approved"] for line in decision["lines"]], [500_000, 60_000, 0])
        with m.connect(self.path) as db:
            revisions = m.list_revisions(db, claim_id)
            self.assertEqual([(r["number"], r["business_date"]) for r in revisions], [
                (2, "2026-07-03"), (1, "2026-07-01"),
            ])
            rendered = ui.view_claim(claim, "token", "mara", m.lab_date(db), m.list_attachments(db, claim_id),
                                     m.list_events(db, claim_id), revisions, settlement)
            self.assertIn('<time datetime="2026-07-03">3 Jul 2026</time>', rendered)
        for notice in ("decision", "remittance"):
            rendered = ui.notice(claim, "token", "mara", "2026-07-03", notice, settlement)
            self.assertIn("<dt>Payee</dt><dd>Mara Vale</dd>", rendered)
            self.assertIn("Companion charges are excluded.", rendered)
            self.assertIn("HKD 5,600.00", rendered)

    def test_roles_and_stale_updates(self):
        with self.assertRaisesRegex(m.ClaimError, "Only the registered representative"):
            self.start("ellis")
        claim_id = self.start()
        for other in ("ellis", "ivo", "tess"):
            with self.assertRaisesRegex(m.ClaimError, "unavailable"):
                self.row(claim_id, other)
        form = self.form()
        self.assertEqual(self.edit(claim_id, form, "save"), "Draft")
        with self.assertRaisesRegex(m.ClaimError, "changed after you opened"):
            self.edit(claim_id, form, "save", version=0)
        adult_id = self.start("ivo")
        with self.assertRaisesRegex(m.ClaimError, "unavailable"):
            self.row(adult_id)

    def test_receipt_identity_distinguishes_people_and_rejects_another_case(self):
        claim_id = self.start()
        form = self.form()
        for kind in ("Receipt", m.MEDICAL_DOCUMENT):
            self.attach(claim_id, form, kind)
        self.edit(claim_id, form, "submit")
        case_two = self.start()
        repeated = self.form(reference="  h-610  ")
        for kind in ("Receipt", m.MEDICAL_DOCUMENT):
            self.attach(case_two, repeated, kind)
        with self.assertRaisesRegex(m.ClaimError, "already recorded on another claim"):
            self.edit(case_two, repeated, "submit")
        adult_id = self.start("ivo")
        for kind in ("Receipt", m.MEDICAL_DOCUMENT):
            self.attach(adult_id, repeated, kind, actor="ivo")
        self.assertEqual(self.edit(adult_id, repeated, "submit", actor="ivo"), "Submitted")

    def test_cross_date_validation_and_open_case_uses_original_received_date(self):
        self.clock("2026-06-30")
        claim_id = self.start()
        form = self.form(service_date="2026-01-01")
        form.update({"admission": "2025-12-31", "discharge": "2026-01-01"})
        self.attach(claim_id, form, "Receipt")
        self.assertEqual(self.edit(claim_id, form, "submit"), "Submitted")
        self.clock("2026-07-01")
        self.assess(claim_id, "request", request_note="Add details in the care notes.")
        form["care_note"] = "Additional fictional details."
        self.assertEqual(self.edit(claim_id, form, "submit"), "Resubmitted")
        self.assertEqual(self.assess(claim_id, "decide"), "Approved")

    def test_follow_up_and_money_boundaries(self):
        self.clock("2026-07-13")
        claim_id = self.start()
        form = self.form()
        form.update({"line_0_category": "Follow-up", "line_0_service_date": "2026-07-12", "line_0_amount": "900",
                     "line_0_other_paid": "200.17", "other_insurance": "Yes", "other_total": "200.17"})
        self.add_line(form, 1, "Follow-up", "2026-07-13", "F-713", "800.50")
        self.attach(claim_id, form, "Receipt")
        self.attach(claim_id, form, m.ITEMISED_STATEMENT)
        with self.assertRaisesRegex(m.ClaimError, "match the payments allocated"):
            self.edit(claim_id, {**form, "other_total": "200.18"}, "submit")
        self.edit(claim_id, form, "submit")
        self.assess(claim_id, "decide", allocations_confirmed="yes")
        decision = json.loads(self.row(claim_id)["decision"])
        self.assertEqual([line["approved"] for line in decision["lines"]], [60_000, 0])

    def test_reset_preserves_schema_and_reseeds(self):
        claim_id = self.start()
        form = self.form()
        self.attach(claim_id, form, "Receipt")
        self.clock("2026-12-29")
        m.initialize(self.path, reset=True)
        with m.connect(self.path) as db:
            self.assertEqual(m.lab_date(db), m.INITIAL_DATE)
            self.assertEqual(m.list_claims(db, "mara"), [])
            self.assertEqual(m.list_attachments(db, claim_id), [])
            self.assertEqual(m.list_events(db, claim_id), [])
        self.assertEqual(self.start(), claim_id)


if __name__ == "__main__":
    unittest.main()
