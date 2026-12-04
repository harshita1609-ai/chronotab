const MAX_ENTRIES = 1000;
const ADDRESS_BAR_TRANSITIONS = new Set([
  "typed",
  "generated",
  "keyword",
  "keyword_generated"
]);

chrome.runtime.onInstalled.addListener(async () => {
  const state = await chrome.storage.local.get(["enabled", "entries"]);
  const initial = {};
  if (typeof state.enabled !== "boolean") initial.enabled = true;
  if (!Array.isArray(state.entries)) initial.entries = [];
  if (Object.keys(initial).length) await chrome.storage.local.set(initial);
});

chrome.webNavigation.onCommitted.addListener(async (event) => {
  if (event.frameId !== 0) return;
  const fromAddressBar = ADDRESS_BAR_TRANSITIONS.has(event.transitionType) ||
    event.transitionQualifiers?.includes("from_address_bar");
  if (!fromAddressBar) return;
  if (!/^https?:\/\//i.test(event.url)) return;

  const { enabled = true, entries = [] } = await chrome.storage.local.get(["enabled", "entries"]);
  if (!enabled) return;

  const next = [{
    id: crypto.randomUUID(),
    url: event.url,
    transition: event.transitionType,
    time: new Date().toISOString()
  }, ...entries].slice(0, MAX_ENTRIES);
  await chrome.storage.local.set({ entries: next });
});
