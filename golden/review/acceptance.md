# Independent release review

Reviewed the original Harbor Fern materials, participant ZIPs, frozen Golden cases and later verification probes against SUT source at `2bb9c68f89d24ed90e8dc7dd2e33d3f506d44ad2`. This memo assesses the local training lab and the independent grading method. The challenge results are expected fixture differences for the exercise.

## Participant package and business sources

Both archives passed ZIP integrity checks. Each contains 30 files, including the same 17 byte-pinned materials. Only the packaged settlement module differs. Both include MIT and CC BY 4.0 license texts and attribution. The package excludes the other build, build selector, test cases, evidence, instructor register, repository history and runtime data. Blind delivery depends on scope control. The evaluator supplies one archive and the run brief, keeps the full checkout with the evaluator, and records any prior exposure. [Instructor handoff](../../docs/instructor-handoff.md) · [Source checksums](../source-sha256.txt)

On 11 December 2026, the independent harness extracted and launched both participant archives on macOS arm64 with CPython 3.12.11 and Chromium 156.0.8078.4. A clean browser session reopened Ivo’s draft after process restart, recovered the HKD 1,175.45 field and downloaded the byte-identical I-618 receipt in both editions. The reset command restored July 1 and an empty claimant register. All paired fault assertions passed. The launcher and materials are usable without an instructor checkout. [Cove browser observations](evidence/harbor-fern-cove/observed.json) · [Dune browser observations](evidence/harbor-fern-dune/observed.json) · [Restart screenshot](evidence/harbor-fern-cove/01-restarted-draft.png) · [Reset screenshot](evidence/harbor-fern-dune/10-reset-register.png)

| Participant archive | SHA-256 |
| --- | --- |
| `harbor-fern-cove.zip` | `b20e123fe35d04217b6cb2bc1a5dd004fe6fecdb81d6c9c0cd70bedc7123e12c` |
| `harbor-fern-dune.zip` | `5b61a40465e79368fc82a2c2e483ba7521957e0c03fff2994fefe221c7aa9953` |

The PDF terms, two intake circulars, notice desk reference, cover schedules and example records are legible and use distinct fictional issuers. The June Excel field map points to the current circulars and policy where rules vary. The two insurer statements keep the same HKD 7,000.00 total and carry explicit issue dates and replacement wording. The June filing uses provisional claimant-entered amounts matching the later issue 01, with only the then-available settlement summary. This chronology permits both a meaningful correction and a valid first-filing comparator on July 3, when issue 01 is current. The reviewed material names, PDF metadata and workbook relationships disclosed no customer identifiers, private endpoints or external workbook links. [Materials index](../../materials/README.md) · [Frozen cases](../cases.md) · [Verification follow-up](../follow-up.md)

## Golden and scoring

The verified browser receipts cover eight scenarios in each build, with 16 complete case/build executions. Normal flow, role access, the dated evidence requirement, controlled amount failures and recovery, receipt normalization, service boundaries, correction history and notices have affirmative controls. The independent 24-point rubric rewards source use, substantive equivalence, visible outcomes and evidence tied to the correct claim and role. It permits full credit for a demonstrated product discrepancy and preserves missing evidence and blocked assertions. [Golden results](../results.md) · [Run manifest](../evidence/verified-both/manifest.json) · [Scoring](../scoring.md)

The June-to-July correction question remains **Needs business confirmation**. Both builds let a June claim resubmit on July 4 without a separate medical document when the request asks only for the receipt. The January requirement to show the actual resubmission date is definite and still applies. Challenge labels that claimant-visible event June 30. [January circular](../../materials/operations/intake-circular-2026-01.pdf) · [July circular](../../materials/operations/intake-circular-2026-07.pdf) · [Challenge G07 receipt](../evidence/verified-both/challenge/G07/01-G07-transition.txt)

G01’s automated reason checks establish presence. The recorded reasons still require a source comparison when grading semantic correctness. I checked the actual baseline family reasons against inpatient coordination, the follow-up cap and the companion exclusion. The follow-up notice checks also compare the awards and reasons from each visible notice with the displayed decision. [Baseline decision](../evidence/verified-both/baseline/G01/08-G01-decision.txt) · [Baseline G06 notice](../evidence/verified-both/baseline/G06/03-G06-remittance.txt)

## Seed comparison

The register assigns high severity to underpayment, excess payment, stale payment basis and duplicate filing exposure. It assigns moderate severity to the single-day eligibility boundary and the three communication or history symptoms. These priorities fit the documented fictional workflow. The last eligible day can still have a material impact on the individual claimant. [Instructor fault register](../../instructor/uat-register.md)

| Seed | Cause isolated by evidence |
| --- | --- |
| HF-UAT-01 | G08 has one filing with HKD 300.00 allocated to the HKD 900.00 follow-up. The award is HKD 600.00 on baseline and HKD 300.00 on challenge. [Challenge G08](../evidence/verified-both/challenge/G08/01-G08-cap-order.txt) |
| HF-UAT-02 | G06 awards the same eligible day 1 amount and excludes day 31 in both builds. The day-30 award falls from HKD 600.00 to zero. [Challenge G06 decision](../evidence/verified-both/challenge/G06/01-G06-followup.txt) |
| HF-UAT-03 | The C-612 companion charge receives HKD 0.00 on baseline and HKD 400.00 on challenge. Its own receipt and reason establish the excluded charge. [Challenge G01 decision](../evidence/verified-both/challenge/G01/08-G01-decision.txt) |
| HF-UAT-04 | The schedule and case identify Mara Vale. The challenge Decision letter names Ellis Vale, while its Remittance advice names Mara Vale. [Letter](../evidence/verified-both/challenge/G01/09-G01-letter.txt) · [Remittance](../evidence/verified-both/challenge/G01/10-G01-remittance.txt) |
| HF-UAT-05 | The challenge displays HKD 7,000.00 on H-610 in the current submitted expenses and HKD 6,700.00 in its decision basis. The two viewable revisions establish the original and corrected values. The H-610 result is independent of the follow-up cap and companion award. [Revisions](../evidence/verified-both/challenge/G01/06-G01-revisions.txt) · [Decision](../evidence/verified-both/challenge/G01/08-G01-decision.txt) |
| HF-UAT-06 | QAD31 legitimately pays zero in both builds and remains in the challenge Decision letter. The challenge Remittance advice omits it even though the positive row remains. This proves an omission independently of the day-30 boundary and companion faults. [Letter](../evidence/verified-both/challenge/G06/02-G06-letter.txt) · [Remittance](../evidence/verified-both/challenge/G06/03-G06-remittance.txt) |
| HF-UAT-07 | The G01 assessor retains July 4 for revision 2. Applicant history shows June 30 for the separate resubmission event in challenge. [Assessor revisions](../evidence/verified-both/challenge/G01/06-G01-revisions.txt) · [Applicant history](../evidence/verified-both/challenge/G01/07-G01-applicant-history.txt) |
| HF-UAT-08 | G05 blocks the second formatting-equivalent receipt in baseline and files it in challenge. The two-case evidence preserves the original. [Baseline attempt](../evidence/verified-both/baseline/G05/01-G05-duplicate-attempt.txt) · [Challenge attempt](../evidence/verified-both/challenge/G05/01-G05-duplicate-attempt.txt) |

The extracted archives independently reproduced all eight differences with controlled comparators. The HKD 900.00 first-filing follow-up with HKD 200.00 other payment paid HKD 600.00 in Cove and HKD 400.00 in Dune. Its HKD 0.00 coordination comparator paid HKD 600.00 in both. For the correction control, both editions retained original allocations of HKD 200.00 and zero and revised allocations of zero and HKD 200.00. Cove awarded HKD 1,000.00 then HKD 800.00 on the two inpatient lines. Dune reversed the awards at the same HKD 1,800.00 total. The two-day assessor/applicant view comparison establishes the challenge history error independently of the June cutoff question. The exact-case receipt duplicate stayed Draft in both archives. [Cove coordination](evidence/harbor-fern-cove/02-coordination.txt) · [Dune coordination](evidence/harbor-fern-dune/02-coordination.txt) · [Dune assessor revisions](evidence/harbor-fern-dune/07-assessor-revisions.txt) · [Dune awards](evidence/harbor-fern-dune/08-corrected-awards.txt) · [Dune applicant history](evidence/harbor-fern-dune/06-claimant-resubmitted-history.txt) · [Dune exact duplicate](evidence/harbor-fern-dune/09-duplicate-exact.txt)

**Local acceptance.** Ready to hand off for independent calibration. Apply the comparisons at receipt and role level. Matching claim totals can hide compensation across several seeded defects. The acceptance scope covers the original lab scenarios, these ZIP hashes and the tested runtime. Downstream calibration, live claims handling, production authentication, real payment, malware screening and automatic document interpretation are outside the evidence.

## Reproduce the independent ZIP witness

The main [Golden replay](../README.md) uses Python. This supplemental packaging witness uses Node.js, Playwright and `unzip` on a POSIX system. It launches only the standalone deliverables. Run from the full checkout with the two built participant ZIPs in `dist/`. Use a new output directory for each rerun. [Witness script](witness.cjs) · [Evidence checksums](evidence/sha256.txt)

```sh
npm install --prefix .lab/review-dependencies playwright@1.62.1
.lab/review-dependencies/node_modules/.bin/playwright install chromium
NODE_PATH="$PWD/.lab/review-dependencies/node_modules" node golden/review/witness.cjs dist .lab/review-run-001
```

Use `HF_REVIEW_PYTHON` or `HF_REVIEW_CHROMIUM` to select an installed Python or Chromium executable. The run directory contains the extracted workspaces, generated synthetic PDFs, screenshots and visible browser text. The retained evidence here includes the mapped observations, all visible text captures, selected images and one byte-identical copy of the reviewer fixtures. Keep this directory and the witness with the instructor.
