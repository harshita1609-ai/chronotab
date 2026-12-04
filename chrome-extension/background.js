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

function siteName(url) {
  try { return new URL(url).hostname.replace(/^www\./i, "") || "Website"; }
  catch { return "Website"; }
}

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
  const trace = tabTraces[key] || { pages: [], index: -1 };
  const qualifiers = event.transitionQualifiers || [];
  const isHistoryMove = qualifiers.includes("forward_back");
  const page = { url: event.url, title: siteName(event.url) };

  if (isHistoryMove) {
    const fromPage = trace.pages[trace.index] || null;
    const previousMatch = trace.index > 0 && trace.pages[trace.index - 1]?.url === event.url;
    const nextMatch = trace.index >= 0 && trace.index < trace.pages.length - 1 && trace.pages[trace.index + 1]?.url === event.url;
    let direction = "unknown";

    if (previousMatch && !nextMatch) {
      direction = "previous";
      trace.index -= 1;
    } else if (nextMatch && !previousMatch) {
      direction = "next";
      trace.index += 1;
    } else {
      trace.pages = [page];
      trace.index = 0;
    }

    const landingPage = trace.pages[trace.index] || page;
    await saveEntry({
      id: crypto.randomUUID(),
      kind: "movement",
      direction,
      fromTitle: fromPage?.title || "Page before tracking",
      toTitle: landingPage.title || page.title,
      title: landingPage.title || page.title,
      url: event.url,
      fromUrl: fromPage?.url || "",
      transition: event.transitionType,
      tabId: event.tabId,
      time: new Date().toISOString()
    });
  } else {
    const wasRedirect = qualifiers.includes("client_redirect") || qualifiers.includes("server_redirect");
    const isReload = event.transitionType === "reload";

    if (wasRedirect && trace.index >= 0) {
      trace.pages[trace.index] = page;
    } else if (!isReload && trace.pages[trace.index]?.url !== event.url) {
      trace.pages = trace.pages.slice(0, trace.index + 1);
      trace.pages.push(page);
      if (trace.pages.length > MAX_TAB_STEPS) trace.pages.shift();
      trace.index = trace.pages.length - 1;
    } else if (trace.index < 0) {
      trace.pages = [page];
      trace.index = 0;
    }

    const fromAddressBar = ADDRESS_BAR_TRANSITIONS.has(event.transitionType) || qualifiers.includes("from_address_bar");
    if (fromAddressBar) {
      await saveEntry({
        id: crypto.randomUUID(),
        kind: "address_bar",
        direction: null,
        title: page.title,
        url: event.url,
        transition: event.transitionType,
        tabId: event.tabId,
        time: new Date().toISOString()
      });
    }
  }

  tabTraces[key] = trace;
  await chrome.storage.session.set({ tabTraces });
}

async function updatePageName(event) {
  if (event.frameId !== 0 || !/^https?:\/\//i.test(event.url)) return;
  let tab;
  try { tab = await chrome.tabs.get(event.tabId); }
  catch { return; }
  const title = typeof tab.title === "string" ? tab.title.trim() : "";
  if (!title || tab.url !== event.url) return;

  const key = String(event.tabId);
  const { tabTraces = {} } = await chrome.storage.session.get("tabTraces");
  const trace = tabTraces[key];
  if (trace?.pages[trace.index]?.url === event.url) {
    trace.pages[trace.index].title = title;
    await chrome.storage.session.set({ tabTraces });
  }

  const { entries = [] } = await chrome.storage.local.get("entries");
  const recentEntry = entries.find((entry) =>
    entry.tabId === event.tabId && entry.url === event.url &&
    Date.now() - Date.parse(entry.time) < 120000
  );
  if (recentEntry) {
    recentEntry.title = title;
    if (recentEntry.kind === "movement") recentEntry.toTitle = title;
    await chrome.storage.local.set({ entries });
  }
}

chrome.webNavigation.onCommitted.addListener((event) => {
  enqueueByTab(event.tabId, () => processNavigation(event));
});

chrome.webNavigation.onCompleted.addListener((event) => {
  enqueueByTab(event.tabId, () => updatePageName(event));
});
