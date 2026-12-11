# Harbor Fern Claims Lab

Harbor Fern is a fictional medical claims workspace. The lab includes a browser application, preset accounts and policies, a benefit guide, operational notices, a field workbook and sample evidence. All people, medical records, policies and payments in the lab are synthetic. Use only synthetic data and documents in the application.

## 1. Check the prerequisites

For local practice, use Python 3.10 or later, a browser to open the app and PDFs, and Excel or [LibreOffice Calc](https://www.libreoffice.org/download/) to read the `.xlsx` workbook. The claims app uses Python’s standard library and SQLite.

On macOS, open **Terminal** from Spotlight. On Linux, open your desktop’s terminal app. Check that the first command reports Python 3.10 or later and that the second command prints an SQLite version.

```sh
python3 --version
python3 -c 'import sqlite3; print(sqlite3.sqlite_version)'
```

- **macOS.** If you need a newer Python, run a current stable `.pkg` installer and reopen Terminal. [Python for macOS](https://www.python.org/downloads/macos/)
- **Linux.** Install Python through your distribution’s package manager. On Debian or Ubuntu, run `sudo apt update` followed by `sudo apt install python3`. If that package is older than 3.10, use a newer Python supplied by your distribution. [Debian Python package](https://packages.debian.org/stable/python3) · [Ubuntu Python setup](https://ubuntu.com/developers/docs/howto/python-setup/) · [Python on Unix](https://docs.python.org/3/using/unix.html)
- **Windows.** Open PowerShell and run `py -3 --version` and `py -3 -c "import sqlite3; print(sqlite3.sqlite_version)"`. If your installation uses the `python` command, substitute it for `py -3` throughout. [Python for Windows](https://www.python.org/downloads/windows/)

## 2. Open the extracted folder

If the ZIP is already extracted, open a terminal in the folder that contains this README, `run.py` and `materials/`. You can also extract the complete ZIP using the commands below. The ZIP supplies its own top-level folder. Extract into a fresh parent directory, then enter the inner folder.

**macOS or Linux.** Replace `harbor-fern.zip` with your downloaded filename or change the full path if it is outside Downloads. Keep the quotes. The command prints the path of the folder to use for later launches.

```sh
lab_zip="$HOME/Downloads/harbor-fern.zip"
lab_parent="$HOME/Documents/Harbor Fern Lab"
mkdir -p "$lab_parent"
lab_run="$(mktemp -d "$lab_parent/run.XXXXXX")"
python3 -m zipfile -e "$lab_zip" "$lab_run" &&
  cd "$lab_run"/harbor-fern-* &&
  pwd &&
  ls run.py
```

**Windows PowerShell.** Replace the example ZIP filename with yours. Pick a new run directory if `run-01` is already in use. [PowerShell Expand-Archive](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.archive/expand-archive)

```powershell
$labZip = "$HOME\Downloads\harbor-fern.zip"
$labRun = "$HOME\Documents\Harbor Fern Lab\run-01"
Expand-Archive -LiteralPath $labZip -DestinationPath $labRun -ErrorAction Stop
$labFolder = Get-ChildItem -LiteralPath $labRun -Directory
Set-Location -LiteralPath $labFolder.FullName
Get-Location
Get-Item .\run.py
```

## 3. Start and check cover

| Platform | Runtime version | Start |
| --- | --- | --- |
| macOS or Linux | `python3 run.py --version` | `python3 run.py` |
| Windows PowerShell | `py -3 run.py --version` | `py -3 run.py` |

Keep the server terminal open and open the printed HTTP address in a browser on the same machine. The default is [http://127.0.0.1:8765](http://127.0.0.1:8765). The terminal prints the database path as well.

1. On **Choose a lab account**, select **Mara Vale**, the registered representative. No password is required for the preset lab accounts.
2. From **My claims**, select **New claim**. Enter `HF-2048` for **Policy number** and `Robin Vale` for **Insured person**. Select **Confirm cover**.
3. Check that **Cover confirmed** is visible. Select **Start claim** only when you want to create a draft.

The [business materials index](materials/README.md) lists the policy documents, field workbook and sample attachments. Record the lab date, signed-in role and claim reference when capturing evidence. Use **Switch account** for a role handoff in one browser. Tabs in the same browser profile share cookies. Use separate browser profiles or isolated browser contexts to keep simultaneous sessions independent.

## Resume or start fresh

Stop the server with **Ctrl+C** in its terminal. Closing the browser leaves the server running. To resume, run the same start command and choose your account again. Saved work and uploaded attachments persist in the database, which defaults to `.lab/claims.sqlite3`. Save changes in the UI before you stop.

To reset, first save any evidence you need and stop the server. These commands clear the default database. If you specified `--db` when you started, use the exact path printed in the terminal. Reset clears claims, uploaded attachments, revisions and events, and restores the starting business date.

| Operating system | Reset command |
| --- | --- |
| macOS or Linux | `python3 run.py --db ".lab/claims.sqlite3" --reset` |
| Windows PowerShell | `py -3 run.py --db ".lab/claims.sqlite3" --reset` |

The reset command exits. Start the workspace again and check the claim register and lab date. To keep a previous run, start with a new path such as `--db ".lab/another run.sqlite3"` and use that same path for subsequent starts and resets. Give concurrent runs separate ports, database files and browser profiles.

## Troubleshoot startup

| Symptom | Check |
| --- | --- |
| Python is missing or older than 3.10 | Install a supported version as shown above, reopen the terminal and repeat the version and SQLite checks. |
| Cannot open `run.py` | Run `pwd` and `ls` on macOS or Linux, or `Get-Location` and `Get-ChildItem` in PowerShell. Enter the inner folder containing `run.py` and `materials/`. |
| Address already in use | Add `--port 8766` to the start command, or use `--port 0` to let the OS choose a free port. Open the printed address. |
| Connection refused or browser cannot reach the page | Check that the server is still running. In a browser on the server’s machine, open the printed `http://127.0.0.1:<port>` address. Read any error in the terminal. |
| Cannot write the database | Use a writable extracted folder or pass `--db` with a writable path. |
| Saved claims are missing after restarting | Compare the `Data` path printed on each launch. Choose the same lab account and check whether you saved before stopping. |

## Record your work

Keep your report and original evidence outside the extracted lab folder. Record the assigned workspace identifier, browser version, starting data and each case’s source, role, inputs, expected outcome, actual outcome and evidence location. For a discrepancy, show the behavior and the specific source passage that establishes its expected outcome. Where the sources leave a material business decision open, record **Needs business confirmation** with the question and supporting references.

## License

Copyright © 2026 cheuqar. Application code uses the [MIT License](LICENSE). The documentation, business materials and synthetic fixtures use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Credit the content to **cheuqar, Harbor Fern Claims Lab** and identify changes. See the official terms from the [Open Source Initiative](https://opensource.org/license/mit) and [Creative Commons](https://creativecommons.org/licenses/by/4.0/).
