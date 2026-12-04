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

## Try the web demo

The interactive web version lives in [`web/`](web/) and is published with GitHub Pages. It simulates browser tabs and history in the page; external sites open in a separate tab because many websites block embedding.

To run it locally, open `web/index.html` in a browser, or serve it from the repository root with:

```bash
python3 -m http.server 8000
```

Then visit `http://localhost:8000/web/`.

## Clone in VS Code

1. Copy the repository URL: `https://github.com/harshita1609-ai/chronotab.git`
2. In VS Code, open the Command Palette (`Cmd+Shift+P` on Mac or `Ctrl+Shift+P` on Windows), choose **Git: Clone**, and paste the URL.
3. Choose a folder where you want the project saved, then select **Open** when VS Code asks.
4. To run the desktop version, open the VS Code terminal and follow the Python setup above. To work on the web demo, edit files in `web/`.

## Chrome extension (Developer mode)

The `chrome-extension/` folder contains a local-only Chrome extension that logs top-level pages and searches opened from the address bar, plus browser Back/Forward movements when their direction can be inferred from the tab history it has observed. The activity list shows page/tab titles (or a site name fallback), and movement entries state both the page you left and the page you landed on. It does not read keystrokes or text typed into websites. Entries stay in Chrome's local extension storage; the popup has **← Previous** and **Next →** filters for movement events, and can pause recording, clear the log, filter addresses, or export a JSON file. Direction may be unknown for a movement that happened before tracking began or when a tab has repeated addresses.

To load it in Chrome:

1. Clone or update this repository in VS Code.
2. Open `chrome://extensions` in Chrome and turn on **Developer mode**.
3. Click **Load unpacked** and select the `chrome-extension` folder from the project.
4. Pin **ChronoTab Typed History** from Chrome's Extensions menu to open its log.

Chrome will show that the extension can observe page navigation. That access is needed to record address-bar visits and searches. The extension only saves address-bar navigations locally; it has no server connection. Search queries and addresses may contain private information. Keep the extension in your own Chrome profile; pause or clear the log from its popup when you do not want new entries saved.
