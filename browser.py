from __future__ import annotations

import base64
import sys
from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QColor, QIcon, QKeySequence, QShortcut
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QSplitter,
    QTabWidget,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from engine import BrowserEngine, DEFAULT_HOME_PAGE


HOME_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: #f8fafc;
      color: #0f172a;
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 92vh;
      margin: 0;
    }
    .container {
      width: 92%;
      max-width: 620px;
      text-align: center;
    }
    .logo-badge {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 52px;
      height: 52px;
      border-radius: 14px;
      background: #ffffff;
      overflow: hidden;
      margin-bottom: 14px;
      box-shadow: 0 6px 18px rgba(37, 99, 235, 0.22);
    }
    .logo-badge img { width: 100%; height: 100%; display: block; object-fit: cover; }
    h1 {
      margin: 0 0 6px;
      font-size: 1.85rem;
      font-weight: 700;
      letter-spacing: -0.025em;
    }
    .subtitle {
      margin: 0 0 26px;
      color: #64748b;
      font-size: 0.95rem;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 10px;
      margin-bottom: 24px;
    }
    .tile {
      display: flex;
      align-items: center;
      gap: 10px;
      text-decoration: none;
      background: #ffffff;
      border: 1px solid #e2e8f0;
      border-radius: 10px;
      padding: 12px 14px;
      color: #0f172a;
      font-size: 0.88rem;
      font-weight: 600;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }
    .tile:hover {
      border-color: #2563eb;
      box-shadow: 0 4px 12px rgba(37, 99, 235, 0.08);
    }
    .dot {
      width: 28px;
      height: 28px;
      border-radius: 7px;
      background: #eff6ff;
      color: #2563eb;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 0.82rem;
      flex-shrink: 0;
    }
    .shortcuts {
      color: #94a3b8;
      font-size: 0.78rem;
    }
    kbd {
      background: #ffffff;
      border: 1px solid #cbd5e1;
      border-radius: 4px;
      padding: 1px 6px;
      color: #475569;
      font-family: inherit;
      font-size: 0.75rem;
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="logo-badge"><img src="data:image/png;base64,__CHRONOTAB_LOGO__" alt="ChronoTab"></div>
    <h1>ChronoTab</h1>
    <p class="subtitle">Type any address above or pick a site below to browse.</p>
    <div class="grid">
      <a class="tile" href="https://www.python.org"><span class="dot">P</span>python.org</a>
      <a class="tile" href="https://docs.python.org"><span class="dot">D</span>docs.python.org</a>
      <a class="tile" href="https://github.com"><span class="dot">G</span>github.com</a>
      <a class="tile" href="https://pypi.org"><span class="dot">Y</span>pypi.org</a>
      <a class="tile" href="https://www.wikipedia.org"><span class="dot">W</span>wikipedia.org</a>
      <a class="tile" href="https://news.ycombinator.com"><span class="dot">H</span>Hacker News</a>
    </div>
    <div class="shortcuts">
      <kbd>Ctrl+T</kbd> New Tab &nbsp;&middot;&nbsp;
      <kbd>Ctrl+Tab</kbd> Cycle Tab &nbsp;&middot;&nbsp;
      <kbd>Alt+&larr;/&rarr;</kbd> Back / Forward &nbsp;&middot;&nbsp;
      <kbd>Ctrl+L</kbd> Address Bar
    </div>
  </div>
</body>
</html>
"""

APP_STYLESHEET = """
QMainWindow, QWidget {
  background-color: #f8fafc;
  color: #0f172a;
  font-family: "Segoe UI", system-ui, sans-serif;
}
QSplitter::handle {
  background-color: #e2e8f0;
  width: 1px;
}
QToolBar {
  background-color: #ffffff;
  border-bottom: 1px solid #e2e8f0;
  spacing: 6px;
  padding: 7px 12px;
}
QToolButton, QPushButton {
  background-color: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 7px;
  padding: 6px 11px;
  color: #0f172a;
  font-size: 12px;
  font-weight: 600;
}
QToolButton:hover, QPushButton:hover {
  background-color: #f1f5f9;
  border-color: #94a3b8;
}
QToolButton:pressed, QPushButton:pressed {
  background-color: #e2e8f0;
}
QPushButton:checked {
  background-color: #eff6ff;
  border-color: #2563eb;
  color: #1d4ed8;
}
QPushButton#primaryBtn {
  background-color: #2563eb;
  border-color: #2563eb;
  color: #ffffff;
}
QPushButton#primaryBtn:hover {
  background-color: #1d4ed8;
  border-color: #1d4ed8;
}
QLineEdit {
  background-color: #f1f5f9;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 7px 12px;
  color: #0f172a;
  font-size: 13px;
}
QLineEdit:focus {
  border-color: #2563eb;
  background-color: #ffffff;
}
QProgressBar {
  background: #f1f5f9;
  border: none;
  max-height: 2px;
}
QProgressBar::chunk {
  background-color: #2563eb;
}
QTabWidget::pane {
  border: none;
  background: #ffffff;
}
QTabBar {
  background: #f1f5f9;
  qproperty-drawBase: 0;
}
QTabBar::tab {
  background: #f1f5f9;
  border: 1px solid transparent;
  border-bottom: 1px solid #e2e8f0;
  border-top-left-radius: 8px;
  border-top-right-radius: 8px;
  padding: 7px 14px;
  margin-top: 4px;
  margin-left: 4px;
  color: #64748b;
  font-size: 12px;
}
QTabBar::tab:hover {
  background: #e2e8f0;
  color: #0f172a;
}
QTabBar::tab:selected {
  background: #ffffff;
  border-color: #e2e8f0;
  border-top: 2px solid #2563eb;
  border-bottom-color: #ffffff;
  color: #0f172a;
  font-weight: 600;
}
QWidget#inspectorPanel {
  background-color: #f8fafc;
  border-left: 1px solid #e2e8f0;
}
QListWidget {
  background-color: #ffffff;
  color: #0f172a;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 12px;
  padding: 4px;
  outline: none;
}
QListWidget::item {
  color: #0f172a;
  padding: 6px 8px;
  border-radius: 5px;
  margin-bottom: 2px;
}
QListWidget::item:selected {
  background-color: #eff6ff;
  color: #1e40af;
}
QScrollBar:vertical {
  background: transparent;
  width: 6px;
  margin: 4px 2px;
}
QScrollBar::handle:vertical {
  background: #cbd5e1;
  border-radius: 3px;
  min-height: 24px;
}
QScrollBar::handle:vertical:hover {
  background: #94a3b8;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
  height: 0px;
}
QStatusBar {
  background-color: #ffffff;
  border-top: 1px solid #e2e8f0;
  font-size: 12px;
  padding: 2px 8px;
}
"""


PROJECT_DIR = Path(__file__).resolve().parent

def home_html() -> str:
    logo = base64.b64encode((PROJECT_DIR / "assets" / "chronotab-logo.png").read_bytes()).decode("ascii")
    return HOME_HTML.replace("__CHRONOTAB_LOGO__", logo)


class ChronoTabBrowser(QMainWindow):


    def __init__(self) -> None:
        super().__init__()
        self.setWindowIcon(QIcon(str(PROJECT_DIR / "assets" / "chronotab-logo.png")))
        self.setWindowTitle("ChronoTab — Python Web Browser")
        self.resize(1340, 840)
        self.setStyleSheet(APP_STYLESHEET)

        self.engine = BrowserEngine()
        self.web_views: dict[int, QWebEngineView] = {}
        self._programmatic_nav: set[int] = set()
        self._syncing_tabs = False

        self._build_ui()
        self._bind_shortcuts()
        self._sync_from_engine(self.engine.get_state(), navigate_active=True)

    def _build_ui(self) -> None:

        toolbar = QToolBar("Navigation")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        self.act_back = QAction("← Back", self)
        self.act_back.triggered.connect(self.on_back)
        toolbar.addAction(self.act_back)

        self.act_forward = QAction("Forward →", self)
        self.act_forward.triggered.connect(self.on_forward)
        toolbar.addAction(self.act_forward)

        self.act_reload = QAction("↻", self)
        self.act_reload.setToolTip("Reload Page")
        self.act_reload.triggered.connect(self.on_reload)
        toolbar.addAction(self.act_reload)

        self.act_home = QAction("⌂", self)
        self.act_home.setToolTip("Home (about:home)")
        self.act_home.triggered.connect(lambda: self.on_visit(DEFAULT_HOME_PAGE))
        toolbar.addAction(self.act_home)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Search or enter URL (e.g. python.org, github.com)...")
        self.url_bar.returnPressed.connect(lambda: self.on_visit(self.url_bar.text()))
        toolbar.addWidget(self.url_bar)

        self.btn_go = QPushButton("Go")
        self.btn_go.setObjectName("primaryBtn")
        self.btn_go.clicked.connect(lambda: self.on_visit(self.url_bar.text()))
        toolbar.addWidget(self.btn_go)

        toolbar.addSeparator()

        self.btn_new_tab = QPushButton("+ Tab")
        self.btn_new_tab.setToolTip("Open New Tab (Ctrl+T)")
        self.btn_new_tab.clicked.connect(self.on_open_tab)
        toolbar.addWidget(self.btn_new_tab)

        self.btn_prev_tab = QPushButton("◀")
        self.btn_prev_tab.setToolTip("Cycle Previous Tab (Ctrl+Shift+Tab)")
        self.btn_prev_tab.clicked.connect(lambda: self.on_cycle_tab("prev"))
        toolbar.addWidget(self.btn_prev_tab)

        self.btn_next_tab = QPushButton("▶")
        self.btn_next_tab.setToolTip("Cycle Next Tab (Ctrl+Tab)")
        self.btn_next_tab.clicked.connect(lambda: self.on_cycle_tab("next"))
        toolbar.addWidget(self.btn_next_tab)

        self.btn_toggle_inspector = QPushButton("Inspector")
        self.btn_toggle_inspector.setCheckable(True)
        self.btn_toggle_inspector.setChecked(True)
        self.btn_toggle_inspector.clicked.connect(self.on_toggle_inspector)
        toolbar.addWidget(self.btn_toggle_inspector)


        central = QWidget()
        central_layout = QVBoxLayout(central)
        central_layout.setContentsMargins(0, 0, 0, 0)
        central_layout.setSpacing(0)

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        central_layout.addWidget(self.progress_bar)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        central_layout.addWidget(splitter, stretch=1)
        self.setCentralWidget(central)

        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.setDocumentMode(True)
        self.tab_widget.currentChanged.connect(self.on_tab_widget_changed)
        self.tab_widget.tabCloseRequested.connect(self.on_tab_close_requested)
        splitter.addWidget(self.tab_widget)


        self.inspector_panel = QWidget()
        self.inspector_panel.setObjectName("inspectorPanel")
        self.inspector_panel.setMinimumWidth(340)
        self.inspector_panel.setMaximumWidth(440)
        insp_layout = QVBoxLayout(self.inspector_panel)
        insp_layout.setContentsMargins(14, 14, 14, 14)
        insp_layout.setSpacing(10)

        insp_header = QHBoxLayout()
        insp_title = QLabel("Engine Inspector")
        insp_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #0f172a;")
        self.btn_demo = QPushButton("Run Demo")
        self.btn_demo.setObjectName("primaryBtn")
        self.btn_demo.setToolTip("Demonstrate Back + Forward History Replacement")
        self.btn_demo.clicked.connect(self.on_run_demo)
        self.btn_reset = QPushButton("Reset")
        self.btn_reset.clicked.connect(self.on_reset)
        insp_header.addWidget(insp_title)
        insp_header.addStretch()
        insp_header.addWidget(self.btn_demo)
        insp_header.addWidget(self.btn_reset)
        insp_layout.addLayout(insp_header)

        self.lbl_consistency_pill = QLabel("✓ Consistency Check: Passed (6/6)")
        self.lbl_consistency_pill.setStyleSheet(
            "background:#ecfdf5; color:#059669; border:1px solid #a7f3d0; "
            "border-radius:7px; padding:7px 10px; font-size:12px; font-weight:600;"
        )
        insp_layout.addWidget(self.lbl_consistency_pill)

        self.lbl_replaced = QLabel("")
        self.lbl_replaced.setWordWrap(True)
        self.lbl_replaced.setStyleSheet(
            "background:#fffbeb; color:#b45309; border:1px solid #fde68a; "
            "border-radius:7px; padding:8px 10px; font-size:11px; font-weight:600;"
        )
        self.lbl_replaced.hide()
        insp_layout.addWidget(self.lbl_replaced)

        self.lbl_history_header = QLabel("Tab History")
        self.lbl_history_header.setStyleSheet("font-size: 12px; font-weight: 700; color: #334155;")
        insp_layout.addWidget(self.lbl_history_header)
        self.history_list = self._make_clean_list()
        insp_layout.addWidget(self.history_list, stretch=2)

        self.lbl_log_header = QLabel("Action Log")
        self.lbl_log_header.setStyleSheet("font-size: 12px; font-weight: 700; color: #334155;")
        insp_layout.addWidget(self.lbl_log_header)
        self.log_list = self._make_clean_list()
        insp_layout.addWidget(self.log_list, stretch=3)

        splitter.addWidget(self.inspector_panel)
        splitter.setSizes([940, 380])


        self.status_msg_label = QLabel("Ready.")
        self.status_consistency_label = QLabel("Consistency: 6/6 Passed")
        self.status_consistency_label.setStyleSheet(
            "color:#059669; font-weight:600; padding-right:8px;"
        )
        self.statusBar().addWidget(self.status_msg_label, stretch=1)
        self.statusBar().addPermanentWidget(self.status_consistency_label)

    @staticmethod
    def _make_clean_list() -> QListWidget:
        lst = QListWidget()
        lst.setWordWrap(True)
        lst.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        lst.setSpacing(1)
        return lst

    def _bind_shortcuts(self) -> None:
        QShortcut(QKeySequence("Ctrl+T"), self, self.on_open_tab)
        QShortcut(QKeySequence("Ctrl+W"), self, self._close_active_tab)
        QShortcut(QKeySequence("Ctrl+Tab"), self, lambda: self.on_cycle_tab("next"))
        QShortcut(QKeySequence("Ctrl+Shift+Tab"), self, lambda: self.on_cycle_tab("prev"))
        QShortcut(QKeySequence("Alt+Left"), self, self.on_back)
        QShortcut(QKeySequence("Alt+Right"), self, self.on_forward)
        QShortcut(QKeySequence("Ctrl+L"), self, self.url_bar.setFocus)

    def _create_web_view(self, tab_id: int) -> QWebEngineView:
        view = QWebEngineView()
        view.setProperty("tab_id", tab_id)
        view.urlChanged.connect(lambda qurl, tid=tab_id: self._on_view_url_changed(tid, qurl))
        view.titleChanged.connect(lambda title, tid=tab_id: self._on_view_title_changed(tid, title))
        view.loadStarted.connect(lambda tid=tab_id: self._on_load_started(tid))
        view.loadProgress.connect(lambda p, tid=tab_id: self._on_load_progress(tid, p))
        view.loadFinished.connect(lambda ok, tid=tab_id: self._on_load_finished(tid))
        self.web_views[tab_id] = view
        return view

    def _on_load_started(self, tab_id: int) -> None:
        if tab_id == self.engine.active_tab.tab_id:
            self.progress_bar.setValue(15)
            self.progress_bar.show()

    def _on_load_progress(self, tab_id: int, progress: int) -> None:
        if tab_id == self.engine.active_tab.tab_id:
            self.progress_bar.setValue(max(progress, 15))

    def _on_load_finished(self, tab_id: int) -> None:
        if tab_id == self.engine.active_tab.tab_id:
            self.progress_bar.hide()

    def _load_page_in_view(self, tab_id: int, page: str) -> None:
        view = self.web_views.get(tab_id)
        if view is None:
            return
        self._programmatic_nav.add(tab_id)
        if page == DEFAULT_HOME_PAGE:
            view.setHtml(home_html(), QUrl(DEFAULT_HOME_PAGE))
        else:
            view.load(QUrl(page))

    def _on_view_url_changed(self, tab_id: int, qurl: QUrl) -> None:
        new_url = qurl.toString()
        if tab_id in self._programmatic_nav:
            self._programmatic_nav.discard(tab_id)
            return

        if not new_url or new_url == "about:blank":
            return

        active_tab = self.engine.active_tab
        if tab_id != active_tab.tab_id:
            return

        if new_url.rstrip("/") == active_tab.current_page.rstrip("/"):
            return

        if new_url.startswith(("http://", "https://", "about:")):
            state = self.engine.visit(new_url)
            self._sync_from_engine(state, navigate_active=False)

    def _on_view_title_changed(self, tab_id: int, title: str) -> None:
        if not title:
            return
        for idx in range(self.tab_widget.count()):
            widget = self.tab_widget.widget(idx)
            if widget is not None and widget.property("tab_id") == tab_id:
                short = title if len(title) <= 22 else f"{title[:19]}..."
                self.tab_widget.setTabText(idx, f"#{tab_id}  {short}")
                break

    def _sync_from_engine(self, state: dict[str, Any], navigate_active: bool) -> None:
        self._syncing_tabs = True
        try:
            engine_tab_ids = [t["tab_id"] for t in state["tabs"]]

            for tid in list(self.web_views.keys()):
                if tid not in engine_tab_ids:
                    view = self.web_views.pop(tid)
                    idx = self.tab_widget.indexOf(view)
                    if idx != -1:
                        self.tab_widget.removeTab(idx)
                    view.deleteLater()

            for tab_data in state["tabs"]:
                tid = tab_data["tab_id"]
                if tid not in self.web_views:
                    view = self._create_web_view(tid)
                    self.tab_widget.addTab(view, f"#{tid}  {tab_data['title']}")
                    self._load_page_in_view(tid, tab_data["current_page"])
                else:
                    idx = self.tab_widget.indexOf(self.web_views[tid])
                    if idx != -1 and tab_data["current_page"] == DEFAULT_HOME_PAGE:
                        self.tab_widget.setTabText(idx, f"#{tid}  Home")

            active_id = state["active_tab_id"]
            active_view = self.web_views.get(active_id)
            if active_view is not None:
                self.tab_widget.setCurrentWidget(active_view)
        finally:
            self._syncing_tabs = False

        active_tab = state["active_tab"]
        if navigate_active:
            self._load_page_in_view(active_tab["tab_id"], active_tab["current_page"])

        self.url_bar.setText(active_tab["current_page"])
        self._refresh_inspector(state)

    def _refresh_inspector(self, state: dict[str, Any]) -> None:
        active_tab = state["active_tab"]
        self.lbl_history_header.setText(f"Tab History · Tab #{active_tab['tab_id']}")

        consistency = state["consistency"]
        if consistency["passed"]:
            self.lbl_consistency_pill.setText(
                f"✓ State Consistent ({consistency['passed_count']}/{consistency['total_count']} checks)"
            )
            self.lbl_consistency_pill.setStyleSheet(
                "background:#ecfdf5; color:#059669; border:1px solid #a7f3d0; "
                "border-radius:7px; padding:7px 10px; font-size:12px; font-weight:600;"
            )
        else:
            self.lbl_consistency_pill.setText("✗ Consistency Check Failed")
            self.lbl_consistency_pill.setStyleSheet(
                "background:#fef2f2; color:#dc2626; border:1px solid #fecaca; "
                "border-radius:7px; padding:7px 10px; font-size:12px; font-weight:600;"
            )

        replaced = state.get("replaced_forward") or []
        if replaced:
            self.lbl_replaced.setText(f"Replaced forward history: {', '.join(replaced)}")
            self.lbl_replaced.show()
        else:
            self.lbl_replaced.hide()

        self.history_list.clear()
        for idx, page in enumerate(active_tab["history"]):
            if idx < active_tab["current_index"]:
                role = "BACK"
                bg = QColor("#ffffff")
                fg = QColor("#475569")
            elif idx == active_tab["current_index"]:
                role = "CURRENT"
                bg = QColor("#eff6ff")
                fg = QColor("#1d4ed8")
            else:
                role = "FORWARD"
                bg = QColor("#f8fafc")
                fg = QColor("#0369a1")

            item = QListWidgetItem(f"{idx + 1}. [{role}]  {page}")
            item.setBackground(bg)
            item.setForeground(fg)
            if role == "CURRENT":
                font = item.font()
                font.setBold(True)
                item.setFont(font)
            self.history_list.addItem(item)

        self.lbl_log_header.setText(f"Action Log · {state['total_actions']}")
        self.log_list.clear()
        for entry in state["action_log"]:
            is_blocked = entry["status"] == "blocked"
            item = QListWidgetItem(
                f"#{entry['seq']}  {entry['action']} · Tab #{entry['tab_id']}\n"
                f"{entry['detail']}"
            )
            if is_blocked:
                item.setBackground(QColor("#fffbeb"))
                item.setForeground(QColor("#b45309"))
            else:
                item.setForeground(QColor("#334155"))
            self.log_list.addItem(item)

        self.status_msg_label.setText(state["message"])
        if state["message_type"] == "warning":
            self.status_msg_label.setStyleSheet("color:#b45309; font-weight:600;")
        else:
            self.status_msg_label.setStyleSheet("color:#0f172a;")

        if consistency["passed"]:
            self.status_consistency_label.setText("✓ Consistent")
            self.status_consistency_label.setStyleSheet("color:#059669; font-weight:600; padding-right:8px;")
        else:
            self.status_consistency_label.setText("✗ Inconsistent")
            self.status_consistency_label.setStyleSheet("color:#dc2626; font-weight:600; padding-right:8px;")


    def on_visit(self, raw_url: str) -> None:
        state = self.engine.visit(raw_url)
        navigate = state["message_type"] != "warning"
        self._sync_from_engine(state, navigate_active=navigate)

    def on_back(self) -> None:
        state = self.engine.back()
        navigate = state["message_type"] != "warning"
        self._sync_from_engine(state, navigate_active=navigate)

    def on_forward(self) -> None:
        state = self.engine.forward()
        navigate = state["message_type"] != "warning"
        self._sync_from_engine(state, navigate_active=navigate)

    def on_reload(self) -> None:
        active_view = self.web_views.get(self.engine.active_tab.tab_id)
        if active_view is not None:
            active_view.reload()

    def on_open_tab(self) -> None:
        state = self.engine.open_tab()
        self._sync_from_engine(state, navigate_active=False)

    def on_cycle_tab(self, direction: str) -> None:
        state = self.engine.cycle_tab(direction)
        self._sync_from_engine(state, navigate_active=False)

    def on_tab_widget_changed(self, index: int) -> None:
        if self._syncing_tabs or index < 0:
            return
        widget = self.tab_widget.widget(index)
        if widget is None:
            return
        tab_id = widget.property("tab_id")
        if isinstance(tab_id, int) and tab_id != self.engine.active_tab.tab_id:
            state = self.engine.switch_tab(tab_id)
            self._sync_from_engine(state, navigate_active=False)

    def on_tab_close_requested(self, index: int) -> None:
        widget = self.tab_widget.widget(index)
        if widget is None:
            return
        tab_id = widget.property("tab_id")
        if isinstance(tab_id, int):
            state = self.engine.close_tab(tab_id)
            self._sync_from_engine(state, navigate_active=False)

    def _close_active_tab(self) -> None:
        state = self.engine.close_tab(self.engine.active_tab.tab_id)
        self._sync_from_engine(state, navigate_active=False)

    def on_toggle_inspector(self, checked: bool) -> None:
        self.inspector_panel.setVisible(checked)

    def on_run_demo(self) -> None:
        self.engine.reset()
        self.engine.visit("https://www.python.org")
        self.engine.visit("https://docs.python.org")
        self.engine.visit("https://pypi.org")
        self.engine.back()
        self.engine.back()
        state = self.engine.visit("https://github.com")
        state["message"] = (
            "Demo complete: went back twice from pypi.org to python.org, "
            "then visited github.com — replacing 2 forward pages!"
        )
        state["message_type"] = "info"
        self._sync_from_engine(state, navigate_active=True)

    def on_reset(self) -> None:
        state = self.engine.reset()
        self._sync_from_engine(state, navigate_active=True)


def main() -> None:
    app = QApplication(sys.argv)
    window = ChronoTabBrowser()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
