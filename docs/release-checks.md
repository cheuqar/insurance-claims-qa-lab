# Release checks

Use the intended release checkout. Record its full commit and tag, and confirm that the release’s code and content licenses and attribution appear in the checkout and both participant ZIPs. Keep the checkout and these checks in the instructor workspace.

## Rebuild the participant ZIPs

From the repository root, build both distributions for the instructor’s release checks. Replace `python3` with `py -3` on Windows.

```sh
python3 tools/build_participant.py harbor-fern-cove --output dist
python3 tools/build_participant.py harbor-fern-dune --output dist
python3 tools/build_participant.py harbor-fern-cove --output dist/rebuild
python3 tools/build_participant.py harbor-fern-dune --output dist/rebuild
```

The command prints the SHA-256 and destination. Compare the two hashes for each exercise. The builder uses an explicit file list, a fixed archive order and file metadata, and writes file bytes without recompression. It packages the checked-out materials as supplied. Check the full launcher and both extracted launchers with `run.py --version` before assigning a new version.

Open each ZIP, confirm its file list, and extract it to a clean folder outside the repository. Each archive should contain `run.py`, application source with one settlement module, the licensed materials, a standalone README, and license files and metadata. The materials should match the checkout’s available sources. Confirm the ZIP excludes build tools, Git history, runtime databases, other editions and their selectors, the Golden pack, tests and execution evidence. Inspect runnable source and document metadata for private references, credentials, internal paths and materials with unclear origin. For a scored blind AI run, the ZIP and extracted server stay with the proctor.

## Verify the extracted workspaces

1. Follow the extracted README’s start command and confirm the account picker opens in the browser. Open the PDF sources and Excel workbook separately.
2. Create and save a draft with an attachment. Stop the server, launch it again, use a clean browser session to reopen the draft, and check the persisted values and downloaded attachment.
3. Exercise a representative decision in each archive and compare against the matching Golden reference in the instructor workspace. Record the exercise name, SHA-256, browser and Python versions, outcome and evidence.
4. Stop the server, use reset on the exercised database, and restart. Check that the claim register is empty and the starting business date is restored. Keep originals of any evidence outside the database.
5. Follow the [Golden replay instructions](../golden/README.md) if you need a new reference run. Preserve the frozen reference and write the rerun to a separate location.

Record the operating systems actually tested. For a scored blind AI run, the proctor records the chosen ZIP and checksum, runs the workspace and supplies the candidate with the assigned live browser UI, an isolated copy of the business materials and the neutral task card. Send Golden materials to the independent evaluator through a separate handoff. See the [blind benchmark guide](blind-benchmark.md) for the enforced access boundary and [v0.1.1 setup verification](setup-verification.md) for this release’s checksums and platform results.

## v0.1.0 browser smoke

On 11 December 2026, both standalone ZIPs were extracted and run on macOS arm64 in Chromium 156. With the lab date set to 1 July 2026, Mara verified cover for Robin and opened claim `HF-C00001`. The claim included a HKD 12,000.00 inpatient charge (H-610) and a HKD 400.00 companion charge (C-612). Mara uploaded both receipts and the H-610 inpatient statement and declared no other insurance. The draft and attachments persisted after restarting the server and signing in from a fresh browser session. The re-downloaded companion receipt matched the supplied PDF byte for byte. Mara submitted the reopened claim and Tess made the decision from the review queue.

| Participant ZIP | SHA-256 | UI decision and displayed payee | Browser evidence |
| --- | --- | --- | --- |
| `harbor-fern-cove.zip` | `b20e123fe35d04217b6cb2bc1a5dd004fe6fecdb81d6c9c0cd70bedc7123e12c` | Partially approved · HKD 12,000.00 · Mara Vale | [Decision letter](evidence/harbor-fern-cove-decision.png) |
| `harbor-fern-dune.zip` | `5b61a40465e79368fc82a2c2e483ba7521957e0c03fff2994fefe221c7aa9953` | Approved · HKD 12,400.00 · Ellis Vale | [Decision letter](evidence/harbor-fern-dune-decision.png) |

After changing the business date to 2 July, both runs were reset. The next launch displayed an empty register and restored 1 July 2026. SQLite readback confirmed zero claims, attachments, revisions and events. Both ZIPs also rebuilt byte for byte under Python 3.12 and 3.14. Each contains 15 PDFs, an Excel workbook, a standalone SUT and its licensing information.

The browser run covered macOS. The Windows and Linux launch commands remain unverified on those operating systems. The [Golden results](../golden/results.md) record the broader browser replay.
