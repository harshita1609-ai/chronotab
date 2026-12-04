(() => {
  const HOME = "about:home";
  const checks = [
    ["tabs_non_empty", "At least one open tab"],
    ["active_in_bounds", "Active tab index is in range"],
    ["unique_ids", "Tab IDs are unique and positive"],
    ["histories_non_empty", "Every tab has a history"],
    ["cursors_in_bounds", "History cursors are in range"],
    ["sequence_monotonic", "Action numbers increase in order"]
  ];
  const $ = (id) => document.getElementById(id);
  const els = {
    tabs: $("tab-strip"), back: $("back-button"), forward: $("forward-button"), refresh: $("refresh-button"),
    form: $("address-form"), input: $("address-input"), newTab: $("new-tab-button"), content: $("browser-content"),
    activeLabel: $("active-tab-label"), currentAddress: $("current-address"), history: $("history-track"),
    pill: $("consistency-pill"), checkCount: $("check-count"), checkList: $("check-list"), actionList: $("action-list"),
    logCount: $("log-count"), demo: $("demo-button"), reset: $("reset-button"), toast: $("toast")
  };

  let engine;

  class BrowserEngine {
    constructor() { this.reset(false, false); }
    reset(record = true, draw = true) {
      this.nextId = 2;
      this.tabs = [{ id: 1, history: [HOME], index: 0 }];
      this.active = 0;
      this.log = [];
      this.sequence = 0;
      this.lastReplaced = [];
      if (record) this.record("RESET", "Reset to the home tab", "ok");
      else this.record("INIT", "Initialized browser with Tab #1 at about:home", "ok");
      if (draw) render();
      if (record) toast("Browser engine reset.");
    }
    get tab() { return this.tabs[this.active]; }
    normalize(raw) {
      if (typeof raw !== "string") throw new Error("Address must be text.");
      const value = raw.trim();
      if (!value) throw new Error("Address cannot be empty.");
      if (/\s/.test(value)) throw new Error("Address cannot contain spaces.");
      if (value.length > 200) throw new Error("Address is too long (maximum 200 characters).");
      if (value.startsWith("about:")) return value;
      const candidate = /^https?:\/\//i.test(value) ? value : `https://${value}`;
      let parsed;
      try { parsed = new URL(candidate); } catch { throw new Error("Enter a valid website address."); }
      if (!["http:", "https:"].includes(parsed.protocol) || !parsed.hostname) throw new Error("Use an http or https website address.");
      return candidate;
    }
    verify() {
      const unique = new Set(this.tabs.map(t => t.id));
      const seq = this.log.map(a => a.seq);
      return [
        this.tabs.length > 0,
        this.active >= 0 && this.active < this.tabs.length,
        unique.size === this.tabs.length && this.tabs.every(t => Number.isInteger(t.id) && t.id > 0),
        this.tabs.every(t => Array.isArray(t.history) && t.history.length > 0),
        this.tabs.every(t => t.index >= 0 && t.index < t.history.length),
        seq.every((n, i) => i === 0 || n > seq[i - 1])
      ];
    }
    record(action, detail, status = "ok", replaced = []) {
      this.sequence += 1;
      this.log.push({ seq: this.sequence, action, tab: this.tab?.id ?? 1, detail, status, replaced });
      if (this.log.length > 30) this.log.shift();
      if (engine) render();
    }
    visit(raw) {
      let url;
      try { url = this.normalize(raw); }
      catch (error) { this.record("VISIT", error.message, "warning"); toast(error.message); return; }
      const t = this.tab;
      const replaced = t.history.slice(t.index + 1);
      t.history = t.history.slice(0, t.index + 1);
      t.history.push(url);
      t.index = t.history.length - 1;
      this.lastReplaced = replaced;
      this.record("VISIT", replaced.length ? `Visited ${url}; replaced ${replaced.length} forward page${replaced.length === 1 ? "" : "s"}` : `Visited ${url}`, "ok", replaced);
      toast(replaced.length ? `Visited ${url} · replaced ${replaced.length} forward page${replaced.length === 1 ? "" : "s"}.` : `Visited ${url}.`);
    }
    back() {
      const t = this.tab;
      if (t.index <= 0) { this.record("BACK", `Cannot go Back in Tab #${t.id}: already at the earliest page.`, "warning"); toast("Already at the earliest page in this tab."); return; }
      const from = t.history[t.index--];
      this.record("BACK", `Back in Tab #${t.id}: ${from} → ${t.history[t.index]}`);
      toast(`Moved back to ${t.history[t.index]}.`);
    }
    forward() {
      const t = this.tab;
      if (t.index >= t.history.length - 1) { this.record("FORWARD", `Cannot go Forward in Tab #${t.id}: already at the latest page.`, "warning"); toast("There are no forward pages in this tab."); return; }
      const from = t.history[t.index++];
      this.record("FORWARD", `Forward in Tab #${t.id}: ${from} → ${t.history[t.index]}`);
      toast(`Moved forward to ${t.history[t.index]}.`);
    }
    openTab(raw = "") {
      let page = HOME;
      if (raw.trim()) { try { page = this.normalize(raw); } catch (error) { this.record("OPEN_TAB", error.message, "warning"); toast(error.message); return; } }
      const tab = { id: this.nextId++, history: [page], index: 0 };
      this.tabs.push(tab); this.active = this.tabs.length - 1;
      this.record("OPEN_TAB", `Opened Tab #${tab.id} at ${page}`);
      toast(`Opened Tab #${tab.id}.`);
    }
    switchTab(id) {
      const index = this.tabs.findIndex(t => t.id === id);
      if (index < 0) { this.record("SWITCH_TAB", `Tab #${id} does not exist.`, "warning"); return; }
      if (index === this.active) return;
      this.active = index;
      this.record("SWITCH_TAB", `Switched to Tab #${id} (${this.tab.history[this.tab.index]})`);
    }
    cycle(direction) {
      if (this.tabs.length < 2) { this.record("CYCLE_TAB", "Only one tab is open; open another tab to cycle.", "warning"); toast("Open another tab before cycling."); return; }
      this.active = (this.active + (direction === "next" ? 1 : -1) + this.tabs.length) % this.tabs.length;
      this.record("CYCLE_TAB", `Cycled ${direction} to Tab #${this.tab.id} (${this.tab.history[this.tab.index]})`);
    }
    closeTab(id) {
      if (this.tabs.length <= 1) { this.record("CLOSE_TAB", "Cannot close the last remaining tab.", "warning"); toast("Keep at least one tab open."); return; }
      const index = this.tabs.findIndex(t => t.id === id);
      if (index < 0) return;
      this.tabs.splice(index, 1);
      if (index < this.active) this.active--;
      else if (this.active >= this.tabs.length) this.active = this.tabs.length - 1;
      this.record("CLOSE_TAB", `Closed Tab #${id}; active is now Tab #${this.tab.id}`);
      toast(`Closed Tab #${id}.`);
    }
    demoRun() {
      this.reset(false, false);
      this.visit("python.org"); this.visit("docs.python.org"); this.visit("pypi.org");
      this.back(); this.back(); this.visit("github.com");
      toast("Demo complete: GitHub replaced the two old forward pages.");
    }
  }

  engine = new BrowserEngine();
  let toastTimer;
  function toast(message) {
    els.toast.textContent = message; els.toast.classList.add("show");
    clearTimeout(toastTimer); toastTimer = setTimeout(() => els.toast.classList.remove("show"), 2600);
  }
  function shortTitle(url) {
    if (url === HOME) return "New tab";
    if (url.startsWith("about:")) return url.slice(6) || "About";
    try { const u = new URL(url); const path = u.pathname === "/" ? "" : u.pathname; return `${u.hostname}${path}`; }
    catch { return url; }
  }
  function safeExternal(url) {
    try { const u = new URL(url); return ["http:", "https:"].includes(u.protocol) ? u.href : null; } catch { return null; }
  }
  function renderTabs() {
    els.tabs.replaceChildren();
    engine.tabs.forEach((tab, index) => {
      const url = tab.history[tab.index];
      const button = document.createElement("button");
      button.className = `browser-tab${index === engine.active ? " active" : ""}`;
      button.setAttribute("role", "tab"); button.setAttribute("aria-selected", String(index === engine.active));
      button.setAttribute("aria-label", `Tab ${tab.id}: ${shortTitle(url)}`);
      const icon = document.createElement("span"); icon.className = "tab-favicon"; icon.textContent = url === HOME ? "C" : shortTitle(url).slice(0, 1).toUpperCase();
      const title = document.createElement("span"); title.className = "tab-title"; title.textContent = shortTitle(url);
      const close = document.createElement("span"); close.className = "close-tab"; close.textContent = "×"; close.title = `Close tab ${tab.id}`; close.setAttribute("role", "button"); close.setAttribute("aria-label", `Close tab ${tab.id}`);
      button.append(icon, title, close);
      button.addEventListener("click", event => { if (event.target === close) engine.closeTab(tab.id); else engine.switchTab(tab.id); });
      els.tabs.append(button);
    });
  }
  function renderPage() {
    const url = engine.tab.history[engine.tab.index];
    els.input.value = url === HOME ? "" : url;
    els.back.disabled = engine.tab.index === 0;
    els.forward.disabled = engine.tab.index >= engine.tab.history.length - 1;
    if (url === HOME) {
      els.content.innerHTML = `<section class="welcome-card"><div class="hero-icon"><img src="assets/chronotab-logo.png" alt="ChronoTab logo"></div><h2>Make browser history visible.</h2><p>ChronoTab is a small interactive demo of tabs, navigation history, and the way a new page replaces forward history after you go Back.</p><div class="site-grid"><a class="site-chip" href="#" data-url="python.org"><b>01 · PYTHON</b>python.org</a><a class="site-chip" href="#" data-url="docs.python.org"><b>02 · DOCUMENTATION</b>docs.python.org</a><a class="site-chip" href="#" data-url="github.com"><b>03 · CODE</b>github.com</a><a class="site-chip" href="#" data-url="pypi.org"><b>04 · PACKAGES</b>pypi.org</a><a class="site-chip" href="#" data-url="wikipedia.org"><b>05 · KNOWLEDGE</b>wikipedia.org</a><a class="site-chip" href="#" data-url="news.ycombinator.com"><b>06 · COMMUNITY</b>Hacker News</a></div><div class="hint">Choose a sample address or type one above. Ctrl+T opens a tab.</div></section>`;
      els.content.querySelectorAll("[data-url]").forEach(a => a.addEventListener("click", event => { event.preventDefault(); engine.visit(a.dataset.url); }));
    } else {
      const external = safeExternal(url);
      let domain = "About page"; try { domain = new URL(url).hostname; } catch { /* about page */ }
      const replaced = engine.lastReplaced.length ? `<div class="preview-note"><strong>Forward history replaced.</strong> Visiting this address after going Back removed ${engine.lastReplaced.map(escapeHtml).join(", ")} from this tab’s forward path.</div>` : `<div class="preview-note">This web demo models the address and browser history. Many websites block embedded previews, so open the page separately if you want to see its live content.</div>`;
      els.content.innerHTML = `<article class="page-preview"><div class="preview-top"><i></i><i></i><i></i><span class="preview-label">SIMULATED PAGE · ${escapeHtml(domain)}</span></div><div class="preview-body"><div class="preview-domain">${escapeHtml(domain)}</div><h2>${escapeHtml(shortTitle(url))}</h2><p>You are viewing this address in ChronoTab’s history simulator. The tab’s navigation position, Back and Forward controls, and history stack are active and can be explored in the Engine Inspector.</p>${replaced}${external ? `<a class="open-external" href="${escapeHtml(external)}" target="_blank" rel="noopener noreferrer">Open live website in a new tab ↗</a>` : ""}</div></article>`;
    }
    els.activeLabel.textContent = `Tab #${engine.tab.id}`;
    els.currentAddress.textContent = url;
  }
  function escapeHtml(value) { return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;", "'":"&#39;"}[c])); }
  function renderHistory() {
    els.history.replaceChildren();
    engine.tab.history.forEach((url, index) => {
      const row = document.createElement("div");
      const type = index < engine.tab.index ? "back" : index === engine.tab.index ? "current" : "forward";
      row.className = `history-item ${type}`;
      const bullet = document.createElement("i"); bullet.className = "history-bullet";
      const label = document.createElement("span"); label.textContent = url;
      row.append(bullet, label); els.history.append(row);
    });
  }
  function renderChecks() {
    const outcomes = engine.verify();
    const passed = outcomes.filter(Boolean).length;
    els.pill.classList.toggle("fail", passed !== checks.length);
    els.pill.querySelector("span").textContent = `${passed} / ${checks.length}`;
    els.checkCount.textContent = `${passed} passed`;
    els.checkList.replaceChildren();
    checks.forEach((item, i) => {
      const li = document.createElement("li"); if (!outcomes[i]) li.className = "failed";
      const mark = document.createElement("span"); mark.className = "check-mark"; mark.textContent = outcomes[i] ? "✓" : "!";
      const label = document.createElement("span"); label.textContent = item[1];
      li.append(mark, label); els.checkList.append(li);
    });
  }
  function renderLog() {
    els.logCount.textContent = `${engine.sequence} action${engine.sequence === 1 ? "" : "s"}`;
    els.actionList.replaceChildren();
    if (!engine.log.length) { const empty = document.createElement("li"); empty.className = "empty-log"; empty.textContent = "Actions will appear here."; els.actionList.append(empty); return; }
    engine.log.slice().reverse().forEach(item => {
      const li = document.createElement("li"); li.className = `action-entry${item.status === "warning" ? " warning" : ""}`;
      const meta = document.createElement("div"); meta.className = "action-meta";
      const kind = document.createElement("span"); kind.className = "action-kind"; kind.textContent = `${String(item.seq).padStart(2, "0")} · ${item.action}`;
      const tab = document.createElement("span"); tab.textContent = `Tab #${item.tab}`; meta.append(kind, tab);
      const detail = document.createElement("div"); detail.className = "action-detail"; detail.textContent = item.detail;
      li.append(meta, detail); els.actionList.append(li);
    });
  }
  function render() { renderTabs(); renderPage(); renderHistory(); renderChecks(); renderLog(); }

  els.back.addEventListener("click", () => engine.back());
  els.forward.addEventListener("click", () => engine.forward());
  els.refresh.addEventListener("click", () => toast("The demo page is up to date."));
  els.newTab.addEventListener("click", () => engine.openTab());
  els.form.addEventListener("submit", event => { event.preventDefault(); engine.visit(els.input.value); });
  els.demo.addEventListener("click", () => engine.demoRun());
  els.reset.addEventListener("click", () => engine.reset());
  document.addEventListener("keydown", event => {
    if (event.ctrlKey && event.key.toLowerCase() === "t") { event.preventDefault(); engine.openTab(); }
    else if (event.ctrlKey && event.key.toLowerCase() === "w") { event.preventDefault(); engine.closeTab(engine.tab.id); }
    else if (event.ctrlKey && event.key === "Tab") { event.preventDefault(); engine.cycle(event.shiftKey ? "prev" : "next"); }
    else if (event.altKey && event.key === "ArrowLeft") { event.preventDefault(); engine.back(); }
    else if (event.altKey && event.key === "ArrowRight") { event.preventDefault(); engine.forward(); }
    else if (event.ctrlKey && event.key.toLowerCase() === "l") { event.preventDefault(); els.input.focus(); els.input.select(); }
  });
  render();
})();
