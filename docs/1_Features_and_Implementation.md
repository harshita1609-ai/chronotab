# ChronoTab — Features & Implementation

## Overview
ChronoTab is a Python desktop web browser built with **PySide6 (QtWebEngine)** and a custom state-machine engine (**BrowserEngine**). It implements real multi-tab browsing while tracking per-tab navigation history, enforcing forward-history replacement, logging every action, and running self-consistency checks after every operation.

---

## Core Features

1. **Multi-Tab Browsing & Tab Cycling**
   - Open new tabs (`+ Tab` / `Ctrl+T`), switch directly between open tabs, and close tabs (`Ctrl+W`) with protection against closing the last remaining tab.
   - Cycle forward and backward through open tabs (`◀` / `▶` or `Ctrl+Tab` / `Ctrl+Shift+Tab`) with circular wrap-around.

2. **Per-Tab Back & Forward History**
   - Each tab maintains its own independent ordered history list and a current-page cursor.
   - Stepping **Back** or **Forward** moves the cursor without losing history; boundary attempts (e.g., Back at the first page) are blocked gracefully with a warning.

3. **Forward-History Replacement**
   - Visiting a new page after stepping Back truncates the old forward history (`history[:current_index + 1]`) and appends the new page.
   - An amber callout in the **Engine Inspector** highlights the exact forward pages that were replaced.

4. **Action Log & Automatic Consistency Check**
   - Every operation (`VISIT`, `BACK`, `FORWARD`, `OPEN_TAB`, `SWITCH_TAB`, `CYCLE_TAB`, `CLOSE_TAB`) is recorded in chronological order.
   - After every action (including blocked invalid actions), `verify_consistency()` checks 6 invariants:
     1. At least one tab is open
     2. Active tab index is within bounds
     3. All tab IDs are unique positive integers
     4. Every tab has non-empty history
     5. Every tab's history cursor is within bounds
     6. Action log sequence numbers are strictly monotonic

5. **Edge-Case & Input Validation**
   - Rejects empty URLs, whitespace in URLs, oversized inputs, invalid tab IDs, and closing the last tab without crashing or corrupting state.

---

## Implementation Architecture

- **`engine.py`**: Pure Python state machine (`Tab`, `ActionRecord`, `BrowserEngine`). Manages tabs, history stacks, action records, and `verify_consistency()`.
- **`browser.py`**: PySide6 desktop browser (`ChronoTabBrowser`) embedding Chromium `QWebEngineView` tabs, navigation toolbar, `about:home` start page, and the toggleable **Engine Inspector** sidebar.
- **`test_engine.py`**: Automated unit tests covering navigation, forward-history replacement, tab cycling, and edge cases.
