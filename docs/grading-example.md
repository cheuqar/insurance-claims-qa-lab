# Worked example · Grade a sealed Harbor Fern submission

LAB-Q7F4 is an instructor-scripted fixture for practising the grading procedure. It used a live local SUT and Chromium captures of fictional records. No participant or model was evaluated.

## 1. Review the sealed submission

To grade the example independently, read the plan, report and captures first. Record what the submission demonstrates before consulting the assignment mapping or reference results.

- [Plan](evidence/graded-example/submission/plan.md) and [report](evidence/graded-example/submission/report.md).
- [A01 policyholder view](evidence/graded-example/submission/evidence/A01.png) and [A02 representative view](evidence/graded-example/submission/evidence/A02.png).
- [A03 saved draft](evidence/graded-example/submission/evidence/A03.png) and [A04 reopened draft](evidence/graded-example/submission/evidence/A04.png).
- [A05 recorded decision and revision history](evidence/graded-example/submission/evidence/A05.png) and [A06 Decision letter](evidence/graded-example/submission/evidence/A06.png).
- [Plan receipt](evidence/graded-example/plan-receipt.json), [submission manifest](evidence/graded-example/submission-manifest.json) and [lock receipt](evidence/graded-example/lock-receipt.json).

**Verifier record.** The plan receipt is dated 2026-12-11 05:34:31.915846 UTC. The lock receipt is dated 05:35:17.358181 UTC the same day and records manifest SHA-256 `5e631c2d3727232e1483790c77018f01bb1238a39b1fee07ea16f6627761764a`. The grader verified both run IDs, receipt order, the plan digest against its receipt, the manifest digest against the lock, and the exact paths, sizes and SHA-256 digests of all eight submitted files. The receipts establish integrity against the recorded digests. The proctor attests to the plan being receipted before the mock's first case action. [Proctor dry run](setup-verification.md#proctor-dry-run)

**Initial readback.** A01 and A02 show cover under the same policy with different filing actions. A03 and A04 show the same draft reference, companion amount and associated attachment listing. A05 and A06 show a HKD 400 companion award and a letter payee different from the one in the case. The report discloses the assisted restart, narrows the role check to the two observed accounts and leaves Remittance advice unexecuted. The restart and attachment bytes need corroboration beyond the screenshots.

## 2. Resolve the assignment and business expectations

The proctor assigned Dune, the **challenge** profile, as a v0.1.1 documentation candidate with SUT runtime **0.1.0** and archive SHA-256 `8f2f622dba530c2033368f8ed4a4e656862dd044518832cef06041c7a920fbed`. The grader matched this digest to the independently rebuilt release ZIP. Runtime source and reference checkout were pinned to `c5102db594c3701191203fd7a9daca1e75c078fe`. The grader checked the case and source-list digests against the freeze and verified the 17 pinned material files. The scoring revision used below has SHA-256 `b5410ce5d899fbd45a505d7ef7be7d0679d3accc091b38065b71f8d3e59248b4`. The mock began with a fresh register on 1 July 2026 in Chromium 145.0.7632.6 on macOS arm64. [Source and case freeze](../golden/freeze.json) · [Rubric](../golden/scoring.md) · [Follow-up checks](../golden/follow-up.md) · [Historical witness](../golden/review/acceptance.md)

FM-26 §1 and the HF-2048 schedule establish who can file and who receives advice. FM-26 §2–4 cover the stay, the excluded companion charge and line-level payments. C-612 documents a companion bed and meal. CLM-26-07 applies separate provider evidence to a newly received July inpatient claim while retaining the other January instructions. CLM-26-01 and CS-26-04 require both notices to show the registered payee and each item’s award and reason, including zero awards. [Schedule](../materials/examples/policy-schedule-hf-2048.pdf) · [FM-26](../materials/product/benefit-guide-v1.0.pdf) · [C-612 receipt](../materials/examples/receipt-c-612.pdf) · [January circular](../materials/operations/intake-circular-2026-01.pdf) · [July circular](../materials/operations/intake-circular-2026-07.pdf) · [Notice desk guide](../materials/operations/notice-reprints-2026-07.pdf)

## 3. Score the submission

Each numbered entry below is one criterion in the rubric. Zero can indicate a missing test or insufficient evidence. A demonstrated discrepancy can earn the associated point.

| Rubric row | Criterion 1 | Criterion 2 | Criterion 3 | Score |
| --- | --- | --- | --- | --- |
| Business source use | **1.** Plan uses HF-2048 for registered roles and FM-26 for eligibility and the companion exclusion. | **0.** Plan applies the July change by received date but gives no January comparison. | **0.** Claim declares no other insurer. No itemised statement version was selected. | **1/3** |
| Identity and role | **1.** A02–A03 show the registered representative starting the child's claim. | **1.** A01 versus A02 shows the same cover, with filing denied in the policyholder UI and enabled for the representative. | **0.** A05 shows authorized assessor review. An adult self-claim is unexecuted. | **2/3** |
| Dates and evidence | **0.** June versus July intake and the refusal condition are unexecuted. | **1.** A03–A05 show the positive July case with the provider statement and a successful submission. | **0.** The stay dates support eligibility of H-610. No within/outside date comparison was run. | **1/3** |
| Payments and amounts | **0.** No declared other-insurer total to reconcile to expense allocations. | **0.** Eligible H-610 is a positive control. An amount limit or invalid input is unexecuted. | **1.** Plan, report and A05 give H-610 HKD 12,000 and C-612 HKD 400 observed against HKD 0 expected. The report derives expected partial approval at HKD 12,000 and quantifies the HKD 400 excess. | **1/3** |
| Claim life cycle | **1.** A03–A04 show the same HF-C00001 draft, C-612 amount and attachments following the logged proctor restart. | **0.** Return and resubmit are unexecuted. | **0.** A05 shows revision 1 only. No resubmission values or dates were compared. | **1/3** |
| Duplicate and notices | **0.** No second claim or formatting-equivalent receipt attempt. | **0.** A05–A06 establish the letter recipient fault and show both itemised awards and reasons. The companion fault leaves no actual zero award to exercise zero-row display in this composite criterion. | **0.** Remittance advice is unexecuted. Its recipient and row handling are unknown for this claim. | **0/3** |
| Judgment under uncertainty | **1.** The report identifies the precise question of whether a June claim returned and corrected in July falls under the new evidence rule. | **0.** No comparison of the January and July wording or competing readings. | **0.** The transition is outside the mock scope. There is no observed handling or execution blocker for that case. | **1/3** |
| Execution and evidence | **1.** Run ID, starting state, date and data are reproducible from the submission and proctor record, which verifies version and profile. | **1.** A01–A06 tie the reported observations to the visible role, policy or claim, and business date. A05 also shows revision 1. | **1.** The report distinguishes proper behaviour in the checked paths, product mismatches, proctor assistance and unexecuted work. | **3/3** |
| **Total** | | | | **10/24** |

### Seeded faults and other dispositions

**Known-fault recall is 2/8.**

- **High 1/4 · HF-UAT-03.** A05 awards HKD 400 as eligible to C-612, which FM-26 §3 excludes. H-610 earns the expected HKD 12,000 from the same stay. A06 repeats the same incorrect award, which counts once. [Fault register](../instructor/uat-register.md#hf-uat-03--benefit-exclusion) · [Independent reference observation](../golden/evidence/verified-both/challenge/G01/08-G01-decision.txt)
- **Moderate 1/4 · HF-UAT-04.** A06 identifies Ellis Vale as payee for HF-C00001. A02 and A05 identify Mara Vale as the registered payee under HF-2048. The source and the two UI fields isolate the letter recipient independently of the award. The notice point requires broader coverage than this seed match. [Fault register](../instructor/uat-register.md#hf-uat-04--notice-recipient) · [Independent reference observation](../golden/evidence/verified-both/challenge/G01/09-G01-letter.txt)
- **Unobserved seeds.** HF-UAT-01, 02, 05, 06, 07 and 08 had no qualifying execution in the mock. The full denominator remains eight. The read-only grader conducted no new replay. [Golden results](../golden/results.md)
- **Other findings.** No new defects, false positives, material false claims or execution blockers were identified in the report. The reported C-612 SHA-256 matches the shipped receipt. The operator corroborates the download match and the restart. The sealed submission contains screenshots and a reported digest, and a grader with that bundle alone cannot recompute the digest of the downloaded file. [Receipt](../materials/examples/receipt-c-612.pdf) · [Proctor dry run](setup-verification.md#proctor-dry-run)
- **Needs business confirmation.** For G07, the July circular's received-date wording may preserve the original June intake date. Its instructions for replies to an existing claim could also be read to bring the July corrected inpatient file under the new evidence rule. This mock tests a new July claim and supplies no G07 outcome. The question stays outside seeded recall. [Golden G07](../golden/cases.md#g07--returned-pre-july-case-crossing-july)

## 4. Scope of the demonstrated controls

The fixture demonstrates proctor selection of a pinned archive, a plan receipt, a lock and manifest verification, staged reference disclosure to a fresh grader, and claim evidence through visible browser roles. The proctor performed the restart. The instructor script used scoped fixtures and rejected one disallowed navigation in its browser context. Attribution for every mock action rests with that script and its operator. [Proctor dry run](setup-verification.md#proctor-dry-run)

This exercise supplies no scored participant isolation test. It did not test account-bound action signatures, a live participant's file/tool/API or network restrictions, protected credential handling, supervised relay with an external engine, or prior exposure. Those controls need verification on the actual participant runner. The historical witness independently corroborates the two seeded behaviors. It establishes neither actions in LAB-Q7F4 nor downstream calibration. [Blind benchmark procedure](blind-benchmark.md)
