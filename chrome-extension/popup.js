const $ = (id) => document.getElementById(id);
const state = $("state");
const stateText = state.querySelector("span");
const toggle = $("toggle");
const filter = $("filter");
const entriesList = $("entries");
const count = $("count");
const clear = $("clear");
let savedEntries = [];
let recording = true;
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

function render() {
  state.classList.toggle("paused", !recording);
  stateText.textContent = recording ? "Recording" : "Paused";
  toggle.textContent = recording ? "Pause recording" : "Resume recording";
  const query = filter.value.trim().toLowerCase();
  const visible = savedEntries.filter((entry) => formatAddress(entry.url).toLowerCase().includes(query));
  count.textContent = `${savedEntries.length} saved · ${visible.length} shown`;
  clear.disabled = savedEntries.length === 0;
  entriesList.replaceChildren();
  if (!visible.length) {
    const empty = document.createElement("li");
    empty.className = "empty";
    empty.textContent = savedEntries.length ? "No saved addresses match this filter." : "Nothing logged yet. Type a website or search in Chrome’s address bar and press Enter.";
    entriesList.append(empty);
    return;
  }
  visible.forEach((entry) => {
    const item = document.createElement("li");
    item.className = "entry";
    const link = document.createElement("a");
    link.href = entry.url;
    link.target = "_blank";
    link.rel = "noreferrer";
    link.textContent = formatAddress(entry.url);
    link.title = entry.url;
    const meta = document.createElement("div");
    meta.className = "entry-meta";
    const type = document.createElement("span");
    type.textContent = entry.transition.replaceAll("_", " ");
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
