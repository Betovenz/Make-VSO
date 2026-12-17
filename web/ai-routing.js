// Settings → "ให้ API ทำหน้าที่อะไรบ้าง": which Gemini jobs the API keeps, and the Gemini-web extension switch.
// Saved to .env as AI_API_TASKS (subtitle,script,draw | none) and EXTENSION_ENABLED (1/0) through /api/settings.
(() => {
  const panel = document.getElementById('ai-routing-panel');
  if (!panel) return;

  const TASKS = ['subtitle', 'script', 'draw'];
  const PRESETS = { all: ['subtitle', 'script', 'draw'], voice_sub: ['subtitle'] };
  const boxes = [...panel.querySelectorAll('[data-air-task]')];
  const radios = [...panel.querySelectorAll('input[name="air-preset"]')];
  const extSwitch = document.getElementById('air-extension');
  const statusEl = document.getElementById('air-status');
  const saveEl = document.getElementById('air-save-status');
  const taskList = panel.querySelector('.air-tasks');
  const modelSel = document.getElementById('air-model');
  const modelId = document.getElementById('air-model-id');
  const modelBox = panel.querySelector('.air-model');
  const KNOWN_MODELS = { pro: 'e6fa609c3fa255c0' };
  const MODEL_NAMES = { e6fa609c3fa255c0: 'Pro' };
  const modelValue = () => (modelSel.value === 'custom' ? modelId.value.trim().toLowerCase() : modelSel.value);
  function renderModel(raw) {
    raw = String(raw || '').trim().toLowerCase();
    const known = Object.keys(KNOWN_MODELS).find((k) => k === raw || KNOWN_MODELS[k] === raw);
    modelSel.value = !raw ? '' : known || 'custom';
    modelId.value = modelSel.value === 'custom' ? raw : '';
    modelId.hidden = modelSel.value !== 'custom';
  }
  let statusTimer = null;

  const selected = () => boxes.filter((b) => b.checked).map((b) => b.dataset.airTask);
  const parseTasks = (raw) => {
    raw = String(raw || '').trim().toLowerCase();
    if (!raw) return [...TASKS];
    return raw.split(/[\s,]+/).filter((t) => TASKS.includes(t));
  };
  const presetOf = (tasks) => {
    const key = [...tasks].sort().join(',');
    for (const [name, list] of Object.entries(PRESETS)) if ([...list].sort().join(',') === key) return name;
    return 'custom';
  };

  function render(tasks, extensionOn) {
    boxes.forEach((b) => { b.checked = tasks.includes(b.dataset.airTask); });
    const preset = presetOf(tasks);
    radios.forEach((r) => { r.checked = r.value === preset; });
    extSwitch.checked = extensionOn;
    taskList.classList.toggle('is-disabled', !extensionOn);
    modelBox.classList.toggle('is-disabled', !extensionOn);
  }

  async function save() {
    const tasks = selected();
    saveEl.textContent = 'กำลังบันทึก…';
    try {
      const res = await fetch('/api/settings', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ AI_API_TASKS: tasks.length ? tasks.join(',') : 'none', EXTENSION_ENABLED: extSwitch.checked ? '1' : '0', GEMINI_WEB_MODEL: modelValue() }),
      });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      saveEl.textContent = 'บันทึกแล้ว';
      refreshStatus();
    } catch (e) {
      saveEl.textContent = 'บันทึกไม่สำเร็จ: ' + e.message;
    }
  }

  function describe(s) {
    const viaExt = TASKS.filter((t) => !s.api_tasks.includes(t));
    const names = { subtitle: 'ซับ', script: 'เขียนเรื่อง', draw: 'วาดตัวละคร' };
    if (!s.enabled) return ['', 'Extension ปิดอยู่ — ทุกงานใช้ API'];
    if (!viaExt.length) return ['', 'Extension เปิดอยู่ แต่ทุกงานเลือกให้ API ทำ จึงยังไม่มีงานส่งไป Gemini เว็บ'];
    const list = viaExt.map((t) => names[t]).join(', ');
    if (!s.online) return ['is-bad', `ยังไม่พบ Extension — งาน ${list} จะใช้ API แทน (ถ้ามี API key) · ติดตั้งตามวิธีด้านล่างแล้วเปิด Chrome ไว้`];
    const g = s.gemini || {};
    if (g.limited) return ['is-warn', `Extension เชื่อมต่อแล้ว แต่ Gemini เว็บชนขีดจำกัดการใช้งาน${g.limitResetAt ? ' (รีเซ็ต ' + new Date(g.limitResetAt).toLocaleString('th-TH') + ')' : ''}`];
    if (g.tabReady && !g.signedIn) return ['is-warn', 'Extension เชื่อมต่อแล้ว แต่ยังไม่ได้ล็อกอิน gemini.google.com ใน Chrome'];
    const busy = s.running || s.queued ? ` · กำลังทำ ${s.running} งาน รอคิว ${s.queued}` : '';
    const model = ` · โมเดล: ${s.model ? (MODEL_NAMES[s.model] || s.model) : 'ค่าเริ่มต้นของบัญชี'}`;
    return ['is-ok', `Extension เชื่อมต่อแล้ว (v${s.version || '?'}) — งาน ${list} ใช้ Gemini เว็บ${model}${busy}`];
  }

  async function refreshStatus() {
    clearTimeout(statusTimer);
    try {
      const s = await (await fetch('/api/ext/status')).json();
      const [cls, text] = describe(s);
      statusEl.className = 'air-status' + (cls ? ' ' + cls : '');
      statusEl.textContent = text;
    } catch {
      statusEl.className = 'air-status is-bad';
      statusEl.textContent = 'อ่านสถานะ Extension ไม่ได้';
    }
    if (!panel.closest('.view')?.classList.contains('hidden')) statusTimer = setTimeout(refreshStatus, 5000);
  }

  radios.forEach((r) => r.addEventListener('change', () => {
    if (!r.checked || r.value === 'custom') return;
    const enableExt = extSwitch.checked || r.value === 'voice_sub';
    render(PRESETS[r.value], enableExt);
    save();
  }));
  boxes.forEach((b) => b.addEventListener('change', () => { render(selected(), extSwitch.checked); save(); }));
  extSwitch.addEventListener('change', () => { taskList.classList.toggle('is-disabled', !extSwitch.checked); modelBox.classList.toggle('is-disabled', !extSwitch.checked); save(); });
  modelSel.addEventListener('change', () => {
    modelId.hidden = modelSel.value !== 'custom';
    if (modelSel.value === 'custom') { modelId.focus(); return; }
    save();
  });
  modelId.addEventListener('change', () => {
    if (/^[0-9a-f]{8,32}$/.test(modelId.value.trim().toLowerCase())) save();
    else saveEl.textContent = 'รหัสโมเดลต้องเป็นตัวเลขฐาน 16 (0-9, a-f) 8-32 ตัว';
  });

  // re-check status whenever the Settings view becomes visible
  const view = panel.closest('.view');
  if (view) new MutationObserver(() => { if (!view.classList.contains('hidden')) refreshStatus(); }).observe(view, { attributes: true, attributeFilter: ['class'] });

  fetch('/api/settings').then((r) => r.json()).then((d) => {
    render(parseTasks(d.AI_API_TASKS), ['1', 'true', 'yes', 'on'].includes(String(d.EXTENSION_ENABLED || '').toLowerCase()));
    renderModel(d.GEMINI_WEB_MODEL);
  }).catch(() => render([...TASKS], false)).finally(refreshStatus);
})();
