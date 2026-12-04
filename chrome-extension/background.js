const MAX_ENTRIES = 1000;
const MAX_TAB_STEPS = 200;
const ADDRESS_BAR_TRANSITIONS = new Set([
  "typed",
  "generated",
  "keyword",
  "keyword_generated"
]);
const tabQueues = new Map();

chrome.runtime.onInstalled.addListener(async () => {
  const state = await chrome.storage.local.get(["enabled", "entries"]);
  const initial = {};
  if (typeof state.enabled !== "boolean") initial.enabled = true;
  if (!Array.isArray(state.entries)) initial.entries = [];
  if (Object.keys(initial).length) await chrome.storage.local.set(initial);
});

function enqueueByTab(tabId, task) {
  const previous = tabQueues.get(tabId) || Promise.resolve();
  const current = previous.catch(() => {}).then(task).catch((error) => {
    console.error("ChronoTab navigation tracking error:", error);
  });
  tabQueues.set(tabId, current);
  current.finally(() => {
    if (tabQueues.get(tabId) === current) tabQueues.delete(tabId);
  });
}

async function saveEntry(entry) {
  const { enabled = true, entries = [] } = await chrome.storage.local.get(["enabled", "entries"]);
  if (!enabled) return;
  const next = [entry, ...(Array.isArray(entries) ? entries : [])].slice(0, MAX_ENTRIES);
  await chrome.storage.local.set({ entries: next });
}

async function processNavigation(event) {
  if (event.frameId !== 0 || !/^https?:\/\//i.test(event.url)) return;

  const key = String(event.tabId);
  const { tabTraces = {} } = await chrome.storage.session.get("tabTraces");
  const trace = tabTraces[key] || { urls: [], index: -1 };
  const qualifiers = event.transitionQualifiers || [];
  const isHistoryMove = qualifiers.includes("forward_back");

  if (isHistoryMove) {
    const previousMatch = trace.index > 0 && trace.urls[trace.index - 1] === event.url;
    const nextMatch = trace.index >= 0 && trace.index < trace.urls.length - 1 && trace.urls[trace.index + 1] === event.url;
    let direction = "unknown";

    if (previousMatch && !nextMatch) {
      direction = "previous";
      trace.index -= 1;
    } else if (nextMatch && !previousMatch) {
      direction = "next";
      trace.index += 1;
    } else if (!trace.urls.length) {
      trace.urls = [event.url];
      trace.index = 0;
    }

    await saveEntry({
      id: crypto.randomUUID(),
      kind: "movement",
      direction,
      url: event.url,
      transition: event.transitionType,
      time: new Date().toISOString()
    });
  } else {
    const wasRedirect = qualifiers.includes("client_redirect") || qualifiers.includes("server_redirect");
    const isReload = event.transitionType === "reload";

    if (wasRedirect && trace.index >= 0) {
      trace.urls[trace.index] = event.url;
    } else if (!isReload && trace.urls[trace.index] !== event.url) {
      trace.urls = trace.urls.slice(0, trace.index + 1);
      trace.urls.push(event.url);
      if (trace.urls.length > MAX_TAB_STEPS) trace.urls.shift();
      trace.index = trace.urls.length - 1;
    } else if (trace.index < 0) {
      trace.urls = [event.url];
      trace.index = 0;
    }

    const fromAddressBar = ADDRESS_BAR_TRANSITIONS.has(event.transitionType) || qualifiers.includes("from_address_bar");
    if (fromAddressBar) {
      await saveEntry({
        id: crypto.randomUUID(),
        kind: "address_bar",
        direction: null,
        url: event.url,
        transition: event.transitionType,
        time: new Date().toISOString()
      });
    }
  }

  tabTraces[key] = trace;
  await chrome.storage.session.set({ tabTraces });
}

chrome.webNavigation.onCommitted.addListener((event) => {
  enqueueByTab(event.tabId, () => processNavigation(event));
});
