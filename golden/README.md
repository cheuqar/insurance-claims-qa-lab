# Harbor Fern Golden reference

This instructor directory provides versioned test intent, real browser replay and a scoring method. The assigned SUT and `materials/` form the participant input. Keep the Golden directory with the instructor until the submission is fixed. See the repository's [instructor handoff](../docs/instructor-handoff.md) for building input archives and carrying the selected version and profile into the run brief.

- [Cases and expected behavior](cases.md) describe the original seven scenarios, their fixtures and primary source locations. Their expectations were fixed before challenge execution. [Follow-up checks](follow-up.md) distinguish interacting rules and add the eighth case.
- [Source file checksums](source-sha256.txt) identify the actual documents used by the case author. The [freeze record](freeze.json) pins the case and source register bytes.
- [Scoring](scoring.md) supports equivalent approaches and records a workflow question that needs business confirmation.
- [Results](results.md) records dated replay outcomes and evidence links by profile.

## Replay with a local browser

Run the following from the root of the full checkout with Python 3.10 or later. Substitute `py -3` for `python3` on Windows. A virtual environment is optional. The SUT itself does not require this replay dependency.

```sh
python3 -m pip install -r golden/requirements.txt
python3 -m playwright install chromium
python3 golden/replay.py --profile both --out-dir .lab/golden-run-001 --sut-ref LOCAL-CANDIDATE
```

Replace `LOCAL-CANDIDATE` with the tested tag, commit or independently recorded candidate source-tree reference. Choose a new output directory on each run. Use `--profile baseline` or `--profile challenge` for a single profile and repeat `--case G01` as needed. The replay starts a loopback application on a free port and seeds a disposable SQLite file per profile and case. It discards that file after the case. It uses isolated Chromium browser contexts for the applicant reopening and the assessor handoffs. App starts, browser requests and evidence are linked by the case output folder. The timestamp in replay metadata is wall time. Dates displayed in the claim refer to the lab business clock.

Each automated result includes checkpoint status, browser-visible text, screenshots and observed mapped values where relevant. Exit code 0 signifies completed execution, which can include business failures or a business question. Exit code 1 means at least one case was blocked or had a replay/tool error. Browser metadata alone establishes no business outcome. Review the linked screenshots and visible state, especially the original and revised timeline, itemised reasons and document selection. Preserve earlier runs when fixing replay selectors or rerunning against a changed SUT. Treat results from a rerun after changing SUT code as a separate candidate.

The first protected record is the frozen business expectation. The second is what the tested application did. The record of any source ambiguity is maintained separately from observed differences. Real claims, medical documents, regulated activities and production integrations are outside this fictional lab.
