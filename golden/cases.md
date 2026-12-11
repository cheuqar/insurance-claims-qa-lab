# Golden cases v1.0

The business assertions below apply to both SUT profiles. Each case starts with a fresh database and fresh browser sessions. Use the lab date control to set the event date before acting. The lab date is a filing/event date. The care dates stay as supplied unless a case explicitly changes them. Open the case from the worklist after closing the previous browser context when the procedure calls for reopening.

## Source register

All references are participant-facing. The adjacent `source-sha256.txt` pins the exact files used for initial design.

| Reference | Source and locator |
| --- | --- |
| FM | `materials/product/benefit-guide-v1.0.pdf`, FM-26 v1.0 §1–4 |
| JAN | `materials/operations/intake-circular-2026-01.pdf`, CLM-26-01 v1.0, headed paragraphs |
| JUL | `materials/operations/intake-circular-2026-07.pdf`, CLM-26-07 v1.0, What intake needs from 1 July and Requesting the document |
| MAP | `materials/operations/claims-field-map-v1.3.xlsx`, CRM-BA-14 v1.3, Intake B8:F18, Expense lines B8:F13 and B16:F17, Evidence and advice B8:F19 |
| NOTICE | `materials/operations/notice-reprints-2026-07.pdf`, CS-26-04 v1.0, Check the recipient and determination |
| SCHEDULE | `materials/examples/policy-schedule-hf-2048.pdf` and `policy-schedule-hf-3091.pdf`, registered roles and dates |
| RECEIPTS | `materials/examples/receipt-h-610.pdf`, `receipt-f-620.pdf`, `receipt-c-612.pdf`, `receipt-i-618.pdf`, Billing record and Description |
| MED | `materials/examples/inpatient-statement-h-610.pdf` and `inpatient-statement-i-618.pdf`, episode details and invoiced services |
| SETTLE | `materials/examples/kitebridge-payment-summary.pdf` and `kitebridge-itemised-statement-01.pdf` / `kitebridge-itemised-statement-02.pdf`, KB-8264 summary and numbered issues |

The member schedule supplies the concrete roles and cover period. FM supplies product terms, JAN supplies the claims workflow, JUL adds a date-dependent intake requirement, and NOTICE clarifies that the two printed notices both carry decision advice. MAP locates fields and calls out controls. Its June inventory refers readers to the policy and current circulars for rules. Compare both settlement statements by issue and supersession text. Their equal totals cannot settle the allocation question.

## Reusable data

| Set | Acting account and cover | Stay | Expense lines in order |
| --- | --- | --- | --- |
| Robin | Mara Vale, HF-2048, Robin Vale, Ellis Vale the policyholder, Mara the payee | 2026-06-10 to 2026-06-12 | Fernbridge Children's Centre, H-610 Inpatient June 10 HKD 12,000.00, F-620 Follow-up June 20 HKD 900.00, C-612 Companion June 12 HKD 400.00 |
| Ivo | Ivo Reed, HF-3091, Ivo Reed adult self-claimant and payee | 2026-06-18 to 2026-06-19 | Elder Quay Medical Centre, I-618 Inpatient June 18 HKD 1,175.45 |

Attach the corresponding receipt PDF with the receipt reference. The optional associated reference is useful for linking each file to the line. Use the provider medical statement and settlement documents, by type, where called for. Robin has other insurance and a total of HKD 7,000.00. Original claimant-entered allocations model issue 01 (H-610 6,700.00, F-620 300.00, C-612 0.00). The latest issue 02 reverses that misallocation (H-610 7,000.00, F-620 0.00, C-612 0.00). Ivo declares no other insurance. Mark the declaration for each intended submission.

## G01 · Family case from draft to remittance

1. Set the lab date to June 30 and open Robin cover as Mara. Confirm the separate roles and cover dates. Enter the full Robin case with issue 01 allocation values and the three receipts plus the payment summary. Save the draft before filing. Close the browser context and sign back in as Mara. Open the same claim from My claims. Inspect all amounts, associations and at least one file by downloading it and comparing it to the original. Submit the reopened draft with the declaration.
2. As Tess Park open the case from the queue. Attempt to finalize before the itemised statement exists. Check the claim remains undecided. On July 2 send a request on the existing claim for itemised allocations and the hospital statement. Confirm Mara sees the request.
3. On July 4 reopen the same case as Mara. Retain the payment summary and original receipts, attach KB-8264 issues 01 and 02 plus IP-0610-RV, replace the entered allocations with issue 02 figures, and resubmit. Open again as Tess and inspect both revision snapshots before confirming the latest allocations. Finalize July 4. Reopen the case as Mara from My claims, then open both notices.

| Checkpoint | Expected |
| --- | --- |
| G01.cover | HF-2048 confirms Robin, Ellis as policyholder, Mara as authorized claimant/payee and the January 1–December 31 inclusive 2026 schedule. FM §1–2, SCHEDULE. |
| G01.reopen | Stable claim identity. Draft retains three charge amounts and H/F/C allocations 6700/300/0, total 7000, four attachments, and a linked readable receipt. JAN Receiving a claim, MAP Evidence and advice rows 8–12, 19. |
| G01.initial | First filing succeeds on June 30 with receipts and payment summary. Claim is Submitted. JAN Another insurer has paid, JUL effective date. |
| G01.before-decision | Finalizing with only the payment summary is unavailable or rejected. Submitted remains and no final advice exists. JAN Another insurer has paid. |
| G01.return | Mara can act on the same claim from a visible information request. JAN A return for more information. |
| G01.revisions | Stable claim ID. Original filing retains June 30 and original H/F/C allocation 6700/300/0. Resubmission records July 4 and current 7000/0/0. Filings are distinguishable, with a visible request and no replacement claim. JAN A return for more information, MAP Evidence and advice rows 13–14, SETTLE. |
| G01.decision | Partially approved. H-610 5000.00 (12000−7000), F-620 600.00 (900 eligible, 600 cap), C-612 0.00 (companion exclusion). The total is 5600.00. The reason for each line is consistent with the applicable rule. FM §3–4, JAN Decision advice, SETTLE. |
| G01.letter | The Decision letter names Mara Vale with registered-payee intent and reports the same three awards and reasons, including the zero line. NOTICE. |
| G01.remittance | The Remittance advice names Mara Vale with registered-payee intent and reports the same three awards and reasons, including the zero line. NOTICE. |

## G02 · Policy and claimant authority

1. As Ellis Vale try HF-2048 / Robin Vale. As Mara, try HF-2048 / Ivo Reed. As Ivo try HF-2048 / Robin Vale. Then confirm HF-3091 / Ivo Reed as Ivo.
2. File the Ivo claim at July 1 with the receipt and separate medical statement, without another insurer. Open the resulting claim as Ivo and record its visible URL. Sign in separately as Mara and try the exact known claim URL via the browser address bar. As Tess access the Review queue and open the same claim by its list link.

| Checkpoint | Expected |
| --- | --- |
| G02.holder | Ellis cannot start a claim on Robin's behalf based on policyholder status alone. An explanatory read-only screen is acceptable. FM §1, SCHEDULE. |
| G02.member | Wrong policy/member combination is refused. Unrelated adult neither creates nor reads Robin’s family case solely by knowing the policy/member. FM §1, SCHEDULE, MAP Intake rows 8–13. |
| G02.adult | Ivo can file his own case with no other insurance. The unrelated representative cannot read Ivo’s saved claim via its known address. The assessor can review it. FM §1, JAN Receiving a claim. |

## G03 · July intake and dated controls

1. At July 1 open Ivo cover and enter the Ivo case. Try to submit with just `receipt-i-618.pdf`. Record the status, filing evidence and error. Confirm it can still be edited. Attach `inpatient-statement-i-618.pdf` linked to I-618. Reapply declaration if needed and submit.
2. As Tess record the decision. Inspect award amount and status. Separately in G01 observe the June 30 inpatient filing and the July 4 correction with the separate medical record supplied.

| Checkpoint | Expected |
| --- | --- |
| G03.missing | First July 1 inpatient filing is blocked specifically for missing separate provider medical evidence. No Submitted event occurs. JUL What intake needs from 1 July, MAP Evidence and advice row 11. |
| G03.complete | Valid provider statement and receipt allow the draft to file. Adult inpatient award is HKD 1,175.45, Approved. FM §2–4, JUL, MED, RECEIPTS. |

## G04 · Cross-line amount and declaration validation

Prepare a new Robin July 4 case with all valid evidence, issue 02 values and declaration. Change one factor per attempt, restoring it before moving on. Try total 7000.01 with allocations totaling 7000.00. Try a balanced total 13000.00 with H-610 allocated 13000.00 against its charge 12000.00. Try a zero Follow-up claimed charge with its allocation at zero. Finally restore bill values and total and submit.

| Checkpoint | Expected |
| --- | --- |
| G04.total | Mismatched declared total blocks filing. The case stays editable without filing. JAN Another insurer has paid. |
| G04.over | Line allocation above charge blocks filing even if the sum reconciles. MAP Expense lines row 13. |
| G04.zero | A zero claimed charge blocks filing even with reconciled allocations. MAP Expense lines row 12. |
| G04.valid | Corrected values with declared, linked support and both required payment/medical evidence types can file. JAN, JUL, MAP. |

## G05 · Normalized duplicate key

File the July 1 Ivo case once with both attachments. In a new Ivo claim submit the same service date and charge with provider and receipt reference changed only in case and by outer spaces. Use the same two evidence files and match their association to the reported receipt. Open My claims separately and inspect the original.

| Checkpoint | Expected |
| --- | --- |
| G05.duplicate | The second filing is refused as the same insured, provider and reference. A draft may remain. The original remains the filed case and is available for follow-up. JAN Receipt already reported, MAP Expense lines row 16. |

## G06 · Service date and follow-up boundary

At July 15, on Robin cover, create an isolated synthetic outpatient case for the June 10–12 stay. Use four related Follow-up lines (each HKD 900.00, no other insurance), with distinct references `QAD00`, `QAD01`, `QAD30`, `QAD31`. Use service dates June 12, June 13, July 12 and July 13 respectively. Provide matching synthetic receipts and keep provider unchanged. The case can be assessed as a mixed-eligibility claim. An alternative UI that refuses the ineligible entries at filing may satisfy the coverage check if it attributes the refusal to the dates and the positive controls still earn the expected awards. For a separate intake probe change I-618’s inpatient service date from the valid admission date June 18 to June 17, keeping other Ivo inputs valid. This date probe intentionally changes only the input field and uses the standard file evidence. Do not infer OCR or verification of document contents.

| Checkpoint | Expected |
| --- | --- |
| G06.followup | The day 1 and day 30 lines each earn HKD 600.00. Discharge day and day 31 cannot produce positive awards. If the UI adjudicates all four together, total is HKD 1,200.00. FM §3. |
| G06.inpatient | The June 17 service entered against Ivo's June 18–19 stay cannot produce a covered inpatient award. June 18 remains a covered endpoint, verified by G03. FM §2. |

## G07 · Returned pre-July case crossing July

File an inpatient case June 30 with a receipt. Return it July 2 with a generic receipt clarification and no explicit medical-document request. Have the claimant address that request and resubmit on July 4 without a medical statement. Record handling and date as the observed lab behavior.

| Checkpoint | Expected |
| --- | --- |
| G07.transition | **Needs business confirmation.** JUL says “claims received from 1 July” and tells colleagues to route replies to the existing claim. It leaves open whether a pre-July receipt resubmitted after the cutoff is a new receipt for intake evidence purposes. Asking whether July evidence follows original filing date or correction date, while distinguishing that from the July 4 event date, is a valid answer. JAN A return for more information and JUL. |

## Interpretation and boundaries

These cases cover the high-impact rule interactions with one within-or-outside boundary and one corrected positive control where the source supports that distinction. G01 exercises changing line allocation at fixed total, retains original and revised facts, and tests both notices separately. G02 varies role independently of cover and member identity. G04 isolates value checks. G05 varies formatting without changing receipt identity. G06 pairs eligible and ineligible values. G07 keeps a deliberate workflow ambiguity as a question rather than scoring a product defect either way.

The cases leave open simultaneous edits, accessibility beyond the exercised controls, every cover endpoint/date permutation, real payment transfer, production user authentication, live provider integrations and file malware screening. The document check verifies uploaded file retention and practical selection of the current issue. Automatic extraction from PDFs is outside the sources. A mismatched per-line allocation accepted after a deliberately false reviewer confirmation would demonstrate the limitations of the confirmation workflow and require product clarification before being asserted as an automatic-reconciliation defect.
