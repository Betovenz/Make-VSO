// Make VSO — content script ในแท็บ gemini.google.com (ISOLATED world)
// ยกมาจาก bmkstory (extension/src/content/gemini.js) — ตัดส่วนอัปโหลดไฟล์ออก
//
// ยิง StreamGenerate จาก "ในแท็บ" เอง (same-origin → cookie/at/context ครบ ไม่มี CORS)
// รูปแบบ request ถอดจาก gemi.har (2026-09-11)
// guard เป็น version-stamped ไม่ใช่ boolean: ฉีดซ้ำแล้วตัวใหม่ต้องชนะตัวเก่า (บทเรียน ref2)
(() => {
  const GUARD = "__MAKEVSO_GEMINI";
  const VERSION = 8;
  if (window[GUARD] >= VERSION) return;
  window[GUARD] = VERSION;

  const STREAM_URL = "/_/BardChatUi/data/assistant.lamda.BardFrontendService/StreamGenerate";
  const BATCH_URL = "/_/BardChatUi/data/batchexecute";
  const LIMIT_MARKERS = ["ถึงขีดจำกัดการใช้งานปัจจุบัน", "reached your limit", "usage limit", "hit your limit"];
  const active = new Map(); // jobId -> AbortController

  // ---------------------------------------------------------- page tokens (อ่านจาก inline script ไม่ต้องใช้ MAIN world)
  function pageTokens() {
    const html = [...document.scripts].map((s) => s.textContent || "").find((t) => t.includes("WIZ_global_data")) || document.documentElement.innerHTML;
    const pick = (key) => { const m = new RegExp(`"${key}":"((?:\\\\.|[^"\\\\])*)"`).exec(html); return m ? JSON.parse(`"${m[1]}"`) : ""; };
    return { at: pick("SNlM0e"), sid: pick("FdrFJe"), bl: pick("cfb2h"), hl: document.documentElement.lang || "th" };
  }

  function reqid() { return String(Math.floor(Math.random() * 900000) + 100000); }

  function signedOut() {
    return location.hostname === "accounts.google.com" || !pageTokens().at;
  }

  // ---------------------------------------------------------- status
  // ชื่อโมเดลที่หน้า Gemini เลือกอยู่ — คำขอ StreamGenerate ไม่ระบุโมเดล ใช้ตามที่แท็บตั้งไว้ จึงอ่านจากปุ่มเลือกโมเดลในหน้า
  function currentModel() {
    const pick = (el) => String(el?.innerText || el?.textContent || "").replace(/\s+/g, " ").trim();
    const isModel = (txt) => txt && txt.length <= 40 && /(\d+(\.\d+)?\s*(flash|pro|thinking|fast|lite|ultra))|^(fast|thinking|pro)\b/i.test(txt);
    const direct = document.querySelector('button[data-test-id="bard-mode-menu-button"], .gds-mode-switch-button, [data-test-id="model-selector"], bard-mode-switcher button');
    if (direct && isModel(pick(direct))) return pick(direct);
    for (const b of document.querySelectorAll("button[aria-haspopup], button[aria-expanded], button")) { const txt = pick(b); if (isModel(txt) && b.getBoundingClientRect().top < 160) return txt; }
    return "";
  }

  async function status() {
    const t = pageTokens();
    const out = { signedIn: !!t.at, hasBl: !!t.bl, limited: false, limitResetAt: null, url: location.pathname, model: currentModel() };
    if (!t.at) return out;
    try {
      const params = new URLSearchParams({ rpcids: "VxUbXb", "source-path": location.pathname, bl: t.bl, hl: t.hl, _reqid: reqid(), rt: "c" });
      if (t.sid) params.set("f.sid", t.sid);
      const res = await fetch(`${BATCH_URL}?${params}`, {
        method: "POST", credentials: "include",
        headers: { "content-type": "application/x-www-form-urlencoded;charset=UTF-8", "x-same-domain": "1" },
        body: `f.req=${encodeURIComponent(JSON.stringify([[["VxUbXb", "[]", null, "generic"]]]))}&at=${encodeURIComponent(t.at)}&`,
      });
      const text = await res.text();
      out.statusHttp = res.status;
      if (LIMIT_MARKERS.some((m) => text.includes(m))) {
        out.limited = true;
        const epoch = /\[(1[6-9]\d{8}),\s*\d+\]/.exec(text);
        if (epoch) out.limitResetAt = new Date(Number(epoch[1]) * 1000).toISOString();
      }
    } catch (error) {
      out.statusError = error.message;
    }
    return out;
  }

  // ---------------------------------------------------------- StreamGenerate (stream)
  function parseChunks(buffer) {
    // response = ")]}'\n\n<len>\n<json>\n<len>\n<json>..." — บรรทัดที่เป็น JSON array ครบบรรทัดเท่านั้น
    const lines = buffer.split("\n");
    const rest = lines.pop();
    const found = [];
    for (const line of lines) {
      if (line.startsWith('[["e",')) { found.push({ end: true, candidates: [] }); continue; } // เฟรมปิดของ batchexecute/StreamGenerate
      if (!line.startsWith("[[")) continue;
      try {
        const arr = JSON.parse(line);
        for (const item of arr) {
          if (item?.[0] !== "wrb.fr" || typeof item[2] !== "string") continue;
          const inner = JSON.parse(item[2]);
          // inner[4] = รายการ candidate (Gemini อาจส่งหลายร่าง; เฟรมสุดท้ายบางครั้งเอาข้อความสำรองสั้น ๆ ไว้ตัวแรก)
          const cands = Array.isArray(inner?.[4]) ? inner[4] : [];
          const candidates = cands.map((c) => ({ rcid: c?.[0] || "", text: typeof c?.[1]?.[0] === "string" ? c[1][0] : null })).filter((c) => c.text !== null);
          found.push({ cid: inner?.[1]?.[0] || "", rid: inner?.[1]?.[1] || "", candidates, raw: inner });
        }
      } catch { /* บรรทัดที่ไม่ใช่ JSON เต็ม */ }
    }
    return { found, rest };
  }

  // เลือก candidate ที่กำลัง stream อยู่ (rcid เดิม) ถ้าไม่มีให้เอาตัวที่ยาวสุด — กันเคสเฟรมสุดท้ายสลับข้อความสำรองมาไว้ตัวแรก
  function pickCandidate(candidates, currentRcid) {
    if (!candidates?.length) return null;
    const same = currentRcid && candidates.find((c) => c.rcid === currentRcid && c.text);
    if (same) return same;
    return candidates.reduce((best, c) => (c.text && (!best || c.text.length > best.text.length) ? c : best), null);
  }

  // Gemini เว็บย้ายโค้ดยาว ๆ ไปไว้ใน Canvas/การ์ด แล้วเหลือแค่ลิงก์ placeholder ในข้อความแชท
  // (เช่น http://googleusercontent.com/immersive_entry_chip/0 หรือ card_content/0) — โค้ดจริงอยู่ที่อื่นใน response
  // จึงไล่หาข้อความที่ยาวที่สุดที่มีโค้ด (<svg, ```, หรือ JSON) จากทุกเฟรมไว้ใช้แทน
  const PLACEHOLDER = /https?:\/\/googleusercontent\.com\/(?:card_content|immersive_entry_chip|[a-z_]+)\/\d+/g;
  const CODE_LIKE = /<svg[\s>]|```|^\s*[\[{]\s*"/;
  function collectCode(node, out, depth = 0) {
    if (depth > 40 || node == null) return;
    if (typeof node === "string") { if (node.length > 40 && CODE_LIKE.test(node)) out.push(node); return; }
    if (Array.isArray(node)) for (const x of node) collectCode(x, out, depth + 1);
  }
  function keepLongest(list, n = 8) {
    const uniq = [...new Set(list)].sort((a, b) => b.length - a.length).slice(0, n);
    list.length = 0; list.push(...uniq);
  }
  function resolveCode(text, codeStrings, prompt) {
    const hasPlaceholder = PLACEHOLDER.test(text); PLACEHOLDER.lastIndex = 0;
    if (!hasPlaceholder && CODE_LIKE.test(text)) return { text, source: "chat" };
    const promptHead = String(prompt || "").slice(0, 80);
    // ตัดตัวข้อความแชทเอง และ prompt ที่ Gemini อาจส่งสะท้อนกลับมา
    const best = codeStrings.filter((c) => c !== text && !(promptHead && c.includes(promptHead))).sort((a, b) => b.length - a.length)[0];
    if (!best) return { text, source: hasPlaceholder ? "placeholder-only" : "chat-no-code" };
    return { text: text.replace(PLACEHOLDER, "").trim() + "\n\n" + best, source: "elsewhere" };
  }

  // เลือกโมเดล: หน้า Gemini ส่งรหัสโมเดลที่ index 4 ของ header นี้ (null = โมเดลเริ่มต้นของบัญชี)
  // รูปแบบคัดลอกจากคำขอจริงของหน้าเว็บหลังเปลี่ยนเป็น Pro (HAR 2026-11-17)
  const CLIENT_UUID = (crypto.randomUUID ? crypto.randomUUID() : String(Date.now())).toUpperCase();
  function modelHeader(model, t, lang) {
    if (!/^[0-9a-f]{8,32}$/.test(model || "")) return {};
    const value = [1, null, null, null, model, null, lang || "th", null, [4, 33, 22, 5, 6, 8, 16, 19, 20, 38],
      null, null, null, null, null, null, null, CLIENT_UUID, [t.bl]];
    return { "x-goog-ext-525001261-jspb": JSON.stringify(value) };
  }

  async function generate(port, msg) {
    const { jobId, prompt, cid = "", rid = "", rcid = "", attachments = [], lang = "th", model = "" } = msg;
    const t = pageTokens();
    if (!t.at) throw Object.assign(new Error("ยังไม่ได้ล็อกอิน Gemini ในแท็บนี้ (ไม่พบ at token)"), { code: "GEMINI_SIGNED_OUT" });
    const att = attachments.length ? attachments.map((a) => [[a.fileId, 1, null, a.mime || "image/jpeg"], a.name || "file"]) : null;
    const inner = [[prompt, 0, null, att, null, null, 0], [lang], [cid, rid, rcid]];
    const params = new URLSearchParams({ bl: t.bl, hl: t.hl, _reqid: reqid(), rt: "c" });
    if (t.sid) params.set("f.sid", t.sid);
    const controller = new AbortController();
    active.set(jobId, controller);
    let res;
    try {
      res = await fetch(`${STREAM_URL}?${params}`, {
        method: "POST", credentials: "include", signal: controller.signal,
        headers: { "content-type": "application/x-www-form-urlencoded;charset=UTF-8", "x-same-domain": "1", ...modelHeader(model, t, lang) },
        body: `f.req=${encodeURIComponent(JSON.stringify([null, JSON.stringify(inner)]))}&at=${encodeURIComponent(t.at)}&`,
      });
      if (res.status === 401 || res.status === 403) throw Object.assign(new Error(`Gemini ปฏิเสธ (HTTP ${res.status}) — ล็อกอินใหม่ในแท็บ`), { code: "GEMINI_SIGNED_OUT" });
      if (!res.ok) throw new Error(`StreamGenerate HTTP ${res.status}: ${(await res.text()).slice(0, 300)}`);
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      let total = 0;
      let head = "";
      let last = null;
      let lastText = "";
      const codeStrings = [];
      const frames = []; // debug: {len, head, tail, rcid, n}
      // Gemini บางครั้งค้าง connection ไว้หลังส่งคำตอบครบ — จบเมื่อเจอเฟรมปิด หรือไม่มีข้อมูลใหม่ 20 วิหลังมีข้อความแล้ว
      let ended = false;
      for (;;) {
        // ยังไม่มีข้อความ: รอได้ 120 วิ · มีข้อความแล้ว: 20 วิ (60 วิ ถ้าบล็อกโค้ด ``` ยังไม่ปิด = คำตอบยาวยังไม่จบ) · เจอเฟรมปิด "e" แล้ว: รออีก 4 วิเผื่อมีต่อ
        const fenceOpen = (lastText.match(/```/g) || []).length % 2 === 1;
        const idleMs = ended ? 4_000 : (lastText ? (fenceOpen ? 60_000 : 20_000) : 120_000);
        const idle = new Promise((resolve) => setTimeout(() => resolve({ idle: true }), idleMs));
        const r = await Promise.race([reader.read(), idle]);
        if (r.idle) { if (lastText) { try { reader.cancel(); } catch { /* ignore */ } break; } throw Object.assign(new Error("Gemini ไม่ส่งข้อมูลใน 120 วิ"), { code: "GEMINI_TIMEOUT" }); }
        if (ended && r.done) break;
        const { done, value } = r;
        if (done) break;
        const piece = decoder.decode(value, { stream: true });
        buffer += piece; total += piece.length;
        if (head.length < 600) head += piece.slice(0, 600 - head.length);
        const { found, rest } = parseChunks(buffer);
        buffer = rest;
        for (const f of found) {
          if (f.end) { ended = true; continue; }
          collectCode(f.raw, codeStrings); keepLongest(codeStrings);
          const pick = pickCandidate(f.candidates, last?.rcid);
          if (f.cid || f.rid || pick) last = { ...(last || {}), cid: f.cid || last?.cid, rid: f.rid || last?.rid, rcid: pick?.rcid || last?.rcid };
          if (frames.length < 400) frames.push({ n: f.candidates.length, len: pick ? pick.text.length : -1, rcid: pick?.rcid || "", head: pick ? pick.text.slice(0, 24) : "", tail: pick ? pick.text.slice(-24) : "", grow: pick ? (pick.text.startsWith(lastText.slice(0, 200)) ? "prefix" : "NEW") : "" });
          if (pick && pick.text.length >= lastText.length) {
            lastText = pick.text;
            port.postMessage({ type: "progress", text: lastText, ...last });
          }
        }
        // เฟรม "e" อาจมาคั่นกลาง (Gemini เขียนร่างใหม่/คิดต่อ) → ไม่ break ทันที ปล่อยให้ loop รอต่อด้วย idle สั้น ๆ
      }
      buffer += decoder.decode();
      const tail = parseChunks(buffer + "\n");
      for (const f of tail.found) {
        if (f.end) continue;
        collectCode(f.raw, codeStrings); keepLongest(codeStrings);
        const pick = pickCandidate(f.candidates, last?.rcid);
        if (f.cid || f.rid || pick) last = { ...(last || {}), cid: f.cid || last?.cid, rid: f.rid || last?.rid, rcid: pick?.rcid || last?.rcid };
        if (pick && pick.text.length >= lastText.length) lastText = pick.text;
      }
      if (!lastText) {
        const limited = LIMIT_MARKERS.some((m) => head.includes(m));
        // Gemini ส่ง error frame เป็น [["er",null,null,null,null,<http-like code>,...]] หรือ wrb.fr ที่ไม่มี text — ถ้ามี cid ส่งมาด้วย มักเป็นห้องที่ใช้ไม่ได้แล้ว
        const er = /\["er",null,null,null,null,(\d+)/.exec(head);
        const detail = head.replace(/\s+/g, " ").slice(0, 240);
        // BardErrorInfo [<code>]: 1095 มาเมื่อส่งหลายคำขอพร้อมกัน/ถี่เกินไป (วัดจาก log 17/11) — รอแล้วลองใหม่ได้
        const bard = /BardErrorInfo",\[(\d+)\]/.exec(head);
        const code = limited ? "GEMINI_LIMITED" : bard ? `GEMINI_BARD_${bard[1]}` : (cid && total > 0 ? "GEMINI_BAD_CONVERSATION" : "GEMINI_EMPTY");
        const msg = limited ? "Gemini ชนขีดจำกัดการใช้งาน"
          : bard?.[1] === "1095" ? "Gemini เว็บปฏิเสธคำขอ (รหัส 1095: ส่งถี่หรือพร้อมกันเกินไป)"
          : `Gemini ไม่คืนข้อความ${bard ? ` (BardErrorInfo ${bard[1]})` : er ? ` (error ${er[1]})` : ""} — response ${total} ตัวอักษร${cid ? ` ห้อง ${cid}` : ""}: ${detail}`;
        throw Object.assign(new Error(msg), { code, total });
      }
      const resolved = resolveCode(lastText, codeStrings, prompt);
      return { text: resolved.text, cid: last?.cid || cid, rid: last?.rid || rid, rcid: last?.rcid || rcid,
        debug: { source: resolved.source, chatText: lastText.slice(0, 4000), codeFound: codeStrings.length, longestCode: Math.max(0, ...codeStrings.map((x) => x.length)), frames: frames.slice(-30), total, ended } };
    } finally {
      active.delete(jobId);
    }
  }

  // ---------------------------------------------------------- keepalive
  // MV3 service worker ถูกฆ่าเมื่อว่าง และ alarm อย่างเดียวปลุกไม่ทันใจ — ข้อความจาก content script ปลุก SW ได้เสมอ
  // แท็บ Gemini เปิดค้างไว้อยู่แล้ว จึงใช้เป็นตัวสะกิดให้ SW ลองต่อ Make VSO ทุก 15 วิ
  setInterval(() => { try { chrome.runtime.sendMessage({ type: "makevso.wake" }).catch(() => {}); } catch { /* extension ถูก reload — แท็บนี้ใช้ตัวเก่า */ } }, 15_000);

  // ---------------------------------------------------------- wiring
  chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
    if (msg?.type === "__makevso_ping") { sendResponse({ ok: true, version: VERSION }); return false; }
    const run = async () => {
      if (msg?.type === "gemini.status") return status();
      if (msg?.type === "gemini.abort") { active.get(msg.jobId)?.abort(); return { aborted: active.has(msg.jobId) }; }
      throw new Error(`ไม่รู้จัก ${msg?.type}`);
    };
    run().then((result) => sendResponse({ result })).catch((error) => sendResponse({ error: error?.message || String(error), code: error?.code || "" }));
    return true;
  });

  chrome.runtime.onConnect.addListener((port) => {
    if (!port.name.startsWith("gemini:")) return;
    port.onMessage.addListener((msg) => {
      if (msg?.type !== "gemini.generate") return;
      generate(port, msg)
        .then((result) => port.postMessage({ type: "result", result }))
        .catch((error) => port.postMessage({ type: "error", error: error?.name === "AbortError" ? "หยุดโดยผู้ใช้" : (error?.message || String(error)), code: error?.code || (error?.name === "AbortError" ? "ABORTED" : "") }));
    });
  });
})();
