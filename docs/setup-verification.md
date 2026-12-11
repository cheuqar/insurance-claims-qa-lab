# Harbor Fern v0.1.1 setup verification

Verified on 11 December 2026. The v0.1.1 documentation release reports application runtime `0.1.0` in the full checkout and both extracted exercises. Use the release tag, its commit and the assigned archive SHA-256 to identify a run. Keep this page and the release provenance with the proctor during a blind exercise.

## Archive checksums

| Practice package | v0.1.1 SHA-256 | Published v0.1.0 SHA-256 |
| --- | --- | --- |
| `harbor-fern-cove.zip` | `90b932bb1c356d2539a575a31fc54eb80721b6d130ba42b26de204142b6215d3` | `b20e123fe35d04217b6cb2bc1a5dd004fe6fecdb81d6c9c0cd70bedc7123e12c` |
| `harbor-fern-dune.zip` | `8f2f622dba530c2033368f8ed4a4e656862dd044518832cef06041c7a920fbed` | `5b61a40465e79368fc82a2c2e483ba7521957e0c03fff2994fefe221c7aa9953` |

Rebuilt each archive twice and matched the complete output byte for byte. Compared each new archive to the original whose digest appears in the v0.1.0 release. Only the standalone `README.md` bytes differ. Each ZIP has 30 member paths and 29 unchanged members, including the launcher, application, selected settlement module, all 15 PDFs and the Excel workbook. The archive list includes one lab, its business materials and licenses. The checkout, other edition, Golden reference, tests and run data stay with the instructor. [Published v0.1.0 assets](https://github.com/cheuqar/insurance-claims-qa-lab/releases/tag/v0.1.0) · [Build and verification procedure](release-checks.md#rebuild-the-participant-zips)

## Platform runs

For each exercise, extracted with `python3 -m zipfile -e` into a fresh directory containing spaces. From its inner folder, ran `python3 run.py --version` and `python3 run.py`, stopped with SIGINT (the terminal’s **Ctrl+C**), and restarted with the same command and database. Reset and restarted a second time with `python3 run.py --db ".lab/claims.sqlite3" --reset` followed by the usual start command.

| Environment | Browser coverage |
| --- | --- |
| macOS 27.2.1 (26B131), arm64, Python 3.12.11 | Chromium 145.0.7632.6 ran on macOS. Both extracted exercise routes completed. |
| Debian GNU/Linux 12 (bookworm), x86_64, Python 3.12.11 | Chromium 145.0.7632.6 and the SUT ran inside the same ephemeral OrbStack Linux container. Both extracted exercise routes completed. |

The Debian x86_64 container ran under emulation on the arm64 host. Its base was `python:3.12.11-slim-bookworm`, with Playwright 1.58.0 and browser libraries installed in a temporary derived image. At execution the container used `--network none`, no host mounts, no published ports and dropped all Linux capabilities. The proctor copied in the exercise ZIPs and a Git source archive of the pinned checkout. The [portable run record](evidence/setup-v0.1.1.json) gives the exact base and tested image IDs.

In Chromium on each platform, Ellis Vale could confirm Robin’s cover but could not start the claim. Mara Vale could start and save `HF-C00001`. After the server restarted, a fresh browser session reopened the same draft and displayed the HKD 400.00 companion line. The downloaded `receipt-c-612.pdf` matched the supplied fixture byte for byte, with SHA-256 `eb1efd555a364cea4711119c95ae8c4d533c8502231d3481113f70ec595f63c9`. Mara submitted and Tess decided the claim. Cove displayed **Partially approved**, HKD 12,000.00 and Mara Vale on the Decision letter. Dune displayed **Approved**, HKD 12,400.00 and Ellis Vale on the letter. After shifting the lab date to 2 July, reset restored 1 July and the empty claim register in both exercises. Instructor readback found zero claims, attachments, revisions and events. The business guide and receipts opened as PDFs on macOS, and the Excel field map rendered in LibreOffice Calc. In the full macOS checkout, the baseline also opened with `python3 run.py` and the challenge profile opened on port 8766 with the documented quoted database path.

## Golden replay

Used a clean copy of the pinned runtime/reference source at `c5102db594c3701191203fd7a9daca1e75c078fe`, the published v0.1.0 commit. v0.1.1 software and runtime materials match this source. Followed the [Golden replay guide](../golden/README.md#replay-with-a-local-browser) and ran this equivalent command with the virtual environment’s Python and a fresh output directory.

```sh
python3 golden/replay.py --profile both --out-dir .lab/golden-verification --sut-ref c5102db594c3701191203fd7a9daca1e75c078fe
```

Both platform replays exited 0 with Playwright 1.58.0 and Chromium 145.0.7632.6. Each completed all 16 profile/case executions and matched all 17 frozen material hashes. Baseline produced 30 passes. Challenge produced 19 passes and 11 observed checkpoints that differed from the expected business behavior. Each profile recorded one question needing business confirmation. These outcomes match the [original results](../golden/results.md).

## Proctor dry run

An instructor-scripted mock used a fresh Dune extraction and a controlled Chromium session. The proctor issued the `LAB-Q7F4` plan receipt before the first case action, captured screenshots from the session, restarted the process after save, and used a fresh browser context to reopen `HF-C00001`. The downloaded receipt matched the SHA-256 above. The route policy aborted a harmless request to `example.invalid`. The proctor sealed the mock report and browser captures before giving a fresh reviewer the instructor reference. The reviewer awarded 10/24 on the rubric and corroborated two of the eight seeded faults. [Sealed example and grading](grading-example.md)

A separate local browser-controls dry run opened the assigned UI, read the policy guide and field workbook through a proctor-scoped reader, uploaded an approved receipt and captured the resulting screen. The exposed action dispatcher denied an unapproved document and upload as well as requests for direct HTTP, script evaluation and terminal access. Both the exposed navigation action and Chromium route policy denied the unrelated origin. A scored run still requires proctors to verify the actual participant runner and its permissions, network and tool inventory. These scripted checks and the mock grade measured the procedure. No downstream QA engine participated.

The PowerShell extraction commands were exercised with PowerShell on macOS. Native Windows setup and browser execution remain unverified.
