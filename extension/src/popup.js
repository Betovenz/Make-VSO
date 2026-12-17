const $ = (id) => document.getElementById(id);
const set = (id, text, ok) => { const el = $(id); el.textContent = text; el.className = ok === undefined ? "" : (ok ? "ok" : "bad"); };

chrome.runtime.sendMessage({ type: "makevso.popup" }, (r) => {
  if (chrome.runtime.lastError || !r) { set("app", "ไม่ตอบ", false); return; }
  set("app", r.base ? `เชื่อมต่อ (${r.base.replace("http://", "")})` : "ไม่พบ", !!r.base);
  const g = r.gemini || {};
  set("tab", g.tabReady ? "พร้อม" : "ยังไม่เปิด", !!g.tabReady);
  set("login", g.limited ? "ชนขีดจำกัด" : (g.signedIn ? "ล็อกอินแล้ว" : "ยังไม่ล็อกอิน"), !!g.signedIn && !g.limited);
  set("model", g.model || "—");
  $("note").textContent = r.lastError || g.reason || (r.lastJobAt ? `งานล่าสุด ${new Date(r.lastJobAt).toLocaleTimeString("th-TH")}` : "");
});
