/* Make VSO — Vector Animation Studio (view-animate)
 * Pipeline: story -> character SVG code -> per-scene voice + subtitles -> per-scene motion JSON -> preview.
 * Characters are sanitized SVG built on a fixed skeleton (see anim_studio.py SKELETON_SPEC);
 * this file animates their parts with a small procedural pose engine.
 */
(() => {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const $ = s => document.querySelector(s);
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const toast = m => (typeof window.showToast === 'function' ? window.showToast(m) : console.log(m));
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = k => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
  const num = (v, d) => (Number.isFinite(+v) ? +v : d);
  const fmt = t => { t = Math.max(0, t || 0); return `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`; };
  const uid = () => Math.random().toString(16).slice(2, 10);
  const LAST_KEY = 'makevso_anim_last_project';

  // ------------------------------------------------------------------ state
  const blankProject = () => ({
    id: '', title: '', outline: '', logline: '', mood: 'สนุก ชวนติดตาม', duration: 60, aspect: '9:16',
    art: '', voice: 'th-TH-PremwadeeNeural', tone: 'storyteller', characters: [], locations: [], scenes: [], hook: '', hookOn: true, sfx: true, music: 'auto', template: '', narrative: 'story', sourceWork: ''
  });
  let P = blankProject();
  const rt = { buffers: new Map(), envelopes: new Map(), charCache: new Map(), active: -1, busy: false, cancel: false, inited: false };

  // ------------------------------------------------------------------ API
  async function api(url, data) {
    let r;
    try {
      r = await fetch(url, data === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
    } catch { throw Error('ติดต่อเซิร์ฟเวอร์ไม่ได้ ตรวจสอบว่าเปิดโปรแกรมอยู่'); }
    let j; try { j = await r.json(); } catch { throw Error(`เซิร์ฟเวอร์ตอบกลับไม่ถูกต้อง (${r.status})`); }
    if (/^\/api\/anim\/(story|character|beats|background|caption)/.test(url)) setTimeout(refreshStatus, 50);
    if (!r.ok || j.error) throw Error(j.error || `HTTP ${r.status}`);
    return j;
  }

  // ------------------------------------------------------------------ SVG sanitizing + character instancing
  const ALLOWED = new Set(['svg', 'g', 'path', 'circle', 'ellipse', 'rect', 'line', 'polyline', 'polygon', 'defs', 'lineargradient', 'radialgradient', 'stop', 'clippath', 'mask', 'title', 'pattern']);
  function sanitizeSvg(str) {
    if (!str) return null;
    const doc = new DOMParser().parseFromString(String(str), 'image/svg+xml');
    const root = doc.documentElement;
    if (!root || root.nodeName.toLowerCase() !== 'svg' || doc.getElementsByTagName('parsererror').length) return null;
    for (const el of [root, ...root.querySelectorAll('*')]) {
      if (!ALLOWED.has(el.nodeName.toLowerCase())) { el.remove(); continue; }
      for (const a of [...el.attributes]) {
        const n = a.name.toLowerCase(), v = a.value;
        if (n.startsWith('on') || /javascript:|expression\(|@import/i.test(v) ||
            ((n === 'href' || n === 'xlink:href') && !v.startsWith('#')) ||
            /url\(\s*['"]?(?!#)/i.test(v)) el.removeAttribute(a.name);
      }
    }
    return root;
  }

  // skeleton v1 (first AI characters) and v2 (data-skel="2": bigger head, shoulders at the costume edges)
  const PIVOTS_V1 = { leg_l: [96, 196], leg_r: [104, 196], arm_l: [96, 124], arm_r: [104, 124], head: [100, 104], upper: [100, 198], eyes: [100, 55], mouth_open: [100, 82], brows: [100, 46] };
  const PIVOTS_V2 = { ...PIVOTS_V1, arm_l: [82, 122], arm_r: [118, 122], eyes: [100, 60], mouth_open: [100, 84], brows: [100, 50] };
  // quadruped (data-skel="q"): back legs = leg_l/leg_r, front legs = arm_l/arm_r, head at the front right
  const PIVOTS_Q = { leg_l: [62, 228], leg_r: [76, 230], arm_l: [128, 226], arm_r: [142, 226], head: [135, 195], upper: [95, 230], eyes: [150, 154], mouth_open: [150, 178], brows: [150, 140] };
  const PARTS = ['leg_l', 'leg_r', 'body', 'arm_l', 'arm_r', 'head', 'eyes', 'brows', 'mouth_closed', 'mouth_open'];

  // Arm geometry per skeleton version: shoulder S, elbow E, hand H (character units).
  const SKEL = {
    1: { l: { S: [96, 124], E: [83, 157], H: [70, 190] }, r: { S: [104, 124], E: [117, 157], H: [130, 190] } },
    2: { l: { S: [82, 122], E: [74, 154], H: [66, 186] }, r: { S: [118, 122], E: [126, 154], H: [134, 186] } },
    3: { l: { S: [128, 226], E: [127, 258], H: [126, 291] }, r: { S: [142, 226], E: [143, 258], H: [144, 291] } }
  };
  const skelOf = root => ({ 2: 2, q: 3 }[root.getAttribute('data-skel')] || 1);
  let measureSvg = null;
  function measureHost() {
    if (!measureSvg) {
      measureSvg = document.createElementNS(NS, 'svg');
      measureSvg.setAttribute('width', '10'); measureSvg.setAttribute('height', '10');
      measureSvg.style.cssText = 'position:absolute;left:-9999px;top:0;visibility:hidden;pointer-events:none';
      document.body.appendChild(measureSvg);
    }
    return measureSvg;
  }
  const near = (x1, y1, x2, y2, d) => Math.hypot(x1 - x2, y1 - y2) <= d;
  /** Tag the arm parts once per character: the stick limb and hand circle get redrawn by the engine so the arm can
   *  bend at the elbow; sleeves stay on the upper arm; anything else in the arm group is a prop that follows the hand. */
  function rigTemplate(root) {
    const v = skelOf(root);
    const host = measureHost();
    host.appendChild(root);
    try {
      for (const side of v === 3 ? [] : ['l', 'r']) {  // quadruped legs swing whole, no elbow rig
        const arm = [...root.children].find(e => e.getAttribute('id') === `arm_${side}`);
        if (!arm) continue;
        const sk = SKEL[v][side];
        let kids = [...arm.children];
        if (kids.length === 1 && kids[0].nodeName.toLowerCase() === 'g') kids = [...kids[0].children];
        let limb = false;
        for (const el of kids) {
          const tag = el.nodeName.toLowerCase();
          if (tag === 'line' && !limb) {
            const x1 = +el.getAttribute('x1'), y1 = +el.getAttribute('y1'), x2 = +el.getAttribute('x2'), y2 = +el.getAttribute('y2');
            if ((near(x1, y1, sk.S[0], sk.S[1], 12) && near(x2, y2, sk.H[0], sk.H[1], 18)) || (near(x2, y2, sk.S[0], sk.S[1], 12) && near(x1, y1, sk.H[0], sk.H[1], 18))) {
              el.setAttribute('data-rig', 'limb'); limb = true; continue;
            }
          }
          if (tag === 'circle' || tag === 'ellipse') {
            const cx = +el.getAttribute('cx'), cy = +el.getAttribute('cy'), r = +(el.getAttribute('r') || el.getAttribute('rx') || 0);
            if (near(cx, cy, sk.H[0], sk.H[1], 10) && r <= 9) { el.setAttribute('data-rig', 'hand'); continue; }
          }
          let bb = null;
          try { bb = el.getBBox(); } catch {}
          const sleeve = bb && bb.height > 0 && bb.y >= sk.S[1] - 18 && bb.y + bb.height <= sk.E[1] + 22 && bb.height < 80;
          // small cuffs / gloves sitting on the forearm follow the forearm; anything bigger is an object the AI put in the hand
          const cx = bb ? bb.x + bb.width / 2 : 0, cy = bb ? bb.y + bb.height / 2 : 0;
          const fx = sk.H[0] - sk.E[0], fy = sk.H[1] - sk.E[1], k = clamp(((cx - sk.E[0]) * fx + (cy - sk.E[1]) * fy) / (fx * fx + fy * fy), 0, 1);
          const cuff = bb && !sleeve && Math.max(bb.width, bb.height) < 40 && Math.hypot(cx - (sk.E[0] + fx * k), cy - (sk.E[1] + fy * k)) < 14;
          el.setAttribute('data-rig', sleeve ? 'sleeve' : cuff ? 'cuff' : 'prop');
        }
        arm.setAttribute('data-rig-limb', limb ? '1' : '0');
      }
    } finally { host.removeChild(root); }
    root.setAttribute('data-rigged', String(v));
    return root;
  }

  function charTemplate(c) {
    const key = c.id + '|' + (c.svg || '').length + '|' + (c.svg || '').slice(-40);
    const hit = rt.charCache.get(c.id);
    if (hit && hit.key === key) return hit.root;
    const root = rigTemplate(sanitizeSvg(c.svg) || sanitizeSvg(fallbackCharSvg(c)));
    rt.charCache.set(c.id, { key, root });
    return root;
  }

  const mkEl = (tag, attrs = {}) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); return e; };
  function rigArm(armG, sk) {
    const handG = mkEl('g', { transform: `translate(${sk.H[0]},${sk.H[1]})` });
    const held = mkEl('g'), mark = mkEl('circle', { cx: 0, cy: 0, r: 0 });
    if (!armG) return { elbow: null, hand: handG, held, mark, E: sk.E };
    const elbowable = armG.getAttribute('data-rig-limb') === '1';
    const tagged = [...armG.querySelectorAll('[data-rig]')];
    // characters are always drawn empty-handed: held objects come from the story beats, so props baked into the SVG are dropped
    for (const p of tagged.filter(e => e.getAttribute('data-rig') === 'prop')) p.remove();
    if (!elbowable) { handG.append(held, mark); armG.appendChild(handG); return { elbow: null, hand: handG, held, mark, E: sk.E }; }
    const limb = tagged.find(e => e.getAttribute('data-rig') === 'limb');
    const handC = tagged.find(e => e.getAttribute('data-rig') === 'hand');
    const stroke = limb.getAttribute('stroke') || '#222', sw = limb.getAttribute('stroke-width') || '5.5';
    limb.remove();
    const back = `translate(${-sk.H[0]},${-sk.H[1]})`;
    const cuffs = tagged.filter(e => e.getAttribute('data-rig') === 'cuff');
    const hcWrap = mkEl('g', { transform: back });
    hcWrap.appendChild(handC || mkEl('circle', { cx: sk.H[0], cy: sk.H[1], r: 4.5, fill: '#fff', stroke: '#222', 'stroke-width': 2.5 }));
    const line = (a, b) => mkEl('line', { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke, 'stroke-width': sw, 'stroke-linecap': 'round' });
    handG.append(held, hcWrap, mark);
    const elbowG = mkEl('g');
    elbowG.append(line(sk.E, sk.H), ...cuffs, handG);
    const upperLine = line(sk.S, sk.E);
    armG.insertBefore(elbowG, armG.firstChild);
    armG.insertBefore(upperLine, elbowG);
    return { elbow: elbowG, hand: handG, held, mark, E: sk.E };
  }

  /** Clone a character template into a live <g> with prefixed ids, a part map and rigged arms. */
  function instantiate(c, prefix) {
    const tpl = charTemplate(c);
    const outer = mkEl('g'), upper = mkEl('g');
    const parts = {};
    const clone = tpl.cloneNode(true);
    for (const el of clone.querySelectorAll('[id]')) { const old = el.getAttribute('id'); if (PARTS.includes(old) && !parts[old]) parts[old] = el; }
    prefixIds(clone, prefix);
    for (const k of [...clone.childNodes]) {
      const id = k.getAttribute && k.getAttribute('id');
      const base = id ? id.slice(prefix.length + 1) : '';
      if (['leg_l', 'leg_r'].includes(base) || (k.nodeName && k.nodeName.toLowerCase() === 'defs')) outer.appendChild(k);
      else upper.appendChild(k);
    }
    outer.appendChild(upper);
    parts.upper = upper;
    const v = +tpl.getAttribute('data-rigged') || 1;
    const arms = { l: rigArm(parts.arm_l, SKEL[v].l), r: rigArm(parts.arm_r, SKEL[v].r) };
    // held items are drawn in front of head and body, positioned from the arm transform every frame
    const front = mkEl('g');
    upper.appendChild(front);
    for (const side of ['l', 'r']) { arms[side].held.remove(); front.appendChild(arms[side].held); arms[side].sk = SKEL[v][side]; }
    const mark = (parent, x, y) => { const m = mkEl('circle', { cx: x, cy: y, r: 0 }); (parent || upper).appendChild(m); return m; };
    const marks = v === 3 ? { hand: arms.r.mark, handL: arms.l.mark, top: mark(parts.head, 150, 112), mouth: mark(parts.head, 150, 178) }
      : { hand: arms.r.mark, handL: arms.l.mark, top: mark(parts.head, 100, v === 2 ? -48 : 4), mouth: mark(parts.head, 100, v === 2 ? 84 : 82) };
    return { g: outer, parts, marks, arms, v, pv: v === 3 ? PIVOTS_Q : v === 2 ? PIVOTS_V2 : PIVOTS_V1 };
  }

  function fallbackCharSvg(c) {
    const col = ['#d6322b', '#2e6fbf', '#2f9e5b', '#7a4fb3', '#d9822b'][Math.abs(hash(c.id)) % 5];
    return `<svg xmlns="${NS}" viewBox="0 -40 200 340" data-skel="2"><defs><clipPath id="hc"><circle cx="100" cy="58" r="48"/></clipPath></defs>
<g id="leg_l"><line x1="96" y1="196" x2="88" y2="286" stroke="#222" stroke-width="6" stroke-linecap="round"/><path d="M76 296 Q76 284 90 284 L94 284 Q96 290 96 296 Z" fill="#3a3a3a" stroke="#222" stroke-width="2.5"/></g>
<g id="leg_r"><line x1="104" y1="196" x2="112" y2="286" stroke="#222" stroke-width="6" stroke-linecap="round"/><path d="M124 296 Q124 284 110 284 L106 284 Q104 290 104 296 Z" fill="#3a3a3a" stroke="#222" stroke-width="2.5"/></g>
<g id="body"><path d="M80 114 Q100 106 120 114 L130 212 Q100 220 70 212 Z" fill="${col}" stroke="#222" stroke-width="3" stroke-linejoin="round"/><path d="M120 114 L130 212 Q120 216 111 217 L114 118 Z" fill="#000" opacity=".12"/><rect x="72" y="176" width="56" height="9" rx="2" fill="#5a3a22" stroke="#222" stroke-width="2"/></g>
<g id="arm_l"><line x1="82" y1="122" x2="66" y2="186" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><polygon points="74,118 90,123 83,152 68,148" fill="${col}" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/><circle cx="66" cy="187" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/></g>
<g id="arm_r"><line x1="118" y1="122" x2="134" y2="186" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><polygon points="126,118 110,123 117,152 132,148" fill="${col}" stroke="#222" stroke-width="2.5" stroke-linejoin="round"/><circle cx="134" cy="187" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/></g>
<g id="head"><circle cx="100" cy="58" r="48" fill="#fff"/><g clip-path="url(#hc)"><circle cx="100" cy="58" r="48" fill="#e2e2e2"/><circle cx="109" cy="50" r="47" fill="#fff"/></g><circle cx="100" cy="58" r="48" fill="none" stroke="#222" stroke-width="4"/>
<g id="brows"><path d="M76 47 L95 52" stroke="#222" stroke-width="5.5" stroke-linecap="round"/><path d="M105 52 L124 47" stroke="#222" stroke-width="5.5" stroke-linecap="round"/></g>
<g id="eyes"><ellipse cx="87" cy="60" rx="3.6" ry="4.6" fill="#222"/><ellipse cx="113" cy="60" rx="3.6" ry="4.6" fill="#222"/></g>
<g id="mouth_closed"><path d="M92 85 Q100 81 108 85" fill="none" stroke="#222" stroke-width="3.2" stroke-linecap="round"/></g>
<g id="mouth_open"><path d="M91 82 Q100 78 109 82 Q108 93 100 93 Q92 93 91 82 Z" fill="#5a1d1d" stroke="#222" stroke-width="2.5"/></g></g></svg>`;
  }
  function hash(s) { let h = 0; for (const ch of String(s)) h = (h * 31 + ch.charCodeAt(0)) | 0; return h; }

  // ------------------------------------------------------------------ pose engine
  // Arms are described as raise (a*, degrees outward/up from hanging) and elbow bend (e*, + = forearm further
  // out/up, - = folded in towards the body/face). They are converted to SVG rotations in applyPose.
  const BASE = () => ({ x: 0, y: 0, lean: 0, upper: 0, head: 0, headY: 0, aL: 8, aR: 8, eL: 10, eR: 10, leg_l: 0, leg_r: 0, mouth: 0, brow: 0 });
  function poseFor(action, t, k = 1) {
    const p = BASE(); const s = Math.sin, PI2 = Math.PI * 2;
    p.y = s(t * 2.2) * 1.5; p.aL += s(t * 1.7) * 3; p.aR += s(t * 1.7 + 1) * 3; p.head = s(t * 0.9) * 2;
    switch (action) {
      case 'walk': { const w = s(t * PI2 * 1.9); p.leg_l = 26 * k * w; p.leg_r = -26 * k * w; p.aL = 12 - 22 * k * w; p.aR = 12 + 22 * k * w; p.eL = p.eR = 22; p.y = -Math.abs(Math.cos(t * PI2 * 1.9)) * 7 * k; p.lean = 3; break; }
      case 'run': { const w = s(t * PI2 * 3.1); p.leg_l = 46 * k * w; p.leg_r = -46 * k * w; p.aL = 25 - 45 * k * w; p.aR = 25 + 45 * k * w; p.eL = p.eR = 80; p.y = -Math.abs(Math.cos(t * PI2 * 3.1)) * 16 * k; p.lean = 11 * k; break; }
      case 'talk': p.aR = 25 + (12 + 10 * s(t * 3.1)) * k; p.eR = 55 + 25 * s(t * 3.1 + 0.6) * k; p.aL = 10 + 6 * Math.max(0, s(t * 2.3 + 2)) * k; p.eL = 14; p.head = s(t * 4.2) * 4 * k; p.headY = Math.abs(s(t * 4.2)) * 2; break;
      case 'wave': p.aR = 120; p.eR = 30 + 32 * s(t * 9); p.head = 5; p.brow = -2; break;
      case 'point': p.aR = 88 + 3 * s(t * 3); p.eR = 0; p.head = 4; p.lean = 2; break;
      case 'jump': { const ph = (t % 0.95) / 0.95, h = Math.sin(Math.PI * ph); p.y = -h * 95 * k; p.leg_l = 18 * h; p.leg_r = -18 * h; p.aL = p.aR = 30 + 90 * h; p.eL = p.eR = 25; break; }
      case 'nod': p.headY = Math.abs(s(t * 7)) * 6 * k; p.head = s(t * 7) * 3; break;
      case 'shake_head': p.head = s(t * 11) * 11 * k; break;
      case 'think': p.aR = 111; p.eR = 53 + 4 * s(t * 3); p.aL = 18; p.eL = -95; p.head = 8 + 2 * s(t * 1.5); p.brow = -3; break;
      case 'surprised': { const e = Math.min(1, t / 0.25); p.aL = p.aR = 8 + 105 * e * k; p.eL = p.eR = 40 * e; p.y = -Math.sin(Math.min(1, t / 0.4) * Math.PI) * 30 * k; p.mouth = 0.9; p.brow = -7; break; }
      case 'celebrate': p.aL = 150 + 15 * s(t * 8); p.aR = 150 + 15 * s(t * 8 + 1); p.eL = p.eR = 12; p.y = -Math.abs(s(t * 6)) * 26 * k; p.mouth = 0.6; p.brow = -4; break;
      case 'dance': { const w = s(t * 6); p.upper = w * 9 * k; p.aL = 90 + 50 * w; p.aR = 90 - 50 * w; p.eL = p.eR = 45; p.leg_l = 14 * w; p.leg_r = 14 * w; p.y = -Math.abs(Math.cos(t * 6)) * 14 * k; p.head = -w * 6; break; }
      case 'sad': p.headY = 7; p.head = -9; p.aL = p.aR = 3; p.eL = p.eR = 0; p.upper = 4 + s(t) * 1.5; p.brow = 2; break;
      case 'angry': p.aL = p.aR = 38 + s(t * 22) * 3; p.eL = p.eR = -100; p.x = s(t * 31) * 2.5 * k; p.brow = 4; p.lean = 4; break;
      case 'laugh': p.y = -Math.abs(s(t * 13)) * 6 * k; p.head = -7 + s(t * 13) * 3; p.upper = -4; p.aL = p.aR = 34 + 6 * Math.abs(s(t * 13)); p.eL = p.eR = -28; p.mouth = 0.4 + 0.5 * Math.abs(s(t * 13)); break;
      case 'sit': p.leg_l = -78; p.leg_r = -86; p.y = 74; p.aL = p.aR = 22; p.eL = p.eR = -40; break;
      case 'bow': { const b = Math.sin(Math.min(1, (t % 2.2) / 1.1) * Math.PI); p.upper = 38 * b * k; p.aL = p.aR = 4; p.eL = p.eR = 0; break; }
      case 'work': { // hammering: lift slowly, strike fast
        const ph = (t * 1.5) % 1, up = ph < 0.7 ? ease(ph / 0.7) : 1 - ease((ph - 0.7) / 0.3);
        p.aR = 40 + 110 * up; p.eR = -15 - 15 * up; p.aL = 25; p.eL = -35; p.upper = 6 * (1 - up); p.head = -4; break;
      }
      case 'give': case 'receive': p.aR = 72; p.eR = -12; p.lean = 3; break;
      case 'throw': { const e = clamp(t / 0.22, 0, 1), f = clamp((t - 0.22) / 0.18, 0, 1); p.aR = 150 - 95 * f; p.eR = 60 * e - 60 * f; p.lean = -4 + 10 * f; break; }
      case 'pick_up': { const b = Math.sin(clamp(t / 0.6, 0, 1) * Math.PI); p.upper = 34 * b; p.aR = 6; p.eR = 0; p.leg_l = 8 * b; p.leg_r = -8 * b; break; }
      case 'eat': p.aR = 138 + 4 * s(t * 10); p.eR = 100; p.mouth = 0.3 + 0.5 * Math.abs(s(t * 9)); break;
      default: break;
    }
    return p;
  }
  function mixPose(a, b, k) { const o = {}; for (const key in a) o[key] = typeof a[key] === 'number' ? lerp(a[key], b[key], k) : b[key]; return o; }

  function findAction(track, t) {
    const acts = (track.actions || []).filter(a => a && a.action).slice().sort((a, b) => num(a.start, 0) - num(b.start, 0));
    if (!acts.length) return { cur: { action: 'idle', start: 0, end: 1e9 }, prev: null };
    let idx = 0;
    for (let i = 0; i < acts.length; i++) if (num(acts[i].start, 0) <= t) idx = i;
    return { cur: acts[idx], prev: idx > 0 ? acts[idx - 1] : null };
  }
  function trackPose(track, t) {
    const { cur, prev } = findAction(track, t);
    const lt = t - num(cur.start, 0);
    let p = poseFor(cur.action, Math.max(0, lt), num(cur.intensity, 1));
    if (prev && lt < 0.25) p = mixPose(poseFor(prev.action, t - num(prev.start, 0), num(prev.intensity, 1)), p, ease(clamp(lt / 0.25, 0, 1)));
    p.action = cur.action; p.expression = cur.expression || 'neutral';
    p.emote = cur.emote && cur.emote !== 'none' ? cur.emote : ''; p.actStart = num(cur.start, 0);
    return p;
  }
  function trackPlacement(track, t, defSize) {
    const kfs = (track.keyframes || []).filter(k => k && Number.isFinite(+k.x)).slice().sort((a, b) => num(a.t, 0) - num(b.t, 0));
    if (!kfs.length) return { x: 0.5, y: FLOOR, size: defSize, facing: 'right' };
    let a = kfs[0], b = kfs[0];
    for (let i = 0; i < kfs.length; i++) { if (num(kfs[i].t, 0) <= t) { a = kfs[i]; b = kfs[i + 1] || kfs[i]; } }
    if (t < num(kfs[0].t, 0)) { a = b = kfs[0]; }
    const span = num(b.t, 0) - num(a.t, 0);
    const lin = span > 0 ? clamp((t - num(a.t, 0)) / span, 0, 1) : 0;
    const k = track.linear ? lin : ease(lin);
    const x = lerp(num(a.x, 0.5), num(b.x, num(a.x, 0.5)), k);
    const y = lerp(num(a.y, FLOOR), num(b.y, num(a.y, FLOOR)), k);
    const size = lerp(num(a.size, defSize), num(b.size, num(a.size, defSize)), k);
    let facing = a.facing;
    if (!facing) { const dx = num(b.x, 0.5) - num(a.x, 0.5); facing = Math.abs(dx) > 0.01 ? (dx > 0 ? 'right' : 'left') : (x > 0.5 ? 'left' : 'right'); }
    return { x, y, size, facing };
  }

  // How each item sits in the hand: grip point in item units and style
  //  fist  = axis perpendicular to the forearm (tools, blades swing with the arm)
  //  staff = stays upright (spear, torch)            carry = stays upright, sits on the palm
  const GRIP = {
    hammer: [0, 24, 'fist'], axe: [0, 26, 'fist'], sword: [0, 38, 'fist'], sword_broken: [0, 38, 'fist'], net: [0, 60, 'fist'],
    stick: [-16, 12, 'fist'], shovel: [0, -26, 'staff'], spear: [0, 12, 'staff'], torch: [0, 26, 'staff'], bow_arrow: [-6, 0, 'staff']
  };
  const gripOf = type => GRIP[type] || [0, -12, 'carry'];

  const EXPR = { neutral: [0, 0], happy: [-2, 0], sad: [2, -1], angry: [4, 1.4], surprised: [-7, 0], worried: [1, -1] };
  function applyPose(inst, pose, place, W, H, mouthAmt, t, blinkSeed) {
    const P_ = inst.parts, PIVOTS = inst.pv;
    const scale = (place.size * H) / 280;
    const flip = place.facing === 'left' ? -1 : 1;
    const X = place.x * W + pose.x * scale, Y = place.y * H + (inst.v === 3 ? clamp(pose.y, -120, 6) * (pose.action === 'sit' ? 0 : 1) : pose.y) * scale;
    inst.g.setAttribute('transform', `translate(${X.toFixed(1)},${Y.toFixed(1)}) scale(${(scale * flip).toFixed(4)},${scale.toFixed(4)}) rotate(${pose.lean.toFixed(2)} 100 296) translate(-100,-296)`);
    const rot = (el, a, pv, extra = '') => { if (el) el.setAttribute('transform', `${extra}rotate(${a.toFixed(2)} ${pv[0]} ${pv[1]})`); };
    if (inst.v === 3) { applyQuad(inst, pose, rot); return applyFace(inst, pose, mouthAmt, t, blinkSeed); }
    rot(P_.upper, pose.upper, PIVOTS.upper);
    rot(P_.leg_l, pose.leg_l, PIVOTS.leg_l);
    rot(P_.leg_r, pose.leg_r, PIVOTS.leg_r);
    const raw = { l: { arm: pose.aL, elb: pose.eL }, r: { arm: -pose.aR, elb: -pose.eR } };
    rot(P_.arm_l, raw.l.arm, PIVOTS.arm_l);
    rot(P_.arm_r, raw.r.arm, PIVOTS.arm_r);
    for (const side of ['l', 'r']) {
      const arm = inst.arms[side], sk = arm.sk;
      if (arm.elbow) arm.elbow.setAttribute('transform', `rotate(${raw[side].elb.toFixed(2)} ${arm.E[0]} ${arm.E[1]})`);
      if (!arm.held.firstChild) continue;
      const elb = arm.elbow ? raw[side].elb : 0;
      const cum = pose.lean + pose.upper + raw[side].arm + elb;
      const hand = new DOMMatrix().translate(sk.S[0], sk.S[1]).rotate(raw[side].arm).translate(-sk.S[0], -sk.S[1])
        .translate(sk.E[0], sk.E[1]).rotate(elb).translate(-sk.E[0], -sk.E[1]).translate(sk.H[0], sk.H[1]);
      for (const it of arm.held.children) {
        const [gx, gy, style] = gripOf(it.getAttribute('data-item'));
        const ang = style === 'fist' ? (side === 'r' ? 90 : -90) : -(pose.lean + pose.upper) - (cum - pose.lean - pose.upper);
        const m = hand.rotate(ang).translate(-gx, -gy);
        it.setAttribute('transform', `matrix(${m.a.toFixed(4)},${m.b.toFixed(4)},${m.c.toFixed(4)},${m.d.toFixed(4)},${m.e.toFixed(2)},${m.f.toFixed(2)})`);
      }
    }
    rot(P_.head, pose.head, PIVOTS.head, `translate(0,${pose.headY.toFixed(2)}) `);
    applyFace(inst, pose, mouthAmt, t, blinkSeed);
  }
  /** Four-legged animal: diagonal gait from the walk/run leg swing, front paw lifts for arm gestures, body stays level. */
  function applyQuad(inst, pose, rot) {
    const P_ = inst.parts, PV = inst.pv;
    const swing = clamp(pose.leg_l, -40, 40) * 0.8;
    const lift = side => -clamp(((side === 'r' ? pose.aR : pose.aL) - 25) * 0.45, 0, 55);  // raise a front paw forward
    const sit = pose.action === 'sit';
    rot(P_.upper, clamp(pose.upper, -12, 12) * 0.5 + (sit ? -6 : 0), PV.upper);
    rot(P_.leg_l, sit ? 0 : swing, PV.leg_l);
    rot(P_.leg_r, sit ? 0 : -swing, PV.leg_r);
    rot(P_.arm_l, sit ? 0 : -swing + lift('l') * 0.4, PV.arm_l);
    rot(P_.arm_r, sit ? 0 : swing + lift('r'), PV.arm_r);
    for (const side of ['l', 'r']) {  // held items sit at the front paw
      const arm = inst.arms[side];
      if (!arm.held.firstChild) continue;
      for (const it of arm.held.children) it.setAttribute('transform', `translate(${arm.sk.H[0]},${arm.sk.H[1] - 10}) scale(.7)`);
    }
    rot(P_.head, pose.head * 0.8 + (pose.action === 'sad' ? 10 : 0), PV.head, `translate(0,${(pose.headY * 0.6).toFixed(2)}) `);
  }
  function applyFace(inst, pose, mouthAmt, t, blinkSeed) {
    const P_ = inst.parts, PIVOTS = inst.pv;
    const ex = EXPR[pose.expression] || EXPR.neutral;
    if (P_.brows) P_.brows.setAttribute('transform', `translate(0,${(pose.brow + ex[0]).toFixed(2)})`);
    if (P_.eyes) {
      const cyc = (t + blinkSeed) % 3.4;
      const blink = cyc < 0.13 ? 0.12 : (pose.expression === 'surprised' || pose.action === 'surprised' ? 1.25 : 1);
      P_.eyes.setAttribute('transform', `translate(0,${PIVOTS.eyes[1]}) scale(1,${blink}) translate(0,${-PIVOTS.eyes[1]})`);
    }
    const m = Math.max(mouthAmt, pose.mouth);
    if (P_.mouth_open) {
      const show = m > 0.1;
      P_.mouth_open.style.display = show ? '' : 'none';
      if (show) P_.mouth_open.setAttribute('transform', `translate(0,${PIVOTS.mouth_open[1]}) scale(1,${(0.35 + m * 0.85).toFixed(2)}) translate(0,${-PIVOTS.mouth_open[1]})`);
      if (P_.mouth_closed) P_.mouth_closed.style.display = show ? 'none' : '';
    }
  }

  // ------------------------------------------------------------------ backgrounds
  const okColor = (c, d) => (/^#[0-9a-f]{3,8}$/i.test(c || '') || /^[a-z]{3,20}$/i.test(c || '') ? c : d);
  function propSvg(p, W, H) {
    const x = clamp(num(p.x, 0.5), -0.2, 1.2) * W, y = clamp(num(p.y, 0.8), 0, 1.1) * H;
    const s = clamp(num(p.scale, 1), 0.2, 4) * Math.min(W, H) / 1080;
    const c = okColor(p.color, null);
    const st = 'stroke="#2b2b2b" stroke-width="5" stroke-linejoin="round"';
    const body = {
      sun: `<circle cx="0" cy="-90" r="90" fill="${c || '#ffd34d'}"/><circle cx="0" cy="-90" r="130" fill="${c || '#ffd34d'}" opacity=".25"/>`,
      moon: `<circle cx="0" cy="-80" r="75" fill="${c || '#f4f1d0'}"/><circle cx="30" cy="-100" r="62" fill="#000" opacity=".18"/>`,
      cloud: `<g fill="${c || '#ffffff'}" opacity=".95"><ellipse cx="0" cy="-50" rx="110" ry="50"/><circle cx="-50" cy="-70" r="55"/><circle cx="35" cy="-85" r="65"/></g>`,
      stars: [...Array(14)].map((_, i) => `<circle cx="${(i * 137) % 900 - 450}" cy="${-((i * 89) % 600)}" r="${3 + (i % 3) * 2}" fill="#fff" opacity="${0.5 + (i % 4) / 8}"/>`).join(''),
      tree: `<rect x="-20" y="-230" width="40" height="230" fill="#7a4b2a" ${st}/><circle cx="0" cy="-300" r="130" fill="${c || '#3f9a4a'}" ${st}/><circle cx="-80" cy="-240" r="80" fill="${c || '#46a853'}" ${st}/><circle cx="85" cy="-245" r="85" fill="${c || '#46a853'}" ${st}/>`,
      pine: `<rect x="-16" y="-90" width="32" height="90" fill="#6b4226" ${st}/><polygon points="0,-460 -130,-200 130,-200" fill="${c || '#2f7a46'}" ${st}/><polygon points="0,-330 -160,-80 160,-80" fill="${c || '#2f7a46'}" ${st}/>`,
      bush: `<g fill="${c || '#4caf50'}" ${st}><circle cx="-60" cy="-50" r="60"/><circle cx="20" cy="-70" r="75"/><circle cx="90" cy="-45" r="55"/></g>`,
      flower: `<line x1="0" y1="0" x2="0" y2="-90" stroke="#3c8d40" stroke-width="8"/><g fill="${c || '#ff6fa3'}">${[0, 72, 144, 216, 288].map(a => `<circle cx="${Math.cos(a * Math.PI / 180) * 22}" cy="${-110 + Math.sin(a * Math.PI / 180) * 22}" r="17"/>`).join('')}</g><circle cx="0" cy="-110" r="13" fill="#ffd34d"/>`,
      house: `<rect x="-170" y="-260" width="340" height="260" fill="${c || '#f2d0a4'}" ${st}/><polygon points="-200,-255 0,-420 200,-255" fill="#b5523b" ${st}/><rect x="-40" y="-150" width="80" height="150" fill="#7a4b2a" ${st}/><rect x="-140" y="-200" width="70" height="60" fill="#9fd3f0" ${st}/><rect x="70" y="-200" width="70" height="60" fill="#9fd3f0" ${st}/>`,
      castle: `<g fill="${c || '#c9c3b6'}" ${st}><rect x="-260" y="-420" width="520" height="420"/><rect x="-320" y="-560" width="130" height="560"/><rect x="190" y="-560" width="130" height="560"/>${[-320, -275, -230, 190, 235, 280].map(v => `<rect x="${v}" y="-600" width="40" height="45"/>`).join('')}</g><path d="M-70 0 V-170 A70 70 0 0 1 70 -170 V0 Z" fill="#5b3a22" ${st}/><polygon points="-255,-560 -255,-660 -175,-630" fill="#c0392b"/><polygon points="255,-560 255,-660 335,-630" fill="#c0392b"/>`,
      building: `<rect x="-140" y="-620" width="280" height="620" fill="${c || '#8a9bb0'}" ${st}/>${[...Array(12)].map((_, i) => `<rect x="${-105 + (i % 3) * 80}" y="${-580 + Math.floor(i / 3) * 140}" width="50" height="80" fill="#ffe9a8" opacity=".85"/>`).join('')}`,
      mountain: `<polygon points="-520,0 -60,-640 400,0" fill="${c || '#7b8fa6'}" ${st}/><polygon points="-160,-500 -60,-640 40,-500 -20,-470 -80,-510" fill="#fff"/><polygon points="80,0 360,-420 640,0" fill="${c || '#90a3b8'}" ${st}/>`,
      hill: `<ellipse cx="0" cy="0" rx="560" ry="200" fill="${c || '#79c46a'}"/>`,
      rock: `<path d="M-90 0 L-70 -70 L-10 -105 L60 -80 L95 0 Z" fill="${c || '#9a9a94'}" ${st}/>`,
      table: `<rect x="-170" y="-150" width="340" height="28" rx="6" fill="${c || '#a0673a'}" ${st}/><rect x="-150" y="-122" width="22" height="122" fill="#7a4b2a" ${st}/><rect x="128" y="-122" width="22" height="122" fill="#7a4b2a" ${st}/>`,
      chair: `<rect x="-55" y="-250" width="18" height="250" fill="${c || '#8b5a2b'}" ${st}/><rect x="-55" y="-110" width="110" height="20" fill="${c || '#8b5a2b'}" ${st}/><rect x="37" y="-90" width="18" height="90" fill="${c || '#8b5a2b'}" ${st}/>`,
      lamp: `<rect x="-8" y="-380" width="16" height="380" fill="#333"/><polygon points="-60,-370 60,-370 35,-440 -35,-440" fill="${c || '#ffd88a'}" ${st}/><circle cx="0" cy="-360" r="90" fill="#ffe7a0" opacity=".25"/>`,
      barrel: `<rect x="-70" y="-180" width="140" height="180" rx="40" fill="${c || '#a0673a'}" ${st}/><line x1="-70" y1="-130" x2="70" y2="-130" stroke="#3a2a1a" stroke-width="8"/><line x1="-70" y1="-50" x2="70" y2="-50" stroke="#3a2a1a" stroke-width="8"/>`,
      crate: `<rect x="-90" y="-180" width="180" height="180" fill="${c || '#c08a4a'}" ${st}/><path d="M-90 -180 L90 0 M90 -180 L-90 0" stroke="#7a4b2a" stroke-width="10"/>`,
      sign: `<rect x="-8" y="-240" width="16" height="240" fill="#7a4b2a"/><rect x="-120" y="-300" width="240" height="100" rx="10" fill="${c || '#e8c48a'}" ${st}/>`,
      boat: `<path d="M-260 -90 L260 -90 L190 0 L-190 0 Z" fill="${c || '#8b5a2b'}" ${st}/><line x1="0" y1="-90" x2="0" y2="-470" stroke="#5b3a22" stroke-width="14"/><polygon points="10,-450 10,-130 210,-150" fill="#f4efe1" ${st}/>`,
      flag: `<line x1="0" y1="0" x2="0" y2="-420" stroke="#555" stroke-width="10"/><path d="M5 -415 Q80 -440 150 -410 T290 -405 V-300 Q220 -330 150 -300 T5 -305 Z" fill="${c || '#c0392b'}" ${st}/>`,
      fence: [...Array(7)].map((_, i) => `<rect x="${-300 + i * 100}" y="-160" width="40" height="160" fill="${c || '#e6d3b0'}" ${st}/>`).join('') + `<rect x="-320" y="-120" width="700" height="22" fill="${c || '#e6d3b0'}" ${st}/>`,
      door: `<rect x="-90" y="-320" width="180" height="320" rx="12" fill="${c || '#7a4b2a'}" ${st}/><circle cx="55" cy="-160" r="10" fill="#e6c35c"/>`,
      window: `<rect x="-120" y="-260" width="240" height="200" fill="${c || '#a8daf5'}" ${st}/><path d="M0 -260 V-60 M-120 -160 H120" stroke="#2b2b2b" stroke-width="8"/>`,
      bookshelf: `<rect x="-160" y="-480" width="320" height="480" fill="${c || '#8b5a2b'}" ${st}/>${[0, 1, 2, 3].map(r => [...Array(7)].map((_, i) => `<rect x="${-140 + i * 40}" y="${-460 + r * 115}" width="32" height="95" fill="${['#c0392b', '#2e86ab', '#e1b12c', '#3bb273', '#7768ae'][(i + r) % 5]}"/>`).join('')).join('')}`
    }[p.type];
    return body ? `<g transform="translate(${x.toFixed(1)},${y.toFixed(1)}) scale(${s.toFixed(3)})">${body}</g>` : '';
  }

  function backgroundSvg(scene, W, H) {
    const bg = (scene.motion && scene.motion.background) || {};
    const url = scene.bg && /^\/api\/anim\/asset\?name=bg-[0-9a-f]{32}\.(png|jpg|webp)$/.test(scene.bg) ? scene.bg : '';
    if (url && document.getElementById('an-use-ai-bg')?.checked !== false) {
      return `<image href="${url}" x="0" y="0" width="${W}" height="${H}" preserveAspectRatio="xMidYMid slice"/>
      <rect x="0" y="${H * 0.78}" width="${W}" height="${H * 0.22}" fill="url(#an-floor-shade)"/>`;
    }
    if (scene.bg_svg || locationOf(scene)?.bg_svg) return `<rect width="${W}" height="${H}" fill="#8fb8d8"/>`;
    const gy = clamp(num(bg.ground_y, 0.8), 0.5, 0.95) * H;
    const props = (bg.props || []).slice(0, 14).sort((a, b) => num(a.y, 0) - num(b.y, 0)).map(p => propSvg(p, W, H)).join('');
    return `<rect width="${W}" height="${H}" fill="url(#an-sky)"/>
      <rect x="0" y="${gy}" width="${W}" height="${H - gy}" fill="${/^#[0-9a-f]{3,8}$/i.test(bg.ground || '') ? bg.ground : '#8bc46a'}"/>
      <rect x="0" y="${gy}" width="${W}" height="10" fill="#000" opacity=".08"/>${props}`;
  }

  // ------------------------------------------------------------------ story objects + emote icons
  // Drawn centred on (0,0) in character units (a character is ~280 units tall).
  const O = 'stroke="#222" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"';
  const ITEM_SVG = {
    spear: `<line x1="0" y1="60" x2="0" y2="-50" stroke="#7a4b2a" stroke-width="5" stroke-linecap="round"/><path d="M0 -78 L-8 -48 H8 Z" fill="#d6dbe2" ${O}/>`,
    sword_broken: `<path d="M-5 -12 L4 -20 L5 -8 V20 H-5 Z" fill="#dfe4ea" ${O}/><path d="M14 -48 L20 -58 L26 -46 L18 -26 L10 -30 Z" fill="#dfe4ea" ${O}/><rect x="-16" y="20" width="32" height="7" rx="2" fill="#e0a516" ${O}/><rect x="-4" y="27" width="8" height="22" fill="#5b3a22" ${O}/><path d="M8 -18 L14 -24 M10 -10 L18 -12" stroke="#ffd34d" stroke-width="3"/>`,
    sword: `<path d="M-5 -60 L0 -70 L5 -60 V20 H-5 Z" fill="#dfe4ea" ${O}/><rect x="-16" y="20" width="32" height="7" rx="2" fill="#e0a516" ${O}/><rect x="-4" y="27" width="8" height="22" fill="#5b3a22" ${O}/>`,
    shield: `<path d="M-26 -30 H26 V0 Q26 26 0 36 Q-26 26 -26 0 Z" fill="#2e6fbf" ${O}/><path d="M0 -24 V30 M-20 -4 H20" stroke="#f2c94c" stroke-width="6"/>`,
    bow_arrow: `<path d="M-6 -40 Q24 0 -6 40" fill="none" stroke="#7a4b2a" stroke-width="5"/><line x1="-6" y1="-40" x2="-6" y2="40" stroke="#ddd" stroke-width="1.5"/><line x1="-22" y1="0" x2="26" y2="0" stroke="#5b3a22" stroke-width="3"/><path d="M26 0 L18 -5 V5 Z" fill="#aaa"/>`,
    net: `<circle r="30" fill="#c9a66b" opacity=".25" ${O}/><path d="M-21 -21 L21 21 M-21 21 L21 -21 M0 -30 V30 M-30 0 H30" stroke="#8a6a3a" stroke-width="2.5"/><line x1="0" y1="30" x2="0" y2="70" stroke="#7a4b2a" stroke-width="5"/>`,
    rope: `<path d="M-20 -10 C-30 10 20 10 10 -10 S-10 -30 -20 -10 Z" fill="none" stroke="#c49a5a" stroke-width="7"/>`,
    hammer: `<rect x="-3" y="-20" width="6" height="50" fill="#7a4b2a" ${O}/><rect x="-16" y="-34" width="32" height="16" rx="3" fill="#6d7179" ${O}/>`,
    axe: `<rect x="-3" y="-30" width="6" height="64" fill="#7a4b2a" ${O}/><path d="M3 -30 Q28 -30 26 -8 Q14 -12 3 -10 Z" fill="#c9ced6" ${O}/>`,
    shovel: `<rect x="-3" y="-50" width="6" height="56" fill="#7a4b2a" ${O}/><path d="M-12 6 H12 V24 Q0 36 -12 24 Z" fill="#8d929c" ${O}/>`,
    torch: `<rect x="-4" y="-6" width="8" height="40" fill="#7a4b2a" ${O}/><path d="M0 -40 Q16 -20 8 -6 H-8 Q-16 -20 0 -40 Z" fill="#ffb52e" ${O}/><path d="M0 -28 Q7 -16 3 -8 H-3 Q-7 -16 0 -28 Z" fill="#fff3b0"/>`,
    campfire: `<ellipse cx="0" cy="22" rx="40" ry="10" fill="#000" opacity=".2"/><path d="M-34 22 L30 8 M-30 8 L34 22" stroke="#6b4226" stroke-width="10" stroke-linecap="round"/><path d="M0 -40 Q26 -10 16 14 H-16 Q-26 -10 0 -40 Z" fill="#ff8a1e" ${O}/><path d="M0 -20 Q12 0 6 12 H-6 Q-12 0 0 -20 Z" fill="#ffe27a"/>`,
    banana: `<path d="M-24 -10 Q-4 22 26 -6 Q24 -14 20 -12 Q-2 6 -18 -14 Z" fill="#f7d33b" ${O}/><path d="M20 -12 L24 -18" stroke="#5b3a22" stroke-width="4"/>`,
    apple: `<path d="M0 -12 Q-22 -22 -22 2 Q-20 24 0 20 Q20 24 22 2 Q22 -22 0 -12 Z" fill="#d6322b" ${O}/><path d="M0 -12 V-22" stroke="#5b3a22" stroke-width="3"/><path d="M2 -20 Q12 -26 14 -18 Q6 -16 2 -20 Z" fill="#3bb273"/>`,
    fruit_basket: `<path d="M-34 -2 H34 L26 28 H-26 Z" fill="#b5803f" ${O}/><circle cx="-16" cy="-8" r="11" fill="#d6322b" ${O}/><circle cx="4" cy="-12" r="11" fill="#f2a12b" ${O}/><path d="M12 -6 Q22 10 34 -10" fill="none" stroke="#f7d33b" stroke-width="8"/>`,
    meat: `<path d="M-24 -6 Q-28 -26 -4 -24 Q22 -22 20 0 Q16 18 -6 16 Q-22 14 -24 -6 Z" fill="#b5472f" ${O}/><path d="M16 4 L32 18" stroke="#f3ead8" stroke-width="8" stroke-linecap="round"/><circle cx="34" cy="20" r="6" fill="#f3ead8" ${O}/>`,
    fish: `<path d="M-26 0 Q-6 -18 18 0 Q-6 18 -26 0 Z" fill="#7fb3d5" ${O}/><path d="M18 0 L32 -12 V12 Z" fill="#7fb3d5" ${O}/><circle cx="-14" cy="-3" r="2.5" fill="#222"/>`,
    bone: `<rect x="-22" y="-5" width="44" height="10" fill="#f3ead8" ${O}/><circle cx="-24" cy="-6" r="7" fill="#f3ead8" ${O}/><circle cx="-24" cy="6" r="7" fill="#f3ead8" ${O}/><circle cx="24" cy="-6" r="7" fill="#f3ead8" ${O}/><circle cx="24" cy="6" r="7" fill="#f3ead8" ${O}/>`,
    bread: `<path d="M-28 8 Q-30 -16 0 -16 Q30 -16 28 8 Z" fill="#d8a056" ${O}/><path d="M-12 -10 L-6 2 M2 -12 L8 0" stroke="#a46a2b" stroke-width="3"/>`,
    cake: `<rect x="-26" y="-6" width="52" height="28" rx="4" fill="#f7c6d9" ${O}/><path d="M-26 -6 Q-13 6 0 -6 Q13 6 26 -6" fill="#fff" ${O}/><rect x="-2" y="-26" width="4" height="18" fill="#7fb3d5"/><path d="M0 -36 Q5 -30 0 -26 Q-5 -30 0 -36 Z" fill="#ffb52e"/>`,
    cup: `<path d="M-14 -16 H14 L10 18 H-10 Z" fill="#e8e8e8" ${O}/><path d="M14 -8 Q26 -6 12 8" fill="none" stroke="#222" stroke-width="3"/>`,
    bottle: `<path d="M-8 -30 H8 V-18 Q16 -10 16 4 V26 H-16 V4 Q-16 -10 -8 -18 Z" fill="#3bb273" opacity=".9" ${O}/>`,
    pot: `<path d="M-30 -10 H30 Q32 24 0 26 Q-32 24 -30 -10 Z" fill="#3a3a3a" ${O}/><rect x="-34" y="-16" width="68" height="8" rx="3" fill="#555" ${O}/>`,
    book: `<path d="M-26 -18 H22 V20 H-26 Z" fill="#c0392b" ${O}/><path d="M22 -18 L28 -14 V24 L22 20" fill="#f3ead8" ${O}/><rect x="-18" y="-10" width="30" height="5" fill="#f2c94c"/>`,
    scroll: `<rect x="-20" y="-24" width="40" height="48" fill="#f3e2b3" ${O}/><rect x="-26" y="-30" width="52" height="10" rx="5" fill="#d8b57a" ${O}/><rect x="-26" y="20" width="52" height="10" rx="5" fill="#d8b57a" ${O}/><path d="M-12 -10 H12 M-12 0 H12 M-12 10 H6" stroke="#8a6a3a" stroke-width="2.5"/>`,
    letter: `<rect x="-26" y="-16" width="52" height="34" fill="#fffaf0" ${O}/><path d="M-26 -16 L0 6 L26 -16" fill="none" ${O}/><circle cx="0" cy="6" r="5" fill="#c0392b"/>`,
    map: `<path d="M-30 -20 L-10 -26 L10 -20 L30 -26 V22 L10 28 L-10 22 L-30 28 Z" fill="#f3e2b3" ${O}/><path d="M-18 12 Q-4 -4 8 6 T20 -10" fill="none" stroke="#c0392b" stroke-width="3" stroke-dasharray="5 4"/><path d="M16 -14 L24 -6 M24 -14 L16 -6" stroke="#c0392b" stroke-width="4"/>`,
    coin: `<circle r="16" fill="#f2c94c" ${O}/><circle r="10" fill="none" stroke="#c99a1e" stroke-width="3"/>`,
    coin_bag: `<path d="M-10 -24 H10 L6 -14 Q30 0 24 20 Q20 30 0 30 Q-20 30 -24 20 Q-30 0 -6 -14 Z" fill="#b5803f" ${O}/><path d="M-10 -14 H10" stroke="#5b3a22" stroke-width="4"/><circle cx="0" cy="10" r="8" fill="#f2c94c" ${O}/>`,
    treasure_chest: `<rect x="-34" y="-8" width="68" height="34" fill="#8b5a2b" ${O}/><path d="M-34 -8 Q-34 -32 0 -32 Q34 -32 34 -8 Z" fill="#a0673a" ${O}/><rect x="-6" y="-12" width="12" height="16" fill="#f2c94c" ${O}/><path d="M-30 -12 Q0 -40 30 -12" fill="none" stroke="#f2c94c" stroke-width="4" opacity=".7"/>`,
    key: `<circle cx="-16" cy="0" r="10" fill="none" stroke="#e0a516" stroke-width="6"/><path d="M-6 0 H26 M18 0 V10 M26 0 V8" stroke="#e0a516" stroke-width="6"/>`,
    crown: `<path d="M-26 14 L-30 -14 L-14 0 L0 -20 L14 0 L30 -14 L26 14 Z" fill="#f2c94c" ${O}/><circle cx="0" cy="6" r="4" fill="#d6322b"/>`,
    gift: `<rect x="-24" y="-12" width="48" height="36" fill="#d6322b" ${O}/><rect x="-28" y="-20" width="56" height="12" fill="#e74c3c" ${O}/><path d="M0 -20 V24" stroke="#f2c94c" stroke-width="8"/><path d="M0 -20 Q-18 -38 -14 -22 M0 -20 Q18 -38 14 -22" fill="none" stroke="#f2c94c" stroke-width="5"/>`,
    flower: `<path d="M0 36 V0" stroke="#3c8d40" stroke-width="5"/>${[0, 72, 144, 216, 288].map(a => `<circle cx="${(Math.cos(a * Math.PI / 180) * 11).toFixed(1)}" cy="${(-6 + Math.sin(a * Math.PI / 180) * 11).toFixed(1)}" r="8" fill="#ff6fa3" ${O}/>`).join('')}<circle cx="0" cy="-6" r="6" fill="#ffd34d"/>`,
    heart: `<path d="M0 20 Q-30 0 -24 -14 Q-16 -28 0 -14 Q16 -28 24 -14 Q30 0 0 20 Z" fill="#e74c6c" ${O}/>`,
    phone: `<rect x="-14" y="-26" width="28" height="52" rx="6" fill="#2b2b2b" ${O}/><rect x="-10" y="-20" width="20" height="36" fill="#7fc8f8"/>`,
    laptop: `<rect x="-28" y="-26" width="56" height="34" rx="3" fill="#3a3f47" ${O}/><rect x="-23" y="-21" width="46" height="24" fill="#7fc8f8"/><path d="M-36 8 H36 L30 16 H-30 Z" fill="#8d929c" ${O}/>`,
    money: `<rect x="-30" y="-14" width="60" height="28" rx="3" fill="#7fbf6a" ${O}/><circle r="8" fill="none" stroke="#3f7a32" stroke-width="3"/>`,
    bucket: `<path d="M-22 -16 H22 L16 22 H-16 Z" fill="#8d929c" ${O}/><path d="M-22 -16 Q0 -40 22 -16" fill="none" stroke="#222" stroke-width="3"/><ellipse cx="0" cy="-16" rx="22" ry="5" fill="#7fb3d5"/>`,
    rock_small: `<path d="M-24 14 L-18 -8 L4 -18 L22 -6 L26 14 Z" fill="#9a9a94" ${O}/>`,
    stick: `<path d="M-30 20 L28 -18 M6 -4 L14 -16" stroke="#7a4b2a" stroke-width="6" stroke-linecap="round"/>`,
    egg: `<path d="M0 -24 Q18 -22 18 4 Q16 22 0 22 Q-16 22 -18 4 Q-18 -22 0 -24 Z" fill="#f6eedc" ${O}/><circle cx="-6" cy="-4" r="4" fill="#7fbf6a"/><circle cx="7" cy="8" r="3" fill="#7fbf6a"/>`,
    cannonball: `<circle r="16" fill="#2b2b2b" ${O}/><circle cx="-5" cy="-5" r="4" fill="#666"/>`
  };
  const EMOTE_SVG = {
    exclaim: `<rect x="-7" y="-34" width="14" height="34" rx="6" fill="#e53935" ${O}/><circle cx="0" cy="12" r="7" fill="#e53935" ${O}/>`,
    question: `<path d="M-14 -16 Q-14 -34 2 -34 Q18 -34 16 -18 Q14 -8 4 -4 V4" fill="none" stroke="#222" stroke-width="12" stroke-linecap="round"/><path d="M-14 -16 Q-14 -34 2 -34 Q18 -34 16 -18 Q14 -8 4 -4 V4" fill="none" stroke="#2e86de" stroke-width="7" stroke-linecap="round"/><circle cx="4" cy="16" r="6" fill="#2e86de" ${O}/>`,
    heart: `<path d="M0 18 Q-28 0 -22 -14 Q-14 -28 0 -14 Q14 -28 22 -14 Q28 0 0 18 Z" fill="#e74c6c" ${O}/>`,
    idea: `<circle cy="-8" r="18" fill="#ffe27a" ${O}/><rect x="-8" y="10" width="16" height="10" fill="#aaa" ${O}/><path d="M0 -40 V-34 M-28 -10 H-34 M28 -10 H34 M-20 -30 L-25 -35 M20 -30 L25 -35" stroke="#f2a12b" stroke-width="4" stroke-linecap="round"/>`,
    sweat: `<path d="M0 -24 Q14 -4 10 8 Q6 16 0 16 Q-6 16 -10 8 Q-14 -4 0 -24 Z" fill="#7fc8f8" ${O}/>`,
    anger: `<path d="M-18 -6 Q-6 -6 -6 -18 M6 -18 Q6 -6 18 -6 M18 6 Q6 6 6 18 M-6 18 Q-6 6 -18 6" fill="none" stroke="#e53935" stroke-width="7" stroke-linecap="round"/>`,
    zzz: `<path d="M-20 -4 H-4 L-20 14 H-4 M0 -26 H18 L0 -6 H18" fill="none" stroke="#5b6b8a" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>`,
    music: `<path d="M-8 14 V-20 L18 -26 V8" fill="none" stroke="#222" stroke-width="5"/><ellipse cx="-14" cy="14" rx="8" ry="6" fill="#7768ae" ${O}/><ellipse cx="12" cy="8" rx="8" ry="6" fill="#7768ae" ${O}/>`,
    sparkle: `<path d="M0 -24 L5 -5 L24 0 L5 5 L0 24 L-5 5 L-24 0 L-5 -5 Z" fill="#ffe27a" ${O}/><path d="M22 -20 L24 -14 L30 -12 L24 -10 L22 -4 L20 -10 L14 -12 L20 -14 Z" fill="#ffe27a"/>`,
    tears: `<path d="M-14 -10 Q-6 4 -10 10 Q-14 14 -18 10 Q-22 4 -14 -10 Z M14 -10 Q22 4 18 10 Q14 14 10 10 Q6 4 14 -10 Z" fill="#7fc8f8" ${O}/>`,
    dots: `<rect x="-34" y="-16" width="68" height="32" rx="16" fill="#fff" ${O}/><circle cx="-14" r="5" fill="#222"/><circle r="5" fill="#222"/><circle cx="14" r="5" fill="#222"/>`,
    skull: `<path d="M-18 4 Q-22 -24 0 -24 Q22 -24 18 4 L12 8 V16 H-12 V8 Z" fill="#f3ead8" ${O}/><circle cx="-7" cy="-6" r="5" fill="#222"/><circle cx="7" cy="-6" r="5" fill="#222"/>`
  };
  const markerPos = el => {
    try {
      const m = el.getCTM(), c = stage.cam && stage.cam.getCTM();
      if (!m || !c) return null;
      const p = new DOMPoint(+el.getAttribute('cx'), +el.getAttribute('cy')).matrixTransform(c.inverse().multiply(m));
      return { x: p.x, y: p.y };
    } catch { return null; }
  };
  function objectState(o, t, it) {
    const kfs = (o.keyframes || []).filter(k => k && Number.isFinite(+k.x)).slice().sort((a, b) => num(a.t, 0) - num(b.t, 0));
    const held = it && (o.release_at == null || t < num(o.release_at, 1e9));
    const first = kfs[0] || {};
    if (held) {
      const p = markerPos(it.inst.marks.hand);
      if (p) return { x: p.x, y: p.y, scale: num(first.scale, 1), rotate: num(first.rotate, 0), opacity: 1, held: true };
    }
    if (!kfs.length) return null;
    let a = kfs[0], b = kfs[0];
    for (let i = 0; i < kfs.length; i++) if (num(kfs[i].t, 0) <= t) { a = kfs[i]; b = kfs[i + 1] || kfs[i]; }
    if (t < num(kfs[0].t, 0)) { a = b = kfs[0]; }
    const span = num(b.t, 0) - num(a.t, 0);
    const k = span > 0 ? clamp((t - num(a.t, 0)) / span, 0, 1) : 0;
    const thrown = o.release_at != null && Math.abs(num(a.t, 0) - num(o.release_at, -1)) < 0.05 && a !== b;
    const kk = thrown ? k : ease(k);
    const { W, H } = stage;
    let y = lerp(num(a.y, 0.8), num(b.y, num(a.y, 0.8)), kk) * H;
    if (thrown) y -= Math.sin(Math.PI * k) * H * 0.08;
    return {
      x: lerp(num(a.x, 0.5), num(b.x, num(a.x, 0.5)), kk) * W, y,
      scale: lerp(num(a.scale, 1), num(b.scale, num(a.scale, 1)), kk),
      rotate: lerp(num(a.rotate, 0), num(b.rotate, num(a.rotate, 0)), kk) + (thrown ? k * 540 : 0),
      opacity: clamp(lerp(num(a.opacity, 1), num(b.opacity, num(a.opacity, 1)), kk), 0, 1)
    };
  }

  // ------------------------------------------------------------------ set pieces (stage layout objects)
  // Drawn by the engine on the floor at the layout spots, in character units (a character is ~280 tall), base at y=0.
  const S = 'stroke="#222" stroke-width="4" stroke-linejoin="round"';
  const SETPIECE = {
    anvil: [72, `<path d="M-22 -48 V-20 H22 V-48 Z" fill="#3d4046" ${S}/><path d="M-44 0 L-30 -20 H30 L44 0 Z" fill="#4c4f55" ${S}/><path d="M-62 -80 H44 Q70 -80 80 -66 Q58 -62 44 -58 L32 -48 H-30 L-42 -60 H-62 Z" fill="#555a62" ${S}/><path d="M-60 -78 H44" stroke="#8a9099" stroke-width="5"/><ellipse cx="-14" cy="-84" rx="16" ry="4" fill="#ff8a1e" opacity=".9"/>`],
    furnace: [86, `<rect x="-26" y="-330" width="52" height="120" fill="#6a6763" ${S}/><path d="M-82 0 V-150 Q-82 -222 0 -222 Q82 -222 82 -150 V0 Z" fill="#807c77" ${S}/><path d="M-82 -100 H82 M-82 -50 H82 M-40 -150 V-100 M40 -150 V-100 M0 -100 V-50 M-50 -50 V0 M50 -50 V0" stroke="#5f5c58" stroke-width="3"/><path d="M-46 -8 V-108 Q-46 -152 0 -152 Q46 -152 46 -108 V-8 Z" fill="#2a1a12" ${S}/><ellipse cx="0" cy="-46" rx="38" ry="30" fill="#ff8a1e"/><path d="M-24 -26 Q-12 -92 0 -60 Q12 -104 24 -26 Z" fill="#ffe27a"/><circle cx="0" cy="-80" r="90" fill="#ffb347" opacity=".18"/>`],
    throne: [70, `<path d="M-58 -250 Q-58 -290 0 -296 Q58 -290 58 -250 V-90 H-58 Z" fill="#e0a516" ${S}/><path d="M-42 -240 Q0 -270 42 -240 V-96 H-42 Z" fill="#c0392b" ${S}/><rect x="-70" y="-100" width="140" height="28" rx="6" fill="#c0392b" ${S}/><rect x="-66" y="-72" width="18" height="72" fill="#e0a516" ${S}/><rect x="48" y="-72" width="18" height="72" fill="#e0a516" ${S}/><circle cx="0" cy="-262" r="9" fill="#2e86de" ${S}/>`],
    table: [96, `<rect x="-96" y="-96" width="192" height="18" rx="4" fill="#a0673a" ${S}/><rect x="-84" y="-78" width="14" height="78" fill="#7a4b2a" ${S}/><rect x="70" y="-78" width="14" height="78" fill="#7a4b2a" ${S}/>`],
    chair: [40, `<rect x="-34" y="-170" width="12" height="170" fill="#8b5a2b" ${S}/><rect x="-34" y="-78" width="68" height="12" fill="#8b5a2b" ${S}/><rect x="22" y="-66" width="12" height="66" fill="#8b5a2b" ${S}/>`],
    desk: [92, `<rect x="-92" y="-100" width="184" height="18" fill="#8b5a2b" ${S}/><rect x="-86" y="-82" width="64" height="82" fill="#a0673a" ${S}/><rect x="-78" y="-70" width="48" height="20" fill="#8b5a2b" ${S}/><rect x="74" y="-82" width="12" height="82" fill="#7a4b2a" ${S}/><rect x="10" y="-128" width="40" height="28" fill="#f3e2b3" ${S}/>`],
    bed: [110, `<rect x="-110" y="-70" width="220" height="40" fill="#8b5a2b" ${S}/><rect x="-104" y="-92" width="208" height="26" rx="8" fill="#e8eef7" ${S}/><rect x="-100" y="-120" width="50" height="30" rx="10" fill="#fff" ${S}/><rect x="-104" y="-30" width="14" height="30" fill="#7a4b2a" ${S}/><rect x="90" y="-30" width="14" height="30" fill="#7a4b2a" ${S}/><path d="M-40 -92 H104 V-70 H-40 Z" fill="#c0392b" ${S}/>`],
    cauldron: [62, `<path d="M-30 0 L-40 -20 M30 0 L40 -20" stroke="#222" stroke-width="7"/><path d="M-62 -90 H62 Q66 -16 0 -14 Q-66 -16 -62 -90 Z" fill="#333" ${S}/><ellipse cx="0" cy="-90" rx="62" ry="12" fill="#5fbf4a" ${S}/><circle cx="-18" cy="-104" r="8" fill="#8fe07a" opacity=".8"/><circle cx="16" cy="-112" r="6" fill="#8fe07a" opacity=".8"/>`],
    barrel: [42, `<path d="M-40 0 Q-48 -55 -40 -110 H40 Q48 -55 40 0 Z" fill="#a0673a" ${S}/><path d="M-44 -30 H44 M-46 -80 H46" stroke="#4a2f19" stroke-width="7"/>`],
    crate: [50, `<rect x="-50" y="-100" width="100" height="100" fill="#c08a4a" ${S}/><path d="M-50 -100 L50 0 M50 -100 L-50 0" stroke="#8b5a2b" stroke-width="7"/><rect x="-50" y="-100" width="100" height="100" fill="none" ${S}/>`],
    chest: [56, `<rect x="-56" y="-60" width="112" height="60" fill="#8b5a2b" ${S}/><path d="M-56 -60 Q-56 -100 0 -100 Q56 -100 56 -60 Z" fill="#a0673a" ${S}/><rect x="-8" y="-66" width="16" height="22" fill="#f2c94c" ${S}/><path d="M-56 -60 H56" stroke="#f2c94c" stroke-width="6"/>`],
    bookshelf: [80, `<rect x="-80" y="-280" width="160" height="280" fill="#8b5a2b" ${S}/>${[0, 1, 2, 3].map(r => [0, 1, 2, 3, 4, 5].map(i => `<rect x="${-68 + i * 22}" y="${-268 + r * 68}" width="18" height="56" fill="${['#c0392b', '#2e86ab', '#e1b12c', '#3bb273', '#7768ae'][(i + r) % 5]}"/>`).join('')).join('')}`],
    door: [60, `<path d="M-60 0 V-230 Q-60 -280 0 -280 Q60 -280 60 -230 V0 Z" fill="#7a4b2a" ${S}/><path d="M-20 -270 V0 M20 -270 V0" stroke="#5b3a22" stroke-width="4"/><circle cx="38" cy="-130" r="7" fill="#e6c35c" ${S}/>`],
    campfire: [48, `<ellipse cx="0" cy="-4" rx="52" ry="12" fill="#000" opacity=".2"/><path d="M-48 -4 L40 -26 M-40 -26 L48 -4" stroke="#6b4226" stroke-width="13" stroke-linecap="round"/><path d="M0 -110 Q38 -60 22 -18 H-22 Q-38 -60 0 -110 Z" fill="#ff8a1e" ${S}/><path d="M0 -70 Q16 -42 8 -20 H-8 Q-16 -42 0 -70 Z" fill="#ffe27a"/><circle cx="0" cy="-50" r="90" fill="#ffb347" opacity=".15"/>`],
    tree: [90, `<rect x="-16" y="-200" width="32" height="200" fill="#7a4b2a" ${S}/><circle cx="0" cy="-270" r="90" fill="#3f9a4a" ${S}/><circle cx="-60" cy="-215" r="58" fill="#46a853" ${S}/><circle cx="62" cy="-220" r="60" fill="#46a853" ${S}/>`],
    rock: [62, `<path d="M-62 0 L-48 -46 L-6 -70 L42 -54 L64 0 Z" fill="#9a9a94" ${S}/><path d="M-6 -70 L4 -30 L42 -54" fill="#000" opacity=".1"/>`],
    cannon: [100, `<circle cx="-30" cy="-30" r="30" fill="#7a4b2a" ${S}/><circle cx="-30" cy="-30" r="8" fill="#5b3a22"/><path d="M-80 -70 L90 -100 L96 -70 L-70 -40 Z" fill="#3a3a3a" ${S}/><circle cx="-82" cy="-56" r="18" fill="#3a3a3a" ${S}/><rect x="-60" y="-12" width="70" height="12" fill="#7a4b2a" ${S}/>`],
    market_stall: [110, `<rect x="-110" y="-110" width="220" height="110" fill="#c08a4a" ${S}/><rect x="-118" y="-118" width="236" height="14" fill="#8b5a2b" ${S}/><rect x="-104" y="-300" width="10" height="190" fill="#7a4b2a"/><rect x="94" y="-300" width="10" height="190" fill="#7a4b2a"/><path d="M-120 -300 H120 L130 -250 H-130 Z" fill="#d6322b" ${S}/><path d="M-80 -300 L-86 -250 M-40 -300 L-43 -250 M0 -300 V-250 M40 -300 L43 -250 M80 -300 L86 -250" stroke="#fff" stroke-width="14"/><circle cx="-60" cy="-130" r="16" fill="#e74c3c" ${S}/><circle cx="-24" cy="-130" r="16" fill="#f2a12b" ${S}/><circle cx="24" cy="-132" r="16" fill="#f7d33b" ${S}/>`],
    well: [70, `<path d="M-70 0 V-80 H70 V0 Z" fill="#9a9a94" ${S}/><path d="M-70 -40 H70 M-35 -80 V-40 M35 -80 V-40 M0 -40 V0" stroke="#7d7d77" stroke-width="3"/><rect x="-62" y="-220" width="12" height="140" fill="#7a4b2a" ${S}/><rect x="50" y="-220" width="12" height="140" fill="#7a4b2a" ${S}/><path d="M-84 -210 L0 -260 L84 -210 Z" fill="#b5523b" ${S}/><line x1="0" y1="-200" x2="0" y2="-120" stroke="#5b3a22" stroke-width="3"/><rect x="-12" y="-122" width="24" height="22" fill="#8d929c" ${S}/>`],
    weapon_rack: [80, `<rect x="-80" y="-170" width="160" height="14" fill="#7a4b2a" ${S}/><rect x="-80" y="-60" width="160" height="14" fill="#7a4b2a" ${S}/><rect x="-74" y="-170" width="12" height="170" fill="#5b3a22" ${S}/><rect x="62" y="-170" width="12" height="170" fill="#5b3a22" ${S}/><g ${S}><line x1="-40" y1="-200" x2="-40" y2="-20" stroke="#7a4b2a" stroke-width="7"/><path d="M-40 -226 L-48 -196 H-32 Z" fill="#d6dbe2"/><line x1="0" y1="-196" x2="0" y2="-20" stroke="#7a4b2a" stroke-width="7"/><path d="M0 -222 L-8 -192 H8 Z" fill="#d6dbe2"/><path d="M36 -200 L44 -192 V-50 H28 V-192 Z" fill="#cfd5dd"/></g>`],
    cart: [100, `<rect x="-100" y="-110" width="200" height="60" fill="#a0673a" ${S}/><path d="M-100 -90 H100 M-100 -70 H100" stroke="#7a4b2a" stroke-width="3"/><circle cx="-50" cy="-36" r="36" fill="#8b5a2b" ${S}/><circle cx="50" cy="-36" r="36" fill="#8b5a2b" ${S}/><circle cx="-50" cy="-36" r="8" fill="#5b3a22"/><circle cx="50" cy="-36" r="8" fill="#5b3a22"/><line x1="100" y1="-80" x2="150" y2="-60" stroke="#7a4b2a" stroke-width="8"/>`],
    statue: [60, `<rect x="-60" y="-60" width="120" height="60" fill="#b7b4ad" ${S}/><path d="M-30 -60 V-200 Q-30 -240 0 -240 Q30 -240 30 -200 V-60 Z" fill="#cfccc5" ${S}/><circle cx="0" cy="-262" r="30" fill="#cfccc5" ${S}/><path d="M30 -190 L70 -230" stroke="#cfccc5" stroke-width="14" stroke-linecap="round"/>`]
  };
  const FLOOR = 0.86;
  // set pieces are drawn a bit smaller than life so a narrow portrait frame still has room to stand
  let PROP_SCALE = 0.85;
  const propScale = () => (PROP_SCALE = P.aspect === '16:9' ? 0.85 : 0.7);
  const defSizeFor = () => (P.aspect === '16:9' ? 0.55 : 0.36);
  const charScale = H => defSizeFor() * H / 280;
  const locationOf = scene => (P.locations || []).find(l => l.id === scene.location) || null;

  // ------------------------------------------------------------------ beat compiler
  // Turns {start, beats} into concrete tracks (positions, actions) and object segments. The end state of a scene is
  // carried into the next scene at the same location so characters keep their places and what they hold.
  const compiled = new Map();
  function compileScene(i) {
    const scene = P.scenes[i];
    if (!scene) return null;
    const mo = scene.motion && Array.isArray(scene.motion.beats) ? scene.motion : (!scene.motion ? defaultMotion(scene) : null);
    if (!mo) return { legacy: true, tracks: scene.motion.tracks || [], objects: scene.motion.objects || [], warnings: [], end: null };
    const prevScene = P.scenes[i - 1];
    const prevEnd = prevScene && prevScene.location && prevScene.location === scene.location ? compileScene(i - 1)?.end : null;
    const loc = locationOf(scene) || { spots: [] };
    const dur = sceneDur(scene);
    const key = JSON.stringify([mo.start, mo.beats, dur, P.aspect, loc.spots, scene.cast, scene.speaker, prevEnd, (scene.cues || []).length]);
    const hit = compiled.get(scene.id);
    if (hit && hit.key === key) return hit.res;
    const res = compileBeats(scene, mo, loc, dur, prevEnd);
    compiled.set(scene.id, { key, res });
    return res;
  }

  function compileBeats(scene, mo, loc, dur, prevEnd) {
    const [W, H] = stageSize();
    const cs = charScale(H);
    propScale();
    const speed = P.aspect === '16:9' ? 0.17 : 0.3;
    const warnings = [];
    const spotOf = id => (loc.spots || []).find(s => s.id === id);
    const gapChar = 135 * cs / W;
    const halfChar = 52 * cs / W;
    const spans = (loc.spots || []).filter(sp => SETPIECE[sp.prop]).map(sp => { const hw = SETPIECE[sp.prop][0] * cs * PROP_SCALE / W; return { id: sp.id, x0: sp.x - hw, x1: sp.x + hw, hw }; });
    const freeAt = (x, ignore) => x > 0.06 && x < 0.94 && !spans.some(p => p.id !== ignore && x + halfChar > p.x0 && x - halfChar < p.x1);
    const pickSlot = (cands, from, ignore) => {
      const ordered = cands.slice().sort((a, b) => Math.abs(a - from) - Math.abs(b - from));
      return ordered.find(x => freeAt(x, ignore)) ?? clamp(ordered[0], 0.08, 0.92);
    };
    const besideProp = (sp, from) => { const p = spans.find(q => q.id === sp.id); const d = (p ? p.hw : 0.1) + halfChar + 0.01; return pickSlot([sp.x - d, sp.x + d], from, sp.id); };
    const gapProp = sp => { const p = spans.find(q => q.id === sp.id); return (p ? p.hw : 0.1) + halfChar + 0.01; };
    const OFF = { left: -0.2, right: 1.2 };
    const cast = (scene.cast || []).filter(id => P.characters.some(c => c.id === id));
    const C = {};
    const startOf = id => (mo.start || []).find(s => s.character === id);
    // ---- initial placement
    const defaults = cast.length === 1 ? [0.5] : cast.map((_, k) => 0.25 + 0.5 * k / Math.max(1, cast.length - 1));
    cast.forEach((id, k) => {
      const st = startOf(id);
      let x = defaults[k];
      const sp = st && spotOf(st.at);
      if (st && st.at === 'offscreen_left') x = OFF.left;
      else if (st && st.at === 'offscreen_right') x = OFF.right;
      else if (prevEnd && prevEnd[id] && prevEnd[id].x > 0 && prevEnd[id].x < 1) x = prevEnd[id].x;
      else if (sp) x = sp.prop !== 'none' ? besideProp(sp, 0.5) : pickSlot([sp.x, sp.x - 0.1, sp.x + 0.1], sp.x);
      else x = pickSlot([x, x - 0.12, x + 0.12, x - 0.24, x + 0.24], x);
      const used = new Set([...(scene.items || []), ...(mo.beats || []).filter(b => b.character === id).map(b => b.item)].filter(Boolean));
      const ph0 = prevEnd?.[id]?.hands || {}, ph = { r: used.has(ph0.r) ? ph0.r : null, l: used.has(ph0.l) ? ph0.l : null };
      C[id] = { id, x, facing: st && /^(left|right)$/.test(st.facing) ? st.facing : (prevEnd?.[id]?.facing || null), kfs: [], acts: [], free: 0, hands: { r: ph.r || null, l: ph.l || null } };
    });
    // first beat 'enter' means the character starts off screen
    for (const b of mo.beats || []) if (b.do === 'enter' && C[b.character] && !C[b.character].kfs.length) {
      const c = C[b.character], sp = spotOf(b.target);
      const tx = sp ? sp.x : (c.x > 0 && c.x < 1 ? c.x : 0.5);
      if (c.x > 0 && c.x < 1 && !(prevEnd && prevEnd[c.id])) c.x = tx < 0.5 ? OFF.left : OFF.right;
    }
    // auto facing: look at the others
    for (const id of cast) {
      const c = C[id];
      if (!c.facing) {
        const others = cast.filter(o => o !== id).map(o => C[o].x).filter(x => x > -0.1 && x < 1.1);
        c.facing = others.length ? (others.reduce((a, b) => a + b, 0) / others.length >= c.x ? 'right' : 'left') : (c.x < 0.5 ? 'right' : 'left');
      }
      c.kfs.push({ t: 0, x: c.x, y: FLOOR, facing: c.facing });
    }
    // ---- objects: one per item type
    const O = {};
    const obj = type => (O[type] ||= { type, segs: [] });
    const setSeg = (type, seg) => { const o = obj(type); o.segs = o.segs.filter(s => s.t0 < seg.t0 - 1e-6); o.segs.push(seg); };
    for (const id of cast) for (const hd of ['r', 'l']) { const it = C[id].hands[hd]; if (it && ITEM_SVG[it]) setSeg(it, { t0: 0, mode: 'held', by: id, hand: hd }); else C[id].hands[hd] = null; }
    const holderOf = (type, t) => { const o = O[type]; if (!o) return null; let s = null; for (const sg of o.segs) if (sg.t0 <= t) s = sg; return s && s.mode === 'held' ? s.by : null; };
    const handOf = (c, item) => (c.hands.r === item ? 'r' : c.hands.l === item ? 'l' : null);
    const release = (c, item) => { const hd = handOf(c, item); if (hd) c.hands[hd] = null; return hd; };
    const grab = (c, item, t, prefer) => {
      // a broken/variant item replaces the original in the same hand
      const base = item.replace(/_broken$/, '');
      let hd = base !== item ? handOf(c, base) : null;
      if (hd) { setSeg(base, { t0: t, mode: 'hidden' }); c.hands[hd] = null; }
      hd = hd || (prefer && !c.hands[prefer] ? prefer : (!c.hands.r ? 'r' : !c.hands.l ? 'l' : null));
      if (!hd) { const old = c.hands.r; setSeg(old, { t0: t, mode: 'ground', x: clamp(c.x + (c.facing === 'right' ? 0.09 : -0.09), 0.05, 0.95) }); c.hands.r = null; hd = 'r'; }
      c.hands[hd] = item;
      setSeg(item, { t0: t, mode: 'held', by: c.id, hand: hd });
      return hd;
    };

    const kf = (c, t, x) => {
      const last = c.kfs[c.kfs.length - 1];
      if (last && t < last.t) return;
      c.kfs.push({ t, x: x ?? c.x, y: FLOOR, facing: c.facing });
    };
    const face = (c, t, tx) => { if (tx == null || Math.abs(tx - c.x) < 0.01) return; const f = tx > c.x ? 'right' : 'left'; if (f !== c.facing) { c.facing = f; kf(c, t); } };
    const act = (c, start, action, b, extra = {}) => c.acts.push({ start, action, expression: b?.expression, emote: b?.emote, ...extra });
    const move = (c, t0, tx, run) => {
      tx = clamp(tx, -0.25, 1.25);
      const dist = Math.abs(tx - c.x);
      if (dist < 0.015) return t0;
      const d = Math.max(0.35, dist / (run ? speed * 1.8 : speed));
      const t1 = Math.min(dur - 0.05, t0 + d);
      c.facing = tx > c.x ? 'right' : 'left';
      kf(c, t0); c.x = tx; kf(c, t1);
      act(c, t0, run ? 'run' : 'walk');
      return t1;
    };
    const targetX = (tg) => {
      if (tg === 'left' || tg === 'right') return OFF[tg];
      const sp = spotOf(tg); if (sp) return sp.x;
      if (C[tg]) return C[tg].x;
      return null;
    };
    const standBy = (c, tg) => {
      const sp = spotOf(tg);
      if (sp) return sp.prop === 'none' ? pickSlot([sp.x, sp.x - 0.1, sp.x + 0.1], c.x) : besideProp(sp, c.x);
      if (C[tg]) { const o = C[tg]; return pickSlot([o.x - gapChar, o.x + gapChar], c.x); }
      return null;
    };
    const ensureHeld = (c, item, t) => {
      if (!item || !ITEM_SVG[item]) return false;
      if (handOf(c, item)) return true;
      const other = cast.find(id => id !== c.id && handOf(C[id], item));
      if (other) release(C[other], item);
      grab(c, item, O[item] ? t : 0);
      return true;
    };

    const beats = (mo.beats || []).slice().sort((a, b) => num(a.t, 0) - num(b.t, 0));
    for (const b of beats) {
      const c = C[b.character];
      if (!c) { warnings.push(`จังหวะอ้างถึงตัวละคร "${b.character}" ที่ไม่ได้อยู่ในฉาก`); continue; }
      let t = Math.max(num(b.t, 0), c.free);
      if (t >= dur - 0.1) continue;
      const tg = b.target;
      if (tg && targetX(tg) == null) warnings.push(`ไม่รู้จักจุด/ตัวละคร "${tg}"`);
      switch (b.do) {
        case 'enter': { const tx = standBy(c, tg) ?? (c.x < 0.5 ? 0.3 : 0.7); c.free = move(c, t, tx); act(c, c.free, 'idle', b); break; }
        case 'exit': { c.free = move(c, t, tg === 'left' ? OFF.left : tg === 'right' ? OFF.right : (c.x < 0.5 ? OFF.left : OFF.right)); break; }
        case 'walk_to': case 'run_to': {
          const tx = standBy(c, tg); if (tx == null) break;
          c.free = move(c, t, tx, b.do === 'run_to'); face(c, c.free, targetX(tg)); act(c, c.free, 'idle', b); break;
        }
        case 'work_at': {
          const tx = standBy(c, tg) ?? c.x; const t1 = move(c, t, tx); face(c, t1, targetX(tg));
          act(c, t1, 'work', b); c.free = t1; break;
        }
        case 'hold': { if (b.item && ITEM_SVG[b.item] && !handOf(c, b.item)) { const other = cast.find(id => id !== c.id && handOf(C[id], b.item)); if (other) release(C[other], b.item); grab(c, b.item, O[b.item] && t > 0.05 ? t : 0); } act(c, t, 'idle', b); break; }
        case 'pick_up': {
          if (b.item && ITEM_SVG[b.item]) {
            if (!O[b.item]) setSeg(b.item, { t0: 0, mode: 'ground', x: clamp(c.x + (c.facing === 'right' ? 0.08 : -0.08), 0.05, 0.95) });
            act(c, t, 'pick_up', b); grab(c, b.item, t + 0.3); c.free = t + 0.6;
          }
          break;
        }
        case 'drop': {
          if (b.item && ensureHeld(c, b.item, t)) { act(c, t, 'pick_up', b); release(c, b.item); setSeg(b.item, { t0: t + 0.25, mode: 'ground', x: clamp(c.x + (c.facing === 'right' ? 0.09 : -0.09), 0.05, 0.95) }); c.free = t + 0.55; }
          break;
        }
        case 'give': {
          const r = C[tg];
          if (!r) { warnings.push('ยื่นของให้ตัวละครที่ไม่ได้อยู่ในฉาก'); break; }
          if (!ensureHeld(c, b.item, t)) { warnings.push('ยื่นของโดยไม่ระบุของ'); break; }
          const t1 = move(c, t, standBy(c, tg)); face(c, t1, r.x);
          const tr = Math.max(t1, r.free); face(r, tr, c.x);
          act(c, t1, 'give', b); act(r, tr + 0.2, 'receive');
          const fromHand = release(c, b.item) || 'r';
          setSeg(b.item, { t0: tr + 0.25, mode: 'fly', from: { char: c.id, hand: fromHand }, to: { char: r.id, hand: !r.hands.r ? 'r' : 'l' }, t1: tr + 0.6, arc: 0.02 });
          grab(r, b.item, tr + 0.6);
          act(c, tr + 0.85, 'idle'); act(r, tr + 0.95, 'idle');
          c.free = tr + 0.85; r.free = Math.max(r.free, tr + 0.95);
          break;
        }
        case 'throw': {
          if (!ensureHeld(c, b.item, t)) { warnings.push('โยนของโดยไม่ระบุของ'); break; }
          const tx = targetX(tg) ?? clamp(c.x + (c.facing === 'right' ? 0.35 : -0.35), 0.05, 0.95);
          face(c, t, tx); act(c, t, 'throw', b);
          const land = clamp(C[tg] ? tx + (tx > c.x ? -0.05 : 0.05) : tx, 0.04, 0.96);
          const th = release(c, b.item) || 'r';
          setSeg(b.item, { t0: t + 0.22, mode: 'fly', from: { char: c.id, hand: th }, to: { x: land, ground: true }, t1: t + 0.9, arc: 0.12, spin: 540 });
          setSeg(b.item, { t0: t + 0.9, mode: 'ground', x: land });
          act(c, t + 0.7, 'idle'); c.free = t + 0.7;
          if (C[tg]) { act(C[tg], Math.max(t + 0.8, C[tg].free), 'surprised', { emote: 'exclaim' }); }
          break;
        }
        case 'eat': {
          if (!ensureHeld(c, b.item, t)) break;
          act(c, t, 'eat', b);
          const eh = release(c, b.item) || 'r';
          setSeg(b.item, { t0: t + 0.3, mode: 'eat', by: c.id, hand: eh, t1: t + 1.0 });
          setSeg(b.item, { t0: t + 1.0, mode: 'hidden' });
          act(c, t + 1.3, 'idle'); c.free = t + 1.3;
          break;
        }
        default: {
          if (tg) face(c, t, targetX(tg));
          act(c, t, BEAT_TO_ACTION[b.do] || 'idle', b);
        }
      }
    }
    // ---- finalize tracks: actions get their end from the next action; the speaker talks while idle
    const tracks = cast.map(id => {
      const c = C[id];
      const acts = c.acts.filter(a => a.start < dur).sort((a, b) => a.start - b.start);
      if (!acts.length || acts[0].start > 0.01) acts.unshift({ start: 0, action: 'idle' });
      for (let k = 0; k < acts.length; k++) acts[k].end = k + 1 < acts.length ? acts[k + 1].start : dur;
      if (scene.speaker === id) for (const a of acts) if (a.action === 'idle') a.action = 'talk';
      if (c.kfs[c.kfs.length - 1].t < dur) c.kfs.push({ t: dur, x: c.x, y: FLOOR, facing: c.facing });
      return { character: id, keyframes: c.kfs, actions: acts, linear: true };
    });
    const objects = Object.values(O).filter(o => o.segs.length).map(o => ({ type: o.type, segs: o.segs.sort((a, b) => a.t0 - b.t0) }));
    // ---- end state for the next scene
    const end = {};
    for (const id of cast) end[id] = { x: +C[id].x.toFixed(3), facing: C[id].facing, hands: { ...C[id].hands } };
    // ---- automatic checks
    const samples = Math.max(4, Math.ceil(dur / 0.25));
    let emptyRun = 0, maxEmpty = 0;
    for (let k = 0; k <= samples; k++) {
      const tt = dur * k / samples;
      const on = tracks.filter(tr => { const x = trackPlacement(tr, tt, 0.36).x; return x > 0.02 && x < 0.98; }).length;
      emptyRun = cast.length && !on ? emptyRun + dur / samples : 0; maxEmpty = Math.max(maxEmpty, emptyRun);
    }
    if (maxEmpty > 0.9) warnings.push(`มีช่วง ${maxEmpty.toFixed(1)} วินาทีที่ไม่มีตัวละครบนจอ`);
    for (const tr of tracks) {
      let off = 0;
      for (let k = 0; k <= samples; k++) { const x = trackPlacement(tr, dur * k / samples, 0.36).x; if (x <= 0.02 || x >= 0.98) off++; }
      if (off / (samples + 1) > 0.6) warnings.push(`${P.characters.find(c => c.id === tr.character)?.name || tr.character} อยู่นอกจอเกือบทั้งฉาก`);
    }
    for (const it of scene.items || []) if (!O[it]) warnings.push(`ไม่มี "${it}" ปรากฏในฉาก`);
    if (!(mo.beats || []).length) warnings.push('ยังไม่มีจังหวะเรื่อง (ใช้ท่าเริ่มต้น)');
    return { tracks, objects, end, warnings, shots: planShots(scene, mo, tracks, dur) };
  }
  const BEAT_TO_ACTION = { talk: 'talk', point: 'point', wave: 'wave', nod: 'nod', shake_head: 'shake_head', think: 'think', surprised: 'surprised', celebrate: 'celebrate', dance: 'dance', sad: 'sad', angry: 'angry', laugh: 'laugh', bow: 'bow', jump: 'jump', sit: 'sit', idle: 'idle' };

  // ---- camera: a shot list per scene (wide, then medium/close-ups on the key moments); editable as motion.shots
  const KEY_BEATS = new Set(['surprised', 'angry', 'laugh', 'celebrate', 'give', 'throw', 'eat', 'point', 'think', 'sad', 'work_at', 'pick_up', 'jump']);
  function planShots(scene, mo, tracks, dur) {
    if (Array.isArray(mo.shots) && mo.shots.length) return mo.shots.slice().sort((a, b) => num(a.t, 0) - num(b.t, 0));
    const shots = [{ t: 0, kind: 'wide' }];
    let last = 0;
    const keys = (mo.beats || []).filter(b => KEY_BEATS.has(b.do) || (b.emote && b.emote !== 'none')).sort((a, b) => a.t - b.t);
    for (const b of keys) {
      if (b.t - last < 1.4 || dur - b.t < 1.1 || shots.length >= 4) continue;
      shots.push({ t: b.t, kind: b.do === 'give' || b.do === 'throw' ? 'two' : (shots.length % 2 ? 'close' : 'medium'), who: b.character, target: b.target });
      last = b.t;
    }
    if (shots.length === 1 && dur > 3.6) {
      const who = scene.speaker !== 'narrator' ? scene.speaker : tracks[0]?.character;
      if (who) shots.push({ t: +(Math.min(dur * 0.5, 2.6)).toFixed(2), kind: 'medium', who });
    }
    return shots;
  }
  function cameraAt(comp, t, places, W, H) {
    const shots = comp?.shots || [{ t: 0, kind: 'wide' }];
    let sh = shots[0], idx = 0;
    shots.forEach((x, k) => { if (num(x.t, 0) <= t) { sh = x; idx = k; } });
    const lt = t - num(sh.t, 0);
    const placeOf = id => places.find(p => p.id === id);
    const a = placeOf(sh.who), b = placeOf(sh.target);
    let z = 1, fx = W / 2, fy = H / 2;
    const head = p => (p.y - p.size * 0.62) * H, chest = p => (p.y - p.size * 0.45) * H;
    if (sh.kind === 'close' && a) { z = 1.42; fx = a.x * W; fy = head(a); }
    else if (sh.kind === 'medium' && a) { z = 1.2; fx = a.x * W; fy = chest(a); }
    else if (sh.kind === 'two' && a) { z = 1.14; fx = (b ? (a.x + b.x) / 2 : a.x) * W; fy = chest(a); }
    else if (sh.kind === 'wide') { z = 1; }
    z = num(sh.zoom, z) * (1 + 0.025 * clamp(lt / 3, 0, 1)); // slow push within every shot
    if (idx === 0 && comp?.first) z *= 1 + 0.12 * (1 - ease(clamp(t / 0.5, 0, 1))); // punch-in on the hook
    fx = clamp(fx, W / (2 * z), W - W / (2 * z)); fy = clamp(fy, H / (2 * z), H - H / (2 * z));
    return { z, e: W / 2 - z * fx, f: H / 2 - z * fy };
  }

  function segAt(o, t) { let s = null; for (const sg of o.segs) if (sg.t0 <= t) s = sg; return s; }

  // Background SVG written by the AI: sanitize, prefix ids and fit it to the stage (cover).
  const bgCache = new Map();
  function backgroundNode(svgText, W, H, prefix) {
    let root = bgCache.get(svgText);
    if (root === undefined) { root = sanitizeSvg(svgText); bgCache.set(svgText, root); }
    if (!root) return null;
    const clone = root.cloneNode(true);
    prefixIds(clone, prefix);
    const vb = (clone.getAttribute('viewBox') || `0 0 ${W} ${H}`).split(/[\s,]+/).map(Number);
    const [vx, vy, vw, vh] = vb.length === 4 && vb[2] > 0 && vb[3] > 0 ? vb : [0, 0, W, H];
    const s = Math.max(W / vw, H / vh);
    const g = document.createElementNS(NS, 'g');
    g.setAttribute('transform', `translate(${((W - vw * s) / 2).toFixed(1)},${(H - vh * s).toFixed(1)}) scale(${s.toFixed(5)}) translate(${-vx},${-vy})`);
    for (const k of [...clone.childNodes]) g.appendChild(k);
    return g;
  }
  function prefixIds(clone, prefix) {
    const idMap = {};
    for (const el of clone.querySelectorAll('[id]')) { const old = el.getAttribute('id'); idMap[old] = `${prefix}-${old}`; el.setAttribute('id', idMap[old]); }
    for (const el of clone.querySelectorAll('*')) {
      for (const a of [...el.attributes]) {
        if (!a.value.includes('#')) continue;
        const v = a.value.replace(/url\(\s*['"]?#([^'")\s]+)['"]?\s*\)/g, (m, id) => (idMap[id] ? `url(#${idMap[id]})` : m)).replace(/^#(.+)$/, (m, id) => (idMap[id] ? '#' + idMap[id] : m));
        if (v !== a.value) el.setAttribute(a.name, v);
      }
    }
    return idMap;
  }

  // ------------------------------------------------------------------ subtitles / timing
  function splitCues(text, dur, aspect) {
    const max = aspect === '16:9' ? 42 : 26;
    const clean = String(text || '').replace(/\s+/g, ' ').trim();
    if (!clean) return [];
    let words;
    try { words = [...new Intl.Segmenter('th', { granularity: 'word' }).segment(clean)].map(s => s.segment); }
    catch { words = clean.split(/(\s+)/); }
    const chunks = []; let cur = '';
    for (const w of words) {
      if (/^\s+$/.test(w) && cur.trim().length >= max * 0.55) { chunks.push(cur.trim()); cur = ''; continue; }
      if ((cur + w).length > max && cur.trim()) { chunks.push(cur.trim()); cur = w.trimStart(); }
      else cur += w;
      if (/[.!?…]$/.test(cur.trim()) && cur.length > max * 0.55) { chunks.push(cur.trim()); cur = ''; }
    }
    if (cur.trim()) chunks.push(cur.trim());
    // a tiny leftover word reads badly on its own: glue it to the previous line
    for (let k = chunks.length - 1; k > 0; k--) if (chunks[k].length < 7 && (chunks[k - 1] + ' ' + chunks[k]).length <= max + 8) { chunks[k - 1] += (clean.includes(chunks[k - 1] + ' ' + chunks[k]) ? ' ' : '') + chunks[k]; chunks.splice(k, 1); }
    const total = chunks.reduce((a, c) => a + c.length, 0) || 1;
    const lead = 0.08, usable = Math.max(0.5, dur - 0.3);
    let t = lead;
    return chunks.map(c => { const d = usable * c.length / total; const cue = { start: +t.toFixed(2), end: +(t + d).toFixed(2), text: c }; t += d; return cue; });
  }
  /** Subtitle chunks from the TTS word timings: exact start/end of every line, text keeps the narration's spacing. */
  function cuesFromWords(text, words, aspect) {
    const max = aspect === '16:9' ? 42 : 26;
    const src = String(text || '');
    let cur = 0;
    const ws = [];
    for (const w of words || []) {
      const k = src.indexOf(w.text, cur);
      if (k < 0) continue;
      ws.push({ ...w, a: k, b: k + w.text.length });
      cur = k + w.text.length;
    }
    if (!ws.length) return null;
    const cues = [];
    let first = 0;
    const flush = last => {
      const a = first === 0 ? 0 : ws[first].a, b = last === ws.length - 1 ? src.length : ws[last].b;
      const txt = src.slice(a, b).replace(/\s+/g, ' ').trim();
      if (txt) cues.push({ start: +ws[first].t.toFixed(2), end: +(ws[last].t + ws[last].d).toFixed(2), text: txt });
      first = last + 1;
    };
    for (let k = 0; k < ws.length; k++) {
      const len = ws[k].b - ws[first].a;
      const next = ws[k + 1];
      const pause = next ? next.t - (ws[k].t + ws[k].d) : 0;
      const punct = /[.!?…,]/.test(src.slice(ws[k].b, next ? next.a : src.length));
      if (!next) { flush(k); break; }
      if (next.b - ws[first].a > max || ((pause > 0.28 || punct) && len >= max * 0.5)) flush(k);
    }
    // a tiny leftover line (one short word) is merged into the previous one
    for (let k = cues.length - 1; k > 0; k--) {
      if (cues[k].text.length < 8 && cues[k - 1].text.length + cues[k].text.length <= max + 8) {
        const joined = src.includes(cues[k - 1].text + ' ' + cues[k].text) ? ' ' : '';
        cues[k - 1].text += joined + cues[k].text; cues[k - 1].end = cues[k].end; cues.splice(k, 1);
      }
    }
    for (let k = 0; k < cues.length - 1; k++) cues[k].end = +Math.max(cues[k].end, Math.min(cues[k + 1].start - 0.02, cues[k].end + 0.4)).toFixed(2);
    return cues;
  }
  const makeCues = s => (s.words && s.words.length && cuesFromWords(s.narration, s.words, P.aspect)) || splitCues(s.narration, Math.max(0.5, (s.duration || estDuration(s)) - 0.35), P.aspect);
  const estDuration = s => Math.max(3, String(s.narration || '').length / 12 + 0.8);
  const sceneDur = s => num(s.duration, 0) > 0 ? s.duration : estDuration(s);
  function timeline() {
    let acc = 0;
    return P.scenes.map((s, i) => { const d = sceneDur(s); const o = { i, start: acc, end: acc + d, dur: d }; acc += d; return o; });
  }
  const totalDur = () => { const tl = timeline(); return tl.length ? tl[tl.length - 1].end : 0; };

  function defaultMotion(scene) {
    const loc = locationOf(scene);
    const spots = (loc?.spots || []).filter(s => s.prop === 'none');
    const cast = (scene.cast && scene.cast.length ? scene.cast : P.characters.slice(0, 1).map(c => c.id));
    return {
      summary: '(ท่าเริ่มต้น — ยังไม่ได้ให้ AI วางจังหวะเรื่อง)', default: true,
      start: cast.map((id, k) => ({ character: id, at: spots[k]?.id || null, facing: 'auto' })),
      beats: cast.filter(id => id !== scene.speaker).map(id => ({ t: 0.6, character: id, do: 'nod' }))
    };
  }

  // ------------------------------------------------------------------ stage rendering
  const stage = { built: -1, insts: [], W: 1080, H: 1920, particles: null, fade: null, cam: null, objs: [] };
  function stageSize() { return P.aspect === '16:9' ? [1920, 1080] : [1080, 1920]; }

  function buildScene(i) {
    const svg = $('#an-stage'); if (!svg) return;
    const [W, H] = stageSize();
    stage.W = W; stage.H = H;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    $('#an-stage-wrap').dataset.aspect = P.aspect;
    svg.textContent = '';
    stage.insts = []; stage.objs = []; stage.built = i;
    const scene = P.scenes[i];
    if (!scene) { svg.innerHTML = `<rect width="${W}" height="${H}" fill="#15171c"/>`; return; }
    const comp = compileScene(i);
    stage.comp = comp;
    const mo = scene.motion || {};
    const bg = mo.background || {};
    svg.innerHTML = `<defs>
      <linearGradient id="an-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${okColor(bg.sky_top, '#8fd3ff')}"/><stop offset="1" stop-color="${okColor(bg.sky_bottom, '#e9f7ff')}"/></linearGradient>
      <linearGradient id="an-floor-shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".18"/></linearGradient>
      <radialGradient id="an-shadow"><stop offset="0" stop-color="#000" stop-opacity=".35"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
    </defs><g id="an-cam"><g id="an-bg">${backgroundSvg(scene, W, H)}</g><g id="an-set"></g><g id="an-shadows"></g><g id="an-chars-layer"></g><g id="an-objs"></g><g id="an-emotes"></g><g id="an-fx"></g></g>
    <rect id="an-fade" width="${W}" height="${H}" fill="#000" opacity="0" pointer-events="none"/>`;
    stage.cam = svg.querySelector('#an-cam');
    stage.fade = svg.querySelector('#an-fade');
    const usingImage = scene.bg && $('#an-use-ai-bg')?.checked !== false;
    const bgText = scene.bg_svg || locationOf(scene)?.bg_svg;
    if (!usingImage && bgText) {
      const node = backgroundNode(bgText, W, H, `bg${i}-${uid()}`);
      if (node) { const bgG = svg.querySelector('#an-bg'); bgG.textContent = ''; bgG.appendChild(node); }
    }
    // set pieces from the stage layout, standing on the floor
    const cs = charScale(H);
    propScale();
    const setG = svg.querySelector('#an-set');
    for (const sp of locationOf(scene)?.spots || []) {
      const def = SETPIECE[sp.prop];
      if (!def) continue;
      const g = mkEl('g', { transform: `translate(${(sp.x * W).toFixed(1)},${(FLOOR * H).toFixed(1)}) scale(${(cs * PROP_SCALE).toFixed(4)})` });
      g.innerHTML = `<ellipse cx="0" cy="0" rx="${def[0] * 1.05}" ry="${def[0] * 0.16}" fill="#000" opacity=".22"/>${def[1]}`;
      setG.appendChild(g);
    }
    const layer = svg.querySelector('#an-chars-layer');
    const shadows = svg.querySelector('#an-shadows');
    const defSize = defSizeFor();
    let tracks = comp ? comp.tracks.filter(tr => P.characters.some(c => c.id === tr.character)) : [];
    if (comp && comp.legacy) {
      const fallback = compileBeats(scene, defaultMotion(scene), locationOf(scene) || { spots: [] }, sceneDur(scene), null).tracks;
      for (const id of (scene.cast || [])) if (!tracks.some(tr => tr.character === id)) { const f = fallback.find(x => x.character === id); if (f) tracks.push(f); }
    }
    for (const tr of tracks) {
      const c = P.characters.find(x => x.id === tr.character);
      const inst = instantiate(c, `s${i}-${c.id}-${uid()}`);
      const sh = mkEl('ellipse', { fill: 'url(#an-shadow)' });
      shadows.appendChild(sh);
      layer.appendChild(inst.g);
      const em = mkEl('g');
      svg.querySelector('#an-emotes').appendChild(em);
      stage.insts.push({ inst, track: tr, char: c, shadow: sh, emote: em, emoteKey: '', seed: (Math.abs(hash(c.id)) % 100) / 37, defSize });
    }
    const objLayer = svg.querySelector('#an-objs');
    stage.objLayer = objLayer;
    for (const o of (comp?.objects || [])) {
      if (!ITEM_SVG[o.type]) continue;
      const g = mkEl('g', { 'data-item': o.type });
      g.innerHTML = ITEM_SVG[o.type];
      objLayer.appendChild(g);
      stage.objs.push({ o, g, holder: stage.insts.find(x => x.char.id === o.holder) || null, defSize });
    }
    // particles
    const fx = svg.querySelector('#an-fx');
    const kind = bg.particles && bg.particles !== 'none' ? bg.particles : '';
    stage.particles = null;
    if (kind && !(scene.bg && kind === 'stars')) {
      const n = { rain: 70, snow: 60, sparkles: 26, leaves: 18, dust: 30, stars: 40 }[kind] || 0;
      const items = [];
      for (let k = 0; k < n; k++) {
        const el = document.createElementNS(NS, kind === 'rain' ? 'line' : (kind === 'leaves' ? 'ellipse' : 'circle'));
        const r = (hash(kind + k) >>> 0) / 4294967296;
        const r2 = (hash(k + kind) >>> 0) / 4294967296;
        if (kind === 'rain') { el.setAttribute('x1', 0); el.setAttribute('y1', 0); el.setAttribute('x2', -8); el.setAttribute('y2', 46); el.setAttribute('stroke', '#cfe3ff'); el.setAttribute('stroke-width', 3); el.setAttribute('opacity', 0.55); }
        else if (kind === 'leaves') { el.setAttribute('rx', 14); el.setAttribute('ry', 7); el.setAttribute('fill', ['#e0892f', '#c9542b', '#e8b93a'][k % 3]); }
        else { el.setAttribute('r', kind === 'snow' ? 6 + r * 6 : (kind === 'dust' ? 3 + r * 3 : 4 + r * 4)); el.setAttribute('fill', kind === 'dust' ? '#fff3d0' : '#fff'); el.setAttribute('opacity', kind === 'dust' ? 0.45 : 0.85); }
        fx.appendChild(el); items.push({ el, r, r2 });
      }
      stage.particles = { kind, items };
    }
  }

  const CARRY_ACTIONS = new Set(['idle', 'talk', 'nod', 'shake_head', 'walk', 'sad', 'bow', 'jump', 'surprised', 'laugh', 'angry']);
  function renderAt(T) {
    const tl = timeline();
    if (!tl.length) { if (stage.built !== -2) { buildScene(-1); stage.built = -2; } setSub(''); updateClock(0); return; }
    T = clamp(T, 0, tl[tl.length - 1].end - 0.0001);
    let seg = tl.find(s => T >= s.start && T < s.end) || tl[tl.length - 1];
    if (stage.built !== seg.i) buildScene(seg.i);
    const scene = P.scenes[seg.i];
    const t = T - seg.start;
    const { W, H } = stage;
    const mo = scene.motion || {};
    // objects that are held go into the holder's hand before the pose is applied
    const instOf = id => stage.insts.find(x => x.char.id === id);
    const held = new Map();
    for (const ob of stage.objs) {
      if (!ob.o.segs) continue;
      const sg = segAt(ob.o, t);
      ob.seg = sg;
      if (sg && sg.mode === 'held' && instOf(sg.by)) {
        const hd = sg.hand === 'l' ? 'l' : 'r', it = instOf(sg.by), dest = it.inst.arms[hd].held;
        if (ob.g.parentNode !== dest) dest.appendChild(ob.g);
        ob.g.removeAttribute('transform');
        ob.g.setAttribute('opacity', 1);
        held.set(sg.by + '|' + hd, ob.o.type);
      } else if (ob.g.parentNode !== stage.objLayer) stage.objLayer.appendChild(ob.g);
    }
    // characters
    const env = rt.envelopes.get(scene.id);
    const envVal = env ? env[Math.min(env.length - 1, Math.floor(t * 30))] || 0 : 0;
    const cueNow = (scene.cues || []).some(c => t >= c.start && t <= c.end);
    const places = stage.insts.map(it => trackPlacement(it.track, t, it.defSize));
    // keep characters from standing inside each other (on screen they must stay readable)
    for (let pass = 0; pass < 3; pass++) for (let a = 0; a < places.length; a++) for (let b = a + 1; b < places.length; b++) {
      const pa = places[a], pb = places[b], minGap = (pa.size + pb.size) * (P.aspect === '16:9' ? 0.3 : 0.5);
      const inside = v => v.x > 0.02 && v.x < 0.98;
      if (!inside(pa) || !inside(pb)) continue;
      const d = pb.x - pa.x;
      if (Math.abs(d) < minGap) { const push = (minGap - Math.abs(d)) / 2 * (d >= 0 ? 1 : -1); pa.x = clamp(pa.x - push, 0.08, 0.92); pb.x = clamp(pb.x + push, 0.08, 0.92); }
    }
    stage.insts.forEach((it, idx) => { it._place = places[idx]; places[idx].id = it.char.id; });
    // camera: shot list (wide / medium / close-up / two-shot) that follows the characters
    if (stage.comp) stage.comp.first = seg.i === 0 && P.hookOn !== false && !!P.hook;
    const camv = cameraAt(stage.comp, t, places, W, H);
    stage.cam?.setAttribute('transform', `matrix(${camv.z.toFixed(4)},0,0,${camv.z.toFixed(4)},${camv.e.toFixed(1)},${camv.f.toFixed(1)})`);
    stage.camParams = camv;
    for (const it of stage.insts) {
      const pose = trackPose(it.track, t);
      const place = it._place;
      const hr = held.get(it.char.id + '|r'), hl = held.get(it.char.id + '|l');
      if (CARRY_ACTIONS.has(pose.action)) {
        // hold the item out beside the body so the arm stays visible (folding it over the costume hides the arm)
        if (hr && gripOf(hr)[2] === 'carry') { pose.aR = 30; pose.eR = 32; }
        if (hl && gripOf(hl)[2] === 'carry') { pose.aL = 30; pose.eL = 32; }
      }
      let mouth = 0;
      if (scene.speaker === it.char.id) mouth = env ? clamp((envVal - 0.12) * 1.6, 0, 1) : (cueNow ? Math.abs(Math.sin(t * 15)) * 0.8 : 0);
      else if (pose.action === 'talk') mouth = Math.abs(Math.sin(t * 14 + it.seed)) * 0.7;
      applyPose(it.inst, pose, place, W, H, mouth, t, it.seed);
      const sw = place.size * H * 0.28, lift = Math.max(0, -pose.y) / 300;
      it.shadow.setAttribute('cx', place.x * W); it.shadow.setAttribute('cy', place.y * H);
      it.shadow.setAttribute('rx', (sw * (1 - lift * 0.5)).toFixed(1)); it.shadow.setAttribute('ry', (sw * 0.18).toFixed(1));
      // emote icon above the head
      const ek = pose.emote ? pose.emote + '|' + pose.actStart : '';
      if (ek !== it.emoteKey) { it.emote.innerHTML = pose.emote && EMOTE_SVG[pose.emote] ? EMOTE_SVG[pose.emote] : ''; it.emoteKey = ek; }
      if (pose.emote) {
        const top = markerPos(it.inst.marks.top);
        if (top) {
          const lt = t - pose.actStart, pop = lt < 0.25 ? Math.sin(clamp(lt / 0.25, 0, 1) * Math.PI * 0.75) * 1.25 : 1;
          const ecs = (place.size * H / 280) * 1.3 * pop;
          it.emote.setAttribute('transform', `translate(${(top.x + 18 * ecs * (place.facing === 'left' ? -1 : 1)).toFixed(1)},${(top.y + Math.sin(t * 4) * 6).toFixed(1)}) scale(${ecs.toFixed(3)})`);
        }
      }
    }
    // free objects: on the ground, flying between hands/places, or being eaten
    const cs = charScale(H);
    const handPos = (id, hd) => { const it = instOf(id); return it ? markerPos(hd === 'l' ? it.inst.marks.handL : it.inst.marks.hand) : null; };
    const worldOf = p => p.char ? handPos(p.char, p.hand) : { x: p.x * W, y: p.ground ? FLOOR * H - 14 * cs : num(p.y, 0.6) * H };
    for (const ob of stage.objs) {
      if (!ob.o.segs) { // legacy keyframe objects
        const st = objectState(ob.o, t, ob.holder);
        if (!st || st.opacity <= 0.01) { ob.g.setAttribute('opacity', 0); continue; }
        ob.g.setAttribute('opacity', st.opacity.toFixed(2));
        ob.g.setAttribute('transform', `translate(${st.x.toFixed(1)},${st.y.toFixed(1)}) rotate(${st.rotate.toFixed(1)}) scale(${(cs * clamp(st.scale, 0.2, 4)).toFixed(3)})`);
        continue;
      }
      const sg = ob.seg;
      if (!sg || sg.mode === 'hidden') { ob.g.setAttribute('opacity', 0); continue; }
      if (sg.mode === 'held' && instOf(sg.by)) continue;
      let x, y, rot = 0, sc = cs, op = 1;
      if (sg.mode === 'ground') { x = sg.x * W; y = FLOOR * H - 14 * cs; rot = ob.o.type.includes('sword') || ob.o.type === 'spear' ? 80 : 0; }
      else if (sg.mode === 'fly') {
        const a = worldOf(sg.from), b = worldOf(sg.to);
        if (!a || !b) { ob.g.setAttribute('opacity', 0); continue; }
        const kk = clamp((t - sg.t0) / Math.max(0.05, sg.t1 - sg.t0), 0, 1);
        x = lerp(a.x, b.x, kk); y = lerp(a.y, b.y, kk) - Math.sin(Math.PI * kk) * H * num(sg.arc, 0.05);
        rot = num(sg.spin, 0) * kk;
      } else if (sg.mode === 'eat') {
        const a = handPos(sg.by, sg.hand), it = instOf(sg.by), b = it ? markerPos(it.inst.marks.mouth) : null;
        if (!a || !b) { ob.g.setAttribute('opacity', 0); continue; }
        const kk = clamp((t - sg.t0) / Math.max(0.05, sg.t1 - sg.t0), 0, 1);
        x = lerp(a.x, b.x, kk); y = lerp(a.y, b.y, kk); sc = cs * (1 - 0.7 * kk); op = 1 - kk * 0.9;
      } else { ob.g.setAttribute('opacity', 0); continue; }
      ob.g.setAttribute('opacity', op.toFixed(2));
      ob.g.setAttribute('transform', `translate(${x.toFixed(1)},${y.toFixed(1)}) rotate(${rot.toFixed(1)}) scale(${sc.toFixed(3)})`);
    }
    // particles
    if (stage.particles) {
      const { kind, items } = stage.particles;
      for (const p of items) {
        let x, y, rot = 0, op = null;
        if (kind === 'rain') { y = ((p.r2 * H + T * 1900) % (H + 100)) - 50; x = (p.r * W * 1.2) % W; }
        else if (kind === 'snow') { y = ((p.r2 * H + T * 140 * (0.6 + p.r)) % (H + 40)) - 20; x = p.r * W + Math.sin(T * 1.3 + p.r * 9) * 40; }
        else if (kind === 'leaves') { y = ((p.r2 * H + T * 170 * (0.6 + p.r)) % (H + 40)) - 20; x = (p.r * W + T * 60) % W + Math.sin(T * 2 + p.r * 7) * 50; rot = T * 120 * (p.r - 0.5) * 4; }
        else if (kind === 'dust') { x = (p.r * W + T * 25 * (p.r2 - 0.5)) % W; y = p.r2 * H * 0.85 + Math.sin(T * 0.7 + p.r * 9) * 30; }
        else { x = p.r * W; y = p.r2 * H * (kind === 'stars' ? 0.55 : 0.9); op = (0.25 + 0.75 * Math.abs(Math.sin(T * (1.5 + p.r * 3) + p.r2 * 9))).toFixed(2); }
        p.el.setAttribute('transform', `translate(${x.toFixed(1)},${y.toFixed(1)}) rotate(${rot.toFixed(1)})`);
        if (op) p.el.setAttribute('opacity', op);
      }
    }
    // scene transition fade
    let fade = 0;
    if (seg.i > 0 && t < 0.14) fade = 1 - t / 0.14;
    if (seg.i < tl.length - 1 && seg.dur - t < 0.14) fade = Math.max(fade, 1 - (seg.dur - t) / 0.14);
    stage.fade?.setAttribute('opacity', (fade * 0.85).toFixed(2));
    // hook title card on top of the first seconds
    stage.hookState = hookState(T);
    const hk = $('#an-hook');
    if (hk) {
      const hs = stage.hookState;
      if (hs) { if (hk.textContent !== hs.text) hk.textContent = hs.text; hk.style.opacity = hs.op.toFixed(2); hk.style.transform = `translate(-50%,0) translate(${hs.dx.toFixed(1)}px,0) scale(${hs.sc.toFixed(3)}) rotate(${hs.rot.toFixed(2)}deg)`; }
      else if (hk.style.opacity !== '0') hk.style.opacity = '0';
    }
    // subtitle + ui
    const cue = (scene.cues || []).find(c => t >= c.start && t <= c.end + 0.15);
    setSub(cue ? cue.text : '');
    $('#an-scene-badge').textContent = `ฉาก ${seg.i + 1}/${tl.length}`;
    if (seg.i !== rt.active && player.playing && player.mode === 'all') selectScene(seg.i, { seek: false, scroll: false });
    updateClock(T);
  }

  function hookState(T) {
    if (P.hookOn === false || !P.hook || T > 2.6) return null;
    const pop = T < 0.3 ? 1.8 - 0.95 * ease(T / 0.3) : (T < 0.45 ? 0.85 + 0.15 * ease((T - 0.3) / 0.15) : 1);
    const shake = T > 0.3 && T < 0.6 ? Math.sin(T * 90) * 6 * (0.6 - T) / 0.3 : 0;
    const op = T < 0.08 ? T / 0.08 : (T > 2.2 ? Math.max(0, 1 - (T - 2.2) / 0.4) : 1);
    return { text: P.hook, sc: pop, dx: shake, rot: -2 + shake * 0.2, op };
  }
  let lastSub = null;
  function setSub(s) { if (s !== lastSub) { $('#an-sub').textContent = s; lastSub = s; } }
  function updateClock(T) {
    const tot = totalDur();
    $('#an-time').textContent = `${fmt(T)} / ${fmt(tot)}`;
    const ph = $('#an-timeline .playhead');
    if (ph) ph.style.left = tot ? `${(T / tot) * 100}%` : '0';
  }

  // ------------------------------------------------------------------ audio + player
  let actx = null;
  const ctx = () => (actx ||= new (window.AudioContext || window.webkitAudioContext)());
  const player = { playing: false, T: 0, t0: 0, from: 0, sources: [], raf: 0, loop: false, range: null };

  async function decodeScene(scene) {
    if (!scene.audio || !scene.audio.b64) return null;
    if (rt.buffers.has(scene.id)) return rt.buffers.get(scene.id);
    const bin = atob(scene.audio.b64); const u8 = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    const buf = await ctx().decodeAudioData(u8.buffer);
    rt.buffers.set(scene.id, buf);
    // loudness envelope at 30 fps for lip sync
    const data = buf.getChannelData(0), win = Math.floor(buf.sampleRate / 30), n = Math.ceil(data.length / win);
    const env = new Float32Array(n); let peak = 0.0001;
    for (let f = 0; f < n; f++) { let sum = 0; const s0 = f * win, s1 = Math.min(data.length, s0 + win); for (let j = s0; j < s1; j += 4) sum += data[j] * data[j]; env[f] = Math.sqrt(sum / Math.max(1, (s1 - s0) / 4)); peak = Math.max(peak, env[f]); }
    for (let f = 0; f < n; f++) env[f] = env[f] / peak;
    rt.envelopes.set(scene.id, env);
    return buf;
  }

  // ---- sound effects derived from what happens on screen
  const EMOTE_SFX = { exclaim: 'ding', question: 'boing', heart: 'chime', idea: 'bling', sweat: 'drip', anger: 'grr', zzz: 'zzz', music: 'chime', sparkle: 'bling', tears: 'drip', dots: 'pop', skull: 'slam' };
  const ACTION_SFX = { surprised: 'boing', jump: 'boing', celebrate: 'chime', throw: 'whoosh', pick_up: 'pop', give: 'pop', eat: 'crunch', angry: 'grr', laugh: 'pop' };
  function sceneSfx(i) {
    const comp = compileScene(i), out = [];
    if (!comp) return out;
    if (i > 0) out.push({ t: 0, type: 'swoosh_soft', vol: 0.8 });
    for (const tr of comp.tracks || []) {
      for (const a of tr.actions || []) {
        if (ACTION_SFX[a.action]) out.push({ t: a.start + (a.action === 'throw' ? 0.2 : 0), type: ACTION_SFX[a.action], vol: 0.9 });
        if (a.emote && EMOTE_SFX[a.emote]) out.push({ t: a.start + 0.05, type: EMOTE_SFX[a.emote], vol: 0.8 });
        if (a.action === 'work') for (let n = 1; a.start + n / 1.5 < a.end; n++) out.push({ t: a.start + n / 1.5 - 0.02, type: 'hammer', vol: 0.8 });
        if (a.action === 'walk' || a.action === 'run') { const step = a.action === 'run' ? 1 / 6.2 : 1 / 3.8; for (let x = a.start + step / 2; x < a.end; x += step) out.push({ t: x, type: 'step', vol: 0.7 }); }
      }
    }
    for (const o of comp.objects || []) {
      const segs = o.segs || [];
      segs.forEach((sg, k) => {
        if (sg.mode === 'fly' && num(sg.spin, 0)) out.push({ t: sg.t0, type: 'whoosh', vol: 0.7 });
        if (sg.mode === 'ground' && segs[k - 1]?.mode === 'fly') out.push({ t: sg.t0, type: 'thud', vol: 0.9 });
        if (sg.mode === 'held' && segs[k - 1]?.mode === 'fly' && /coin|money|treasure/.test(o.type)) out.push({ t: sg.t0, type: 'coin', vol: 0.9 });
      });
    }
    return out.sort((a, b) => a.t - b.t);
  }
  function timelineSfx() {
    if (P.sfx === false || !window.AnimAudio) return [];
    const tl = timeline(), all = [];
    for (const seg of tl) for (const e of sceneSfx(seg.i)) if (e.t < seg.dur) all.push({ ...e, t: seg.start + e.t });
    return all;
  }
  const musicStyle = () => (P.music === 'none' || !window.AnimAudio ? null : (P.music && P.music !== 'auto' ? P.music : AnimAudio.styleForMood(P.mood)));

  function stopSources() {
    for (const s of player.sources) { try { s.stop(); } catch {} }
    player.sources = [];
    if (player.bus) { try { player.bus.disconnect(); } catch {} player.bus = null; }
  }
  /** mode 'scene' plays only the selected scene; 'all' plays every scene back to back. */
  /** mode 'scene' plays only the selected scene; 'all' plays every scene back to back.
   *  Audio (voice, sfx, music) is scheduled in a rolling ~20 s window so long stories don't flood Web Audio. */
  const AHEAD = 20;
  async function play(from, mode = 'all') {
    stopSources();
    const gen = player.gen = (player.gen || 0) + 1;
    const tl = timeline(); if (!tl.length) return;
    if (mode === 'scene' && !tl[rt.active]) selectScene(0, { seek: false, scroll: false });
    player.mode = mode;
    player.loop = $('#an-loop-scene').checked;
    player.range = mode === 'scene' ? [tl[rt.active].start, tl[rt.active].end] : [0, tl[tl.length - 1].end];
    if (from == null || from < player.range[0] || from >= player.range[1] - 0.05) from = player.range[0];
    const c = ctx(); await c.resume();
    if (gen !== player.gen) return;
    player.bus = c.createGain(); player.bus.connect(c.destination);
    player.fx = null;
    if (window.AnimAudio) { player.fx = c.createGain(); player.fx.gain.value = 0.55; player.fx.connect(player.bus); }
    player.sfxList = null; player.music = musicStyle(); player.tl = tl;
    player.schedTo = from; player.scheduling = null;
    // decode the voices of the first window before the clock starts
    for (const seg of tl) if (seg.end > from && seg.start < from + AHEAD && seg.start < player.range[1]) await decodeScene(P.scenes[seg.i]).catch(() => null);
    if (gen !== player.gen) return;
    player.from = from; player.t0 = c.currentTime + 0.08; player.playing = true;
    await scheduleAhead(gen, from);
    updatePlayButtons();
    cancelAnimationFrame(player.raf);
    const tick = () => {
      if (!player.playing || gen !== player.gen) return;
      const T = player.from + Math.max(0, ctx().currentTime - player.t0);
      if (T >= player.range[1]) { if (player.loop) { play(player.range[0], player.mode); return; } pause(player.range[0]); return; }
      if (player.schedTo < player.range[1] && T + AHEAD / 2 > player.schedTo && !player.scheduling) scheduleAhead(gen, T);
      player.T = T; renderAt(T);
      player.raf = requestAnimationFrame(tick);
    };
    tick();
  }
  /** Schedule voice/sfx/music for [player.schedTo, T + AHEAD). */
  function scheduleAhead(gen, T) {
    const run = (async () => {
      const c = ctx(), a = player.schedTo, b = Math.min(player.range[1], T + AHEAD);
      if (b <= a) return;
      const at = t => player.t0 + (t - player.from);
      for (const seg of player.tl) {
        if (seg.start >= b || seg.end <= a || seg.start >= player.range[1]) continue;
        // a scene's voice is started by the window that contains its start (or the first window, mid-scene)
        if (seg.start < a && a !== player.from) continue;
        const buf = await decodeScene(P.scenes[seg.i]).catch(() => null);
        if (gen !== player.gen || !player.playing) return;
        if (!buf) continue;
        const off = Math.max(0, a - seg.start);
        if (off >= buf.duration) continue;
        const src = c.createBufferSource(); src.buffer = buf; src.connect(player.bus);
        src.start(Math.max(c.currentTime, at(Math.max(seg.start, a))), off);
        player.sources.push(src);
      }
      if (player.fx) {
        if (!player.sfxList) player.sfxList = timelineSfx().filter(e => e.t < player.range[1]);
        const evs = player.sfxList.filter(e => e.t >= a - 0.01 && e.t < b);
        AnimAudio.scheduleSfx(c, player.fx, evs, at(a), a);
        if (player.music) AnimAudio.scheduleMusic(c, player.bus, player.music, a, b, at(a), a === player.from);
      }
      player.schedTo = b;
    })().finally(() => { if (player.scheduling === run) player.scheduling = null; });
    player.scheduling = run;
    return run;
  }
  function pause(at) {
    player.playing = false; player.gen = (player.gen || 0) + 1; stopSources(); cancelAnimationFrame(player.raf);
    if (at != null) player.T = at;
    updatePlayButtons();
    renderAt(player.T);
  }
  function updatePlayButtons() {
    const on = m => player.playing && player.mode === m;
    $('#an-play-scene').textContent = on('scene') ? '❚❚ หยุด' : `▶ เล่นฉากนี้${rt.active >= 0 ? ` (${rt.active + 1})` : ''}`;
    $('#an-play').textContent = on('all') ? '❚❚ หยุด' : '▶▶ เล่นทั้งเรื่อง';
  }
  function toggle(mode) {
    if (player.playing && player.mode === mode) { pause(); return; }
    const tl = timeline();
    const seg = tl[rt.active];
    // in scene mode resume inside the selected scene, otherwise start it from the top
    const from = mode === 'scene' ? (seg && player.T > seg.start && player.T < seg.end - 0.05 ? player.T : seg?.start) : player.T;
    play(from, mode);
  }
  function seek(T) {
    player.T = T;
    if (!player.playing) { renderAt(T); return; }
    const seg = timeline().find(s => T >= s.start && T < s.end);
    if (player.mode === 'scene' && seg) selectScene(seg.i, { seek: false, scroll: false });
    play(T, player.mode);
  }

  // ------------------------------------------------------------------ UI: timeline
  function renderTimeline() {
    const el = $('#an-timeline'); const tl = timeline(); const tot = totalDur() || 1;
    el.innerHTML = tl.map(s => `<div class="seg${P.scenes[s.i].audio ? '' : ' nov'}${s.i === rt.active ? ' active' : ''}" data-i="${s.i}" style="flex:${(s.dur / tot).toFixed(4)}">${s.i + 1}</div>`).join('') + '<div class="playhead"></div>';
    updateClock(player.T);
  }

  // ------------------------------------------------------------------ UI: characters
  const miniLoops = [];
  const CHAR_STYLE_OPTS = [['stick', 'Stick figure'], ['flat', 'Flat คนจริง'], ['doodle', 'Doodle'], ['animal', 'สัตว์']];
  const KIND_OPTS = [['', 'ชนิด: ให้ AI ดู'], ['male', 'ผู้ชาย'], ['female', 'ผู้หญิง'], ['boy', 'เด็กชาย'], ['girl', 'เด็กหญิง'], ['animal', 'สัตว์ยืน 2 ขา'], ['animal4', 'สัตว์ 4 ขา (ธรรมชาติ)'], ['object', 'สิ่งของ'], ['creature', 'สัตว์ในจินตนาการ']];
  const styleLabel = v => (CHAR_STYLE_OPTS.find(o => o[0] === v) || [])[1] || '';
  function renderChars() {
    const box = $('#an-chars'); miniLoops.length = 0;
    if (!P.characters.length) { box.innerHTML = '<div class="an-empty">ยังไม่มีตัวละคร — เริ่มจากขั้นที่ 01</div>'; return; }
    box.innerHTML = P.characters.map((c, i) => `
      <div class="an-char" data-i="${i}">
        <div class="an-char-stage">${c.svg ? `<svg viewBox="-30 -45 260 345" xmlns="${NS}"></svg>` : `<div class="an-char-wait">${c._busy ? 'AI กำลังวาดตัวละคร…' : 'ยังไม่มีโค้ดตัวละคร<br>กด "สร้างโค้ด"'}</div>`}</div>
        <input class="an-char-name" data-f="name" value="${esc(c.name)}" title="ชื่อ">
        <textarea data-f="description" title="รูปลักษณ์ (ภาษาอังกฤษจะได้ผลดีที่สุด)">${esc(c.description)}</textarea>
        <div class="an-row">
          <button data-act="gen" ${c._busy ? 'disabled' : ''}>${c.svg ? 'วาดใหม่' : 'สร้างโค้ด'}</button>
          <select data-act="pose" title="ทดสอบท่า">${['idle', 'walk', 'talk', 'wave', 'jump', 'run', 'think', 'celebrate', 'dance', 'surprised', 'angry', 'sad', 'bow', 'work', 'sit'].map(a => `<option ${a === (c._pose || 'talk') ? 'selected' : ''}>${a}</option>`).join('')}</select>
          <button data-act="code">โค้ด</button>
          <select data-f="kind" title="ชนิดตัวละคร (มีผลตอนกดวาดใหม่)">${KIND_OPTS.map(([v, l]) => `<option value="${v}" ${(c.kind || '') === v ? 'selected' : ''}>${l}</option>`).join('')}</select>
          <select data-f="style" title="สไตล์ตัวละครตัวนี้ (มีผลตอนกดวาดใหม่)"><option value="">ตามโปรเจกต์</option>${CHAR_STYLE_OPTS.map(([v, l]) => `<option value="${v}" ${c.style === v ? 'selected' : ''}>${l}</option>`).join('')}</select>
          ${c.svg ? '<button data-act="lib-save" title="เก็บเข้าคลังตัวละคร ใช้ซ้ำในตอนต่อไป">เก็บเข้าคลัง</button>' : ''}
        </div>
        <input data-f="_feedback" placeholder="สั่งแก้ เช่น ใส่หมวกโจรสลัด ถือดาบ" value="${esc(c._feedback || '')}">
        ${c._missing && c._missing.length ? `<div class="an-warn">ขาดชิ้นส่วน: ${esc(c._missing.join(', '))} (บางส่วนจะไม่ขยับ)</div>` : ''}
        <div class="an-code-box" ${c._showCode ? '' : 'hidden'}><textarea class="an-code" data-f="svg" spellcheck="false">${esc(c.svg)}</textarea><div class="an-row"><button data-act="apply-code">ใช้โค้ดนี้</button></div></div>
      </div>`).join('');
    box.querySelectorAll('.an-char').forEach(card => {
      const c = P.characters[+card.dataset.i];
      const svg = card.querySelector('.an-char-stage svg');
      if (svg && c.svg) {
        const inst = instantiate(c, `mini-${c.id}-${uid()}`);
        svg.appendChild(inst.g);
        miniLoops.push({ c, inst });
      }
    });
    startMiniLoop();
  }
  let miniRaf = 0;
  function startMiniLoop() {
    cancelAnimationFrame(miniRaf);
    const step = () => {
      if (!isVisible() || !miniLoops.length) { miniRaf = 0; return; }
      const t = performance.now() / 1000;
      for (const m of miniLoops) {
        const a = m.c._pose || 'talk';
        const pose = poseFor(a, t, 1); pose.expression = 'neutral'; pose.action = a;
        const walkX = (a === 'walk' || a === 'run') ? 0 : 0;
        applyPose(m.inst, pose, { x: (100 + walkX) / 200, y: 296 / 300, size: 280 / 300, facing: 'right' }, 200, 300, a === 'talk' ? Math.abs(Math.sin(t * 14)) * 0.8 : 0, t, 0.3);
      }
      miniRaf = requestAnimationFrame(step);
    };
    miniRaf = requestAnimationFrame(step);
  }

  async function genCharacter(i) {
    const c = P.characters[i]; if (!c || c._busy) return;
    c._busy = true; renderChars();
    try {
      const j = await api('/api/anim/character', { character: { name: c.name, role: c.role, kind: c.kind || '', description: c.description }, feedback: c._feedback || '', style: c.style || P.charStyle || 'stick', source_work: P.sourceWork || '' });
      c.svg = j.svg; c.drawnStyle = j.style; c._missing = j.missing || []; rt.charCache.delete(c.id);
      stage.built = -1; renderAt(player.T); scheduleSave();
    } catch (e) { toast('สร้างตัวละครไม่สำเร็จ: ' + e.message); throw e; }
    finally { c._busy = false; renderChars(); }
  }

  // ------------------------------------------------------------------ UI: scenes
  function chip(label, state) { return `<span class="an-chip ${state || ''}">${label}</span>`; }
  const sceneWarnings = i => { try { const c = compileScene(i); const w = (c && c.warnings) || []; const s = P.scenes[i]; return (s.audio ? [] : ['ยังไม่มีเสียงพากย์']).concat(w); } catch (e) { return ['คำนวณท่าทางไม่ได้: ' + e.message]; } };
  function sceneChips(s) {
    const st = s._status || {};
    const nw = sceneWarnings(P.scenes.indexOf(s)).length;
    return (nw ? chip(`⚠ ${nw}`, 'err') : chip('✓ ตรวจแล้ว', 'ok')) + chip(st.voice === 'busy' ? 'เสียง…' : (s.audio ? (s._voiceStale ? 'เสียงเก่า' : 'เสียง ✓') : 'เสียง'), st.voice === 'busy' ? 'busy' : st.voice === 'err' ? 'err' : (s.audio && !s._voiceStale ? 'ok' : (s._voiceStale ? 'err' : '')))
      + chip(st.motion === 'busy' ? 'ท่าทาง…' : (s.motion ? 'ท่าทาง ✓' : 'ท่าทาง'), st.motion === 'busy' ? 'busy' : st.motion === 'err' ? 'err' : (s.motion ? 'ok' : ''))
      + chip(st.bg === 'busy' ? 'ฉาก…' : (s.bg || s.bg_svg ? 'ฉากหลัง ✓' : 'ฉากหลัง'), st.bg === 'busy' ? 'busy' : st.bg === 'err' ? 'err' : (s.bg || s.bg_svg ? 'ok' : ''));
  }
  function speakerOptions(s) {
    return [`<option value="narrator" ${s.speaker === 'narrator' ? 'selected' : ''}>ผู้บรรยาย</option>`]
      .concat(P.characters.map(c => `<option value="${esc(c.id)}" ${s.speaker === c.id ? 'selected' : ''}>${esc(c.name)} พูด</option>`)).join('');
  }
  function renderScenes() {
    const box = $('#an-scenes');
    if (!P.scenes.length) { box.innerHTML = '<div class="an-empty">ยังไม่มีฉาก — เริ่มจากขั้นที่ 01</div>'; renderTimeline(); return; }
    renderLocations();
    if (boardView) setTimeout(renderBoard, 0);
    box.innerHTML = P.scenes.map((s, i) => `
      <div class="an-scene${i === rt.active ? ' active' : ''}" data-i="${i}">
        <div class="an-scene-head" data-act="select"><span class="an-scene-num">${i + 1}</span><span class="an-scene-text">${esc(s.narration)}</span><span class="an-chips">${sceneChips(s)}</span><button class="an-mini" data-act="play-scene" title="ดูฉากนี้">▶</button></div>
        <div class="an-scene-body">
          ${sceneWarnings(i).length ? `<div class="an-warns">${sceneWarnings(i).map(w => `<div>⚠ ${esc(w)}</div>`).join('')}</div>` : ''}
          ${s.visual_beat ? `<label>ภาพที่คนดูต้องเห็น</label><div class="an-beat">${esc(s.visual_beat)}${(s.items || []).length ? ` · ของในฉาก: ${esc(s.items.join(', '))}` : ''}</div>` : ''}
          <label>คำพากย์ (แก้แล้วกด "สร้างเสียงใหม่")</label>
          <textarea data-f="narration">${esc(s.narration)}</textarea>
          <div class="an-two">
            <div><label>ผู้พูด</label><select data-f="speaker">${speakerOptions(s)}</select>${(P.locations || []).length ? `<label>สถานที่</label><select data-f="location">${(P.locations || []).map(l => `<option value="${esc(l.id)}" ${l.id === s.location ? 'selected' : ''}>${esc(l.id)}</option>`).join('')}</select>` : ''}</div>
            <div><label>ตัวละครในฉาก</label><div class="an-row">${P.characters.map(c => `<label class="an-check"><input type="checkbox" data-cast="${esc(c.id)}" ${(s.cast || []).includes(c.id) ? 'checked' : ''}> ${esc(c.name)}</label>`).join('')}</div></div>
          </div>
          <div class="an-cues">${(s.cues || []).map(c => `<span><b>${c.start.toFixed(1)}s</b>${esc(c.text)}</span>`).join('') || '<span>ยังไม่มีซับ — สร้างเสียงก่อน</span>'}</div>
          <div class="an-row" style="margin-top:8px"><button data-act="voice">${s.audio ? 'สร้างเสียงใหม่' : 'สร้างเสียง + ซับ'}</button>${s.duration ? `<span class="an-chip">${s.duration.toFixed(1)} วินาที</span>` : ''}</div>
          <label>สิ่งที่เกิดขึ้นในฉาก / สั่งท่าทางเพิ่ม</label>
          <input data-f="action_hint" value="${esc(s.action_hint || '')}" placeholder="เช่น ราชาเดินเข้ามาจากซ้าย ชี้ไปที่ดาบ แล้วหัวเราะ">
          <div class="an-row" style="margin-top:6px"><button data-act="motion">${s.motion ? 'วางจังหวะเรื่องใหม่' : 'ให้ AI วางจังหวะเรื่อง'}</button><button data-act="code">แก้โค้ดจังหวะ</button>${s.motion?.summary ? `<span class="an-chip">${esc(String(s.motion.summary).slice(0, 80))}</span>` : ''}</div>
          <div class="an-code-box" ${s._showCode ? '' : 'hidden'}><textarea class="an-code" data-f="motion-code" spellcheck="false">${esc(JSON.stringify(s.motion || defaultMotion(s), null, 2))}</textarea><div class="an-row"><button data-act="apply-code">ใช้โค้ดนี้</button><span class="an-chip">shots (มุมกล้อง ไม่ใส่ = อัตโนมัติ): [{"t":0,"kind":"wide"},{"t":2,"kind":"close|medium|two","who":"id"}]</span><span class="an-chip">do: enter · exit · walk_to · run_to · work_at · hold · pick_up · drop · give · throw · eat · talk · point · wave · nod · shake_head · think · surprised · celebrate · dance · sad · angry · laugh · bow · jump · sit · idle</span></div></div>
          <label>ฉากหลัง (คำบรรยายให้ AI วาด)</label>
          <div class="an-row" style="align-items:flex-start;flex-wrap:nowrap"><textarea data-f="setting" style="min-height:48px">${esc(s.setting || '')}</textarea>${s.bg ? `<img class="an-bg-thumb" src="${esc(s.bg)}" alt="">` : ''}</div>
          <div class="an-row" style="margin-top:6px"><button data-act="bg">${s.bg || s.bg_svg ? 'วาดฉากหลังใหม่' : 'วาดฉากหลัง'}</button>${s.bg || s.bg_svg ? '<button data-act="bg-clear">ลบฉากหลัง</button>' : ''}${s.location ? `<span class="an-chip">สถานที่: ${esc(s.location)}</span>` : ''}<button data-act="delete" style="margin-left:auto">ลบฉาก</button></div>
        </div>
      </div>`).join('');
    renderTimeline();
  }
  function renderLocations() {
    const box = $('#an-locs'); if (!box) return;
    const locs = P.locations || [];
    if (!locs.length) { box.innerHTML = ''; return; }
    box.innerHTML = locs.map((l, i) => `
      <div class="an-loc" data-li="${i}">
        <div class="an-loc-head"><b>แผนผังเวที: ${esc(l.id)}</b><span>${P.scenes.filter(s => s.location === l.id).length} ฉาก</span><button class="an-mini" data-act="loc-lib" style="margin-left:auto" title="เก็บสถานที่ + แผนผัง + ฉากหลังเข้าคลัง">เก็บเข้าคลัง</button><button class="an-mini" data-act="loc-code">แก้แผนผัง</button></div>
        <div class="an-loc-map">${(l.spots || []).map(sp => `<span class="${sp.prop !== 'none' ? 'prop' : ''}" style="left:${(clamp(+sp.x || 0.5, 0, 1) * 100).toFixed(1)}%">${esc(sp.label || sp.id)}${sp.prop !== 'none' ? ' · ' + esc(sp.prop) : ''}</span>`).join('')}</div>
        <div class="an-code-box" ${l._showCode ? '' : 'hidden'}><textarea class="an-code" data-f="loc-code" spellcheck="false" style="min-height:120px">${esc(JSON.stringify({ id: l.id, setting: l.setting, spots: l.spots }, null, 2))}</textarea>
        <div class="an-row"><button data-act="loc-apply">ใช้แผนผังนี้</button><span class="an-chip">prop: ${Object.keys(SETPIECE).join(' · ')} · none</span></div></div>
      </div>`).join('');
  }
  function refreshSceneHead(i) {
    const card = document.querySelector(`.an-scene[data-i="${i}"]`); if (!card) return;
    card.querySelector('.an-chips').innerHTML = sceneChips(P.scenes[i]);
  }
  function selectScene(i, { seek: doSeek = true, scroll = true } = {}) {
    rt.active = i;
    document.querySelectorAll('.an-scene').forEach(el => el.classList.toggle('active', +el.dataset.i === i));
    document.querySelectorAll('#an-timeline .seg').forEach(el => el.classList.toggle('active', +el.dataset.i === i));
    if (scroll) document.querySelector(`.an-scene[data-i="${i}"]`)?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    if (doSeek) { const tl = timeline(); if (tl[i]) seek(tl[i].start + 0.001); }
    updatePlayButtons();
  }

  // ------------------------------------------------------------------ generation steps
  async function genVoice(i) {
    const s = P.scenes[i]; if (!s) return;
    s._status = { ...(s._status || {}), voice: 'busy' }; refreshSceneHead(i);
    try {
      const j = await api('/api/anim/tts', { text: s.narration, voice_name: P.voice, tone_style: P.tone, speed_rate: '1.15x', enable_google_ai: true });
      if (!j.audio_base64) throw Error('ไม่ได้รับไฟล์เสียง');
      s.audio = { b64: j.audio_base64, mime: j.mime_type || 'audio/mpeg' };
      rt.buffers.delete(s.id); rt.envelopes.delete(s.id);
      const buf = await decodeScene(s);
      s.duration = +(buf.duration + 0.35).toFixed(2);
      s.words = Array.isArray(j.words) ? j.words : [];
      s.cues = makeCues(s);
      s._voiceStale = false; s._status.voice = '';
      if (s.motion) clampMotion(s);
      if (j.fallback_notice) toast(j.fallback_notice);
    } catch (e) { s._status.voice = 'err'; throw e; }
    finally { refreshSceneHead(i); renderTimeline(); stage.built = -1; scheduleSave(); }
  }
  function clampMotion(s) {
    if (!s.motion || !s.motion.tracks) return;
    const d = sceneDur(s);
    for (const tr of s.motion.tracks) {
      const acts = (tr.actions || []).filter(a => num(a.start, 0) < d);
      if (acts.length) acts[acts.length - 1].end = d;
      tr.actions = acts;
    }
  }
  const sceneForBeats = (s, i) => ({
    index: i, narration: s.narration, speaker: s.speaker, location: s.location, cast: s.cast, items: s.items || [],
    visual_beat: s.visual_beat || '', action_hint: s.action_hint || '', duration: sceneDur(s),
    cues: s.cues || splitCues(s.narration, sceneDur(s), P.aspect)
  });
  async function requestBeats(indices, instruction = '') {
    pushHistory('วางจังหวะเรื่องใหม่');
    const first = indices[0];
    const prevEnd = first > 0 && P.scenes[first - 1].location === P.scenes[first].location ? compileScene(first - 1)?.end : null;
    const j = await api('/api/anim/beats', {
      characters: P.characters.map(c => ({ id: c.id, name: c.name, role: c.role })),
      locations: P.locations || [], scenes: indices.map(i => sceneForBeats(P.scenes[i], i)),
      previous_end: prevEnd || undefined, instruction
    });
    for (const sc of j.scenes || []) {
      const s = P.scenes[sc.index];
      if (s) s.motion = { summary: sc.summary || '', start: sc.start || [], beats: sc.beats || [], camera: s.motion?.camera };
    }
  }
  async function genMotion(i, chunk) {
    const list = chunk || [i];
    list.forEach(k => { const s = P.scenes[k]; s._status = { ...(s._status || {}), motion: 'busy' }; refreshSceneHead(k); });
    try {
      await requestBeats(list, chunk ? '' : (P.scenes[i]._instruction || ''));
      list.forEach(k => { P.scenes[k]._status.motion = ''; });
    } catch (e) { list.forEach(k => { P.scenes[k]._status.motion = 'err'; }); throw e; }
    finally { list.forEach(k => refreshSceneHead(k)); if (list.includes(rt.active)) renderScenes(); stage.built = -1; renderAt(player.T); scheduleSave(); }
  }
  async function genBg(i) {
    const s = P.scenes[i]; if (!s) return;
    s._status = { ...(s._status || {}), bg: 'busy' }; refreshSceneHead(i);
    try {
      const j = await api('/api/anim/background', { setting: locationOf(s)?.setting || s.setting || s.narration, spots: locationOf(s)?.spots || [], aspect: P.aspect, art_style: P.art, mode: rt.noImageQuota ? 'svg' : '' });
      if (j.svg) rt.noImageQuota = true;
      s.bg = j.url || ''; s.bg_svg = j.svg || ''; s._status.bg = '';
      const lc = locationOf(s); if (lc && s.bg_svg) lc.bg_svg = s.bg_svg;
      if (s.location) P.scenes.forEach((o, k) => { if (k !== i && o.location === s.location && !o.bg && !o.bg_svg) { o.bg = s.bg; o.bg_svg = s.bg_svg; refreshSceneHead(k); } });
    } catch (e) { s._status.bg = 'err'; throw e; }
    finally { if (rt.active === i) renderScenes(); else refreshSceneHead(i); stage.built = -1; renderAt(player.T); scheduleSave(); }
  }

  async function runBulk(label, list, fn, { stopOnQuota = false } = {}) {
    if (rt.busy) { toast('กำลังทำงานอื่นอยู่ รอสักครู่'); return false; }
    rt.busy = true; rt.cancel = false;
    const box = $('#an-progress'); box.classList.remove('hidden');
    let done = 0, failed = 0, lastErr = '';
    try {
      for (const item of list) {
        if (rt.cancel) break;
        $('#an-progress-text').textContent = `${label} (${done + 1}/${list.length})`;
        $('#an-progress-fill').style.width = `${(done / Math.max(1, list.length)) * 100}%`;
        try { await fn(item); } catch (e) {
          failed++; lastErr = e.message;
          if (stopOnQuota && /429|quota|RESOURCE_EXHAUSTED|billing|limit/i.test(e.message)) { toast(`${label}: โควตาไม่พอ หยุดขั้นนี้ไว้ก่อน (${e.message.slice(0, 120)})`); break; }
        }
        done++;
      }
    } finally {
      rt.busy = false; box.classList.add('hidden');
      renderScenes();
      if (failed) toast(`${label}: ไม่สำเร็จ ${failed} รายการ — ${lastErr.slice(0, 140)}`);
    }
    return !rt.cancel;
  }

  const LONG_STORY_SEC = 90;
  /** Long stories: one call plans cast + chapters, then each chapter's scenes are written in its own call (3 at a time). */
  async function genLongStory(base, req) {
    if (rt.busy) { toast('กำลังทำงานอื่นอยู่ รอสักครู่'); return null; }
    rt.busy = true; rt.cancel = false;
    const box = $('#an-progress'); box.classList.remove('hidden');
    const prog = (txt, x) => { $('#an-progress-text').textContent = txt; $('#an-progress-fill').style.width = `${Math.round(x * 100)}%`; };
    try {
      prog('AI กำลังวางโครงเรื่องยาว…', 0.02);
      const plan = await api('/api/anim/story', { ...req, mode: 'plan' });
      const chapters = plan.chapters || [];
      if (!chapters.length) throw new Error('AI ไม่ได้วางโครงเรื่องกลับมา');
      const total = plan.scene_total || Math.round(base.duration / 6);
      const counts = chapters.map((_, k) => Math.floor(total / chapters.length) + (k < total % chapters.length ? 1 : 0)).map(n => clamp(n, 1, 10));
      const fixed = {
        fixed_characters: plan.characters.map(c => ({ id: c.id, name: c.name, role: c.role, kind: c.kind || '', description: c.description })),
        fixed_locations: plan.locations.map(l => ({ id: l.id, setting: l.setting, spots: l.spots }))
      };
      const parts = new Array(chapters.length).fill(null);
      let next = 0, done = 0, lastErr = '';
      const worker = async () => {
        while (!rt.cancel && next < chapters.length) {
          const k = next++;
          const prev = parts[k - 1];
          const body = { ...base, ...fixed, mode: 'part', chapters, chapter: k, scene_count: counts[k],
            prev_tail: prev && prev.length ? prev.slice(-2).map(s => s.narration).join(' ') : '' };
          for (let attempt = 0; attempt < 3 && !parts[k]; attempt++) {
            try { parts[k] = (await api('/api/anim/story', body)).scenes || []; }
            catch (e) { lastErr = e.message; if (/429|quota|RESOURCE_EXHAUSTED/i.test(e.message)) await new Promise(r => setTimeout(r, 8000)); }
          }
          done++;
          prog(`เขียนบทช่วง ${done}/${chapters.length}${parts[k] ? '' : ' (ช่วงนี้ไม่สำเร็จ)'}`, 0.05 + 0.95 * done / chapters.length);
        }
      };
      prog(`เขียนบทช่วง 0/${chapters.length}`, 0.05);
      await Promise.all([worker(), worker(), worker()]);
      const failed = parts.filter(p => !p).length;
      if (failed) toast(`เขียนบทไม่สำเร็จ ${failed} ช่วง${rt.cancel ? ' (กดหยุด)' : ''} — ${lastErr.slice(0, 120)}`);
      const scenes = parts.flatMap(p => p || []);
      if (!scenes.length) throw new Error(lastErr || 'ไม่ได้ฉากกลับมาเลย');
      return { ...plan, scenes };
    } finally { rt.busy = false; box.classList.add('hidden'); }
  }

  async function genStory() {
    const title = $('#an-title').value.trim(), outline = $('#an-outline').value.trim();
    if (!title && !outline) { toast('ใส่ชื่อเรื่องหรือเค้าโครงก่อน'); return; }
    if (P.scenes.length && !confirm($('#an-keep-cast').checked ? 'จะแต่งเรื่องใหม่แทนฉากเดิม (ใช้ตัวละครและสถานที่เดิม) ต้องการทำต่อไหม? ย้อนกลับได้' : 'จะแทนที่ตัวละครและฉากทั้งหมดของเรื่องนี้ ต้องการทำต่อไหม? ย้อนกลับได้')) return;
    readForm();
    const btn = $('#an-gen-story'); btn.disabled = true; btn.innerHTML = 'AI กำลังคิดบท…';
    try {
      const keep = $('#an-keep-cast').checked && P.characters.length;
      const base = { title, outline, mood: P.mood, duration: P.duration, art_style: P.art, char_style: P.charStyle || 'stick', aspect: P.aspect, template: P.template, narrative: P.narrative || 'story', source_work: P.sourceWork || '' };
      const req = {
        ...base,
        fixed_characters: keep ? P.characters.map(c => ({ id: c.id, name: c.name, role: c.role, kind: c.kind || '', description: c.description })) : [],
        fixed_locations: keep ? (P.locations || []).map(l => ({ id: l.id, setting: l.setting, spots: l.spots })) : []
      };
      const j = P.duration > LONG_STORY_SEC ? await genLongStory(base, req) : await api('/api/anim/story', req);
      if (!j) return;
      pushHistory('คิดบทใหม่');
      pause(0);
      if (keep) {
        const svgs = Object.fromEntries(P.characters.map(c => [c.id, c.svg]));
        const bgs = Object.fromEntries((P.locations || []).map(l => [l.id, l.bg_svg || '']));
        (j.characters || []).forEach(c => { if (svgs[c.id]) c.svg = svgs[c.id]; });
        (j.locations || []).forEach(l => { if (bgs[l.id]) l.bg_svg = bgs[l.id]; });
      }
      P.title = j.title || title; P.logline = j.logline || '';
      if (j.source_work && !P.sourceWork) { P.sourceWork = j.source_work; $('#an-source').value = j.source_work; }
      P.characters = j.characters || []; P.locations = j.locations || []; P.scenes = j.scenes || []; P.hook = j.hook || P.title || '';
      rt.buffers.clear(); rt.envelopes.clear(); rt.charCache.clear(); rt.active = P.scenes.length ? 0 : -1;
      $('#an-title').value = P.title; $('#an-hook-text').value = P.hook;
      renderAll(); scheduleSave();
      toast(`ได้ ${P.characters.length} ตัวละคร ${P.scenes.length} ฉาก — ต่อไปสร้างโค้ดตัวละคร`);
    } catch (e) { toast('คิดบทไม่สำเร็จ: ' + e.message); }
    finally { btn.disabled = false; btn.innerHTML = 'ให้ AI คิดบท <span>→</span>'; }
  }
  const allChars = () => runBulk('สร้างตัวละคร', P.characters.map((_, i) => i).filter(i => !P.characters[i].svg), genCharacter);
  const allVoice = (force) => runBulk('สร้างเสียงพากย์', P.scenes.map((_, i) => i).filter(i => force || !P.scenes[i].audio || P.scenes[i]._voiceStale), genVoice);
  const allMotion = (force) => {
    const todo = P.scenes.map((_, i) => i).filter(i => force || !P.scenes[i].motion || !Array.isArray(P.scenes[i].motion.beats));
    const chunks = [];
    for (let k = 0; k < todo.length; k += 5) chunks.push(todo.slice(k, k + 5));
    return runBulk('วางจังหวะเรื่อง', chunks, ch => genMotion(ch[0], ch), { stopOnQuota: true });
  };
  const allBg = (force) => {
    const seen = new Set();
    const list = P.scenes.map((_, i) => i).filter(i => {
      const s = P.scenes[i];
      if (!force && (s.bg || s.bg_svg)) return false;
      const key = s.location || s.id;
      if (seen.has(key)) return false;
      seen.add(key);
      if (force) P.scenes.forEach(o => { if ((o.location || o.id) === key) { o.bg = ''; o.bg_svg = ''; } });
      return true;
    });
    return runBulk('วาดฉากหลัง', list, genBg, { stopOnQuota: true });
  };
  async function genAll() {
    if (!P.scenes.length) { await genStory(); if (!P.scenes.length) return; }
    if (!(await allChars())) return;
    if (!(await allVoice(false))) return;
    if ($('#an-use-ai-bg').checked && !(await allBg(false))) return;
    if (!(await allMotion(false))) return;
    toast('เสร็จแล้ว กด ▶ เพื่อดูพรีวิวทั้งเรื่อง');
  }

  // ------------------------------------------------------------------ MP4 export
  function encodeWav(buf) {
    const ch = Math.min(2, buf.numberOfChannels), rate = buf.sampleRate, n = buf.length;
    const out = new DataView(new ArrayBuffer(44 + n * ch * 2));
    const str = (o, t) => { for (let i = 0; i < t.length; i++) out.setUint8(o + i, t.charCodeAt(i)); };
    str(0, 'RIFF'); out.setUint32(4, 36 + n * ch * 2, true); str(8, 'WAVE'); str(12, 'fmt ');
    out.setUint32(16, 16, true); out.setUint16(20, 1, true); out.setUint16(22, ch, true); out.setUint32(24, rate, true);
    out.setUint32(28, rate * ch * 2, true); out.setUint16(32, ch * 2, true); out.setUint16(34, 16, true); str(36, 'data'); out.setUint32(40, n * ch * 2, true);
    const data = [...Array(ch)].map((_, c) => buf.getChannelData(c));
    let o = 44;
    for (let i = 0; i < n; i++) for (let c = 0; c < ch; c++) { const v = clamp(data[c][i], -1, 1); out.setInt16(o, v < 0 ? v * 0x8000 : v * 0x7fff, true); o += 2; }
    return new Blob([out.buffer], { type: 'audio/wav' });
  }
  const blobToB64 = b => new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(String(r.result).split(',')[1] || ''); r.onerror = rej; r.readAsDataURL(b); });
  const loadImg = src => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = src; });

  function drawSubtitle(ctx, text, W, H) {
    if (!text) return;
    const wide = P.aspect === '16:9';
    const size = Math.round(W * (wide ? 0.034 : 0.062));
    ctx.font = `700 ${size}px Kanit, sans-serif`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
    let words; try { words = [...new Intl.Segmenter('th', { granularity: 'word' }).segment(text)].map(s => s.segment); } catch { words = text.split(''); }
    const maxW = W * 0.88, lines = []; let cur = '';
    for (const w of words) { if (ctx.measureText(cur + w).width > maxW && cur) { lines.push(cur.trim()); cur = w.trimStart(); } else cur += w; }
    if (cur.trim()) lines.push(cur.trim());
    const lh = size * 1.35, bottom = H * (wide ? 0.94 : 0.965);
    lines.forEach((ln, k) => {
      const y = bottom - (lines.length - 1 - k) * lh - size * 0.25;
      ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.3; ctx.strokeStyle = '#111'; ctx.strokeText(ln, W / 2, y);
      ctx.fillStyle = '#fff'; ctx.fillText(ln, W / 2, y);
    });
  }

  async function drawFrame(ctx, T, imgCache) {
    const { W, H } = stage;
    const svgEl = $('#an-stage');
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    const scene = P.scenes[stage.built];
    const usingImage = scene && scene.bg && $('#an-use-ai-bg')?.checked !== false;
    if (usingImage) {
      let im = imgCache.get(scene.bg);
      if (!im) { im = await loadImg(scene.bg).catch(() => null); imgCache.set(scene.bg, im); }
      if (im) {
        const { z, e, f } = stage.camParams || { z: 1, e: 0, f: 0 };
        ctx.setTransform(z, 0, 0, z, e, f);
        const s = Math.max(W / im.naturalWidth, H / im.naturalHeight);
        ctx.drawImage(im, (W - im.naturalWidth * s) / 2, (H - im.naturalHeight * s) / 2, im.naturalWidth * s, im.naturalHeight * s);
        ctx.setTransform(1, 0, 0, 1, 0, 0);
      }
    }
    let xml = new XMLSerializer().serializeToString(svgEl).replace(/<image\b[^>]*\/?>(<\/image>)?/g, '');
    xml = xml.replace(/^<svg\b/, `<svg width="${W}" height="${H}"`);
    const url = URL.createObjectURL(new Blob([xml], { type: 'image/svg+xml' }));
    try { const im = await loadImg(url); ctx.drawImage(im, 0, 0, W, H); } finally { URL.revokeObjectURL(url); }
    drawSubtitle(ctx, $('#an-sub').textContent, W, H);
    drawHook(ctx, stage.hookState, W, H);
  }
  function drawHook(ctx, hs, W, H) {
    if (!hs || hs.op <= 0.01) return;
    const wide = P.aspect === '16:9';
    const size = Math.round(W * (wide ? 0.06 : 0.105));
    ctx.save();
    ctx.globalAlpha = hs.op;
    ctx.translate(W / 2 + hs.dx * (W / 360), H * (wide ? 0.16 : 0.13));
    ctx.rotate(hs.rot * Math.PI / 180); ctx.scale(hs.sc, hs.sc);
    ctx.font = `800 ${size}px Kanit, sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    let words; try { words = [...new Intl.Segmenter('th', { granularity: 'word' }).segment(hs.text)].map(x => x.segment); } catch { words = hs.text.split(''); }
    const wrap = maxW => { const out = []; let cur = ''; for (const w of words) { if (ctx.measureText(cur + w).width > maxW && cur) { out.push(cur.trim()); cur = w.trimStart(); } else cur += w; } if (cur.trim()) out.push(cur.trim()); return out; };
    let lines = wrap(W * 0.86);
    if (lines.length > 1) { const even = ctx.measureText(hs.text).width / lines.length * 1.12; const bal = wrap(Math.min(W * 0.86, even)); if (bal.length === lines.length) lines = bal; }
    lines.slice(0, 3).forEach((ln, k) => {
      const y = (k - (Math.min(3, lines.length) - 1) / 2) * size * 1.15;
      ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.26; ctx.strokeStyle = '#111'; ctx.strokeText(ln, 0, y);
      ctx.fillStyle = k === 0 ? '#ffd43b' : '#fff'; ctx.fillText(ln, 0, y);
    });
    ctx.restore();
  }

  async function renderVideo(progress, title) {
    let job = '';
    try {
      const fps = 30;
      const [W, H] = stageSize();
      stage.built = -1; renderAt(0);
      const tl = timeline(), tot = totalDur(), N = Math.ceil(tot * fps);
      progress('กำลังรวมเสียงพากย์…', 0);
      const rate = 48000;
      const oac = new OfflineAudioContext(2, Math.max(1, Math.ceil(tot * rate)), rate);
      for (const seg of tl) {
        const buf = await decodeScene(P.scenes[seg.i]).catch(() => null);
        if (!buf) continue;
        const src = oac.createBufferSource(); src.buffer = buf; src.connect(oac.destination); src.start(seg.start);
      }
      if (window.AnimAudio) {
        const fx = oac.createGain(); fx.gain.value = 0.55; fx.connect(oac.destination);
        AnimAudio.scheduleSfx(oac, fx, timelineSfx(), 0, 0);
        const ms = musicStyle(); if (ms) AnimAudio.scheduleMusic(oac, oac.destination, ms, 0, tot, 0);
      }
      const mixed = await oac.startRendering();
      const audio_b64 = await blobToB64(encodeWav(mixed));
      // Prefer the browser's hardware H.264 encoder (WebCodecs); fall back to JPEG frames for ffmpeg.
      const vcfg = { codec: 'avc1.640028', width: W, height: H, bitrate: 9e6, framerate: fps, avc: { format: 'annexb' } };
      let useWC = false;
      try { useWC = typeof VideoEncoder !== 'undefined' && (await VideoEncoder.isConfigSupported(vcfg)).supported; } catch {}
      const st = await api('/api/anim/export/start', { fps, width: W, height: H, title, audio_b64, format: useWC ? 'h264' : 'mjpeg' });
      job = st.job;
      try { await document.fonts.load(`700 ${Math.round(W * 0.062)}px Kanit`); } catch {}
      const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
      const cctx = cv.getContext('2d', { willReadFrequently: true });
      const imgCache = new Map();
      let batch = [], batchBytes = 0, batchCount = 0, encErr = null;
      const flush = async () => {
        if (!batch.length) return;
        const body = new Blob(batch, { type: 'application/octet-stream' });
        const n = batchCount; batch = []; batchBytes = 0; batchCount = 0;
        const r = await fetch(`/api/anim/export/frames?job=${job}&count=${n}`, { method: 'POST', body });
        const j = await r.json().catch(() => ({}));
        if (!r.ok || j.error) throw Error(j.error || `HTTP ${r.status}`);
      };
      let enc = null;
      if (useWC) {
        enc = new VideoEncoder({
          output: chunk => { const buf = new Uint8Array(chunk.byteLength); chunk.copyTo(buf); batch.push(buf); batchBytes += buf.byteLength; batchCount++; },
          error: e => { encErr = e; }
        });
        enc.configure(vcfg);
      }
      const t0 = performance.now();
      for (let f = 0; f < N; f++) {
        if (rt.cancel) throw Error('ยกเลิกแล้ว');
        if (encErr) throw encErr;
        const T = Math.min(f / fps, tot - 0.001);
        renderAt(T);
        await drawFrame(cctx, T, imgCache);
        if (enc) {
          const vf = new VideoFrame(cv, { timestamp: Math.round(f * 1e6 / fps), duration: Math.round(1e6 / fps) });
          enc.encode(vf, { keyFrame: f % (fps * 2) === 0 });
          vf.close();
          while (enc.encodeQueueSize > 6) await new Promise(r => setTimeout(r, 5));
        } else {
          batch.push(await new Promise(r => cv.toBlob(r, 'image/jpeg', 0.92))); batchCount++;
        }
        if (batchCount >= 30 || batchBytes > 3e6) await flush();
        if (f % 5 === 0) {
          const el = (performance.now() - t0) / 1000, eta = f ? el / f * (N - f) : 0;
          progress(`กำลัง export เฟรม ${f + 1}/${N} · เหลือประมาณ ${fmt(eta)}`, f / N);
        }
      }
      if (enc) { await enc.flush(); enc.close(); }
      if (encErr) throw encErr;
      await flush();
      progress('ffmpeg กำลังรวมไฟล์ MP4…', 1);
      const done = await api('/api/anim/export/finish', { job });
      job = '';
      return done;
    } catch (e) {
      if (job) api('/api/anim/export/cancel', { job }).catch(() => {});
      throw e;
    }
  }

  // ------------------------------------------------------------------ undo history
  const history = [];
  function snapshot() {
    const clone = v => JSON.parse(JSON.stringify(v, (k, x) => (k.startsWith('_') ? undefined : x)));
    return {
      characters: clone(P.characters), locations: clone(P.locations || []), hook: P.hook, title: P.title,
      scenes: P.scenes.map(s => { const { audio, ...rest } = s; const c = clone(rest); c.audio = audio; return c; })
    };
  }
  function pushHistory(label) {
    history.push({ label, snap: snapshot() });
    if (history.length > 30) history.shift();
    updateUndo();
  }
  function undo() {
    const h = history.pop();
    if (!h) { toast('ไม่มีอะไรให้ย้อนกลับ'); return; }
    pause();
    Object.assign(P, h.snap);
    rt.charCache.clear(); stage.built = -1;
    rt.active = Math.min(rt.active, P.scenes.length - 1);
    writeForm(); renderAll(); scheduleSave(); updateUndo();
    toast('ย้อนกลับ: ' + h.label);
  }
  function updateUndo() { const b = $('#an-undo'); if (b) { b.disabled = !history.length; b.title = history.length ? `ย้อนกลับ: ${history[history.length - 1].label} (Ctrl+Z)` : 'ไม่มีอะไรให้ย้อนกลับ'; } }

  // ------------------------------------------------------------------ AI status line
  async function refreshStatus() {
    try {
      const j = await api('/api/anim/status');
      const text = j.models.filter(m => m.kind === 'text');
      const used = text.filter(m => m.state === 'ok').sort((a, b) => (a.ago ?? 1e9) - (b.ago ?? 1e9))[0];
      const quota = j.models.filter(m => m.state === 'quota').map(m => m.model.replace('gemini-', ''));
      const el = $('#an-ai-status');
      if (!el) return;
      el.textContent = (used ? `AI ล่าสุด: ${used.model.replace('gemini-', '')}` : 'AI: ยังไม่ได้เรียกใช้') + (quota.length ? ` · โควตาหมด: ${quota.join(', ')}` : '');
      el.className = 'an-ai-status' + (quota.length ? ' warn' : '');
      el.title = j.models.map(m => `${m.model}: ${m.state}${m.msg ? ' — ' + m.msg : ''}`).join('\n');
    } catch {}
  }

  // ------------------------------------------------------------------ library (characters + locations reused across episodes)
  rt.library = { characters: [], locations: [] };
  async function loadLibrary() { try { rt.library = await api('/api/anim/library'); } catch {} }
  function thumbSvg(svgText, prefix, viewBox) {
    const root = sanitizeSvg(svgText);
    if (!root) return '';
    prefixIds(root, prefix);
    root.setAttribute('viewBox', viewBox);
    root.removeAttribute('width'); root.removeAttribute('height');
    return root.outerHTML;
  }
  function renderLibPicker(kind) {
    const box = $(kind === 'character' ? '#an-lib-char-picker' : '#an-lib-loc-picker');
    const items = kind === 'character' ? rt.library.characters : rt.library.locations;
    if (!items.length) { box.innerHTML = `<div class="an-empty">คลังยังว่าง — กด "เก็บเข้าคลัง" ที่${kind === 'character' ? 'การ์ดตัวละคร' : 'แผนผังเวที'}ก่อน</div>`; return; }
    box.innerHTML = items.map((it, k) => `
      <div class="an-lib-item" data-k="${k}">
        <div class="an-lib-thumb">${kind === 'character' ? thumbSvg(it.svg, `lib${k}${uid()}`, '-30 -45 260 345') : (it.bg_svg ? thumbSvg(it.bg_svg, `libl${k}${uid()}`, it.aspect === '16:9' ? '0 0 1920 1080' : '0 0 1080 1920') : '<span>ไม่มีภาพ</span>')}</div>
        <b>${esc(it.name || it.id)}</b><small>${esc(kind === 'character' ? [it.role, styleLabel(it.style)].filter(Boolean).join(' · ') : (it.spots || []).map(s => s.label || s.id).join(' · '))}</small>
        <div class="an-row"><button data-act="lib-add">เพิ่ม</button><button data-act="lib-del" title="ลบออกจากคลัง">ลบ</button></div>
      </div>`).join('');
  }
  async function saveToLibrary(kind, item) {
    try { await api('/api/anim/library/save', { kind, item }); await loadLibrary(); toast(`เก็บ "${item.name || item.id}" เข้าคลังแล้ว`); }
    catch (e) { toast('เก็บเข้าคลังไม่สำเร็จ: ' + e.message); }
  }
  function addFromLibrary(kind, it) {
    pushHistory(kind === 'character' ? 'เพิ่มตัวละครจากคลัง' : 'เพิ่มสถานที่จากคลัง');
    if (kind === 'character') {
      const ex = P.characters.find(c => c.id === it.id);
      if (ex) Object.assign(ex, { name: it.name, role: it.role, description: it.description, svg: it.svg, style: it.style || '', kind: it.kind || '' });
      else P.characters.push({ id: it.id, name: it.name, role: it.role, description: it.description, svg: it.svg, style: it.style || '', kind: it.kind || '' });
      rt.charCache.delete(it.id);
      renderChars();
    } else {
      P.locations = P.locations || [];
      const loc = { id: it.id, setting: it.setting, spots: it.spots || [], bg_svg: it.bg_svg || '' };
      const k = P.locations.findIndex(l => l.id === it.id);
      if (k >= 0) P.locations[k] = loc; else P.locations.push(loc);
      if (!P.scenes.length) { /* scenes will use it when the story is written */ }
      renderScenes();
    }
    $('#an-keep-cast').checked = true;
    stage.built = -1; renderAt(player.T); scheduleSave();
    toast(`เพิ่ม "${it.name || it.id}" แล้ว · ติ๊ก "ใช้ตัวละครและสถานที่ที่มี" เพื่อให้ AI แต่งเรื่องรอบตัวละครนี้`);
  }

  // ------------------------------------------------------------------ import a script from the script library page
  async function openScriptPicker() {
    const box = $('#an-script-picker');
    if (!box.classList.contains('hidden')) { box.classList.add('hidden'); return; }
    box.classList.remove('hidden');
    box.innerHTML = '<div class="an-empty">กำลังโหลด…</div>';
    try {
      const list = await api('/api/scripts');
      box.innerHTML = (list || []).slice(0, 60).map((s, k) => `<button class="an-script-item" data-k="${k}"><b>${esc(s.title || s.topic || 'ไม่มีชื่อ')}</b><small>${esc(String(s.body || s.content || '').slice(0, 90))}</small></button>`).join('') || '<div class="an-empty">ยังไม่มีสคริปที่บันทึกไว้</div>';
      box.onclick = e => {
        const b = e.target.closest('.an-script-item'); if (!b) return;
        const s = list[+b.dataset.k];
        $('#an-title').value = s.title || s.topic || '';
        $('#an-outline').value = String(s.body || s.content || (s.scenes || []).map(x => x.narration).join(' ')).slice(0, 1800);
        if (s.short_headline) $('#an-hook-text').value = s.short_headline;
        box.classList.add('hidden'); readForm(); scheduleSave();
        toast('นำเข้าสคริปแล้ว กด "ให้ AI คิดบท" เพื่อแปลงเป็นฉากแอนิเมชัน');
      };
    } catch (e) { box.innerHTML = `<div class="an-empty">โหลดไม่สำเร็จ: ${esc(e.message)}</div>`; }
  }

  // ------------------------------------------------------------------ storyboard (thumbnails, drag to reorder, duplicate, insert)
  const thumbCache = new Map();
  let boardView = false;
  async function sceneThumb(i) {
    const s = P.scenes[i];
    const key = JSON.stringify([s.id, s.motion, s.bg_svg ? s.bg_svg.length : 0, s.cast, s.location, P.aspect, (P.characters || []).map(c => (c.svg || '').length)]);
    const hit = thumbCache.get(s.id);
    if (hit && hit.key === key) return hit.url;
    const tl = timeline();
    const seg = tl[i];
    renderAt(seg.start + seg.dur * 0.55);
    const { W, H } = stage;
    let xml = new XMLSerializer().serializeToString($('#an-stage')).replace(/<image\b[^>]*\/?>(<\/image>)?/g, '');
    xml = xml.replace(/^<svg\b/, `<svg width="${W}" height="${H}"`);
    const blobUrl = URL.createObjectURL(new Blob([xml], { type: 'image/svg+xml' }));
    try {
      const im = await loadImg(blobUrl);
      const cv = document.createElement('canvas'); const tw = P.aspect === '16:9' ? 320 : 180; cv.width = tw; cv.height = Math.round(tw * H / W);
      cv.getContext('2d').drawImage(im, 0, 0, cv.width, cv.height);
      const url = cv.toDataURL('image/jpeg', 0.8);
      thumbCache.set(s.id, { key, url });
      return url;
    } finally { URL.revokeObjectURL(blobUrl); }
  }
  async function renderBoard() {
    const box = $('#an-board');
    if (!boardView || !box) return;
    if (!P.scenes.length) { box.innerHTML = '<div class="an-empty">ยังไม่มีฉาก</div>'; return; }
    box.innerHTML = P.scenes.map((s, i) => `
      <div class="an-board-card${i === rt.active ? ' active' : ''}" draggable="true" data-i="${i}">
        <div class="an-board-thumb${P.aspect === '16:9' ? ' wide' : ''}"><img alt="" data-thumb="${i}"><span class="an-board-num">${i + 1}</span>${sceneWarnings(i).length ? `<span class="an-board-warn">⚠ ${sceneWarnings(i).length}</span>` : ''}</div>
        <p>${esc(s.narration)}</p>
        <div class="an-row"><button data-act="b-play" title="ดูฉากนี้">▶</button><button data-act="b-dup" title="ทำซ้ำฉาก">⧉</button><button data-act="b-add" title="แทรกฉากใหม่ถัดไป">＋</button><button data-act="b-del" title="ลบฉาก">✕</button></div>
      </div>`).join('');
    if (player.playing) return;
    const keepT = player.T;
    for (let i = 0; i < P.scenes.length; i++) {
      if (!boardView) break;
      try { const url = await sceneThumb(i); const img = box.querySelector(`img[data-thumb="${i}"]`); if (img) img.src = url; } catch {}
    }
    renderAt(keepT);
  }
  function setBoardView(on) {
    boardView = on;
    $('#an-board').classList.toggle('hidden', !on);
    $('#an-scenes').classList.toggle('hidden', on);
    $('#an-view-list').classList.toggle('active', !on);
    $('#an-view-board').classList.toggle('active', on);
    if (on) renderBoard();
  }
  function moveScene(from, to) {
    if (from === to || from < 0 || to < 0) return;
    pushHistory('ย้ายฉาก');
    const [s] = P.scenes.splice(from, 1);
    P.scenes.splice(to, 0, s);
    rt.active = to; stage.built = -1;
    renderScenes(); renderBoard(); renderAt(player.T); scheduleSave();
  }
  function duplicateScene(i) {
    pushHistory('ทำซ้ำฉาก');
    const src = P.scenes[i];
    const { audio, ...rest } = src;
    const copy = JSON.parse(JSON.stringify(rest, (k, x) => (k.startsWith('_') ? undefined : x)));
    copy.id = uid(); copy.audio = audio;
    P.scenes.splice(i + 1, 0, copy);
    rt.active = i + 1; stage.built = -1;
    if (audio && rt.buffers.has(src.id)) { rt.buffers.set(copy.id, rt.buffers.get(src.id)); rt.envelopes.set(copy.id, rt.envelopes.get(src.id)); }
    renderScenes(); renderBoard(); scheduleSave();
  }
  function insertScene(i) {
    pushHistory('แทรกฉาก');
    const prev = P.scenes[i] || {};
    P.scenes.splice(i + 1, 0, { id: uid(), narration: 'พิมพ์คำพากย์ของฉากใหม่ที่นี่', speaker: 'narrator', location: prev.location || (P.locations?.[0]?.id || ''), setting: prev.setting || '', cast: (prev.cast || []).slice(), items: [], visual_beat: '', action_hint: '' });
    rt.active = i + 1; stage.built = -1;
    renderScenes(); renderBoard(); scheduleSave();
    toast('แทรกฉากแล้ว แก้คำพากย์ แล้วกดสร้างเสียงและวางจังหวะเรื่องของฉากนี้');
  }
  function deleteScene(i) {
    if (!confirm(`ลบฉาก ${i + 1}?`)) return;
    pushHistory('ลบฉาก');
    P.scenes.splice(i, 1);
    rt.active = Math.min(rt.active, P.scenes.length - 1); stage.built = -1;
    renderScenes(); renderBoard(); renderAt(player.T); scheduleSave();
  }

  // ------------------------------------------------------------------ export pack: 9:16 + 16:9, cover image, caption
  async function withAspect(aspect, fn) {
    const keep = { aspect: P.aspect, cues: P.scenes.map(s => s.cues) };
    if (aspect !== P.aspect) { P.aspect = aspect; for (const s of P.scenes) if (s.duration) s.cues = makeCues(s); stage.built = -1; }
    try { return await fn(); }
    finally { P.aspect = keep.aspect; P.scenes.forEach((s, k) => { s.cues = keep.cues[k]; }); stage.built = -1; }
  }
  function bestCoverTime() {
    // the most eventful moment: the first emote / key beat after the hook, else the middle of scene 1
    const tl = timeline();
    for (const seg of tl) {
      const b = (P.scenes[seg.i].motion?.beats || []).find(x => (x.emote && x.emote !== 'none') || KEY_BEATS.has(x.do));
      if (b && seg.start + b.t > 2.6) return seg.start + b.t + 0.4;
    }
    return tl[0] ? tl[0].start + tl[0].dur * 0.6 : 0;
  }
  async function renderCover() {
    const [W, H] = stageSize();
    const T = bestCoverTime();
    stage.built = -1; renderAt(T);
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const c2 = cv.getContext('2d');
    // the cover has no subtitle; the title card is drawn on top instead
    const keepSub = $('#an-sub').textContent; $('#an-sub').textContent = ''; stage.hookState = null;
    try { await drawFrame(c2, T, new Map()); } finally { $('#an-sub').textContent = keepSub; }
    const grd = c2.createLinearGradient(0, 0, 0, H * 0.4); grd.addColorStop(0, 'rgba(0,0,0,.55)'); grd.addColorStop(1, 'rgba(0,0,0,0)');
    c2.fillStyle = grd; c2.fillRect(0, 0, W, H * 0.4);
    drawHook(c2, { text: P.hook || P.title || '', sc: 1.05, dx: 0, rot: -2, op: 1 }, W, H);
    return cv.toDataURL('image/jpeg', 0.92);
  }
  async function exportPack() {
    if (rt.busy) { toast('กำลังทำงานอื่นอยู่ รอสักครู่'); return; }
    if (!P.scenes.length) { toast('ยังไม่มีฉากให้ export'); return; }
    const want = { v: $('#an-ex-916').checked, h: $('#an-ex-169').checked, cover: $('#an-ex-cover').checked, caption: $('#an-ex-caption').checked };
    if (!want.v && !want.h) { toast('เลือกอย่างน้อย 1 สัดส่วนจอ'); return; }
    const silent = P.scenes.filter(s => !s.audio).length;
    if (silent && !confirm(`มี ${silent} ฉากที่ยังไม่มีเสียงพากย์ ฉากเหล่านั้นจะเงียบในวิดีโอ ต้องการ export ต่อไหม?`)) return;
    $('#an-export-opts').classList.add('hidden');
    pause(0);
    rt.busy = true; rt.cancel = false;
    const box = $('#an-progress'); box.classList.remove('hidden');
    const btn = $('#an-export'); btn.disabled = true;
    const results = [];
    try {
      const formats = [want.v && '9:16', want.h && '16:9'].filter(Boolean);
      for (const [k, f] of formats.entries()) {
        const label = formats.length > 1 ? `[${k + 1}/${formats.length} · ${f}] ` : '';
        const progress = (txt, x) => { $('#an-progress-text').textContent = label + txt; $('#an-progress-fill').style.width = `${Math.round(x * 100)}%`; };
        const done = await withAspect(f, () => renderVideo(progress, (P.title || 'animation') + (f === '16:9' ? ' 16x9' : '')));
        results.push({ kind: `วิดีโอ ${f}`, path: done.path, url: done.url, name: done.name });
        const a = document.createElement('a'); a.href = done.url; a.download = done.name; document.body.appendChild(a); a.click(); a.remove();
        if (want.cover) {
          $('#an-progress-text').textContent = label + 'กำลังทำภาพปก…';
          const jpg = await withAspect(f, renderCover);
          const r = await api('/api/anim/export/extra', { name: done.name, kind: 'cover', data: jpg });
          results.push({ kind: `ภาพปก ${f}`, path: r.path, img: jpg });
        }
      }
      if (want.caption) {
        $('#an-progress-text').textContent = 'AI กำลังเขียนแคปชันและแฮชแท็ก…';
        const cap = await api('/api/anim/caption', { title: P.title, hook: P.hook, story: P.scenes.map(s => s.narration).join(' ') });
        const text = `${cap.caption}\n\n${cap.hashtags.join(' ')}`;
        const first = results.find(r => r.name);
        if (first) { const r = await api('/api/anim/export/extra', { name: first.name, kind: 'caption', data: text }); results.push({ kind: 'แคปชัน', path: r.path, text }); }
      }
      showExportResult(results);
      toast('Export ครบชุดแล้ว');
    } catch (e) {
      toast('Export ไม่สำเร็จ: ' + e.message);
      if (results.length) showExportResult(results);
    } finally {
      rt.busy = false; btn.disabled = false; box.classList.add('hidden');
      stage.built = -1; renderAt(player.T); refreshStatus();
    }
  }
  function showExportResult(results) {
    const box = $('#an-export-result');
    box.classList.remove('hidden');
    box.innerHTML = `<div class="an-row" style="justify-content:space-between"><b>ผลการ export</b><button class="an-mini" data-act="close">ปิด</button></div>` + results.map(r => `
      <div class="an-ex-row">
        ${r.img ? `<img src="${r.img}" alt="">` : ''}
        <div><b>${esc(r.kind)}</b><small>${esc(r.path || '')}</small>
        ${r.text ? `<textarea readonly>${esc(r.text)}</textarea><button class="an-mini" data-act="copy">คัดลอกแคปชัน</button>` : ''}
        ${r.url ? `<a class="an-mini" href="${esc(r.url)}" download>ดาวน์โหลดอีกครั้ง</a>` : ''}</div>
      </div>`).join('');
    box.onclick = e => {
      const b = e.target.closest('[data-act]'); if (!b) return;
      if (b.dataset.act === 'close') box.classList.add('hidden');
      if (b.dataset.act === 'copy') { const ta = b.parentNode.querySelector('textarea'); navigator.clipboard?.writeText(ta.value).then(() => toast('คัดลอกแล้ว'), () => { ta.select(); document.execCommand('copy'); toast('คัดลอกแล้ว'); }); }
    };
  }

  // ------------------------------------------------------------------ project persistence
  function readForm() {
    P.title = $('#an-title').value.trim(); P.outline = $('#an-outline').value.trim();
    P.mood = $('#an-mood').value; P.duration = $('#an-duration').value === 'custom' ? Math.round(clamp(+$('#an-duration-custom').value || 1, 0.5, 120) * 60) : +$('#an-duration').value; P.art = $('#an-art').value; P.charStyle = $('#an-char-style').value;
    P.voice = $('#an-voice').value; P.tone = $('#an-tone').value;
    P.hook = $('#an-hook-text').value.trim(); P.hookOn = $('#an-hook-on').checked;
    P.sfx = $('#an-sfx').checked; P.music = $('#an-music').value; P.template = $('#an-template').value;
    P.narrative = $('#an-narrative').value; P.sourceWork = $('#an-source').value.trim();
    const asp = $('#an-aspect').value;
    if (asp !== P.aspect) { P.aspect = asp; for (const s of P.scenes) if (s.duration) s.cues = makeCues(s); stage.built = -1; }
  }
  function writeForm() {
    $('#an-title').value = P.title || ''; $('#an-outline').value = P.outline || '';
    const setSel = (sel, v) => { const el = $(sel); if (v != null && [...el.options].some(o => o.value === String(v))) el.value = String(v); };
    setSel('#an-mood', P.mood); setSel('#an-duration', P.duration); if (P.duration && $('#an-duration').value !== String(P.duration)) { $('#an-duration').value = 'custom'; $('#an-duration-custom').value = +(P.duration / 60).toFixed(1); } $('#an-duration-custom').classList.toggle('hidden', $('#an-duration').value !== 'custom'); setSel('#an-aspect', P.aspect); setSel('#an-art', P.art); setSel('#an-char-style', P.charStyle || 'stick');
    setSel('#an-voice', P.voice); setSel('#an-tone', P.tone); setSel('#an-music', P.music || 'auto'); setSel('#an-template', P.template || '');
    setSel('#an-narrative', P.narrative || 'story'); $('#an-source').value = P.sourceWork || '';
    $('#an-hook-text').value = P.hook || ''; $('#an-hook-on').checked = P.hookOn !== false; $('#an-sfx').checked = P.sfx !== false;
  }
  function serialize() {
    readForm();
    return JSON.parse(JSON.stringify(P, (k, v) => (k.startsWith('_') ? undefined : v)));
  }
  let saveTimer = 0;
  function scheduleSave() { clearTimeout(saveTimer); saveTimer = setTimeout(() => saveProject(true), 1500); }
  async function saveProject(silent) {
    if (!P.scenes.length && !P.title) { if (!silent) toast('ยังไม่มีอะไรให้บันทึก'); return; }
    try {
      const j = await api('/api/anim/project/save', serialize());
      P.id = j.id;
      try { localStorage.setItem(LAST_KEY, j.id); } catch {}
      if (!silent) toast('บันทึกโปรเจกต์แล้ว');
      refreshProjectList();
    } catch (e) { if (!silent) toast('บันทึกไม่สำเร็จ: ' + e.message); else console.warn('[anim] autosave', e); }
  }
  async function refreshProjectList() {
    try {
      const j = await api('/api/anim/projects');
      const sel = $('#an-project-list');
      sel.innerHTML = '<option value="">— เปิดโปรเจกต์ที่บันทึกไว้ —</option>' + j.items.map(p => `<option value="${esc(p.id)}" ${p.id === P.id ? 'selected' : ''}>${esc(p.title)} · ${p.scenes} ฉาก</option>`).join('');
    } catch {}
  }
  async function loadProject(id) {
    try {
      const j = await api('/api/anim/project?id=' + encodeURIComponent(id));
      pause(0);
      P = Object.assign(blankProject(), j);
      P.scenes.forEach(s => { s.id ||= uid(); if (s.duration && s.audio) s.cues = makeCues(s); });
      rt.buffers.clear(); rt.envelopes.clear(); rt.charCache.clear(); rt.active = P.scenes.length ? 0 : -1;
      try { localStorage.setItem(LAST_KEY, P.id); } catch {}
      writeForm(); renderAll();
      for (const s of P.scenes) decodeScene(s).catch(() => {});
    } catch (e) { toast('เปิดโปรเจกต์ไม่สำเร็จ: ' + e.message); }
  }
  async function deleteProject() {
    const id = $('#an-project-list').value || P.id;
    if (!id) { toast('ยังไม่ได้เลือกโปรเจกต์ที่จะลบ'); return; }
    const name = [...$('#an-project-list').options].find(o => o.value === id)?.textContent || P.title || id;
    if (!confirm(`ลบโปรเจกต์ "${name}"?\n(ไฟล์จะถูกย้ายไปโฟลเดอร์ anim_projects/_trash กู้คืนได้)`)) return;
    try {
      await api('/api/anim/project/delete', { id });
      if (id === P.id) {
        clearTimeout(saveTimer);
        pause(0); P = blankProject(); rt.active = -1; rt.buffers.clear(); rt.envelopes.clear(); rt.charCache.clear();
        try { localStorage.removeItem(LAST_KEY); } catch {}
        writeForm(); renderAll();
      }
      toast('ลบโปรเจกต์แล้ว');
      refreshProjectList();
    } catch (e) { toast('ลบไม่สำเร็จ: ' + e.message); }
  }
  function newProject() {
    if (P.scenes.length && !confirm('เริ่มเรื่องใหม่? (เรื่องปัจจุบันถูกบันทึกอัตโนมัติแล้ว)')) return;
    pause(0); P = blankProject(); rt.active = -1; rt.buffers.clear(); rt.envelopes.clear(); rt.charCache.clear();
    try { localStorage.removeItem(LAST_KEY); } catch {}
    writeForm(); renderAll(); refreshProjectList();
  }

  function renderAll() { renderChars(); renderScenes(); stage.built = -1; renderAt(player.T = 0); if (rt.active >= 0) selectScene(rt.active, { seek: false, scroll: false }); }

  // ------------------------------------------------------------------ events
  const isVisible = () => !$('#view-animate')?.classList.contains('hidden');
  function bind() {
    $('#an-gen-story').onclick = genStory;
    $('#an-gen-chars').onclick = () => (P.characters.some(c => !c.svg) ? allChars() : runBulk('วาดตัวละครใหม่', P.characters.map((_, i) => i), genCharacter));
    $('#an-gen-voice').onclick = () => allVoice(P.scenes.every(s => s.audio && !s._voiceStale));
    $('#an-gen-motion').onclick = () => allMotion(P.scenes.every(s => s.motion));
    $('#an-gen-bg').onclick = () => allBg(P.scenes.every(s => s.bg || s.bg_svg));
    $('#an-gen-all').onclick = genAll;
    $('#an-duration').addEventListener('change', () => { const c = $('#an-duration').value === 'custom'; $('#an-duration-custom').classList.toggle('hidden', !c); if (c) $('#an-duration-custom').focus(); });
    $('#an-cancel').onclick = () => { rt.cancel = true; $('#an-progress-text').textContent = 'กำลังหยุดหลังจบรายการนี้…'; };
    $('#an-save').onclick = () => saveProject(false);
    $('#an-new').onclick = newProject;
    $('#an-delete-project').onclick = deleteProject;
    $('#an-project-list').onchange = e => { if (e.target.value) loadProject(e.target.value); };
    $('#an-play').onclick = () => toggle('all');
    $('#an-play-scene').onclick = () => toggle('scene');
    $('#an-export').onclick = () => { const o = $('#an-export-opts'); o.classList.toggle('hidden'); if (!o.classList.contains('hidden')) { const pv = $('.an-preview'); pv.scrollTop = pv.scrollHeight; } };
    $('#an-export-go').onclick = exportPack;
    $('#an-undo').onclick = undo;
    $('#an-import-script').onclick = openScriptPicker;
    $('#an-view-list').onclick = () => setBoardView(false);
    $('#an-view-board').onclick = () => setBoardView(true);
    for (const kind of ['character', 'location']) {
      const btn = $(kind === 'character' ? '#an-lib-chars' : '#an-lib-locs'), box = $(kind === 'character' ? '#an-lib-char-picker' : '#an-lib-loc-picker');
      btn.onclick = async () => { box.classList.toggle('hidden'); if (!box.classList.contains('hidden')) { await loadLibrary(); renderLibPicker(kind); } };
      box.addEventListener('click', async e => {
        const b = e.target.closest('[data-act]'); const card = e.target.closest('.an-lib-item'); if (!b || !card) return;
        const list = kind === 'character' ? rt.library.characters : rt.library.locations, it = list[+card.dataset.k];
        if (b.dataset.act === 'lib-add') addFromLibrary(kind, it);
        if (b.dataset.act === 'lib-del' && confirm(`ลบ "${it.name || it.id}" ออกจากคลัง?`)) { await api('/api/anim/library/delete', { kind, id: it.id }); await loadLibrary(); renderLibPicker(kind); }
      });
    }
    const board = $('#an-board');
    let dragFrom = -1;
    board.addEventListener('dragstart', e => { const c = e.target.closest('.an-board-card'); if (c) { dragFrom = +c.dataset.i; c.classList.add('dragging'); e.dataTransfer.effectAllowed = 'move'; } });
    board.addEventListener('dragend', e => { e.target.closest('.an-board-card')?.classList.remove('dragging'); board.querySelectorAll('.drop').forEach(x => x.classList.remove('drop')); });
    board.addEventListener('dragover', e => { const c = e.target.closest('.an-board-card'); if (c) { e.preventDefault(); board.querySelectorAll('.drop').forEach(x => x.classList.remove('drop')); c.classList.add('drop'); } });
    board.addEventListener('drop', e => { const c = e.target.closest('.an-board-card'); if (c) { e.preventDefault(); moveScene(dragFrom, +c.dataset.i); } });
    board.addEventListener('click', e => {
      const c = e.target.closest('.an-board-card'); if (!c) return;
      const i = +c.dataset.i, act = e.target.closest('[data-act]')?.dataset.act;
      if (act === 'b-play') { selectScene(i, { seek: false, scroll: false }); play(timeline()[i].start, 'scene'); return; }
      if (act === 'b-dup') return duplicateScene(i);
      if (act === 'b-add') return insertScene(i);
      if (act === 'b-del') return deleteScene(i);
      selectScene(i, { scroll: false }); board.querySelectorAll('.an-board-card').forEach(x => x.classList.toggle('active', +x.dataset.i === i));
    });
    $('#an-use-ai-bg').onchange = () => { stage.built = -1; renderAt(player.T); };
    for (const id of ['#an-hook-text', '#an-hook-on', '#an-sfx', '#an-music']) $(id).addEventListener('input', () => { readForm(); renderAt(player.T); scheduleSave(); });
    for (const id of ['#an-voice', '#an-tone']) $(id).onchange = () => { readForm(); P.scenes.forEach(s => { if (s.audio) s._voiceStale = true; }); renderScenes(); toast('เปลี่ยนเสียงแล้ว กด "สร้างเสียง + ซับทุกฉาก" เพื่อสร้างใหม่'); };
    $('#an-aspect').onchange = () => { readForm(); renderAll(); scheduleSave(); };
    const tlEl = $('#an-timeline');
    tlEl.onclick = e => {
      const r = tlEl.getBoundingClientRect(); const T = clamp((e.clientX - r.left) / r.width, 0, 1) * totalDur();
      const seg = timeline().find(s => T >= s.start && T < s.end);
      if (seg) selectScene(seg.i, { seek: false });
      seek(T);
    };

    // character cards
    const chars = $('#an-chars');
    chars.addEventListener('input', e => {
      const card = e.target.closest('.an-char'); if (!card) return;
      const c = P.characters[+card.dataset.i]; const f = e.target.dataset.f;
      if (f && f !== 'svg') { c[f] = e.target.value; if (!f.startsWith('_')) scheduleSave(); }
    });
    chars.addEventListener('change', e => {
      const card = e.target.closest('.an-char'); if (!card) return;
      if (e.target.dataset.act === 'pose') { P.characters[+card.dataset.i]._pose = e.target.value; }
    });
    chars.addEventListener('click', e => {
      const btn = e.target.closest('button'); const card = e.target.closest('.an-char'); if (!btn || !card) return;
      const i = +card.dataset.i, c = P.characters[i];
      if (btn.dataset.act === 'gen') genCharacter(i).catch(() => {});
      if (btn.dataset.act === 'code') { c._showCode = !c._showCode; renderChars(); }
      if (btn.dataset.act === 'lib-save') saveToLibrary('character', { ...c, style: c.drawnStyle || c.style || P.charStyle || 'stick' });
      if (btn.dataset.act === 'apply-code') {
        const code = card.querySelector('[data-f="svg"]').value;
        if (!sanitizeSvg(code)) { toast('โค้ด SVG ไม่ถูกต้อง'); return; }
        pushHistory('แก้โค้ดตัวละคร'); c.svg = code; rt.charCache.delete(c.id); stage.built = -1; renderChars(); renderAt(player.T); scheduleSave(); toast('ใช้โค้ดตัวละครใหม่แล้ว');
      }
    });

    // stage layout editor
    $('#an-locs').addEventListener('click', e => {
      const btn = e.target.closest('[data-act]'); const card = e.target.closest('.an-loc'); if (!btn || !card) return;
      const l = P.locations[+card.dataset.li];
      if (btn.dataset.act === 'loc-code') { l._showCode = !l._showCode; renderLocations(); }
      if (btn.dataset.act === 'loc-lib') saveToLibrary('location', { ...l, name: l.id, bg_svg: l.bg_svg || P.scenes.find(x => x.location === l.id && x.bg_svg)?.bg_svg || '', aspect: P.aspect });
      if (btn.dataset.act === 'loc-apply') {
        try {
          const v = JSON.parse(card.querySelector('[data-f="loc-code"]').value);
          if (!Array.isArray(v.spots)) throw Error('ต้องมี "spots" เป็น array');
          pushHistory('แก้แผนผังเวที');
          l.setting = v.setting ?? l.setting;
          l.spots = v.spots.map(sp => ({ id: String(sp.id || 'spot'), label: sp.label || sp.id, x: clamp(+sp.x || 0.5, 0.05, 0.95), prop: SETPIECE[sp.prop] ? sp.prop : 'none' }));
          l._showCode = false; stage.built = -1; renderScenes(); renderAt(player.T); scheduleSave(); toast('ใช้แผนผังใหม่แล้ว');
        } catch (err) { toast('แผนผังผิดรูปแบบ: ' + err.message); }
      }
    });
    // scene cards
    const sc = $('#an-scenes');
    sc.addEventListener('input', e => {
      const card = e.target.closest('.an-scene'); if (!card) return;
      const s = P.scenes[+card.dataset.i]; const f = e.target.dataset.f;
      if (f === 'narration') { s.narration = e.target.value; if (s.audio) s._voiceStale = true; card.querySelector('.an-scene-text').textContent = s.narration; refreshSceneHead(+card.dataset.i); scheduleSave(); }
      else if (f === 'setting' || f === 'action_hint') { s[f] = e.target.value; if (f === 'action_hint') s._instruction = e.target.value; scheduleSave(); }
    });
    sc.addEventListener('change', e => {
      const card = e.target.closest('.an-scene'); if (!card) return;
      const s = P.scenes[+card.dataset.i];
      if (e.target.dataset.f === 'location') { pushHistory('เปลี่ยนสถานที่ของฉาก'); s.location = e.target.value; const lc = locationOf(s); if (lc) { s.setting = lc.setting; if (lc.bg_svg) s.bg_svg = lc.bg_svg; } stage.built = -1; renderScenes(); renderAt(player.T); scheduleSave(); return; }
      if (e.target.dataset.f === 'speaker') { s.speaker = e.target.value; stage.built = -1; renderAt(player.T); scheduleSave(); }
      if (e.target.dataset.cast) {
        const set = new Set(s.cast || []); e.target.checked ? set.add(e.target.dataset.cast) : set.delete(e.target.dataset.cast);
        s.cast = P.characters.map(c => c.id).filter(id => set.has(id));
        if (s.motion) toast('เปลี่ยนตัวละครในฉากแล้ว กด "คิดท่าทางใหม่" เพื่ออัปเดตท่า');
        stage.built = -1; renderAt(player.T); scheduleSave();
      }
    });
    sc.addEventListener('click', e => {
      const card = e.target.closest('.an-scene'); if (!card) return;
      const i = +card.dataset.i, s = P.scenes[i];
      const btn = e.target.closest('[data-act]'); if (!btn) return;
      const act = btn.dataset.act;
      if (act === 'select') { if (rt.active !== i) selectScene(i, { scroll: false }); return; }
      if (act === 'play-scene') { e.stopPropagation(); selectScene(i, { seek: false, scroll: false }); play(timeline()[i].start, 'scene'); return; }
      const guard = fn => { if (rt.busy) { toast('กำลังทำงานอื่นอยู่ รอสักครู่'); return; } rt.busy = true; fn().catch(err => toast(err.message)).finally(() => { rt.busy = false; }); };
      if (act === 'voice') guard(() => genVoice(i).then(() => renderScenes()));
      if (act === 'motion') guard(() => genMotion(i));
      if (act === 'bg') guard(() => genBg(i));
      if (act === 'bg-clear') { s.bg = ''; s.bg_svg = ''; renderScenes(); stage.built = -1; renderAt(player.T); scheduleSave(); }
      if (act === 'code') { s._showCode = !s._showCode; renderScenes(); }
      if (act === 'apply-code') {
        try {
          const m = JSON.parse(card.querySelector('[data-f="motion-code"]').value);
          if (!m || !(Array.isArray(m.beats) || Array.isArray(m.tracks))) throw Error('ต้องมี "beats" เป็น array');
          delete m.default;
          pushHistory('แก้โค้ดจังหวะ'); s.motion = m; stage.built = -1; renderScenes(); seek(timeline()[i].start + 0.001); scheduleSave(); toast('ใช้โค้ดท่าทางใหม่แล้ว');
        } catch (err) { toast('โค้ดท่าทางผิดรูปแบบ: ' + err.message); }
      }
      if (act === 'delete') deleteScene(i);
    });

    // pause when leaving the page; init when entering
    document.querySelectorAll('.nav[data-view]').forEach(b => b.addEventListener('click', () => {
      if (b.dataset.view === 'animate') onShow(); else if (player.playing) pause();
    }));
    window.addEventListener('keydown', e => {
      if (!isVisible() || /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || '')) return;
      if (e.code === 'Space') { e.preventDefault(); toggle('scene'); }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); undo(); }
    });
  }

  async function onShow() {
    const pn = $('#page-name'); if (pn) pn.textContent = '6. แอนิเมชันเวกเตอร์';
    refreshStatus(); loadLibrary(); updateUndo();
    if (!rt.inited) {
      rt.inited = true;
      await refreshProjectList();
      let last = ''; try { last = localStorage.getItem(LAST_KEY) || ''; } catch {}
      if (last) await loadProject(last); else renderAll();
    } else { startMiniLoop(); renderAt(player.T); }
  }

  function init() {
    if (!$('#view-animate')) return;
    bind();
    if (isVisible()) onShow();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();

  // exposed for debugging / future export
  window.AnimStudio = { get project() { return P; }, get _player() { return player; }, _ctx: () => actx, renderAt, play, pause, poseFor, sanitizeSvg, instantiate, applyPose, ITEM_SVG, SETPIECE, EMOTE_SVG };
})();
