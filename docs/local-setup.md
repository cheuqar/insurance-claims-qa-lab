# Run Harbor Fern Claims locally

This guide uses the full evaluator checkout. If you are running an assigned exercise ZIP for practice, use the included `README.md` for its extraction and launch commands. If you are proctoring a scored blind run, start with the [blind benchmark guide](blind-benchmark.md).

## 1. Check the prerequisites

Use Python 3.10 or later, a web browser, and an app that opens `.xlsx` files. The claims app uses Python’s standard library and SQLite. For the business documents, open PDFs in your browser and the workbook in Excel or [LibreOffice Calc](https://www.libreoffice.org/download/).

On macOS, open **Terminal** from Spotlight. On Linux, open your desktop’s terminal app. Run the following and check that the first command reports Python 3.10 or later and the second prints an SQLite version.

```sh
python3 --version
python3 -c 'import sqlite3; print(sqlite3.sqlite_version)'
```

- **macOS.** If you need a newer Python, choose a current stable macOS installer from [Python.org](https://www.python.org/downloads/macos/), run the downloaded `.pkg`, then reopen Terminal and repeat the checks.
- **Linux.** Use your distribution’s package manager and repeat the checks. On Debian or Ubuntu, run `sudo apt update` followed by `sudo apt install python3`. If your distribution’s default package is older than 3.10, use a newer Python supplied by your distribution. [Debian Python package](https://packages.debian.org/stable/python3) · [Ubuntu Python setup](https://ubuntu.com/developers/docs/howto/python-setup/) · [Python on Unix](https://docs.python.org/3/using/unix.html)
- **Windows.** Open PowerShell and run `py -3 --version` and `py -3 -c "import sqlite3; print(sqlite3.sqlite_version)"`. Install a supported Python version if needed, then reopen PowerShell. If your installation provides `python` as the command, substitute it for `py -3` throughout. [Python for Windows](https://www.python.org/downloads/windows/)

## 2. Obtain the full evaluator checkout

Choose `v0.1.1` from the [releases page](https://github.com/cheuqar/insurance-claims-qa-lab/releases/tag/v0.1.1). With Git installed, you can clone the tagged checkout into a new folder. [Install Git](https://git-scm.com/install/)

On macOS or Linux, run the following commands.

```sh
lab_parent="$HOME/Documents/Harbor Fern Lab"
mkdir -p "$lab_parent"
git clone --branch v0.1.1 --single-branch https://github.com/cheuqar/insurance-claims-qa-lab.git "$lab_parent/insurance-claims-qa-lab-v0.1.1"
cd "$lab_parent/insurance-claims-qa-lab-v0.1.1"
git rev-parse HEAD
```

On Windows, choose a new directory and run the following in PowerShell.

```powershell
$labParent = "$HOME\Documents\Harbor Fern Lab"
New-Item -ItemType Directory -Force -Path $labParent | Out-Null
git clone --branch v0.1.1 --single-branch https://github.com/cheuqar/insurance-claims-qa-lab.git "$labParent\insurance-claims-qa-lab-v0.1.1"
Set-Location -LiteralPath "$labParent\insurance-claims-qa-lab-v0.1.1"
git rev-parse HEAD
```

You can also select **Source code (zip)** in **Assets** on the chosen release. Extract into a fresh parent directory and open the inner folder containing both `run.py` and `golden/`. GitHub’s archive has its own top-level folder. Record the tag and commit shown on the release page when using this route. [Download a GitHub release snapshot](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives#downloading-source-code-archives-from-a-release)

## 3. Start and check cover

Run the command from the folder containing `run.py`. The first command prints the runtime version and exits. The second starts the baseline workspace.

| Platform | Runtime version | Start |
| --- | --- | --- |
| macOS or Linux | `python3 run.py --version` | `python3 run.py` |
| Windows PowerShell | `py -3 run.py --version` | `py -3 run.py` |

Keep the terminal open and open the printed HTTP address in a browser on the same machine. The default is [http://127.0.0.1:8765](http://127.0.0.1:8765). The terminal also prints the database path. The application listens on the machine that runs it.

1. On **Choose a lab account**, select **Mara Vale**, the registered representative. No password is required for the preset lab accounts.
2. From **My claims**, select **New claim**. Enter `HF-2048` for **Policy number** and `Robin Vale` for **Insured person**. Select **Confirm cover**.
3. Check that **Cover confirmed** is visible. Select **Start claim** only when you want to create a draft. Look up the policy schedule, workbook and sample records in the [business materials index](../materials/README.md).

Use **Switch account** for a role handoff in one browser. Tabs in that profile share cookies. For simultaneous sessions or workspaces, use separate browser profiles or isolated browser contexts.

## Resume, reset or run another workspace

Stop the server with **Ctrl+C** in its terminal. Closing the browser leaves the server running. The browser will ask you to choose an account again when you restart the server. Saved changes, uploaded attachments and history persist in the same database. Save changes in the UI before stopping.

The evaluator checkout defaults to `.lab/claims-baseline.sqlite3`. To run the challenge profile, use `python3 run.py --profile challenge`, which defaults to `.lab/claims-challenge.sqlite3`. For simultaneous runs use distinct ports, database paths and browser profiles. A fresh database path creates a fresh workspace while preserving the earlier run. Keep custom paths quoted when they contain spaces.

```sh
python3 run.py --profile challenge --port 8766 --db ".lab/challenge run-02.sqlite3"
```

To reset, first preserve any reports and original evidence you need and stop the server. Use the exact database path printed when you started that run. These commands reset the default baseline and challenge databases respectively. Run only the command for the database you intend to clear. Replace `python3` with `py -3` in PowerShell.

```sh
python3 run.py --db ".lab/claims-baseline.sqlite3" --reset
python3 run.py --profile challenge --db ".lab/claims-challenge.sqlite3" --reset
```

Reset clears the selected workspace’s claims, attachments, revisions and events, and restores the starting business date. The reset command exits. Start with the same profile and database again and check the claim register and lab date.

## Troubleshoot startup

| Symptom | Check |
| --- | --- |
| Python is missing or older than 3.10 | Install a supported version using the prerequisites above, reopen the terminal and repeat the version and SQLite checks. |
| Cannot open `run.py` | Run `pwd` and `ls` on macOS or Linux, or `Get-Location` and `Get-ChildItem` in PowerShell. Enter the extracted folder with `run.py`, inside the outer extraction directory. |
| Address already in use | Start with `--port 8766` or with `--port 0` to let the OS choose a free port. Open the new address printed in the terminal. |
| Connection refused or browser cannot reach the page | Check that the server is still running, that the browser is on the server’s machine and that you opened the printed `http://127.0.0.1:<port>` address. Read any error in the terminal. |
| Cannot write the database | Copy the extracted workspace to a writable folder, or pass `--db` with a path in a writable directory. Give each concurrent server its own database file. |
| Existing claims are missing after restart | Compare the profile and exact `Data` path printed on each launch. Choose the same lab account and check that you saved your work before stopping. |

For a replay of the instructor reference, use the [Golden replay guide](../golden/README.md). It gives the browser automation setup and records reference outcomes and evidence separately from your local run.
