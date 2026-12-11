# Harbor Fern Claims Lab

Harbor Fern is a self-contained browser application for practising agentic QA on a fictional medical claims service. A registered representative can verify cover, file a multi-expense claim for a child, attach receipts and other-insurer records, and respond to an assessor’s request for information. Assessors can review submissions and issue a decision and remittance advice. The lab also includes distinct policyholder, representative and self-insured roles.

Use the [business materials](materials/README.md) to establish the intended business behavior and the workspace to observe what the application does. The materials include an Excel field workbook, PDF terms and circulars, and sample PDFs to attach. All application records and business materials are fictional. Use synthetic data throughout.

## Get started

- **Practise from an exercise ZIP.** Extract the assigned archive and follow its `README.md`. The archive includes the app, business documents and sample attachments. If you need a ZIP, choose one from the [instructor handoff](docs/instructor-handoff.md#choose-an-exercise-package).
- **Run the full checkout.** Follow the [local setup guide](docs/local-setup.md) for installation, first launch, reset and troubleshooting on macOS, Linux and Windows. The full checkout includes the instructor files and [Golden reference](golden/README.md).
- **Proctor a scored blind benchmark.** Follow the [blind benchmark guide](docs/blind-benchmark.md). The proctor extracts and runs the assigned ZIP. Give the tested agent the live browser UI, an isolated copy of the business materials and the neutral task card. Keep the ZIP, server files and Golden reference in the proctor and evaluator workspaces.

Release `v0.1.1` updates the setup and benchmark instructions. `run.py --version` reports the application runtime as `0.1.0`. Use the release tag and commit, together with the ZIP checksum for an extracted workspace, to identify the input for a scored run.

## Scope

The workspace uses fixed synthetic identities, a controllable business date and simulated settlement. It is intended for local use by a tester on a trusted machine. Its sign-in is a role selector for the exercise. Browser evidence can establish what this build did on the tested path. The downstream QA system can use the exercise to measure its own source interpretation, test execution and evidence quality.

See [setup verification](docs/setup-verification.md) for the release’s platform results and checksums and [release checks](docs/release-checks.md) for the packaging procedure and original browser evidence.

## License

Copyright © 2026 cheuqar. The original application and tooling, including the Golden replay and independent review code, use the [MIT License](LICENSE). The documentation, business materials, fixtures and synthetic data, including synthetic records embedded in `app/model.py`, and the Golden cases, expected outcomes, observed results and evidence use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Credit the content to **cheuqar, Harbor Fern Claims Lab** and identify changes. The [Open Source Initiative](https://opensource.org/license/mit) and [Creative Commons](https://creativecommons.org/licenses/by/4.0/) publish the official licenses. File scope is recorded in [REUSE.toml](REUSE.toml).
