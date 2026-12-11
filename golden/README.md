# Harbor Fern Golden reference

This instructor directory provides versioned test intent, real browser replay and a scoring method. For a scored blind run, give the participant the assigned live SUT UI, `materials/` and the neutral task card. Keep the SUT archive and Golden directory in the proctor workspace. Release the Golden pack to a separate grader after the participant's submission is locked. See the [instructor handoff](../docs/instructor-handoff.md) to select and verify the archive and the [blind benchmark guide](../docs/blind-benchmark.md) for proctoring and grading.

- [Cases and expected behavior](cases.md) describe the original seven scenarios, their fixtures and primary source locations. Their expectations were fixed before challenge execution. [Follow-up checks](follow-up.md) distinguish interacting rules and add the eighth case.
- [Source file checksums](source-sha256.txt) identify the actual documents used by the case author. The [freeze record](freeze.json) pins the case and source register bytes.
- [Scoring](scoring.md) supports equivalent approaches and records a workflow question that needs business confirmation.
- [Results](results.md) records dated replay outcomes and evidence links by profile.

## Replay with a local browser

Follow the [local setup guide](../docs/local-setup.md) to obtain the full checkout and Python 3.10 or later. Run the replay commands in the checkout root. Install the pinned replay dependencies in a virtual environment so they stay separate from your system Python.

On Debian or Ubuntu, run `sudo apt update` and `sudo apt install python3-venv` before creating the virtual environment. On a supported Debian or Ubuntu host, replace the Chromium installation command in the block below with `.venv/bin/python -m playwright install --with-deps chromium` to install Chromium and its system libraries in one step. The system package step can require administrator permission. [Playwright browser and system dependencies](https://playwright.dev/python/docs/browsers#install-system-dependencies)

**macOS and Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r golden/requirements.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python golden/replay.py --profile both --out-dir ".lab/golden-run-001" --sut-ref LOCAL-CANDIDATE
```

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r golden/requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe golden/replay.py --profile both --out-dir ".lab/golden-run-001" --sut-ref LOCAL-CANDIDATE
```

Replace `LOCAL-CANDIDATE` with the tested tag, commit or independently recorded candidate source-tree reference. Choose a new output directory on each run. Use `--profile baseline` or `--profile challenge` for a single profile and repeat `--case G01` as needed. The replay starts a loopback application on a free port and seeds a disposable SQLite file per profile and case. It discards that file after the case. It uses isolated Chromium browser contexts for the applicant reopening and the assessor handoffs. App starts, browser requests and evidence are linked by the case output folder. The timestamp in replay metadata is wall time. Dates displayed in the claim refer to the lab business clock.

Each automated result includes checkpoint status, browser-visible text, screenshots and observed mapped values where relevant. Exit code 0 signifies completed execution, which can include business failures or a business question. Exit code 1 means at least one case was blocked or had a replay/tool error. Browser metadata alone establishes no business outcome. Review the linked screenshots and visible state, especially the original and revised timeline, itemised reasons and document selection. Preserve earlier runs when fixing replay selectors or rerunning against a changed SUT. Treat results from a rerun after changing SUT code as a separate candidate.

The reference preserves its frozen business expectations, observed behavior and source ambiguity. Real claims, medical documents, regulated activities and production integrations are outside this fictional lab.
