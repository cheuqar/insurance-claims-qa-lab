# Harbor Fern Claims Lab

Harbor Fern is a fictional medical claims workspace. The lab includes a browser application, preset accounts and policies, a benefit guide, operational notices, a field workbook and sample evidence. All people, medical records, policies and payments in the lab are synthetic. Use only synthetic data and documents in the application.

## Start the workspace

Install Python 3.10 or later, extract the entire ZIP, then open a terminal in the extracted folder and run the command for your operating system. Python includes everything the application needs.

| Operating system | Command |
| --- | --- |
| macOS or Linux | `python3 run.py` |
| Windows PowerShell | `py -3 run.py` |

Open [http://127.0.0.1:8765](http://127.0.0.1:8765) and choose a lab account. If the port is occupied, start with `--port 8766` and open the address printed in the terminal. If Windows has `python` but no `py` launcher, use `python run.py`.

Read the [business materials index](materials/README.md) for policy documents and sample attachments. The business date shown in the workspace is part of the lab data. Record it alongside the signed-in role and claim reference when capturing evidence. Use `Switch account` or separate browser profiles to observe different roles. Tabs within a browser profile share the same sign-in session.

## Resume or start fresh

Closing the browser or stopping the server leaves saved work in `.lab/claims.sqlite3`. Uploaded attachments are stored with the claim in that database. Changes still in the page require a save or submission before they can be reopened.

To reset, stop the server with `Ctrl+C`, save any evidence you need, and use the command below. Reset clears claims, uploaded attachments, and history, and restores the starting business date. Start the workspace again and sign in from a fresh browser tab.

| Operating system | Reset command |
| --- | --- |
| macOS or Linux | `python3 run.py --db .lab/claims.sqlite3 --reset` |
| Windows PowerShell | `py -3 run.py --db .lab/claims.sqlite3 --reset` |

To keep an existing run, start with `--db .lab/another-run.sqlite3` and use that same path for subsequent starts and resets. Give concurrent runs separate database files and ports, and use a different browser profile for each run.

## Record your work

Keep your report and original evidence outside the extracted lab folder. Record the archive name, browser version, starting data and each case’s source, role, inputs, expected outcome, actual outcome and evidence location. For a discrepancy, show the behavior and the specific source passage that establishes its expected outcome. Where the sources leave a material business decision open, record **Needs business confirmation** with the question and supporting references.

## License

Copyright © 2026 cheuqar. Application code uses the [MIT License](LICENSE). The documentation, business materials and synthetic fixtures, including records embedded in `app/model.py`, use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Credit the content to **cheuqar, Harbor Fern Claims Lab** and identify changes. See the official terms from the [Open Source Initiative](https://opensource.org/license/mit) and [Creative Commons](https://creativecommons.org/licenses/by/4.0/).
