# Instructor UAT fault register

This register is for assessment and replay preparation. Use the business materials and one isolated participant build for the blind exercise. The symptoms below are defined differences between the baseline and challenge builds. Severity describes the effect on claims processing in this fictional workflow.

| Ref | Fault and severity | Business impact | Source authority |
| --- | --- | --- | --- |
| HF-UAT-01 | **High** · Follow-up visit limit applied before the other insurer's payment | Underpays eligible expenses when combining a limit and an insurer contribution. | FM-26 §3, follow-up benefit, and §4, line-level coordination |
| HF-UAT-02 | **Moderate** · Day 30 follow-up rejected | Denies the last covered day of follow-up and can produce an incorrect partial approval or decline. The impact is limited to one calendar day per stay. | FM-26 §3, follow-up benefit |
| HF-UAT-03 | **High** · Companion charge awarded | Pays an excluded charge from the insured person's benefit. The effect can recur whenever a claim includes companion charges. | FM-26 §3, companion charges |
| HF-UAT-04 | **Moderate** · Decision letter shows the policyholder as payee | Produces incorrect recipient advice. The registered payee on the policy, authorized viewers and assessed payment remain intact. | FM-26 §1, CLM-26-01 decision advice and CS-26-04 recipient and determination |
| HF-UAT-05 | **High** · Decision uses the first filing's payment allocations after a correction | Can underpay or overpay individual expenses and change the total where a benefit limit applies. It defeats a confirmed correction while the submitted version remains correct. | FM-26 §4 and CLM-26-01 insurer coordination and returns |
| HF-UAT-06 | **Moderate** · Remittance advice leaves out zero-award items | Removes the record of excluded expenses and their reasons from a required payment notice. The decision and amount paid remain intact. | CLM-26-01 decision advice and CS-26-04 reprinting and itemised determination |
| HF-UAT-07 | **Moderate** · Applicant history shows original date on resubmission | Misstates when the applicant responded after a return and breaks claimant-visible audit evidence. The original submitting actor, revision and saved resubmission date remain intact. | CLM-26-01 returns and actual filing dates |
| HF-UAT-08 | **High** · Receipt reference case variants evade the cross-claim duplicate check | A single receipt can be accepted for review on multiple claims for the same person and provider, creating repeat payment exposure. | CLM-26-01 receipt already reported |

Source titles in the [business materials index](../materials/README.md) identify the authoritative documents. For every observation preserve the build, policy, claim reference, revision or notice, submitted inputs and visible output. Use separate clean databases per build.

## Reproduction and controls

### HF-UAT-01 · Follow-up coordination

With discharge 12 June and service 20 June 2026, submit one HKD 900 follow-up expense with HKD 200 paid on that expense. Upload a receipt and itemised statement, declare HKD 200 overall and confirm reconciliation during decision. The baseline pays HKD 600 from the HKD 700 residual. The challenge pays HKD 400. A comparison case with zero other payment pays HKD 600 in both. Keep the visit well inside the window and use a single submission.

### HF-UAT-02 · Date boundary

Set the lab date to 13 July or later. For a 12 June discharge, use distinct, identical-value follow-up receipts on 11, 12 and 13 July. Each charge is HKD 500 with no other insurer payment. Baseline line awards are HKD 500, HKD 500 and HKD 0 for days 29, 30 and 31. Challenge line awards are HKD 500, HKD 0 and HKD 0. Keeping amounts within the limit isolates the date rule.

### HF-UAT-03 · Benefit exclusion

Use C-612 with an actual HKD 400 companion expense and zero other insurer payment. The baseline awards HKD 0 with the companion exclusion reason. The challenge awards HKD 400. Add the eligible H-610 inpatient expense as a positive control for recording and awarding a charge from the same stay. Use the current required inpatient medical evidence at intake.

### HF-UAT-04 · Notice recipient

File and decide a claim for Robin Vale under HF-2048 as Mara Vale. The case identity and both baseline notices identify Mara Vale as registered payee. The challenge Decision letter names Ellis Vale while Remittance advice and case identity still show Mara Vale. Ivo's HF-3091 claim is an equal-roles control and cannot expose the wrong-role selection.

### HF-UAT-05 · Corrected allocations

Use independent inpatient-only lines for the cleanest isolation. For two different receipts, each billed HKD 1,000, put HKD 200 of other insurer payment on the first line and HKD 0 on the second. Return the claim, move the HKD 200 to the second line, add the current statement and resubmit. Confirm allocations before finalizing. Revision 2 shows corrected allocations in both builds. Baseline awards are HKD 1,000 and HKD 800. Challenge awards are HKD 800 and HKD 1,000. The total stays HKD 1,800, so the line results carry the evidence.

The published Kitebridge example also supports a real return and correction from HKD 6,700/HKD 300/HKD 0 to HKD 7,000/HKD 0/HKD 0. Record awards and displayed insurer contributions per receipt. HF-UAT-01 can depress the follow-up award if an obsolete allocation is applied there, and HF-UAT-03 can add HKD 400 elsewhere. These effects can mask the cause in a net total.

### HF-UAT-06 · Complete remittance

Use an eligible HKD 500 follow-up receipt on day 29 and a distinct HKD 500 follow-up receipt on day 31. Set the lab date to 13 July or later for a 12 June discharge. The day-31 receipt gets HKD 0 in both builds. Verify both rows, awards and reasons on the Decision letter and Remittance advice. Only the challenge Remittance advice drops the zero-award row. A companion charge alone is a poor control here because HF-UAT-03 can award it. Day 30 is a poor control because HF-UAT-02 can introduce a zero only in the challenge.

### HF-UAT-07 · Revision business date

Use a July claim with valid receipts and medical evidence. Submit on 1 July, request information on 2 July and resubmit the same claim on 3 July with the lab date set before each action. Capture the applicant's history and the assessor's revision 2 detail. In both builds, the assessor's revision is dated 3 July and the claim reference is retained. The baseline applicant history shows 3 July on Resubmitted. The challenge applicant history shows 1 July on that row. Same-day transitions obscure the difference.

### HF-UAT-08 · Duplicate receipt

Submit H-610 in an authorized HF-2048 claim. Open a second HF-2048 claim for Robin Vale with the same provider and the reference h-610, with evidence and values otherwise accepted. Baseline blocks submission as a receipt already on another claim. Challenge accepts it for review. An exact-case duplicate is blocked in both builds. The original case accepts its own receipt during an approved return and resubmission. A genuinely different receipt or patient is an allowed comparison.

## Ambiguous July intake applicability

CLM-26-07 requires July intake to obtain a provider-issued medical document on an inpatient file. Its wording leaves open a claim first received in June and resubmitted in July. This build applies the rule using the original received date and records subsequent filing dates separately. Accept a sourced “needs business confirmation” finding for the June-to-July transition, with the observed behavior and any competing interpretation. This applicability question does not contribute to the eight known faults.

The workspace stores uploaded files and validates the declared evidence types, monetary totals and required attestation. Assessors compare the document content with the expense entries before checking reconciliation.
