**English** | [Русский](README.ru.md)

<p align="center"><img src="assets/logo.svg" width="120" alt="Leftover logo"></p>
<h1 align="center">Leftover</h1>
<p align="center"><strong>Close the editor. See what stayed behind.</strong><br>Local process and resource monitoring by project, not just by PID.</p>
<p align="center"><img src="https://img.shields.io/badge/version-0.1.0_preview-94e6bd" alt="Preview version"> <img src="https://img.shields.io/badge/Windows-first-557da4" alt="Windows first"> <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT"></p>

![Illustrated dashboard preview with example data](assets/preview.svg)

*Illustrated preview based on the implemented UI. All numbers are example data, not a measured machine or screenshot.*

## Why Leftover?

An editor closes, but a development server, Python worker or coding agent may still be running. A process list tells you what is running; Leftover tries to tell you **which project it belongs to**.

- See detected project roots, process IDs, memory (RSS), sampled CPU and listening ports.
- Track memory history locally for seven days; inspect the last 24 hours in the dashboard.
- Flag a surviving tracked process if its previously observed tool parent disappears.
- Inspect individual processes and stop eligible ones only after explicit confirmation.
- Detect common Node.js, Python, Docker CLI, VS Code, Cursor, Claude and Codex process names; container-level accounting is not implemented.
- English, Russian, Spanish and German interface. No cloud account, network telemetry or external dashboard assets.

## Try it

Python 3.11+ is required. Windows is the intended platform; the collector and HTTP API have been smoke-tested in Linux. Windows tray and real Windows process attribution still require validation.

```powershell
git clone https://github.com/hilsetapp/Leftover.git
cd Leftover
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m leftover
```

Open the dashboard from the Windows tray. Quit from the tray or stop the foreground process. To explore the interface **without accessing real processes**:

```powershell
.\.venv\Scripts\python.exe -m leftover --demo
```

## How it works

The collector samples visible processes every four seconds, checks project markers in runtime working directories, and inherits attribution through observed parent processes. Samples are stored in a local SQLite database. The dashboard is served only on a random loopback port and uses a per-session token. No process command-line arguments are collected.

A candidate is a hint, not proof of a leak. Processes that were already detached when monitoring began may not be detected; permission restrictions, wrappers, unusual project layouts and Docker containers can limit attribution. Unknown processes remain unattributed. RSS may count shared memory more than once, and CPU is measured as the sum of usage across cores. Ports may be unavailable without elevated access; Leftover does not request elevation.

Stopping a process may interrupt a service or lose unsaved work. The monitor validates PID, creation time, username and executable name; the user must confirm a single eligible process. No automatic kills or tree-wide kills.

## Development

```bash
python -m unittest discover -s tests -v
node --check leftover/static/app.js
```

For browser UI smoke tests, install Playwright and its Chromium binary, then run `python tests/browser_smoke.py` from the repository root. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Status

Early preview. The process collector, history and local API have automated checks; the Windows release and real-device UI acceptance are not yet verified. No executable installer is published yet. Feedback and reproducible process-tree examples are welcome (redact usernames and paths).

[MIT](LICENSE). If Leftover helps you find a forgotten process, a star helps others discover it.
