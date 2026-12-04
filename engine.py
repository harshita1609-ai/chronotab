from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


DEFAULT_HOME_PAGE = "about:home"


class BrowserEngineError(ValueError):
    pass


class ConsistencyError(RuntimeError):
    pass


def normalize_page_input(raw_url: str) -> str:

    if not isinstance(raw_url, str):
        raise BrowserEngineError("Page URL must be a text string.")
    cleaned = raw_url.strip()
    if not cleaned:
        raise BrowserEngineError("Page URL cannot be empty.")
    if any(ch.isspace() for ch in cleaned):
        raise BrowserEngineError("Page URL cannot contain spaces.")
    if len(cleaned) > 200:
        raise BrowserEngineError("Page URL is too long (max 200 characters).")

    if cleaned.startswith(("http://", "https://", "about:")):
        return cleaned
    return f"https://{cleaned}"


def extract_page_title(url: str) -> str:

    if url == DEFAULT_HOME_PAGE:
        return "Home"
    if url.startswith("about:"):
        return url.replace("about:", "").capitalize() or "About"
    stripped = url.replace("https://", "").replace("http://", "")
    host = stripped.split("/")[0]
    path = stripped[len(host):].strip("/")
    if not path:
        return host
    short_path = path if len(path) <= 18 else f"{path[:15]}..."
    return f"{host}/{short_path}"


@dataclass
class Tab:


    tab_id: int
    history: list[str] = field(default_factory=lambda: [DEFAULT_HOME_PAGE])
    current_index: int = 0

    @property
    def current_page(self) -> str:
        return self.history[self.current_index]

    @property
    def title(self) -> str:
        return extract_page_title(self.current_page)

    @property
    def can_go_back(self) -> bool:
        return self.current_index > 0

    @property
    def can_go_forward(self) -> bool:
        return self.current_index < len(self.history) - 1

    @property
    def back_stack(self) -> list[str]:
        return list(self.history[: self.current_index])

    @property
    def forward_stack(self) -> list[str]:
        return list(self.history[self.current_index + 1 :])

    def to_dict(self, is_active: bool = False) -> dict[str, Any]:
        return {
            "tab_id": self.tab_id,
            "title": self.title,
            "current_page": self.current_page,
            "current_index": self.current_index,
            "history": list(self.history),
            "back_stack": self.back_stack,
            "forward_stack": self.forward_stack,
            "can_go_back": self.can_go_back,
            "can_go_forward": self.can_go_forward,
            "is_active": is_active,
        }


@dataclass
class ActionRecord:


    seq: int
    action: str
    tab_id: int
    detail: str
    status: str
    consistency_passed: bool
    timestamp: str
    replaced_forward: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "seq": self.seq,
            "action": self.action,
            "tab_id": self.tab_id,
            "detail": self.detail,
            "status": self.status,
            "consistency_passed": self.consistency_passed,
            "timestamp": self.timestamp,
            "replaced_forward": list(self.replaced_forward),
        }


class BrowserEngine:


    def __init__(self, initial_page: str = DEFAULT_HOME_PAGE) -> None:
        self._next_tab_id: int = 1
        self.tabs: list[Tab] = []
        self.active_tab_index: int = 0
        self.action_log: list[ActionRecord] = []
        self._init_first_tab(initial_page)

    def _init_first_tab(self, initial_page: str) -> None:
        page = (
            DEFAULT_HOME_PAGE
            if initial_page == DEFAULT_HOME_PAGE
            else normalize_page_input(initial_page)
        )
        first_tab = Tab(tab_id=self._allocate_tab_id(), history=[page], current_index=0)
        self.tabs = [first_tab]
        self.active_tab_index = 0
        report = self.verify_consistency()
        self._record_action(
            action="INIT",
            tab_id=first_tab.tab_id,
            detail=f"Initialized browser with Tab #{first_tab.tab_id} at {page}",
            status="ok",
            consistency_passed=report["passed"],
        )

    def _allocate_tab_id(self) -> int:
        tab_id = self._next_tab_id
        self._next_tab_id += 1
        return tab_id

    @property
    def active_tab(self) -> Tab:
        return self.tabs[self.active_tab_index]

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).strftime("%H:%M:%S")

    def verify_consistency(self) -> dict[str, Any]:

        checks: list[dict[str, Any]] = []


        tabs_non_empty = len(self.tabs) >= 1
        checks.append(
            {
                "name": "tabs_non_empty",
                "label": "At least one open tab",
                "passed": tabs_non_empty,
                "detail": f"{len(self.tabs)} tab(s) open",
            }
        )


        active_valid = 0 <= self.active_tab_index < len(self.tabs)
        checks.append(
            {
                "name": "active_index_valid",
                "label": "Active tab pointer in bounds",
                "passed": active_valid,
                "detail": f"active_index={self.active_tab_index}, total={len(self.tabs)}",
            }
        )


        tab_ids = [t.tab_id for t in self.tabs]
        unique_ids = len(tab_ids) == len(set(tab_ids)) and all(tid > 0 for tid in tab_ids)
        checks.append(
            {
                "name": "unique_tab_ids",
                "label": "Unique positive tab IDs",
                "passed": unique_ids,
                "detail": f"IDs={tab_ids}",
            }
        )


        histories_non_empty = all(len(t.history) >= 1 for t in self.tabs)
        checks.append(
            {
                "name": "history_non_empty",
                "label": "Non-empty history per tab",
                "passed": histories_non_empty,
                "detail": f"lengths={[len(t.history) for t in self.tabs]}",
            }
        )


        pointers_valid = all(0 <= t.current_index < len(t.history) for t in self.tabs)
        checks.append(
            {
                "name": "current_pointer_valid",
                "label": "History cursor within bounds",
                "passed": pointers_valid,
                "detail": f"cursors={[(t.tab_id, t.current_index, len(t.history)) for t in self.tabs]}",
            }
        )


        seqs = [entry.seq for entry in self.action_log]
        log_monotonic = seqs == list(range(1, len(seqs) + 1))
        checks.append(
            {
                "name": "log_monotonic",
                "label": "Action log sequence monotonic",
                "passed": log_monotonic,
                "detail": f"{len(seqs)} recorded action(s)",
            }
        )

        all_passed = all(c["passed"] for c in checks)
        if not all_passed:
            failed = [c["name"] for c in checks if not c["passed"]]
            raise ConsistencyError(f"Consistency check failed: {failed}")

        return {
            "passed": True,
            "passed_count": len(checks),
            "total_count": len(checks),
            "checks": checks,
            "checked_at": self._now_iso(),
        }

    def _record_action(
        self,
        action: str,
        tab_id: int,
        detail: str,
        status: str,
        consistency_passed: bool,
        replaced_forward: list[str] | None = None,
    ) -> ActionRecord:
        record = ActionRecord(
            seq=len(self.action_log) + 1,
            action=action,
            tab_id=tab_id,
            detail=detail,
            status=status,
            consistency_passed=consistency_passed,
            timestamp=self._now_iso(),
            replaced_forward=replaced_forward or [],
        )
        self.action_log.append(record)

        self.verify_consistency()
        return record

    def _handle_blocked_action(self, action: str, tab_id: int, error: BrowserEngineError) -> dict[str, Any]:
        report = self.verify_consistency()
        self._record_action(
            action=action,
            tab_id=tab_id,
            detail=str(error),
            status="blocked",
            consistency_passed=report["passed"],
        )
        return self.get_state(
            message=str(error),
            message_type="warning",
            consistency_report=report,
        )

    def visit(self, raw_url: str) -> dict[str, Any]:

        tab = self.active_tab
        try:
            url = normalize_page_input(raw_url)
        except BrowserEngineError as exc:
            return self._handle_blocked_action("VISIT", tab.tab_id, exc)

        replaced = tab.forward_stack
        if replaced:
            tab.history = tab.history[: tab.current_index + 1]

        tab.history.append(url)
        tab.current_index = len(tab.history) - 1

        report = self.verify_consistency()
        if replaced:
            detail = (
                f"Visited {url} in Tab #{tab.tab_id} "
                f"(replaced {len(replaced)} forward page(s): {', '.join(replaced)})"
            )
            msg = f"Visited {url} — replaced {len(replaced)} forward history item(s)."
        else:
            detail = f"Visited {url} in Tab #{tab.tab_id}"
            msg = f"Visited {url}."

        self._record_action(
            action="VISIT",
            tab_id=tab.tab_id,
            detail=detail,
            status="ok",
            consistency_passed=report["passed"],
            replaced_forward=replaced,
        )
        return self.get_state(
            message=msg,
            message_type="info" if replaced else "success",
            consistency_report=report,
            replaced_forward=replaced,
        )

    def back(self) -> dict[str, Any]:

        tab = self.active_tab
        if not tab.can_go_back:
            return self._handle_blocked_action(
                "BACK",
                tab.tab_id,
                BrowserEngineError(
                    f"Cannot go Back in Tab #{tab.tab_id}: already at the earliest page."
                ),
            )

        prev_page = tab.current_page
        tab.current_index -= 1
        report = self.verify_consistency()
        detail = f"Back in Tab #{tab.tab_id}: {prev_page} -> {tab.current_page}"
        self._record_action(
            action="BACK",
            tab_id=tab.tab_id,
            detail=detail,
            status="ok",
            consistency_passed=report["passed"],
        )
        return self.get_state(
            message=f"Moved back to {tab.current_page}.",
            message_type="success",
            consistency_report=report,
        )

    def forward(self) -> dict[str, Any]:

        tab = self.active_tab
        if not tab.can_go_forward:
            return self._handle_blocked_action(
                "FORWARD",
                tab.tab_id,
                BrowserEngineError(
                    f"Cannot go Forward in Tab #{tab.tab_id}: already at the latest page."
                ),
            )

        prev_page = tab.current_page
        tab.current_index += 1
        report = self.verify_consistency()
        detail = f"Forward in Tab #{tab.tab_id}: {prev_page} -> {tab.current_page}"
        self._record_action(
            action="FORWARD",
            tab_id=tab.tab_id,
            detail=detail,
            status="ok",
            consistency_passed=report["passed"],
        )
        return self.get_state(
            message=f"Moved forward to {tab.current_page}.",
            message_type="success",
            consistency_report=report,
        )

    def open_tab(self, raw_url: str | None = None) -> dict[str, Any]:

        if raw_url is not None and raw_url.strip():
            try:
                page = normalize_page_input(raw_url)
            except BrowserEngineError as exc:
                return self._handle_blocked_action("OPEN_TAB", self.active_tab.tab_id, exc)
        else:
            page = DEFAULT_HOME_PAGE

        new_tab = Tab(tab_id=self._allocate_tab_id(), history=[page], current_index=0)
        self.tabs.append(new_tab)
        self.active_tab_index = len(self.tabs) - 1

        report = self.verify_consistency()
        detail = f"Opened Tab #{new_tab.tab_id} at {page}"
        self._record_action(
            action="OPEN_TAB",
            tab_id=new_tab.tab_id,
            detail=detail,
            status="ok",
            consistency_passed=report["passed"],
        )
        return self.get_state(
            message=f"Opened Tab #{new_tab.tab_id} ({page}).",
            message_type="success",
            consistency_report=report,
        )

    def switch_tab(self, tab_id: int) -> dict[str, Any]:

        for idx, tab in enumerate(self.tabs):
            if tab.tab_id == tab_id:
                if idx == self.active_tab_index:
                    report = self.verify_consistency()
                    return self.get_state(
                        message=f"Tab #{tab_id} is already active.",
                        message_type="info",
                        consistency_report=report,
                    )
                self.active_tab_index = idx
                report = self.verify_consistency()
                detail = f"Switched to Tab #{tab_id} ({tab.current_page})"
                self._record_action(
                    action="SWITCH_TAB",
                    tab_id=tab_id,
                    detail=detail,
                    status="ok",
                    consistency_passed=report["passed"],
                )
                return self.get_state(
                    message=f"Switched to Tab #{tab_id}.",
                    message_type="success",
                    consistency_report=report,
                )

        return self._handle_blocked_action(
            "SWITCH_TAB",
            self.active_tab.tab_id,
            BrowserEngineError(f"Tab #{tab_id} does not exist."),
        )

    def cycle_tab(self, direction: str = "next") -> dict[str, Any]:

        if direction not in ("next", "prev"):
            return self._handle_blocked_action(
                "CYCLE_TAB",
                self.active_tab.tab_id,
                BrowserEngineError(f"Invalid cycle direction: {direction}"),
            )

        if len(self.tabs) == 1:
            return self._handle_blocked_action(
                "CYCLE_TAB",
                self.active_tab.tab_id,
                BrowserEngineError("Only one tab is open; open another tab to cycle."),
            )

        step = 1 if direction == "next" else -1
        self.active_tab_index = (self.active_tab_index + step) % len(self.tabs)
        target = self.active_tab

        report = self.verify_consistency()
        detail = f"Cycled {direction} to Tab #{target.tab_id} ({target.current_page})"
        self._record_action(
            action="CYCLE_TAB",
            tab_id=target.tab_id,
            detail=detail,
            status="ok",
            consistency_passed=report["passed"],
        )
        return self.get_state(
            message=f"Cycled {direction} to Tab #{target.tab_id}.",
            message_type="success",
            consistency_report=report,
        )

    def close_tab(self, tab_id: int) -> dict[str, Any]:

        if len(self.tabs) <= 1:
            return self._handle_blocked_action(
                "CLOSE_TAB",
                self.active_tab.tab_id,
                BrowserEngineError("Cannot close the last remaining tab."),
            )

        target_idx = next((i for i, t in enumerate(self.tabs) if t.tab_id == tab_id), None)
        if target_idx is None:
            return self._handle_blocked_action(
                "CLOSE_TAB",
                self.active_tab.tab_id,
                BrowserEngineError(f"Cannot close Tab #{tab_id}: tab not found."),
            )

        closed_tab = self.tabs.pop(target_idx)
        if target_idx < self.active_tab_index:
            self.active_tab_index -= 1
        elif self.active_tab_index >= len(self.tabs):
            self.active_tab_index = len(self.tabs) - 1

        report = self.verify_consistency()
        detail = f"Closed Tab #{closed_tab.tab_id}; active is now Tab #{self.active_tab.tab_id}"
        self._record_action(
            action="CLOSE_TAB",
            tab_id=closed_tab.tab_id,
            detail=detail,
            status="ok",
            consistency_passed=report["passed"],
        )
        return self.get_state(
            message=f"Closed Tab #{closed_tab.tab_id}.",
            message_type="success",
            consistency_report=report,
        )

    def reset(self) -> dict[str, Any]:

        self._next_tab_id = 1
        self.tabs = []
        self.active_tab_index = 0
        self.action_log = []
        self._init_first_tab(DEFAULT_HOME_PAGE)
        return self.get_state(
            message="Browser engine reset to initial state.",
            message_type="info",
        )

    def get_state(
        self,
        message: str = "Ready.",
        message_type: str = "info",
        consistency_report: dict[str, Any] | None = None,
        replaced_forward: list[str] | None = None,
    ) -> dict[str, Any]:

        report = consistency_report or self.verify_consistency()
        return {
            "tabs": [
                tab.to_dict(is_active=(i == self.active_tab_index))
                for i, tab in enumerate(self.tabs)
            ],
            "active_tab_id": self.active_tab.tab_id,
            "active_tab_index": self.active_tab_index,
            "active_tab": self.active_tab.to_dict(is_active=True),
            "action_log": [entry.to_dict() for entry in reversed(self.action_log)],
            "total_actions": len(self.action_log),
            "consistency": report,
            "message": message,
            "message_type": message_type,
            "replaced_forward": replaced_forward or [],
        }
