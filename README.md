# ChronoTab

ChronoTab is a Python desktop browser prototype built with PySide6 and Qt WebEngine. It demonstrates multi-tab browsing, per-tab navigation history, forward-history replacement, an action log, and automatic consistency checks.

## Features

- Open, switch, cycle, and close tabs
- Navigate backward and forward independently in each tab
- Replace forward history when visiting a new page after going Back
- Inspect browser-engine actions and six state-consistency checks
- Run a guided demo from the Engine Inspector

## Requirements

- Python 3.10 or newer
- PySide6 (includes Qt WebEngine)
- Internet connection to browse external websites

## Run on macOS or Linux

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python browser.py
```

On Windows, activate the environment with `.venv\\Scripts\\activate` instead of the `source` command.

## Run the engine tests

```bash
python -m unittest test_engine.py -v
```

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| Ctrl+T | Open a new tab |
| Ctrl+W | Close the active tab |
| Ctrl+Tab | Cycle to the next tab |
| Ctrl+Shift+Tab | Cycle to the previous tab |
| Alt+Left / Alt+Right | Back / Forward |
| Ctrl+L | Focus the address bar |

## Demo

1. Start ChronoTab and click **Run Demo** in the Engine Inspector.
2. Watch it visit Python.org, Python documentation, and PyPI, then go Back twice.
3. It visits GitHub, replacing the old forward pages; the inspector shows what changed.
4. Open another tab and cycle between tabs.

## Project files

- `browser.py` — PySide6 desktop interface and embedded web views
- `engine.py` — tab, history, action log, and consistency-check state machine
- `test_engine.py` — unit tests for the browser engine
- `docs/` — feature notes and running guide

ChronoTab is a desktop application. GitHub hosts this source code; GitHub Pages does not run the desktop app as a website.
