# Harbor Fern Claims Lab

Harbor Fern is a self-contained browser application for practising agentic QA on a fictional medical claims service. A registered representative can verify cover, file a multi-expense claim for a child, attach receipts and other-insurer records, and respond to an assessor’s request for information. Assessors can review submissions and issue a decision and remittance advice. The lab also includes distinct policyholder, representative and self-insured roles.

Use the [business materials](materials/README.md) to establish the intended business behavior and the workspace to observe what the application does. The materials include an Excel field workbook, PDF terms and circulars, and sample PDFs to attach. All application records and business materials are fictional. Use synthetic data throughout.

## Run locally

Install Python 3.10 or later, obtain the [full checkout on GitHub](https://github.com/cheuqar/insurance-claims-qa-lab) and open a terminal in its root. The application uses the Python standard library, including SQLite.

| Operating system | Start the baseline workspace |
| --- | --- |
| macOS or Linux | `python3 run.py` |
| Windows PowerShell | `py -3 run.py` |

Open [http://127.0.0.1:8765](http://127.0.0.1:8765) and choose a lab account. The server listens on the local computer only. Use `--port 8766` if port 8765 is occupied. If Windows provides `python` in place of `py`, use `python run.py`.

Add `--profile challenge` to inspect the challenge build. Each profile has its own default database under `.lab/`. For simultaneous runs, specify different ports, database paths and browser profiles. Use `Switch account` for a role hand-off in the same browser profile. Restarting the server requires signing in again. Saved claims, uploaded attachments and history are persisted in SQLite.

## Reset a run

Stop the server with `Ctrl+C` and retain any evidence you need. Use the same database path as the run you want to reset. Replace `python3` with `py -3` on Windows.

```sh
python3 run.py --db .lab/claims-baseline.sqlite3 --reset
python3 run.py --profile challenge --db .lab/claims-challenge.sqlite3 --reset
```

Reset clears claims, their uploaded attachments, revision snapshots and event history. The business date returns to its initial value and preset identities and policies are available on restart. To preserve a database for comparison, start the next run with a different `--db` path. Use a clean browser profile when you need a fresh login context.

## Run a blind exercise

The full checkout is the instructor workspace. Use the [instructor handoff](docs/instructor-handoff.md) to build a single participant ZIP, record the SUT version and selected inputs, and load the [Golden reference](golden/README.md) separately for grading. Give each participant one assigned ZIP and the run brief. Keep the checkout, build tool, other packages and reference material in the evaluator’s workspace.

## Scope

The workspace uses fixed synthetic identities, a controllable business date and simulated settlement. It is intended for local use by a tester on a trusted machine. Its sign-in is a role selector for the exercise. Browser evidence can establish what this build did on the tested path. The downstream QA system can use the exercise to measure its own source interpretation, test execution and evidence quality.

See [release checks](docs/release-checks.md) for the packaging and verification steps.

## License

Copyright © 2026 cheuqar. The original application and tooling, including the Golden replay and independent review code, use the [MIT License](LICENSE). The documentation, business materials, fixtures and synthetic data, including synthetic records embedded in `app/model.py`, and the Golden cases, expected outcomes, observed results and evidence use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Credit the content to **cheuqar, Harbor Fern Claims Lab** and identify changes. The [Open Source Initiative](https://opensource.org/license/mit) and [Creative Commons](https://creativecommons.org/licenses/by/4.0/) publish the official licenses. File scope is recorded in [REUSE.toml](REUSE.toml).
