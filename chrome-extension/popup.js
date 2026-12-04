const $ = (id) => document.getElementById(id);
const state = $("state");
const stateText = state.querySelector("span");
const toggle = $("toggle");
const filter = $("filter");
const entriesList = $("entries");
const count = $("count");
const clear = $("clear");
const filterButtons = [...document.querySelectorAll(".filter-button")];
let savedEntries = [];
let recording = true;
let activeFilter = "all";
let confirmClearTimer;

function formatAddress(url) {
  try {
    const parsed = new URL(url);
    const path = parsed.pathname === "/" ? "" : parsed.pathname;
    return `${parsed.hostname}${path}${parsed.search}${parsed.hash}`;
  } catch {
    return url;
  }
}

function formatTime(value) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "Unknown time" : date.toLocaleString([], { dateStyle: "medium", timeStyle: "short" });
}

function getKind(entry) {
  if (entry.kind) return entry.kind;
  return "address_bar";
}

function getLabel(entry) {
  if (getKind(entry) === "movement") {
    if (entry.direction === "previous") return "← Previous";
    if (entry.direction === "next") return "Next →";
    return "Back/Forward · direction unknown";
  }
  return entry.transition === "generated" || entry.transition === "keyword_generated" ? "Address bar · search" : "Address bar · typed";
}

function matchesMovementFilter(entry) {
  if (activeFilter === "all") return true;
  return getKind(entry) === "movement" && entry.direction === activeFilter;
}

function render() {
  state.classList.toggle("paused", !recording);
  stateText.textContent = recording ? "Recording" : "Paused";
  toggle.textContent = recording ? "Pause recording" : "Resume recording";
  filterButtons.forEach((button) => {
    const selected = button.dataset.filter === activeFilter;
    button.classList.toggle("active", selected);
    button.setAttribute("aria-pressed", String(selected));
  });

  const query = filter.value.trim().toLowerCase();
  const visible = savedEntries.filter((entry) => {
    const addressMatch = formatAddress(entry.url).toLowerCase().includes(query);
    return addressMatch && matchesMovementFilter(entry);
  });
  count.textContent = `${savedEntries.length} saved · ${visible.length} shown`;
  clear.disabled = savedEntries.length === 0;
  entriesList.replaceChildren();
  if (!visible.length) {
    const empty = document.createElement("li");
    empty.className = "empty";
    if (savedEntries.length) empty.textContent = "No activity matches this filter.";
    else empty.textContent = "Nothing logged yet. Type a website or search in Chrome’s address bar, then try Back or Forward.";
    entriesList.append(empty);
    return;
  }

  visible.forEach((entry) => {
    const item = document.createElement("li");
    const kind = getKind(entry);
    item.className = `entry${kind === "movement" ? ` movement ${entry.direction || "unknown"}` : ""}`;
    const link = document.createElement("a");
    link.href = entry.url;
    link.target = "_blank";
    link.rel = "noreferrer";
    link.textContent = formatAddress(entry.url);
    link.title = entry.url;
    const meta = document.createElement("div");
    meta.className = "entry-meta";
    const type = document.createElement("span");
    type.textContent = getLabel(entry);
    const time = document.createElement("span");
    time.textContent = formatTime(entry.time);
    meta.append(type, time);
    item.append(link, meta);
    entriesList.append(item);
  });
}

async function load() {
  const data = await chrome.storage.local.get({ enabled: true, entries: [] });
  recording = data.enabled;
  savedEntries = Array.isArray(data.entries) ? data.entries : [];
  render();
}

toggle.addEventListener("click", async () => {
  recording = !recording;
  await chrome.storage.local.set({ enabled: recording });
  render();
});

filter.addEventListener("input", render);
filterButtons.forEach((button) => {
  button.addEventListener("click", () => {
    activeFilter = button.dataset.filter;
    render();
  });
});

clear.addEventListener("click", async () => {
  if (!savedEntries.length) return;
  if (clear.dataset.confirm !== "yes") {
    clear.dataset.confirm = "yes";
    clear.textContent = "Confirm clear";
    clearTimeout(confirmClearTimer);
    confirmClearTimer = setTimeout(() => { clear.dataset.confirm = ""; clear.textContent = "Clear log"; }, 4000);
    return;
  }
  clear.dataset.confirm = "";
  clear.textContent = "Clear log";
  clearTimeout(confirmClearTimer);
  savedEntries = [];
  await chrome.storage.local.set({ entries: [] });
  render();
});

$("export").addEventListener("click", () => {
  if (!savedEntries.length) return;
  const file = new Blob([JSON.stringify(savedEntries, null, 2)], { type: "application/json" });
  const downloadUrl = URL.createObjectURL(file);
  const link = document.createElement("a");
  link.href = downloadUrl;
  link.download = "chronotab-typed-history.json";
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);
});

chrome.storage.onChanged.addListener((changes, area) => {
  if (area !== "local") return;
  if (changes.enabled) recording = changes.enabled.newValue;
  if (changes.entries) savedEntries = changes.entries.newValue || [];
  render();
});

load();
