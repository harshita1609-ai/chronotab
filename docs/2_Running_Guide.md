# ChronoTab — Running Guide

## Requirements
- **Python 3.10+** (tested on Python 3.12)
- **PySide6** (includes `QtWebEngineWidgets` for live web rendering)

If `PySide6` is not installed:
```bash
pip install PySide6
```

---

## Files Included
- `browser.py` — Desktop web browser application
- `engine.py` — Core history, tab cycle, action log, and consistency engine
- `test_engine.py` — Unit test suite
- `docs/` — Documentation (`1_Features_and_Implementation.md`, `2_Running_Guide.md`)

---

## How to Run

1. Open a terminal in the project folder:
   ```bash
   cd browser-history-tab-engine
   ```

2. Launch the browser:
   ```bash
   python browser.py
   ```

3. Run the automated unit tests:
   ```bash
   python -m unittest test_engine.py -v
   ```

---

## Keyboard Shortcuts
- `Ctrl+T` — Open a new tab
- `Ctrl+W` — Close the active tab
- `Ctrl+Tab` — Cycle to the next tab
- `Ctrl+Shift+Tab` — Cycle to the previous tab
- `Alt+Left` / `Alt+Right` — Back / Forward in active tab
- `Ctrl+L` — Focus the address bar

---

## Quick 30-Second Demo Steps
1. Click **Run Demo** in the **Engine Inspector** sidebar to watch the browser visit pages, go Back twice, and replace old forward history with `https://github.com`.
2. Click **`+ Tab`** and open another site (e.g., `python.org`), then use **`◀`** / **`▶`** to cycle between tabs.
3. Click **`← Back`** at the start of a new tab to demonstrate graceful edge-case handling while **State Consistent (6/6 checks)** remains green.
