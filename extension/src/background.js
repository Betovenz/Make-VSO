// Make VSO Gemini Connector — service worker
//
// ถามงานจาก Make VSO (127.0.0.1:8765-8779) แบบ long-poll แล้วส่ง prompt ให้ content script ในแท็บ gemini.google.com
// ที่ล็อกอินอยู่ ยิง StreamGenerate จากในแท็บเอง (ไม่ใช้ API key) แล้วส่งคำตอบกลับ
// MV3 service worker ถูกปิดเมื่อว่าง: ปลุกด้วย alarm ทุก 30 วิ + ข้อความจากแท็บ Gemini ทุก 15 วิ (gemini.js)

const VERSION = chrome.runtime.getManifest().version;
const PORTS = Array.from({ length: 15 }, (_, i) => 8765 + i);
const GEMINI_URL = "https://gemini.google.com/app";
const HEADERS = { "Content-Type": "application/json", "X-MakeVSO-Ext": "1" };
const WORKERS = 1;               // ทีละงาน: Gemini เว็บตอบ BardErrorInfo 1095 เมื่อส่งพร้อมกันหลายคำขอ
const GAP_MS = 2500;             // เว้นระยะระหว่างงาน กันส่งถี่เกินไป
const ANSWER_TIMEOUT = 300_000;  // Gemini ตอบ 1 งาน
const CONTENT_PING = "__makevso_ping";

const state = { base: null, running: 0, lastError: "", lastJobAt: null, gemini: null };

// ---------------------------------------------------------------- Make VSO server
async function fetchJson(url, opts = {}, timeoutMs = 5000) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, { ...opts, headers: HEADERS, signal: ctrl.signal });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } finally {
    clearTimeout(timer);
  }
}

async function hello(base, gemini = state.gemini) {
  return fetchJson(`${base}/api/ext/hello`, { method: "POST", body: JSON.stringify({ version: VERSION, gemini }) }, 1500);
}

let finding = null;
async function findServer() {
  if (state.base) return state.base;
  if (!finding) {
    finding = (async () => {
      for (const p of PORTS) {
        const base = `http://127.0.0.1:${p}`;
        try { const r = await hello(base); if (r?.app === "makevso") { state.base = base; return base; } } catch { /* ไม่ใช่พอร์ตนี้ */ }
      }
      return null;
    })().finally(() => { finding = null; });
  }
  return finding;
}

// ---------------------------------------------------------------- Gemini tab
function isGeminiUrl(url) {
  const value = String(url || "");
  return !value.includes("accounts.google.com") && value.startsWith("https://gemini.google.com/");
}

async function findTab() {
  const tabs = await chrome.tabs.query({ url: "https://gemini.google.com/*" });
  const hits = tabs.filter((t) => Number.isInteger(t.id) && isGeminiUrl(t.url));
  hits.sort((l, r) => Number(r.lastAccessed || 0) - Number(l.lastAccessed || 0));
  return hits[0] || null;
}

function waitForTabComplete(tabId, timeoutMs = 30_000) {
  return new Promise((resolve, reject) => {
    const deadline = setTimeout(() => { chrome.tabs.onUpdated.removeListener(listener); reject(new Error("แท็บ Gemini โหลดไม่เสร็จใน 30 วิ")); }, timeoutMs);
    function listener(id, info) {
      if (id === tabId && info.status === "complete") { clearTimeout(deadline); chrome.tabs.onUpdated.removeListener(listener); resolve(); }
    }
    chrome.tabs.onUpdated.addListener(listener);
    chrome.tabs.get(tabId).then((t) => { if (t.status === "complete") { clearTimeout(deadline); chrome.tabs.onUpdated.removeListener(listener); resolve(); } }).catch(() => {});
  });
}

// แท็บที่ถูก memory saver ทิ้งไว้: URL ถูกแต่หน้าตาย ต้องรีโหลด
async function reviveIfDead(tabId) {
  let tab;
  try { tab = await chrome.tabs.get(tabId); } catch { return; }
  let dead = tab.discarded === true || tab.frozen === true;
  if (!dead) {
    try {
      const [probe] = await chrome.scripting.executeScript({ target: { tabId }, func: () => document.readyState });
      dead = probe?.result !== "interactive" && probe?.result !== "complete";
    } catch { dead = true; }
  }
  if (!dead) return;
  await chrome.tabs.reload(tabId, { bypassCache: true }).catch(() => {});
  await waitForTabComplete(tabId, 45_000);
}

let creating = null;
async function ensureTab() {
  const existing = await findTab();
  if (existing) { await reviveIfDead(existing.id); return existing; }
  if (!creating) {
    creating = (async () => {
      const tab = await chrome.tabs.create({ url: GEMINI_URL, active: false });
      await waitForTabComplete(tab.id);
      await new Promise((r) => setTimeout(r, 1500));
      return tab;
    })().finally(() => { creating = null; });
  }
  return creating;
}

// ส่งข้อความให้ content script; แท็บที่เปิดค้างก่อนติดตั้ง extension จะยังไม่มีสคริปต์ → ฉีดให้แล้วลองใหม่
async function ensureContentScript(tabId) {
  try {
    await new Promise((resolve, reject) => chrome.tabs.sendMessage(tabId, { type: CONTENT_PING }, (r) => (chrome.runtime.lastError || !r?.ok ? reject(new Error("no content script")) : resolve())));
  } catch {
    await chrome.scripting.executeScript({ target: { tabId }, files: ["src/gemini.js"] });
    await new Promise((r) => setTimeout(r, 300));
  }
}

async function sendToTab(tabId, message, timeoutMs = 20_000) {
  await ensureContentScript(tabId);
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("แท็บ Gemini ไม่ตอบ")), timeoutMs);
    chrome.tabs.sendMessage(tabId, message, (response) => {
      clearTimeout(timer);
      if (chrome.runtime.lastError) { reject(new Error(chrome.runtime.lastError.message)); return; }
      if (response?.error) { const e = new Error(response.error); e.code = response.code; reject(e); return; }
      resolve(response?.result);
    });
  });
}

async function geminiStatus() {
  const tab = await findTab();
  if (!tab) return { tabReady: false, signedIn: false, limited: false, reason: "ยังไม่มีแท็บ gemini.google.com (จะเปิดให้เองเมื่อมีงาน)" };
  try {
    const info = await sendToTab(tab.id, { type: "gemini.status" });
    return { tabReady: true, ...info };
  } catch (e) {
    return { tabReady: false, signedIn: false, limited: false, reason: e.message };
  }
}

async function geminiGenerate(job) {
  const tab = await ensureTab();
  await ensureContentScript(tab.id);
  return new Promise((resolve, reject) => {
    const port = chrome.tabs.connect(tab.id, { name: `gemini:${job.id}` });
    const timer = setTimeout(() => { try { port.disconnect(); } catch { /* ignore */ } reject(new Error(`Gemini ไม่ตอบใน ${ANSWER_TIMEOUT / 1000} วิ`)); }, ANSWER_TIMEOUT);
    port.onMessage.addListener((m) => {
      if (m.type === "result") { clearTimeout(timer); resolve(m.result); }
      else if (m.type === "error") { clearTimeout(timer); const e = new Error(m.error); e.code = m.code; reject(e); }
    });
    port.onDisconnect.addListener(() => { clearTimeout(timer); reject(new Error(chrome.runtime.lastError?.message || "แท็บ Gemini ปิดก่อนตอบเสร็จ")); });
    port.postMessage({ type: "gemini.generate", jobId: job.id, prompt: job.prompt, cid: job.cid || "", rid: job.rid || "", rcid: job.rcid || "", model: job.model || "", lang: "th" });
  });
}

// ---------------------------------------------------------------- job loop
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function runJob(base, job) {
  state.lastJobAt = new Date().toISOString();
  let body;
  try {
    const r = await geminiGenerate(job);
    body = { id: job.id, text: r.text, cid: r.cid, rid: r.rid, rcid: r.rcid, debug: r.debug };
  } catch (e) {
    body = { id: job.id, error: e.message || String(e), code: e.code || "" };
  }
  await fetchJson(`${base}/api/ext/result`, { method: "POST", body: JSON.stringify(body) }, 10_000);
}

async function worker() {
  state.running += 1;
  try {
    for (;;) {
      const base = await findServer();
      if (!base) { state.lastError = "ไม่พบ Make VSO ที่ 127.0.0.1:8765-8779"; await sleep(5000); continue; }
      try {
        const job = await fetchJson(`${base}/api/ext/poll?wait=20`, {}, 30_000);
        state.lastError = "";
        if (job?.id) { await runJob(base, job); await sleep(GAP_MS); }
        else if (job?.enabled === false) await sleep(10_000); // ปิด Extension ไว้ในหน้าตั้งค่า: ถามห่าง ๆ
      } catch (e) {
        state.base = null; // Make VSO ปิด/ย้ายพอร์ต → หาใหม่
        state.lastError = e.message;
        await sleep(3000);
      }
    }
  } finally {
    state.running -= 1;
  }
}

function ensureWorkers() {
  while (state.running < WORKERS) worker();
}

async function report() {
  ensureWorkers();
  const base = await findServer();
  if (!base) return;
  state.gemini = await geminiStatus();
  try { await hello(base); } catch { state.base = null; }
}

// ---------------------------------------------------------------- wake-ups
chrome.alarms.create("makevso-keepalive", { periodInMinutes: 0.5 });
chrome.alarms.onAlarm.addListener((a) => { if (a.name === "makevso-keepalive") report(); });
chrome.runtime.onStartup.addListener(() => report());
chrome.runtime.onInstalled.addListener(() => report());
chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg?.type === "makevso.wake") { ensureWorkers(); return false; }
  if (msg?.type === "makevso.popup") {
    (async () => {
      await report().catch(() => {});
      sendResponse({ version: VERSION, base: state.base, lastError: state.lastError, gemini: state.gemini, lastJobAt: state.lastJobAt });
    })();
    return true;
  }
  return false;
});
report();
