const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];















const state = {







  view: 'create',







  activeId: null,







  media: [],







  template: {







    platform: 'Facebook',







    formatId: 'fb-reels',







    aspect: '9:16',







    outputWidth: 1080,







    outputHeight: 1920,







    zoom: 100,







    font: 'Kanit',







    preset: 'soft',







    transform: { scale: 100, rotate: 0, brightness: 100, motion: 'none' },







    pixabaySearch: { hashtags: '', imageCount: 6, videoCount: 2 },







    refPreset: 'slide-zoom',







    presentationMode: 'preset',







    transitionMode: 'random-dynamic',







    previewTime: 0,







    previewPlaying: true,







    previewPlaylist: [],







    previewIndex: 0,







    pacingMode: 'auto',







    pacingSeconds: 4.5







  },







  templateUrls: {}







};







window.state = state;















function toast(msg) {







  const el = $('#toast');







  if (!el) return;







  el.textContent = msg;







  el.classList.add('show');







  clearTimeout(toast.timer);







  toast.timer = setTimeout(() => el.classList.remove('show'), 2800);







}























function formatAIPostCaption(text) {







  if (!text) return '';







  return escapeHtml(text)







    .replace(/\{#([0-9a-fA-F]{3,6}):([^}]+)\}/g, '<span style="color:#$1;">$2</span>')







    .replace(/\n/g, '<br>');







}







function escapeHtml(value) {







  return String(value ?? '').replace(/[&<>"']/g, c => ({







    '&': '&amp;',







    '<': '&lt;',







    '>': '&gt;',







    '"': '&quot;',







    "'": '&#39;'







  }[c]));







}















async function post(url, data) {







  let r;







  try {







    r = await fetch(url, {







      method: 'POST',







      headers: { 'Content-Type': 'application/json' },







      body: JSON.stringify(data)







    });







  } catch {







    throw Error('ติดต่อเซิร์ฟเวอร์ไม่ได้ ตรวจสอบว่าเปิด server.py / start.bat อยู่หรือไม่');







  }







  let j;







  try { j = await r.json(); } catch { throw Error('เซิร์ฟเวอร์ตอบกลับไม่ถูกต้อง'); }







  if (!r.ok) throw Error(j.error || 'เกิดข้อผิดพลาด');







  return j;







}















const DEFAULT_SCRIPTS = [







  {







    id: 'sample-fermi-paradox',







    title: 'ปริศนาดาวเงียบ',







    short_headline: 'ปริศนาดาวเงียบ',







    topic: 'ปริศนา "ดาวเงียบ" ในจักรวาลกว้าง: มนุษย์ต่างดาวหายไปไหน? ไข 5 ข้ออ้างสุดปัง ทำไมเรายังหา "เพื่อนต่างดาว" ไม่เจอ!',







    body: 'จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงดูเหมือนจะมีสูงมาก แต่ทำไมจนถึงทุกวันนี้ เราถึงยังไม่เคยได้รับการติดต่อใดๆ เลย? นี่คือสิ่งที่นักวิทยาศาสตร์เรียกว่า Fermi Paradox หรือ ปริศนาดาวเงียบ...',







    content: 'จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงดูเหมือนจะมีสูงมาก แต่ทำไมจนถึงทุกวันนี้ เราถึงยังไม่เคยได้รับการติดต่อใดๆ เลย? นี่คือสิ่งที่นักวิทยาศาสตร์เรียกว่า Fermi Paradox หรือ ปริศนาดาวเงียบ...',







    mood: 'เล่าเรื่องให้ความรู้',







    story: 'วิเคราะห์วิทยาศาสตร์',







    duration: 30,







    type: 'ร่าง',







    scenes: [







      { narration: 'จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง', visual: 'deep space galaxy universe stars' },







      { narration: 'แต่ทำไมจนถึงทุกวันนี้ เราถึงยังไม่เคยพบเจอร่องรอยของสิ่งมีชีวิตต่างดาวเลยแม้แต่น้อย?', visual: 'telescope observatory astronomy' },







      { narration: 'นักวิทยาศาสตร์ตั้งทฤษฎี Fermi Paradox ไขคำตอบว่าพวกเขากำลังซ่อนตัว หรือเรายังหาไม่ถูกวิธีกันแน่', visual: 'alien planet extraterrestrial cosmos' }







    ],







    createdAt: new Date().toISOString(),







    updatedAt: new Date().toISOString()







  },







  {







    id: 'sample-moon-lost',







    title: 'โลกไร้เงาจันทร์',







    short_headline: 'โลกไร้เงาจันทร์',







    topic: 'โลกไร้เงาจันทร์: เมื่อเพื่อนซี้ "โลก-ดวงจันทร์" เลิกคบ ชีวิตเราจะป่วนแค่ไหน? เตรียมรับมือหายนะสุดกาว!',







    body: 'ลองจินตนาการดูสิครับ ถ้าวันดีคืนดี "ดวงจันทร์" เพื่อนซี้ตลอดกาลของโลก เกิดอันตรธานหายไปเฉยๆ ชีวิตบนโลกของเราจะเป็นอย่างไร? ไม่ใช่แค่กลางคืนจะมืดสนิท แต่น้ำขึ้นน้ำลงจะหยุดชะงัก แกนโลกจะแกว่งจนสภาพอากาศแปรปรวนสุดขั้ว!',







    content: 'ลองจินตนาการดูสิครับ ถ้าวันดีคืนดี "ดวงจันทร์" เพื่อนซี้ตลอดกาลของโลก เกิดอันตรธานหายไปเฉยๆ ชีวิตบนโลกของเราจะเป็นอย่างไร? ไม่ใช่แค่กลางคืนจะมืดสนิท แต่น้ำขึ้นน้ำลงจะหยุดชะงัก แกนโลกจะแกว่งจนสภาพอากาศแปรปรวนสุดขั้ว!',







    mood: 'สนุกสนาน ตื่นเต้น',







    story: 'สมมติเหตุการณ์ (What-if)',







    duration: 30,







    type: 'ร่าง',







    scenes: [







      { narration: 'ลองจินตนาการดูสิครับ ถ้าวันดีคืนดี ดวงจันทร์เพื่อนซี้ตลอดกาลของโลก เกิดอันตรธานหายไปเฉยๆ', visual: 'full moon night sky glowing' },







      { narration: 'ไม่ใช่แค่ท้องฟ้ายามค่ำคืนจะมืดมิด แต่น้ำขึ้นน้ำลงของมหาสมุทรจะลดฮวบลงอย่างรุนแรง', visual: 'ocean wave tides dark night' },







      { narration: 'แกนหมุนของโลกจะสูญเสียเสถียรภาพ ส่งผลให้สภาพอากาศทั่วโลกปั่นป่วนแบบคาดเดาไม่ได้', visual: 'storm extreme weather earth' }







    ],







    createdAt: new Date().toISOString(),







    updatedAt: new Date().toISOString()







  },







  {







    id: 'sample-solar-aliens',







    title: 'เอเลี่ยนใกล้ตัวเรา',







    short_headline: 'เอเลี่ยนใกล้ตัวเรา',







    topic: 'เอเลี่ยนอาจจะอยู่ใกล้กว่าที่คิด! 4 ดาวเคราะห์ในระบบสุริยะที่เราอาจมองข้ามการมีอยู่ของสิ่งมีชีวิตต่างดาว',







    body: 'ท่ามกลางการค้นหาสิ่งมีชีวิตต่างดาวในกาแล็กซีอันไกลโพ้น เราอาจลืมสำรวจเพื่อนบ้านใกล้เคียงในระบบสุริยะของเราเอง เช่น ดวงจันทร์ยูโรปาของดาวพฤหัส หรือเอนเซลาดัสของดาวเสาร์ ที่ซ่อนมหาสมุทรน้ำอุ่นไว้ใต้ผิวน้ำแข็งหนา!',







    content: 'ท่ามกลางการค้นหาสิ่งมีชีวิตต่างดาวในกาแล็กซีอันไกลโพ้น เราอาจลืมสำรวจเพื่อนบ้านใกล้เคียงในระบบสุริยะของเราเอง เช่น ดวงจันทร์ยูโรปาของดาวพฤหัส หรือเอนเซลาดัสของดาวเสาร์ ที่ซ่อนมหาสมุทรน้ำอุ่นไว้ใต้ผิวน้ำแข็งหนา!',







    mood: 'น่าค้นหา ลึกลับ',







    story: 'สำรวจวิทยาศาสตร์',







    duration: 30,







    type: 'ร่าง',







    scenes: [







      { narration: 'เอเลี่ยนอาจจะอยู่ใกล้กว่าที่เราคิด ท่ามกลางเพื่อนบ้านในระบบสุริยะของเราเอง', visual: 'solar system planets orbit space' },







      { narration: 'ดวงจันทร์ยูโรปาของดาวพฤหัส ซ่อนมหาสมุทรน้ำเหลวขนาดใหญ่ไว้ใต้เปลือกน้ำแข็งหนา', visual: 'jupiter europa icy moon ocean' },







      { narration: 'และใต้พวยน้ำแข็งของดวงจันทร์เอนเซลาดัส อาจมีสภาพแวดล้อมที่เหมาะสมต่อสิ่งมีชีวิตจุลินทรีย์', visual: 'saturn enceladus geyser ice' }







    ],







    createdAt: new Date().toISOString(),







    updatedAt: new Date().toISOString()







  }







];















let memoryScripts = null;















function allScripts() {







  if (Array.isArray(memoryScripts)) return memoryScripts;







  try {







    const raw = localStorage.getItem('makeVsoScripts');







    if (raw !== null) {







      const parsed = JSON.parse(raw);







      if (Array.isArray(parsed)) {







        memoryScripts = parsed;







        return memoryScripts;







      }







    }







  } catch (e) {}















  memoryScripts = JSON.parse(JSON.stringify(DEFAULT_SCRIPTS));







  try { localStorage.setItem('makeVsoScripts', JSON.stringify(memoryScripts)); } catch (e) {}







  return memoryScripts;







}















function putScripts(rows, syncServer = true) {







  memoryScripts = rows;







  try { localStorage.setItem('makeVsoScripts', JSON.stringify(rows)); } catch (e) {}







  updateCount();







  if (syncServer) {







    post('/api/scripts', rows).catch(e => console.warn('Could not sync scripts to server:', e));







  }







}















function updateCount() {







  const countEl = $('#script-count');







  if (countEl) countEl.textContent = allScripts().length;







}















function go(view) {







  window.go = go;







  if (view === 'savedTemplates' || view === 'presets') view = 'templates';







  state.view = view;







  $$('.view').forEach(e => e.classList.add('hidden'));







  const target = $('#view-' + view);







  if (target) target.classList.remove('hidden');















  $$('.nav[data-view]').forEach(b => b.classList.toggle('active', b.dataset.view === view));







  const pageNameEl = $('#page-name');







  if (pageNameEl) {







    pageNameEl.textContent = ({

      create: 'สร้างคอนเทนต์สคริป',

      library: 'สคริปที่บันทึกไว้',

      templates: 'ตัดต่อแบบเดี่ยว',

      batch: 'สร้างทีละหลายคลิป',
      dropclip: '5. โยนคลิป (Drop Video)',

      settings: 'Settings · API'

    })[view] || view;







  }















  if (view === 'library') renderLibrary();



  if (view === 'batch') initBatchStudio();
  if (view === 'dropclip') initDropClipStudio();







  if (view === 'templates') {







    renderTemplate();







    renderPresetLibrary();







    renderTransitionOptions();







    refreshPlaylistUi();







    initLiveCanvas();







  }







  persistUiState();







}















$$('.nav[data-view]').forEach(b => b.onclick = () => go(b.dataset.view));







$$('[data-goto]').forEach(b => b.onclick = () => go(b.dataset.goto));















function splitCamelCaseTag(tag) {
  const str = String(tag || '').trim().replace(/^#+/, '');
  if (!str) return [];
  if (/[\u0E00-\u0E7F]/.test(str)) {
    return [str];
  }
  const tokens = str.match(/[A-Z]+(?=[A-Z][a-z]|\d|\b)|[A-Z]?[a-z]+|\d+/g) || [str];
  const words = [];
  let i = 0;
  while (i < tokens.length) {
    if (tokens[i].toLowerCase() === 'sci' && i + 1 < tokens.length && tokens[i+1].toLowerCase() === 'fi') {
      words.push('SciFi');
      i += 2;
    } else {
      words.push(tokens[i]);
      i += 1;
    }
  }
  return words.length ? words : [str];
}

function formatSingleHashtag(word) {
  const clean = String(word || '').trim().replace(/[^A-Za-z0-9_]/g, '');
  if (!clean) return '';
  if (clean.toLowerCase() === 'scifi') return '#SciFi';
  if (clean === clean.toUpperCase() && clean.length <= 4) return '#' + clean;
  return '#' + clean.charAt(0).toUpperCase() + clean.slice(1);
}

function normalizeHashtagText(value) {
  const rawTags = Array.isArray(value) ? value : String(value || '').match(/#[^\s,]+/g) || [];
  const result = [];
  for (const raw of rawTags) {
    const splitWords = splitCamelCaseTag(raw);
    for (const w of splitWords) {
      if (/[\u0E00-\u0E7F]/.test(w)) {
        const clean = String(w).trim().replace(/[^#\p{L}\p{N}_]/gu, '');
        if (clean) {
          const formatted = clean.startsWith('#') ? clean : '#' + clean;
          if (!result.includes(formatted)) result.push(formatted);
        }
      } else {
        const formatted = formatSingleHashtag(w);
        if (formatted && !result.some(r => r.toLowerCase() === formatted.toLowerCase())) {
          result.push(formatted);
        }
      }
    }
  }
  return result.join(' ');
}

function getEnglishHashtags(item) {
  const raw = item?.hashtags_en || item?.hashtags || '';
  const rawTags = (Array.isArray(raw) ? raw : String(raw).match(/#[^\s,]+/g) || []);
  const tags = [];
  for (const t of rawTags) {
    for (const word of splitCamelCaseTag(t)) {
      if (/[\u0E00-\u0E7F]/.test(word)) continue;
      const formatted = formatSingleHashtag(word);
      if (formatted && formatted.length >= 3 && !tags.some(x => x.toLowerCase() === formatted.toLowerCase())) {
        tags.push(formatted);
      }
    }
  }
  if (tags.length < 3) {
    const excluded = new Set(['the', 'and', 'for', 'with', 'from', 'that', 'this', 'your', 'about', 'into', 'over', 'under', 'story', 'visual', 'beautiful', 'amazing']);
    const sceneTerms = Array.isArray(item?.scenes) ? item.scenes.map(scene => scene?.visual || '') : [];
    const words = [item?.title || '', item?.topic || '', ...sceneTerms].join(' ').match(/[A-Za-z][A-Za-z0-9]{2,}/g) || [];
    for (const word of words) {
      if (excluded.has(word.toLowerCase())) continue;
      const tag = formatSingleHashtag(word);
      if (tag && !tags.some(x => x.toLowerCase() === tag.toLowerCase())) tags.push(tag);
      if (tags.length >= 5) break;
    }
  }
  return tags.slice(0, 5);
}

function values() {







  const durEl = $('#duration');







  return {







    topic: $('#topic')?.value?.trim() || '',







    mood: $('#mood')?.value || 'อบอุ่น เป็นกันเอง',







    story: $('#story')?.value || 'เล่าเรื่องส่วนตัว',







    extra_notes: $('#extra-notes')?.value?.trim() || '',







    ...(durEl ? { duration: +durEl.value } : {}),







    title: $('#script-title')?.value?.trim() || '',
    short_headline: $('#script-short-headline')?.value?.trim() || extractCleanShortHeadline($('#script-title')?.value || ''),







    body: $('#script-body')?.value?.trim() || '',
    hashtags: normalizeHashtagText($('#script-hashtags')?.value || ''),
    hashtags_en: getEnglishHashtags({ hashtags: $('#script-hashtags')?.value || '', topic: $('#topic')?.value || '', title: $('#script-title')?.value || '', scenes: state.scenes || [] }),
    hashtags_th: ($('#script-hashtags')?.value?.match(/#[^\s,]+/g) || []).filter(tag => /[\u0E00-\u0E7F]/.test(tag)).slice(0, 2),







    media: state.media







  };







}















function setDirty() {







  const hasBody = !!$('#script-body')?.value?.trim();







  const saveBtn = $('#save-script');







  if (saveBtn) saveBtn.disabled = !hasBody;







  const draftStatus = $('#draft-status');







  if (draftStatus) {







    draftStatus.textContent = hasBody ? (state.activeId ? 'มีการแก้ไข' : 'รอบันทึก') : 'ยังไม่มีสคริป';







    draftStatus.classList.remove('saved');







  }







  const saveHint = $('#save-hint');







  if (saveHint) {







    saveHint.textContent = hasBody ? (state.activeId ? 'มีการแก้ไขที่ยังไม่ได้บันทึก' : 'กดบันทึกเพื่อเก็บสคริปนี้ในคลัง') : 'บันทึกสคริปไว้เปิดแก้ไขภายหลังได้';







  }







  countText();







}















function countText() {







  const text = $('#script-body')?.value || '';







  let words;







  if (typeof Intl.Segmenter === 'function') {







    const seg = new Intl.Segmenter('th', { granularity: 'word' });







    words = [...seg.segment(text)].filter(s => s.isWordLike).length;







  } else {







    words = text.trim() ? text.trim().split(/\s+/).length : 0;







  }







  const wEl = $('#word-count'), cEl = $('#char-count');







  if (wEl) wEl.textContent = `${words.toLocaleString()} คำ`;







  if (cEl) cEl.textContent = `${text.length.toLocaleString()} ตัวอักษร`;







}















['script-title', 'script-short-headline', 'script-body', 'script-hashtags', 'topic', 'extra-notes'].forEach(id => {
  const el = $('#' + id);
  if (el) el.addEventListener('input', () => { setDirty(); queueUiSave(); });
});

const scriptHashtagInput = $('#script-hashtags');
if (scriptHashtagInput) {
  scriptHashtagInput.addEventListener('blur', () => {
    if (scriptHashtagInput.value.trim()) {
      scriptHashtagInput.value = normalizeHashtagText(scriptHashtagInput.value);
      setDirty();
      queueUiSave();
    }
  });
}















if ($('#generate-script')) {







  $('#generate-script').onclick = async () => {







    const input = values();







    if (!input.topic) return toast('กรอกหัวข้อก่อนสร้างสคริป');







    const btn = $('#generate-script');







    btn.disabled = true;







    btn.textContent = 'กำลังเขียนสคริป…';







    try {







      const result = await post('/api/script', input);







      const scenes = result.scenes || [];







      $('#script-title').value = result.title || input.topic;
      if ($('#script-short-headline')) $('#script-short-headline').value = result.short_headline || extractCleanShortHeadline(result.title || input.topic);







      $('#script-body').value = scenes.map(s => s.narration).filter(Boolean).join('\n\n');
      $('#script-hashtags').value = normalizeHashtagText(result.hashtags || [...(result.hashtags_en || []), ...(result.hashtags_th || [])]);







      state.activeId = null;







      state.media = [];







      const ds = $('#draft-status');







      if (ds) { ds.textContent = 'สร้างแล้ว · ยังไม่บันทึก'; ds.classList.remove('saved'); }







      setDirty();







      queueUiSave();







      toast('สร้างสคริปเสร็จแล้ว ตรวจสอบและกดบันทึกได้เลย');







    } catch (e) {







      toast(e.message);







    } finally {







      btn.disabled = false;







      btn.innerHTML = 'สร้างสคริป <span>→</span>';







    }







  };







}















if ($('#save-script')) {







  $('#save-script').onclick = () => {







    const v = values();







    if (!v.body) return toast('ยังไม่มีเนื้อหาสคริปให้บันทึก');







    if (!v.title) v.title = v.topic || 'สคริปไม่มีชื่อ';







    const rows = allScripts(), now = new Date().toISOString();







    let item = rows.find(x => x.id === state.activeId);







    if (item) {







      Object.assign(item, v, {







        updatedAt: now,







        content: v.body,







        scenes: (state.scenes && state.scenes.length) ? state.scenes : (item.scenes || [])







      });







    } else {







      item = {







        id: crypto.randomUUID ? crypto.randomUUID() : ('draft-' + Date.now()),







        ...v,







        content: v.body,







        type: 'ร่าง',







        scenes: state.scenes || [],







        createdAt: now,







        updatedAt: now







      };







      rows.unshift(item);







      state.activeId = item.id;







    }







    putScripts(rows);







    const ds = $('#draft-status');







    if (ds) { ds.textContent = 'บันทึกแล้ว'; ds.classList.add('saved'); }







    const sh = $('#save-hint');







    if (sh) sh.textContent = 'บันทึกการแก้ไขล่าสุดแล้ว';







    $('#save-script').disabled = true;







    queueUiSave();















    // Re-render both views so data is unified in real time







    if (typeof renderLibrary === 'function') renderLibrary();







    if (typeof renderDraftLibrary === 'function') renderDraftLibrary(false);















    // If active in video studio, update canvas live







    if (activeDraftId === item.id) {







      applyDraftToCanvas(item);







    }















    toast('บันทึกการแก้ไขลงคลังและเชื่อมโยงชุดข้อมูลเรียบร้อย');







  };







}















function clearEditor() {







  state.activeId = null;







  state.media = [];







  if ($('#topic')) $('#topic').value = '';







  if ($('#script-title')) $('#script-title').value = '';
  if ($('#script-short-headline')) $('#script-short-headline').value = '';







  if ($('#script-body')) $('#script-body').value = '';
  if ($('#script-hashtags')) $('#script-hashtags').value = '';







  if ($('#extra-notes')) $('#extra-notes').value = '';







  if ($('#mood')) $('#mood').value = 'อบอุ่น เป็นกันเอง';







  if ($('#story')) $('#story').value = 'เล่าเรื่องส่วนตัว';







  if ($('#duration')) $('#duration').value = '30';







  const ds = $('#draft-status');







  if (ds) { ds.textContent = 'ยังไม่มีสคริป'; ds.classList.remove('saved'); }







  setDirty();







  queueUiSave();







}















if ($('#new-script')) {







  $('#new-script').onclick = () => {







    if ($('#script-body')?.value?.trim() && !$('#save-script')?.disabled && !confirm('สคริปนี้ยังไม่ได้บันทึก ต้องการเริ่มใหม่หรือไม่?')) return;







    clearEditor();







    go('create');







  };







}















const selectedScriptIds = new Set();







let libraryBatchEventsBound = false;















function updateLibraryBatchUi(filteredRows) {







  const selectAll = $('#library-select-all');







  const clearBtn = $('#btn-library-clear-select');







  const deleteBtn = $('#btn-library-delete-selected');







  const countBadge = $('#library-selected-count');















  const visibleIds = (filteredRows || []).map(x => x.id);







  const selectedCount = visibleIds.filter(id => selectedScriptIds.has(id)).length;















  if (countBadge) countBadge.textContent = `(${selectedCount})`;







  if (deleteBtn) deleteBtn.disabled = (selectedCount === 0);







  if (clearBtn) clearBtn.classList.toggle('hidden', selectedCount === 0);















  if (selectAll) {







    if (visibleIds.length > 0 && selectedCount === visibleIds.length) {







      selectAll.checked = true;







      selectAll.indeterminate = false;







    } else if (selectedCount > 0) {







      selectAll.checked = false;







      selectAll.indeterminate = true;







    } else {







      selectAll.checked = false;







      selectAll.indeterminate = false;







    }







  }







}















function initLibraryBatchEvents() {







  if (libraryBatchEventsBound) return;







  libraryBatchEventsBound = true;















  const selectAll = $('#library-select-all');







  if (selectAll) {







    selectAll.onchange = (e) => {







      const query = ($('#library-search')?.value || '').trim().toLocaleLowerCase('th');







      const rows = allScripts();







      const filtered = rows.filter(x => ((x.title || '') + ' ' + (x.topic || '') + ' ' + (x.body || x.content || '')).toLocaleLowerCase('th').includes(query));







      if (e.target.checked) {







        filtered.forEach(x => selectedScriptIds.add(x.id));







      } else {







        filtered.forEach(x => selectedScriptIds.delete(x.id));







      }







      renderLibrary();







    };







  }















  const clearBtn = $('#btn-library-clear-select');







  if (clearBtn) {







    clearBtn.onclick = () => {







      selectedScriptIds.clear();







      renderLibrary();







    };







  }















  const deleteBtn = $('#btn-library-delete-selected');







  if (deleteBtn) {







    deleteBtn.onclick = () => {







      const count = selectedScriptIds.size;







      if (count === 0) return;







      if (!confirm(`คุณต้องการลบสคริปต์ที่เลือกจำนวน ${count} รายการออกจากคลังใช่หรือไม่?`)) return;















      const remaining = allScripts().filter(x => !selectedScriptIds.has(x.id));







      putScripts(remaining);







      selectedScriptIds.clear();







      renderLibrary();







      if (typeof renderDraftLibrary === 'function') renderDraftLibrary(false);







      toast(`ลบสคริปต์ ${count} รายการเรียบร้อยแล้ว`);







    };







  }















  const searchInput = $('#library-search');







  if (searchInput) {







    searchInput.oninput = () => {







      renderLibrary();







    };







  }







}















function renderLibrary() {







  initLibraryBatchEvents();















  const rows = allScripts();







  const query = ($('#library-search')?.value || '').trim().toLocaleLowerCase('th');







  const filtered = rows.filter(x => ((x.title || '') + ' ' + (x.topic || '') + ' ' + (x.body || x.content || '')).toLocaleLowerCase('th').includes(query));







  const root = $('#library-list');







  if (!root) return;







  const countEl = $('#library-count');







  if (countEl) countEl.textContent = `${filtered.length} สคริป`;















  root.innerHTML = filtered.map(x => {







    const isSelected = selectedScriptIds.has(x.id);







    const date = x.updatedAt ? new Date(x.updatedAt).toLocaleDateString('th-TH', { year: 'numeric', month: 'short', day: 'numeric' }) : '';







    const bodySnippet = (x.body || x.content || '').slice(0, 160) + ((x.body || x.content || '').length > 160 ? '...' : '');







    return `<article class="script-card ${isSelected ? 'selected' : ''}" data-id="${escapeHtml(x.id)}">







      <div class="script-card-top" style="display:flex; justify-content:space-between; align-items:center;">







        <div class="script-card-check">







          <input type="checkbox" class="script-select-checkbox" data-id="${escapeHtml(x.id)}" ${isSelected ? 'checked' : ''} title="เลือกสคริปต์นี้">







          <small>${escapeHtml(x.mood || 'ร่างบทความ')}</small>







        </div>







        ${x.duration ? `<small>${escapeHtml(x.duration)} วินาที</small>` : ''}







      </div>







      <h3>${escapeHtml(x.title || x.topic || 'ไม่มีชื่อ')}</h3>







      <p>${escapeHtml(bodySnippet)}</p>







      <div class="script-card-footer">







        <small>แก้ไข ${escapeHtml(date)}</small>







        <div class="card-actions">







          <button class="open-script">เปิดแก้ไข</button>







          <button class="outline-button send-vdo-btn" style="padding:4px 8px; font-size:11px;" onclick="event.stopPropagation(); window.sendLibraryItemToVideoStudio('${escapeHtml(x.id)}')">🎬 จัดเทมเพลต</button>







          <button class="delete-script" title="ลบสคริปต์นี้">ลบ</button>







        </div>







      </div>







    </article>`;







  }).join('');















  updateLibraryBatchUi(filtered);















  const emptyEl = $('#library-empty');







  if (emptyEl) {







    emptyEl.classList.toggle('hidden', filtered.length > 0);







    if (rows.length && filtered.length === 0) {







      emptyEl.querySelector('b').textContent = 'ไม่พบสคริปที่ค้นหา';







      emptyEl.querySelector('p').textContent = 'ลองค้นหาด้วยคำอื่น';







      emptyEl.querySelector('[data-goto]')?.classList.add('hidden');







    } else {







      emptyEl.querySelector('b').textContent = 'ยังไม่มีสคริปที่บันทึกไว้';







      emptyEl.querySelector('p').textContent = 'สร้างสคริปแรกของคุณ แล้วบันทึกไว้ที่หน้านี้';







      emptyEl.querySelector('[data-goto]')?.classList.remove('hidden');







    }







  }















  root.querySelectorAll('.script-card').forEach(card => {







    const id = card.dataset.id;







    const chk = card.querySelector('.script-select-checkbox');















    // Click checkbox







    if (chk) {







      chk.onclick = (e) => {







        e.stopPropagation();







        if (chk.checked) {







          selectedScriptIds.add(id);







        } else {







          selectedScriptIds.delete(id);







        }







        card.classList.toggle('selected', chk.checked);







        updateLibraryBatchUi(filtered);







      };







    }















    // Click card body to toggle selection (if not clicking buttons)







    card.onclick = (e) => {







      if (e.target.closest('button') || e.target.closest('input')) return;







      const willSelect = !selectedScriptIds.has(id);







      if (willSelect) {







        selectedScriptIds.add(id);







      } else {







        selectedScriptIds.delete(id);







      }







      if (chk) chk.checked = willSelect;







      card.classList.toggle('selected', willSelect);







      updateLibraryBatchUi(filtered);







    };















    // Open button







    const openBtn = card.querySelector('.open-script');







    if (openBtn) {







      openBtn.onclick = (e) => {







        e.stopPropagation();







        openScript(id);







      };







    }















    // Individual Delete button







    const delBtn = card.querySelector('.delete-script');







    if (delBtn) {







      delBtn.onclick = (e) => {







        e.stopPropagation();







        const item = rows.find(x => x.id === id);







        const name = item?.title || item?.topic || 'ไม่มีชื่อ';







        if (!confirm(`ต้องการลบสคริปต์ "${name}" ออกจากคลังใช่หรือไม่?`)) return;















        selectedScriptIds.delete(id);







        const remaining = allScripts().filter(x => x.id !== id);







        putScripts(remaining);







        renderLibrary();







        if (typeof renderDraftLibrary === 'function') renderDraftLibrary(false);







        toast('ลบสคริปต์เรียบร้อยแล้ว');







      };







    }







  });







}















function openScript(id) {







  const item = allScripts().find(x => x.id === id);







  if (!item) return;







  state.activeId = item.id;







  state.media = item.media || [];







  state.scenes = item.scenes || [];







  if ($('#topic')) $('#topic').value = item.topic || '';







  if ($('#script-title')) $('#script-title').value = item.title || item.topic || '';
  if ($('#script-short-headline')) $('#script-short-headline').value = item.short_headline || extractCleanShortHeadline(item.title || item.topic || '');







  if ($('#script-body')) $('#script-body').value = item.body || item.content || '';
  if ($('#script-hashtags')) $('#script-hashtags').value = normalizeHashtagText(item.hashtags || [...getEnglishHashtags(item), ...(Array.isArray(item.hashtags_th) ? item.hashtags_th : [])]);







  if ($('#extra-notes')) $('#extra-notes').value = item.extra_notes || '';







  if ($('#mood')) $('#mood').value = item.mood || 'อบอุ่น เป็นกันเอง';







  if ($('#story')) $('#story').value = item.story || 'เล่าเรื่องส่วนตัว';







  if ($('#duration')) $('#duration').value = String(item.duration || 30);







  const ds = $('#draft-status');







  if (ds) { ds.textContent = 'เปิดจากคลัง'; ds.classList.add('saved'); }







  const sh = $('#save-hint');







  if (sh) sh.textContent = 'แก้ไขแล้วกดบันทึกเพื่ออัปเดต';







  setDirty();







  const sb = $('#save-script');







  if (sb) sb.disabled = true;







  queueUiSave();







  go('create');







  toast('เปิดสคริปต์เรียบร้อย พร้อมแก้ไขได้ทันที');







}















window.openScriptFromRepository = function(id) {







  openScript(id);







};















const UI_STORAGE_KEY = 'makeVsoUiState';







let uiSaveTimer;















function persistUiState() {







  const data = {







    view: state.view,







    activeId: state.activeId,







    topic: $('#topic')?.value || '',







    title: $('#script-title')?.value || '',







    body: $('#script-body')?.value || '',
    hashtags: $('#script-hashtags')?.value || '',







    extra_notes: $('#extra-notes')?.value || '',







    mood: $('#mood')?.value || 'อบอุ่น เป็นกันเอง',







    story: $('#story')?.value || 'เล่าเรื่องส่วนตัว',







    duration: $('#duration')?.value || '30'







  };







  try { localStorage.setItem(UI_STORAGE_KEY, JSON.stringify(data)); } catch (e) {}







}















function queueUiSave() {







  clearTimeout(uiSaveTimer);







  uiSaveTimer = setTimeout(persistUiState, 300);







}















window.addEventListener('pagehide', persistUiState);















function restoreUiState() {







  try {







    const data = JSON.parse(localStorage.getItem(UI_STORAGE_KEY) || 'null');







    if (!data) return;







    if ($('#topic')) $('#topic').value = data.topic || '';







    if ($('#script-title')) $('#script-title').value = data.title || '';
    if ($('#script-short-headline')) $('#script-short-headline').value = data.short_headline || extractCleanShortHeadline(data.title || '');







    if ($('#script-body')) $('#script-body').value = data.body || '';
    if ($('#script-hashtags')) $('#script-hashtags').value = data.hashtags || '';







    if ($('#extra-notes')) $('#extra-notes').value = data.extra_notes || '';







    if ($('#mood')) $('#mood').value = data.mood || 'อบอุ่น เป็นกันเอง';







    if ($('#story')) $('#story').value = data.story || 'เล่าเรื่องส่วนตัว';







    if ($('#duration')) $('#duration').value = data.duration || '30';







    state.activeId = data.activeId || null;







    state.view = data.view || 'create';







  } catch (e) {}







}















// ==========================================







// AIPost 18 Template Presets







// ==========================================







const refTemplateStyles = [







  {







    "id": "slide-zoom",







    "name": "สไลด์ซูม (Slide Zoom Classic)",







    "badge": "คลาสสิก • ซูมภาพ",







    "category": "Classic Ken Burns",







    "templateLayout": "slide-zoom",







    "defaultTransition": "cross-zoom",







    "accentColor": "#fde047",







    "secondaryColor": "#6366f1",







    "description": "เทมเพลตมาตรฐาน ซูมและแพนภาพเต็มจอแบบนุ่มนวล พร้อมพาร์ติเคิล คลื่นเสียง และซับไตเติลสีเหลืองขอบดำ",







    "background": "linear-gradient(180deg, #0f172a, #1e293b)",







    "captionStyle": {







      "fontSize": 64,







      "color": "#fde047",







      "strokeColor": "#000000",







      "strokeWidth": 16,







      "yPositionRatio": 0.45,







      "enterPresets": [







        "scaleUp",







        "slideUp"







      ]







    },







    "defaultCaptions": [







      "สรุปประเด็นสำคัญ\n{#fb923c:เข้าใจง่าย} {#ffffff:ในคลิปเดียว!}",







      "{#fde047:เคล็ดลับที่ 1}\n{#ffffff:เริ่มต้นอย่างถูกวิธี}",







      "ประหยัดเวลาทำงานขึ้น {#4ade80:10 เท่า!}",







      "{#38bdf8:นำไปปรับใช้}\n{#ffffff:เห็นผลลัพธ์ทันที}",







      "{#f87171:กดแชร์เก็บไว้}\n{#ffffff:ดูย้อนหลังได้เลย!}"







    ],







    "defaultSubtitles": [







      "วันนี้เรามาสรุปประเด็นสำคัญจากบทความนี้ แบบเข้าใจง่ายในคลิปเดียว",







      "เคล็ดลับข้อแรก คือการวางโครงสร้างและเริ่มต้นอย่างถูกวิธีตั้งแต่ก้าวแรก",







      "ช่วยให้คุณประหยัดเวลาและเพิ่มประสิทธิภาพการทำงานได้มากกว่าสิบเท่า",







      "เป็นเทคนิคที่สามารถนำไปปรับใช้กับงานจริงและเห็นผลลัพธ์ได้ทันที",







      "ถ้าชอบความรู้ดีๆ แบบนี้ อย่าลืมกดไลก์และกดแชร์เก็บไว้ดูย้อนหลัง"







    ]







  },







  {







    "id": "podcast-audiogram",







    "name": "พอดแคสต์ ออดิโอแกรม (Podcast Audiogram 360°)",







    "badge": " วงแหวนคลื่นเสียง",







    "category": "Remotion Audiogram",







    "templateLayout": "podcast-audiogram",







    "defaultTransition": "circle-iris",







    "accentColor": "#38bdf8",







    "secondaryColor": "#f43f5e",







    "description": "กรอบภาพวงกลมสไตล์แผ่นเสียง ล้อมด้วยกราฟิกคลื่นเสียง 360° เต้นตามเสียงพากย์ + ป้าย ON AIR และแถบเวลาพอดแคสต์",







    "background": "linear-gradient(180deg, #090d16, #1e1b4b)",







    "captionStyle": {







      "fontSize": 60,







      "color": "#ffffff",







      "strokeColor": "#000000",







      "strokeWidth": 14,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "fade",







        "slideUp"







      ]







    },







    "defaultCaptions": [







      "AI PODCAST {#38bdf8:สรุปเรื่องเด่น}",







      "ฟังเพลิน {#4ade80:เข้าใจแก่นแท้ใน 1 นาที}",







      "วิเคราะห์ลึก {#fde047:พร้อมนำไปใช้จริง}",







      "กดติดตาม {#f43f5e:ฟังสาระดีๆ ทุกวัน}"







    ],







    "defaultSubtitles": [







      "ยินดีต้อนรับเข้าสู่ช่วงสรุปบทความพิเศษ ฟังเข้าใจง่ายในหนึ่งนาที",







      "ประเด็นสำคัญของเรื่องนี้เริ่มต้นจากสิ่งที่หลายคนอาจมองข้ามไปในชีวิตประจำวัน",







      "เมื่อเราเข้าใจกลไกหลักแล้ว จะสามารถนำไปปรับใช้ให้เกิดผลลัพธ์ได้ทันที",







      "ฝากกดติดตามเพจไว้ เพื่อไม่พลาดบทความและเสียงสรุปดีๆ แบบนี้ในทุกวัน"







    ]







  },







  {







    "id": "breaking-news-hud",







    "name": "ข่าวด่วน ทีวีบรอดแคสต์ (Breaking News & Ticker)",







    "badge": " ป้ายข่าว + ตัววิ่ง",







    "category": "Broadcast Lower-Third",







    "templateLayout": "breaking-news-hud",







    "defaultTransition": "whip-slide",







    "accentColor": "#ef4444",







    "secondaryColor": "#f59e0b",







    "description": "กราฟิกรายการข่าวทีวี ป้ายไฟกะพริบ LIVE BREAKING + แถบพาดหัวข่าว Lower-Third + แถบตัววิ่งข่าวด้านล่างสุดตลอดคลิป",







    "background": "linear-gradient(180deg, #111827, #1f2937)",







    "captionStyle": {







      "fontSize": 62,







      "color": "#ffffff",







      "strokeColor": "#000000",







      "strokeWidth": 16,







      "yPositionRatio": 0.45,







      "enterPresets": [







        "slideUp",







        "scaleUp"







      ]







    },







    "defaultCaptions": [







      "{#ef4444:เกาะติดประเด็นร้อน}\nที่คุณต้องรู้วันนี้!",







      "เปิดข้อมูลจริง {#fde047:เจาะลึกทุกมุมมอง}",







      "ผลกระทบสำคัญ {#38bdf8:ที่กำลังจะเกิดขึ้น}",







      "{#4ade80:แชร์ด่วน!} ให้เพื่อนรู้ทันเทรนด์"







    ],







    "defaultSubtitles": [







      "เกาะติดประเด็นสำคัญที่กำลังเป็นที่สนใจ สรุปครบจบในคลิปเดียว",







      "จากการตรวจสอบข้อมูลเชิงลึกพบจุดที่น่าสนใจและส่งผลโดยตรงต่อพวกเราทุกคน",







      "แนวโน้มนี้กำลังเปลี่ยนแปลงอย่างรวดเร็ว จึงควรเตรียมความพร้อมตั้งแต่วันนี้",







      "กดแชร์คลิปนี้เพื่อส่งต่อข้อมูลสำคัญให้เพื่อนและคนใกล้ตัวรู้ทันไปพร้อมกัน"







    ]







  },







  {







    "id": "creator-kinetic-pop",







    "name": "ครีเอเตอร์ ป๊อปการ์ด 3D (Creator Bento & Timer Ring)",







    "badge": " การ์ดลอย + วงแหวนเวลา",







    "category": "Remotion Kinetic Scenes",







    "templateLayout": "creator-kinetic-pop",







    "defaultTransition": "flash-pop",







    "accentColor": "#4ade80",







    "secondaryColor": "#fde047",







    "description": "จัดวางภาพในกรอบการ์ดลอย 3D ขอบนีออน + วงแหวนนับเวลาแต่ละฉาก + กราฟิกรูปทรงเรขาคณิตลอยเคลื่อนไหวและซับเด้ง Pop-up",







    "background": "linear-gradient(160deg, #090d16, #131c31)",







    "captionStyle": {







      "fontSize": 64,







      "color": "#4ade80",







      "strokeColor": "#000000",







      "strokeWidth": 16,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "scaleUp",







        "slideUp"







      ]







    },







    "defaultCaptions": [







      "3 ความลับ {#4ade80:ที่คนสำเร็จ}\nไม่เคยบอกคุณ!",







      "1. โฟกัสสิ่งที่ {#fde047:สร้างผลลัพธ์จริง}",







      "2. ใช้ระบบ {#38bdf8:AI อัตโนมัติ} ช่วยทำงาน",







      "3. ลงมือทำทันที {#f87171:อย่ารอให้พร้อม!}"







    ],







    "defaultSubtitles": [







      "รู้ไหมว่ามีเคล็ดลับสำคัญที่ช่วยให้เราเข้าใจเรื่องนี้ได้เร็วขึ้นหลายเท่า",







      "ข้อแรก ให้โฟกัสเฉพาะแก่นสำคัญที่สร้างผลลัพธ์หลักและตัดสิ่งฟุ่มเฟือยออก",







      "ข้อสอง นำเทคนิคและข้อมูลที่ถูกต้องมาประยุกต์ใช้อย่างเป็นระบบ",







      "และข้อสุดท้าย คือการลงมือทำทันทีตั้งแต่วันนี้โดยไม่ต้องรอให้สมบูรณ์แบบ"







    ]







  },







  {







    "id": "cyberpunk-tech-hud",







    "name": "ไซเบอร์พังก์ สแกนเนอร์ HUD (Sci-Fi Scanner & Radar)",







    "badge": " เลเซอร์สแกน + เรดาร์",







    "category": "Motion Canvas Sci-Fi",







    "templateLayout": "cyberpunk-tech-hud",







    "defaultTransition": "glitch-cut",







    "accentColor": "#22d3ee",







    "secondaryColor": "#e879f9",







    "description": "กราฟิก HUD อนาคต เส้นเลเซอร์สแกนภาพขึ้น-ลง + เรดาร์หมุนมุมจอ + กรอบเล็งเป้าหมาย และคลื่นเสียงดิจิทัลซ้าย-ขวา",







    "background": "linear-gradient(180deg, #020617, #0f172a)",







    "captionStyle": {







      "fontSize": 62,







      "color": "#22d3ee",







      "strokeColor": "#000000",







      "strokeWidth": 16,







      "yPositionRatio": 0.45,







      "enterPresets": [







        "glitch",







        "scaleUp"







      ]







    },







    "defaultCaptions": [







      "{#22d3ee:AI DATA SCAN}\nเจาะลึกข้อมูลอนาคต",







      "วิเคราะห์ระบบ {#e879f9:แม่นยำ 100%}",







      "{#4ade80:อัปเกรดความรู้} ก้าวทันโลกยุคใหม่",







      "{#fde047:กดเซฟไว้} ใช้เป็นคัมภีร์ได้เลย"







    ],







    "defaultSubtitles": [







      "เจาะลึกข้อมูลเชิงเทคนิคและเรื่องน่ารู้ด้วยมุมมองใหม่ที่คุณอาจไม่เคยเห็นมาก่อน",







      "ระบบและกลไกเบื้องหลังเรื่องนี้มีความน่าทึ่งกว่าที่หลายคนคิดไว้มาก",







      "การเข้าใจหลักการที่แท้จริงจะช่วยให้เราก้าวทันการเปลี่ยนแปลงของโลกยุคใหม่",







      "กดบันทึกคลิปนี้เก็บไว้ดูทบทวนและแชร์ต่อให้เพื่อนที่สนใจเรื่องเดียวกันได้เลย"







    ]







  },







  {







    "id": "polaroid-film-showcase",







    "name": "โพลารอยด์ สตอรี่บอร์ด & แถบฟิล์ม (Polaroid & 35mm Film)",







    "badge": " กรอบโพลารอยด์ + ฟิล์มวิ่ง",







    "category": "Scrapbook / Storyboard",







    "templateLayout": "polaroid-film-showcase",







    "defaultTransition": "card-flip-3d",







    "accentColor": "#fbbf24",







    "secondaryColor": "#fb7185",







    "description": "แสดงภาพและวิดีโอในกรอบรูปโพลารอยด์เอียงมีมิติพร้อมเทปแปะ + แถบหนามเตยฟิล์ม 35mm วิ่งด้านข้างซ้าย-ขวาสุดคลาสสิก",







    "background": "linear-gradient(160deg, #1c1917, #292524)",







    "captionStyle": {







      "fontSize": 60,







      "color": "#fef08a",







      "strokeColor": "#000000",







      "strokeWidth": 15,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "scaleUp",







        "fade"







      ]







    },







    "defaultCaptions": [







      "เปิดบันทึก {#fbbf24:เรื่องราวสุดทึ่ง}",







      "ภาพสะท้อน {#fb7185:ที่คุณไม่เคยรู้มาก่อน}",







      "เก็บตกทุกเกร็ดความรู้ {#4ade80:แบบเข้าใจง่าย}",







      "กดแชร์เรื่องราวดีๆ {#38bdf8:ส่งต่อแรงบันดาลใจ}"







    ],







    "defaultSubtitles": [







      "พาเปิดบันทึกเรื่องราวน่ารู้และเกร็ดประวัติศาสตร์ที่น่าติดตามไปพร้อมกัน",







      "ทุกภาพและเหตุการณ์ล้วนมีที่มาที่ไปซึ่งซ่อนความลับที่น่าทึ่งเอาไว้",







      "เมื่อนำจิ๊กซอว์แต่ละชิ้นมาต่อกัน เราจะเห็นภาพรวมที่ชัดเจนและเข้าใจง่ายขึ้น",







      "หากชอบเรื่องราวสไตล์สตอรี่บอร์ดแบบนี้ ฝากกดไลก์และแชร์เป็นกำลังใจด้วยนะ"







    ]







  },







  {







    "id": "infographic-timeline",







    "name": "อินโฟกราฟิก สเต็ปไทม์ไลน์ (Step Timeline & Data Bars)",







    "badge": " ไทม์ไลน์ขั้นตอน + กราฟ",







    "category": "Motion Canvas Explainer",







    "templateLayout": "infographic-timeline",







    "defaultTransition": "shutter-slices",







    "accentColor": "#818cf8",







    "secondaryColor": "#34d399",







    "description": "แสดงเส้นไทม์ไลน์จุดเชื่อมต่อ 1-2-3-4-5 ด้านบนที่วิ่งสว่างตามท่อนพูดจริง + กราฟแท่งอนิเมชัน และหน้าต่างสื่อแบบอินโฟกราฟิก",







    "background": "linear-gradient(180deg, #0f172a, #172554)",







    "captionStyle": {







      "fontSize": 58,







      "color": "#ffffff",







      "strokeColor": "#000000",







      "strokeWidth": 15,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "slideUp",







        "scaleUp"







      ]







    },







    "defaultCaptions": [







      "{#34d399:STEP 01} • เริ่มต้นทำความเข้าใจ",







      "{#818cf8:STEP 02} • วิเคราะห์โครงสร้างหลัก",







      "{#38bdf8:STEP 03} • เชื่อมโยงข้อมูลสำคัญ",







      "{#fde047:STEP 04} • สรุปผลลัพธ์นำไปใช้จริง"







    ],







    "defaultSubtitles": [







      "มาไล่เรียงข้อมูลเรื่องนี้ทีละขั้นตอนแบบอินโฟกราฟิกเพื่อให้เห็นภาพชัดเจนที่สุด",







      "จุดเริ่มต้นสำคัญคือการเข้าใจโครงสร้างและปัจจัยหลักที่เกี่ยวข้องทั้งหมด",







      "จากนั้นนำข้อมูลแต่ละส่วนมาเชื่อมโยงกันเพื่อดูแนวโน้มและผลลัพธ์ที่เกิดขึ้น",







      "เพียงเท่านี้เราก็จะได้ข้อสรุปที่ครบถ้วนและนำไปใช้งานต่อได้ทันที"







    ]







  },







  {







    "id": "cinematic-letterbox",







    "name": "ซีเนมาติก ช่องมองกล้อง (Cinema Letterbox & Viewfinder)",







    "badge": " กรอบกล้อง REC + แฟลร์",







    "category": "Documentary Viewfinder",







    "templateLayout": "cinematic-letterbox",







    "defaultTransition": "cross-zoom",







    "accentColor": "#f59e0b",







    "secondaryColor": "#ef4444",







    "description": "แถบดำภาพยนตร์จอกว้าง + กรอบช่องมองกล้อง Viewfinder [ + ] + ไฟกะพริบ ● REC 4K, แถบวัดเสียง dB, แสงแฟลร์ และซับสารคดีพรีเมียม",







    "background": "linear-gradient(135deg, #05070e, #131633)",







    "captionStyle": {







      "fontSize": 60,







      "color": "#fde68a",







      "strokeColor": "#000000",







      "strokeWidth": 14,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "fade",







        "slideUp"







      ]







    },







    "defaultCaptions": [







      "สารคดีพิเศษ {#f59e0b:เจาะลึกเรื่องจริง}",







      "วิเคราะห์ทุกมิติ {#4ade80:อย่างตรงไปตรงมา}",







      "เปิดมุมมองใหม่ {#38bdf8:ที่คุณไม่เคยเห็น}",







      "แชร์ต่อสาระดีๆ {#fb923c:ให้คนที่คุณรัก}"







    ],







    "defaultSubtitles": [







      "รับชมเรื่องราวเจาะลึกสไตล์สารคดีที่จะพาคุณไปเห็นมุมมองใหม่ของเรื่องนี้",







      "ทุกรายละเอียดถูกถ่ายทอดและวิเคราะห์อย่างตรงไปตรงมาเพื่อความเข้าใจที่แท้จริง",







      "สะท้อนให้เห็นถึงความสำคัญและเรื่องราวเบื้องหลังที่น่าค้นหาอย่างยิ่ง",







      "สามารถกดแชร์คลิปนี้เพื่อส่งต่อสาระความรู้ดีๆ ให้กับเพื่อนๆ ได้ทันที"







    ]







  },







  {







    "id": "tiktok-pop-sticker",







    "name": "ติ๊กต็อก ป๊อปสติ๊กเกอร์ & บับเบิ้ล (TikTok Pop Sticker & Tape)",







    "badge": " สติ๊กเกอร์ LIKE! + เทปคาด",







    "category": "TikTok Promo Pop",







    "templateLayout": "tiktok-pop-sticker",







    "defaultTransition": "flash-pop",







    "accentColor": "#f43f5e",







    "secondaryColor": "#3b82f6",







    "description": "พื้นหลังคัลเลอร์บล็อกสดใส + กรอบภาพขอบมน + สติ๊กเกอร์ป๊อปอาร์ตตั๋ว LIKE!, หน้ายิ้ม, ดวงตา, หัวใจเด้งดึ๋ง และแถบเทปคาดเฉียง TIK-TOK PROMO",







    "background": "linear-gradient(135deg, #2563eb, #0f172a)",







    "captionStyle": {







      "fontSize": 62,







      "color": "#ffffff",







      "strokeColor": "#000000",







      "strokeWidth": 15,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "scaleUp",







        "slideUp"







      ]







    },







    "defaultCaptions": [







      "เทรนด์มาแรง {#f43f5e:ห้ามพลาดเด็ดขาด!}",







      "รู้หรือไม่? {#fde047:เรื่องนี้มีคำตอบ}",







      "สรุปสั้นๆ {#4ade80:เข้าใจใน 30 วิ}",







      "กดหัวใจ {#f43f5e:แล้วแชร์ให้เพื่อนเลย!}"







    ],







    "defaultSubtitles": [







      "พามาอัปเดตเรื่องราวสุดฮิตที่กำลังเป็นกระแสและหลายคนอยากรู้คำตอบ",







      "เบื้องหลังของเรื่องนี้มีจุดที่น่าสนใจและใกล้ตัวเรามากกว่าที่คิดไว้",







      "สรุปแก่นสำคัญแบบสั้นกระชับเพื่อให้เข้าใจภาพรวมทั้งหมดได้ในทันที",







      "ถ้าชอบคลิปสไตล์ป๊อปสดใสแบบนี้ อย่าลืมกดหัวใจและแชร์ต่อให้เพื่อนๆ ด้วยนะ"







    ]







  },







  {







    "id": "minimal-video-player",







    "name": "มินิมอล วิดีโอเพลเยอร์ (Minimal Floating Player UI)",







    "badge": " หน้าต่างเครื่องเล่นมินิมอล",







    "category": "Minimal Player Window",







    "templateLayout": "minimal-video-player",







    "defaultTransition": "whip-slide",







    "accentColor": "#ef4444",







    "secondaryColor": "#ffffff",







    "description": "ฉากหลังสีแดงสดตัดกับหน้าต่างเครื่องเล่นวิดีโอสีขาวสะอาดตา + แถบเวลาสีแดงเลื่อนจริง + ปุ่มควบคุม Play/Next/Volume/Gear/Fullscreen ครบชุด",







    "background": "linear-gradient(160deg, #dc2626, #991b1b)",







    "captionStyle": {







      "fontSize": 60,







      "color": "#ffffff",







      "strokeColor": "#000000",







      "strokeWidth": 15,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "slideUp",







        "scaleUp"







      ]







    },







    "defaultCaptions": [







      "NOW PLAYING {#fde047:สาระดีๆ วันนี้}",







      "จุดเปลี่ยนสำคัญ {#ffffff:ที่คุณต้องดูให้จบ}",







      "เข้าใจง่าย {#4ade80:นำไปใช้ได้จริง}",







      "กด Replay {#fde047:หรือแชร์เก็บไว้เลย}"







    ],







    "defaultSubtitles": [







      "กดเพลย์มารับชมเรื่องราวน่ารู้ที่เราคัดสรรมาย่อยให้เข้าใจง่ายที่สุด",







      "ทุกฉากจะพาคุณไปเห็นรายละเอียดสำคัญแบบชัดเจนเหมือนดูผ่านเครื่องเล่นส่วนตัว",







      "ช่วยให้จับประเด็นหลักได้อย่างรวดเร็วและนำไปต่อยอดได้ทันที",







      "สามารถกดแชร์คลิปนี้เก็บไว้ในเพลย์ลิสต์ส่วนตัวเพื่อดูย้อนหลังได้เลย"







    ]







  },







  {







    "id": "youtube-social-watch",







    "name": "โซเชียล วอทช์เพจ & ปุ่มซับสไครบ์ (Social Watch & Subscribe UI)",







    "badge": " ปุ่ม SUBSCRIBE + ยอดวิวพุ่ง",







    "category": "Social Video Mockup",







    "templateLayout": "youtube-social-watch",







    "defaultTransition": "cross-zoom",







    "accentColor": "#ff0033",







    "secondaryColor": "#38bdf8",







    "description": "จำลองหน้าจอดูวิดีโอโซเชียลโหมดมืด พร้อมช่องค้นหาด้านบน, แถบเล่นวิดีโอ, ยอดวิวและยอดไลก์วิ่งขึ้นแบบเรียลไทม์ + ปุ่มแดง  SUBSCRIBE เด้งเร้าใจ",







    "background": "linear-gradient(180deg, #0f0f0f, #18181b)",







    "captionStyle": {







      "fontSize": 60,







      "color": "#fde047",







      "strokeColor": "#000000",







      "strokeWidth": 15,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "scaleUp",







        "slideUp"







      ]







    },







    "defaultCaptions": [







      "คลิปมาแรง {#ff0033:#1 ON TRENDING}",







      "เจาะลึกประเด็นเด็ด {#38bdf8:คนดูหลักแสน}",







      "ครบทุกข้อมูลจริง {#4ade80:แบบไม่มีกั๊ก}",







      "อย่าลืมกด {#ff0033:SUBSCRIBE & SHARE!}"







    ],







    "defaultSubtitles": [







      "คลิปพิเศษมาแรงวันนี้ พาเจาะลึกเรื่องราวที่คนกำลังค้นหามากที่สุด",







      "รวบรวมข้อมูลจริงและมุมมองสำคัญมาให้ครบจบในที่เดียวแบบไม่ต้องไปหาเพิ่ม",







      "ดูจบแล้วเข้าใจที่มาที่ไปและเหตุผลเบื้องหลังทั้งหมดอย่างชัดเจน",







      "อย่าลืมกดไลก์ กดซับสไครบ์ และกดแชร์เพื่อไม่พลาดคลิปใหม่ๆ ของเรานะ"







    ]







  },







  {







    "id": "editorial-arch-lookbook",







    "name": "แมกกาซีน ซุ้มโค้งมินิมอล (Editorial Arch Lookbook)",







    "badge": " กรอบซุ้มโค้ง Arch หรูหรา",







    "category": "Luxury Editorial Magazine",







    "templateLayout": "editorial-arch-lookbook",







    "defaultTransition": "circle-iris",







    "accentColor": "#d97706",







    "secondaryColor": "#78350f",







    "description": "ดีไซน์แมกกาซีนมินิมอลโทนครีมเอิร์ธโทนหรูหรา จัดแสดงภาพและวิดีโอในกรอบซุ้มโค้งสถาปัตยกรรม (Arch Frame) พร้อมเส้นสายบางเฉียบและป้าย NEW INSIGHT",







    "background": "linear-gradient(180deg, #f5f0e6, #e7dec8)",







    "captionStyle": {







      "fontSize": 58,







      "color": "#fef3c7",







      "strokeColor": "#000000",







      "strokeWidth": 14,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "fade",







        "slideUp"







      ]







    },







    "defaultCaptions": [







      "EDITORIAL {#f59e0b:SPECIAL STORY}",







      "มุมมองละเมียดละไม {#fbbf24:ที่คุณควรรู้}",







      "คัดสรรเนื้อหาคุณภาพ {#34d399:ระดับพรีเมียม}",







      "บันทึกและแชร์ {#f59e0b:เรื่องราวดีๆ วันนี้}"







    ],







    "defaultSubtitles": [







      "เปิดหน้าแมกกาซีนดิจิทัล พาไปสัมผัสเรื่องราวน่ารู้ในมุมมองที่เรียบหรูและชัดเจน",







      "ทุกรายละเอียดถูกคัดสรรมาอย่างพิถีพิถันเพื่อให้ได้สาระที่ถูกต้องและครบถ้วน",







      "สะท้อนทั้งความสวยงามของเรื่องราวและแก่นความรู้ที่นำไปใช้ได้จริง",







      "ฝากกดแชร์คอลัมน์พิเศษนี้เก็บไว้เป็นแรงบันดาลใจดีๆ ในทุกวัน"







    ]







  },







  {







    "id": "duotone-split-geometric",







    "name": "ดูโอโทน สปลิท & กราฟิกป๊อป (Duo-Tone Split & Starburst)",







    "badge": " พื้นหลังตัดสลับ + ดาวแฉกหมุน",







    "category": "Creative Color-Block",







    "templateLayout": "duotone-split-geometric",







    "defaultTransition": "diagonal-wipe",







    "accentColor": "#f472b6",







    "secondaryColor": "#2563eb",







    "description": "ฉากหลังแบ่งครึ่งสองสีตัดกันสุดจี๊ด (ชมพูพาสเทล & น้ำเงินอิเล็กทริก) + เส้นคลื่นซิกแซกเคลื่อนไหว + ดาวแฉก Starburst หมุนได้ และป้าย UNIQUE INSIGHT",







    "background": "linear-gradient(90deg, #fbcfe8, #1d4ed8)",







    "captionStyle": {







      "fontSize": 62,







      "color": "#fde047",







      "strokeColor": "#000000",







      "strokeWidth": 16,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "scaleUp",







        "slideUp"







      ]







    },







    "defaultCaptions": [







      "UNIQUE INSIGHT {#f472b6:มุมมองใหม่สุดจี๊ด}",







      "ฉีกกรอบเดิมๆ {#fde047:ด้วยความจริงข้อนี้}",







      "เข้าใจไว {#4ade80:จำง่ายในพริบตา}",







      "แชร์ต่อความเจ๋ง {#38bdf8:ให้เพื่อนดูเลย!}"







    ],







    "defaultSubtitles": [







      "มาเปิดมุมมองใหม่ที่ไม่ซ้ำใคร กับความจริงของเรื่องนี้ที่หลายคนยังไม่เคยรู้",







      "การมองเห็นภาพทั้งสองด้านช่วยให้เราเข้าใจจุดเชื่อมโยงที่สำคัญได้อย่างชัดเจน",







      "ย่อยข้อมูลยากๆ ให้กลายเป็นเรื่องสนุกและจดจำได้ง่ายในพริบตาเดียว",







      "กดแชร์ไอเดียและสาระดีๆ แบบนี้ไปให้เพื่อนๆ ร่วมอัปเดตด้วยกันนะ"







    ]







  },







  {







    "id": "y2k-comic-speech",







    "name": "การ์ตูนป๊อป Y2K & สติ๊กเกอร์ (Y2K Comic Pop & WOW Bubbles)",







    "badge": " บับเบิ้ล COOL / WOW! + ตาการ์ตูน",







    "category": "Y2K Comic Sticker",







    "templateLayout": "y2k-comic-speech",







    "defaultTransition": "card-flip-3d",







    "accentColor": "#a855f7",







    "secondaryColor": "#facc15",







    "description": "สไตล์ Y2K ป๊อปคอมิกสุดน่ารัก กรอบภาพขอบมนพร้อมบับเบิ้ลคำพูดการ์ตูน COOL! / WOW!, สติ๊กเกอร์ลูกตากลอกไปมา และประกายดาววิบวับ",







    "background": "linear-gradient(150deg, #f3e8ff, #fae8ff)",







    "captionStyle": {







      "fontSize": 62,







      "color": "#fde047",







      "strokeColor": "#000000",







      "strokeWidth": 16,







      "yPositionRatio": 0.44,







      "enterPresets": [







        "scaleUp",







        "slideUp"







      ]







    },







    "defaultCaptions": [







      "WOW! {#facc15:เรื่องจริงที่คุณคาดไม่ถึง}",







      "COOL FACT {#c084fc:รู้ไว้คุยกับเพื่อนได้}",







      "สนุกและได้สาระ {#4ade80:ครบในคลิปเดียว}",







      "กดไลก์ & แชร์ {#f472b6:เก็บไว้ดูกันเลย!}"







    ],







    "defaultSubtitles": [







      "ว้าว! รู้ไหมว่าเรื่องใกล้ตัวเรื่องนี้มีความลับสุดเจ๋งซ่อนอยู่เพียบเลย",







      "แต่ละข้อบอกเลยว่าน่าทึ่งและสามารถนำไปเล่าต่อให้เพื่อนฟังได้สนุกแน่นอน",







      "ได้ทั้งความรู้ที่ถูกต้องและเข้าใจง่ายแบบไม่ต้องอ่านยาวๆ ให้ปวดหัว",







      "ถ้าชอบเกร็ดความรู้สนุกๆ แบบนี้ กดไลก์และกดแชร์ให้กำลังใจกันได้เลย"







    ]







  }







];















const transitionPresets = [







  { id: 'random-dynamic', name: 'สุ่มเปลี่ยนเรื่อยๆ ทุกรูป/คลิป (True Random Media)' },







  { id: 'auto', name: 'อัตโนมัติตามเทมเพลต (Template Signature)' },







  { id: 'whip-slide', name: 'สไลด์ผลักความเร็วสูง (Whip Pan Slide)' },







  { id: 'circle-iris', name: 'วงกลมขยายเปิดภาพ (Circular Iris Reveal)' },







  { id: 'diagonal-wipe', name: 'ปาดแนวทแยงนีออน (Diagonal Slash Wipe)' },







  { id: 'card-flip-3d', name: 'พลิกการ์ด 3 มิติ (3D Card Flip & Shine)' },







  { id: 'flash-pop', name: 'แฟลชชัตเตอร์กล้อง + ซูมเด้ง (Camera Flash Pop)' },







  { id: 'shutter-slices', name: 'บานเกล็ด 5 แถบสไลซ์ (5-Blade Shutter)' },







  { id: 'glitch-cut', name: 'กลิตช์แยกแถบไซเบอร์ (Cyber RGB Glitch)' },







  { id: 'cross-zoom', name: 'ซูมซ้อนภาพสมูท (Smooth Cross-Zoom)' }







];















function savedTemplateRows() {







  try { return JSON.parse(localStorage.getItem('makeVsoSavedTemplates') || '[]'); } catch { return []; }







}















function renderTransitionOptions() {







  const mode = state.template.transitionMode || 'random-dynamic';







  const grid = $('#transition-chip-grid');







  if (!grid) return;







  grid.innerHTML = transitionPresets.map(t =>







    `<button type="button" class="transition-chip ${mode === t.id ? 'active' : ''}" data-transition="${t.id}">${escapeHtml(t.name)}</button>`







  ).join('');















  grid.querySelectorAll('[data-transition]').forEach(button => {







    button.onclick = () => {







      state.template.transitionMode = button.dataset.transition;







      renderTransitionOptions();







      renderLiveCanvas(true);







      queueTemplateSave();







    };







  });















  const label = $('#transition-mode-label');







  if (label) {







    label.textContent = mode === 'random-dynamic' ? 'สุ่มเปลี่ยนเรื่อยๆ ทุกรูป/คลิป (True Random Media)' :







      mode === 'auto' ? 'ตาม Transition ประจำ Template' :







      transitionPresets.find(t => t.id === mode)?.name || 'เลือกเอฟเฟกต์แล้ว';







  }







}















function renderPresetLibrary() {







  const grid = $('#preset-library-grid');







  if (!grid) return;







  const q = ($('#preset-search')?.value || '').toLowerCase().trim();







  const rows = refTemplateStyles.filter(x => (x.name + ' ' + (x.description || x.desc || '') + ' ' + x.id).toLowerCase().includes(q));







  const countLabel = $('#preset-count-label');







  if (countLabel) countLabel.textContent = `${rows.length} / ${refTemplateStyles.length} รูปแบบ`;















  grid.innerHTML = rows.map(x => {







    const isSelected = state.template.refPreset === x.id;







    const transObj = transitionPresets.find(t => t.id === (x.defaultTransition || x.transition));







    const transName = transObj?.name ? transObj.name.split('(')[0].trim() : 'ซูมซ้อนภาพสมูท';







    const bgStyle = x.background || `linear-gradient(145deg, ${x.accentColor || '#6366f1'}, ${x.secondaryColor || '#4f46e5'})`;







    const descText = x.description || x.desc || '';







    return `







      <article class="ready-template-card ${isSelected ? 'selected' : ''}" data-ready-template="${x.id}">







        <div class="ready-template-art" style="background:${bgStyle};">







          <span>Aa</span>







          <small>Transition: ${escapeHtml(transName)}</small>







        </div>







        <b>${escapeHtml(x.name)}</b>







        <p>${escapeHtml(descText)}</p>







        <button type="button" class="outline-button ${isSelected ? 'active' : ''}">







          ${isSelected ? '✓ ใช้งานอยู่' : 'ใช้รูปแบบนี้'}







        </button>







      </article>







    `;







  }).join('');















  grid.querySelectorAll('[data-ready-template]').forEach(card => {







    card.onclick = () => {







      applyReadyTemplate(card.dataset.readyTemplate);







    };







  });







  renderTransitionOptions();







}















function applyReadyTemplate(id) {







  const item = refTemplateStyles.find(x => x.id === id);







  if (!item) return;







  state.template.refPreset = id;







  state.template.presentationMode = 'preset';







  if (item.defaultTransition && state.template.transitionMode !== 'random-dynamic') {







    state.template.transitionMode = item.defaultTransition;







  }







  renderPresetLibrary();







  renderTransitionOptions();







  renderLiveCanvas(true);







  queueTemplateSave();







  toast(`เลือกเทมเพลต: ${item.name}`);







}















let liveCanvasTimer = null, liveCanvasLastScene = -1;















function activeTransition() {







  const mode = state.template.transitionMode || 'random-dynamic';







  const style = refTemplateStyles.find(x => x.id === state.template.refPreset) || refTemplateStyles[0];







  if (mode === 'auto') return style.defaultTransition || style.transition || 'cross-zoom';







  if (mode === 'random-dynamic') {







    const pool = transitionPresets.filter(t => !['random-dynamic', 'auto'].includes(t.id));







    return pool[Math.floor(Math.random() * pool.length)].id;







  }







  return mode;







}















function triggerLiveTransition(force = false) {







  const screen = $('#live-canvas-screen');







  if (!screen) return;







  const transition = activeTransition();







  screen.dataset.transition = transition;







  screen.classList.remove('transition-run');







  void screen.offsetWidth;







  screen.classList.add('transition-run');







  setTimeout(() => screen.classList.remove('transition-run'), 850);







}















function getMasterClipDuration() {
  const selEl = $('#vdo-story-duration');
  let selectedSec = null;
  if (selEl) {
    if (selEl.value === 'custom') {
      const customIn = Number($('#vdo-custom-duration-input')?.value) || 30;
      const unit = $('#vdo-custom-duration-unit')?.value || 'sec';
      selectedSec = unit === 'min' ? customIn * 60 : customIn;
    } else {
      const v = Number(selEl.value);
      if (!isNaN(v) && v > 0) selectedSec = v;
    }
  }

  // Actual narration length is authoritative, even when shorter or longer than estimate.
  if (currentTtsAudio && Number.isFinite(currentTtsAudio.duration) && currentTtsAudio.duration > 0.5) return currentTtsAudio.duration;
  if (Number(state.template?.audioDuration) > 0.5) return Number(state.template.audioDuration);
  if (Number(state.script?.audio_duration) > 0.5) return Number(state.script.audio_duration);

  if (selectedSec && selectedSec > 0) return selectedSec;
  if (state.template?.storyDuration && !isNaN(state.template.storyDuration) && state.template.storyDuration > 0) {
    return Number(state.template.storyDuration);
  }

  const pacing = state.template?.pacingMode === 'custom' ? (Number(state.template?.pacingSeconds) || 4.5) : 4.5;
  const scenesCount = state.script?.scenes?.length || 4;
  return Math.max(15, scenesCount * pacing);
}















function paintLiveClock() {







  const mediaList = state.template.previewPlaylist?.length ? state.template.previewPlaylist : (state.media?.length ? state.media : []);







  const pacing = state.template.pacingMode === 'custom' ? (Number(state.template.pacingSeconds) || 4.5) : 4.5;







  const style = refTemplateStyles.find(x => x.id === state.template.refPreset) || refTemplateStyles[0];







  const captions = (style.defaultCaptions && style.defaultCaptions.length) ? style.defaultCaptions : ['หัวข้อพาดหัวคลิป'];







  const subtitles = (style.defaultSubtitles && style.defaultSubtitles.length) ? style.defaultSubtitles : ['ซับไตเติลเนื้อหาบรรยายคลิป'];







  const sceneCount = Math.max(captions.length, subtitles.length, mediaList.length, 4);







  // ความยาวของคลิปขึ้นอยู่กับความยาวของเสียงเสมอ (Master Audio Duration)







  const total = getMasterClipDuration();















  const curTime = (currentTtsAudio && !currentTtsAudio.paused && !isNaN(currentTtsAudio.currentTime))







    ? currentTtsAudio.currentTime







    : Math.max(0, Math.min(total, Number(state.template.previewTime) || 0));







  state.template.previewTime = curTime;















  const scrub = $('#live-canvas-scrub');







  const time = $('#live-canvas-time');







  const prog = $('#live-canvas-progress-fill');







  const sc = $('#live-canvas-scene');















  if (scrub) {







    scrub.max = total;







    scrub.value = curTime;







  }







  if (time) time.textContent = `${curTime.toFixed(1)}s / ${total.toFixed(1)}s`;







  if (prog) prog.style.width = `${Math.min(100, (curTime / total) * 100)}%`;















  const scenesList = state.script?.scenes?.length ? state.script.scenes : (state.template?.twoLineSubtitles?.length ? state.template.twoLineSubtitles : []);







  const sceneCountEffective = Math.max(scenesList.length, sceneCount);







  let sceneIdx = 0;







  if (state.script?.scenes && state.script.scenes.length > 0) {







    sceneIdx = getSceneIndexAtTime(curTime, state.script.scenes, total);







  } else {







    sceneIdx = Math.floor(curTime / (total / sceneCountEffective)) % sceneCountEffective;







  }







  const scene = sceneIdx + 1;







  if (sc) sc.textContent = String(scene).padStart(2, '0');















  if (mediaList.length) {







    state.template.previewIndex = sceneIdx % mediaList.length;







    state.template.previewMedia = mediaList[state.template.previewIndex];







    const ps = $('#playlist-status');







    if (ps) {







      ps.textContent = `${mediaList.length} รายการในสไลด์โชว์ · กำลังแสดงสไลด์ ${state.template.previewIndex + 1}/${mediaList.length} · สลับทุก ${pacing.toFixed(pacing % 1 ? 1 : 0)} วินาที`;







    }







  }















  if (scene !== liveCanvasLastScene) {







    const hadScene = liveCanvasLastScene >= 0;







    liveCanvasLastScene = scene;







    if (hadScene) {







      renderLiveCanvas(true);







    }







  }







}















// ==========================================







// CHROMA KEY (GREEN SCREEN REMOVAL) ENGINE







// ==========================================















function getSafeMediaUrl(url) {







  if (!url) return '';







  if (url.startsWith('data:') || url.startsWith('blob:') || url.startsWith('/')) return url;







  try {







    const u = new URL(url, window.location.href);







    if (u.hostname === window.location.hostname) return url;







    return `/api/media/proxy?url=${encodeURIComponent(url)}`;







  } catch (_) {







    return url;







  }







}















function isGreenScreenDetected(item) {







  if (!item) return false;







  if (typeof item.chromaKey === 'boolean') return item.chromaKey;







  const autoDetect = $('#chroma-auto-detect') ? $('#chroma-auto-detect').checked : true;







  if (!autoDetect) return false;







  const text = `${item.title || ''} ${item.searchTerm || ''} ${item.tags || ''}`.toLowerCase();







  return /green\s*screen|greenscreen|chroma|ฉากเขียว/.test(text);







}















function processImageWithChromaKey(source) {







  const off = document.createElement('canvas');







  const w = source.naturalWidth || source.videoWidth || source.width || 640;







  const h = source.naturalHeight || source.videoHeight || source.height || 360;







  off.width = w;







  off.height = h;







  const ctx = off.getContext('2d', { willReadFrequently: true });







  ctx.drawImage(source, 0, 0, w, h);







  try {







    const imgData = ctx.getImageData(0, 0, w, h);







    const d = imgData.data;







    const threshold = 0.14;







    const smoothness = 0.10;







    for (let i = 0; i < d.length; i += 4) {







      const r = d[i] / 255;







      const g = d[i + 1] / 255;







      const b = d[i + 2] / 255;







      const maxRB = Math.max(r, b);







      const diff = g - maxRB;







      if (g > 0.25 && diff > threshold) {







        const factor = Math.min(1.0, Math.max(0.0, (diff - threshold) / smoothness));







        const alpha = 1.0 - factor;







        d[i + 1] = Math.min(d[i + 1], Math.round(maxRB * 255 * 1.05));







        d[i + 3] = Math.round(d[i + 3] * alpha);







      }







    }







    ctx.putImageData(imgData, 0, 0);







  } catch (_) {}







  return off;







}















let activeChromaControllers = [];















function stopActiveChromaPlayer() {







  if (activeChromaControllers && activeChromaControllers.length) {







    for (const ctrl of activeChromaControllers) {







      try { ctrl.stop(); } catch (_) {}







    }







    activeChromaControllers = [];







  }







}















function registerChromaController(ctrl) {







  if (ctrl) activeChromaControllers.push(ctrl);







  return ctrl;







}















function createChromaVideoCanvas(videoSrc, options = {}) {







  const canvas = document.createElement('canvas');







  canvas.className = options.className || 'live-canvas-media live-canvas-media-item chroma-canvas';







  canvas.style.width = '100%';







  canvas.style.height = '100%';







  canvas.style.objectFit = options.objectFit || 'cover';







  canvas.style.display = 'block';















  const video = document.createElement('video');







  video.crossOrigin = 'anonymous';







  video.src = getSafeMediaUrl(videoSrc);







  video.autoplay = true;







  video.loop = true;







  video.muted = true;
  video.defaultMuted = true;
  video.volume = 0;







  video.playsInline = true;















  let running = true;







  let animId = null;















  const gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: false });







  if (!gl) {







    const ctx2d = canvas.getContext('2d', { willReadFrequently: true });







    function loop2d() {







      if (!running) return;







      if (video.readyState >= 2) {







        if (canvas.width !== video.videoWidth || canvas.height !== video.videoHeight) {







          canvas.width = video.videoWidth || 640;







          canvas.height = video.videoHeight || 360;







        }







        ctx2d.clearRect(0, 0, canvas.width, canvas.height);







        ctx2d.drawImage(video, 0, 0, canvas.width, canvas.height);







        const imgData = ctx2d.getImageData(0, 0, canvas.width, canvas.height);







        const d = imgData.data;







        for (let i = 0; i < d.length; i += 4) {







          const r = d[i] / 255, g = d[i + 1] / 255, b = d[i + 2] / 255;







          const maxRB = Math.max(r, b), diff = g - maxRB;







          if (g > 0.25 && diff > 0.14) {







            const a = 1.0 - Math.min(1.0, Math.max(0.0, (diff - 0.14) / 0.10));







            d[i + 1] = Math.min(d[i + 1], Math.round(maxRB * 255 * 1.05));







            d[i + 3] = Math.round(d[i + 3] * a);







          }







        }







        ctx2d.putImageData(imgData, 0, 0);







      }







      animId = requestAnimationFrame(loop2d);







    }







    video.play().then(() => loop2d()).catch(() => loop2d());







    return {







      element: canvas,







      video,







      stop() {







        running = false;







        if (animId) cancelAnimationFrame(animId);







        video.pause();







        video.removeAttribute('src');







        video.load();







      }







    };







  }















  const vs = `







    attribute vec2 a_pos;







    attribute vec2 a_uv;







    varying vec2 v_uv;







    void main() {







      gl_Position = vec4(a_pos, 0.0, 1.0);







      v_uv = a_uv;







    }







  `;







  const fs = `







    precision mediump float;







    uniform sampler2D u_tex;







    uniform float u_threshold;







    uniform float u_smoothness;







    varying vec2 v_uv;







    void main() {







      vec4 color = texture2D(u_tex, v_uv);







      float maxRB = max(color.r, color.b);







      float diff = color.g - maxRB;







      if (color.g > 0.25 && diff > u_threshold) {







        float alpha = 1.0 - smoothstep(u_threshold, u_threshold + u_smoothness, diff);







        color.g = min(color.g, maxRB * 1.05);







        gl_FragColor = vec4(color.rgb, color.a * alpha);







      } else {







        gl_FragColor = color;







      }







    }







  `;















  function compileShader(type, src) {







    const s = gl.createShader(type);







    gl.shaderSource(s, src);







    gl.compileShader(s);







    return s;







  }















  const prog = gl.createProgram();







  gl.attachShader(prog, compileShader(gl.VERTEX_SHADER, vs));







  gl.attachShader(prog, compileShader(gl.FRAGMENT_SHADER, fs));







  gl.linkProgram(prog);







  gl.useProgram(prog);















  const posBuf = gl.createBuffer();







  gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);







  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([







    -1, -1, 0, 1,







     1, -1, 1, 1,







    -1,  1, 0, 0,







    -1,  1, 0, 0,







     1, -1, 1, 1,







     1,  1, 1, 0







  ]), gl.STATIC_DRAW);















  const aPos = gl.getAttribLocation(prog, 'a_pos');







  const aUv = gl.getAttribLocation(prog, 'a_uv');







  gl.enableVertexAttribArray(aPos);







  gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 16, 0);







  gl.enableVertexAttribArray(aUv);







  gl.vertexAttribPointer(aUv, 2, gl.FLOAT, false, 16, 8);















  gl.uniform1f(gl.getUniformLocation(prog, 'u_threshold'), 0.14);







  gl.uniform1f(gl.getUniformLocation(prog, 'u_smoothness'), 0.10);















  const tex = gl.createTexture();







  gl.bindTexture(gl.TEXTURE_2D, tex);







  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);







  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);







  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);







  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);















  function renderFrame() {







    if (!running) return;







    if (video.readyState >= 2 && video.videoWidth > 0) {







      if (canvas.width !== video.videoWidth || canvas.height !== video.videoHeight) {







        canvas.width = video.videoWidth;







        canvas.height = video.videoHeight;







        gl.viewport(0, 0, canvas.width, canvas.height);







      }







      gl.bindTexture(gl.TEXTURE_2D, tex);







      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, video);







      gl.clearColor(0, 0, 0, 0);







      gl.clear(gl.COLOR_BUFFER_BIT);







      gl.drawArrays(gl.TRIANGLES, 0, 6);







    }







    animId = requestAnimationFrame(renderFrame);







  }















  video.play().then(() => {







    renderFrame();







  }).catch(() => {







    renderFrame();







  });















  return {







    element: canvas,







    video,







    stop() {







      running = false;







      if (animId) cancelAnimationFrame(animId);







      video.pause();







      video.removeAttribute('src');







      video.load();







    }







  };







}















function createChromaImageCanvas(imgSrc, options = {}) {







  const canvas = document.createElement('canvas');







  canvas.className = options.className || 'live-canvas-media live-canvas-media-item chroma-canvas';







  canvas.style.width = '100%';







  canvas.style.height = '100%';







  canvas.style.objectFit = options.objectFit || 'cover';







  canvas.style.display = 'block';















  const img = new Image();







  img.crossOrigin = 'anonymous';







  img.src = getSafeMediaUrl(imgSrc);







  img.onload = () => {







    const processed = processImageWithChromaKey(img);







    canvas.width = processed.width;







    canvas.height = processed.height;







    const ctx = canvas.getContext('2d');







    ctx.drawImage(processed, 0, 0);







  };















  return {







    element: canvas,







    stop() {}







  };







}















function splitSubtitleIntoTwoLines(text) {







  if (!text) return { top: 'ซับไตเติล AI ชั้นบน', bottom: 'ไฮไลต์คีย์เวิร์ด ชั้นล่าง' };







  const clean = text.replace(/^[0-9\.\-\s]+/, '').trim();







  if (clean.includes('\n')) {







    const parts = clean.split('\n');







    return { top: parts[0].trim(), bottom: parts.slice(1).join(' ').trim() };







  }















  // Use Intl.Segmenter for intelligent Thai and multilingual word boundaries (never break middle of words)







  if (typeof Intl !== 'undefined' && Intl.Segmenter) {







    try {







      const segmenter = new Intl.Segmenter('th', { granularity: 'word' });







      const words = [...segmenter.segment(clean)].map(s => s.segment);







      const totalLen = clean.length;







      const mid = totalLen / 2;







      const hasSpace = clean.includes(' ');















      let bestSplitIndex = -1;







      let minScore = Infinity;







      let accumulated = 0;















      for (let i = 0; i < words.length - 1; i++) {







        accumulated += words[i].length;







        const distFromMid = Math.abs(accumulated - mid);







        const isSpace = words[i].trim() === '' || words[i + 1].trim() === '';















        let score = distFromMid;







        if (hasSpace) {







          if (isSpace) score -= 10;







          else score += 12;







        }















        if (score < minScore) {







          minScore = score;







          bestSplitIndex = i;







        }







      }















      if (bestSplitIndex !== -1) {







        return {







          top: words.slice(0, bestSplitIndex + 1).join('').trim(),







          bottom: words.slice(bestSplitIndex + 1).join('').trim()







        };







      }







    } catch (e) {







      // Fallback below







    }







  }















  const words = clean.split(' ');







  if (words.length >= 2) {







    const wmid = Math.floor(words.length / 2);







    return {







      top: words.slice(0, wmid).join(' ').trim(),







      bottom: words.slice(wmid).join(' ').trim()







    };







  }







  const mid = Math.floor(clean.length / 2);







  const combining = new Set(['\u0e31','\u0e34','\u0e35','\u0e36','\u0e37','\u0e38','\u0e39','\u0e3a','\u0e47','\u0e48','\u0e49','\u0e4a','\u0e4b','\u0e4c','\u0e4d','\u0e4e']);







  let safeMid = mid;







  while (safeMid < clean.length && combining.has(clean[safeMid])) {







    safeMid++;







  }







  return {







    top: clean.slice(0, safeMid).trim(),







    bottom: clean.slice(safeMid).trim()







  };







}















function isBogusHeadline(str) {
  if (!str || typeof str !== 'string') return true;
  const s = str.trim();
  if (s.length < 2) return true;
  return /^(เริ่มต้นการเดินทาง|เริ่มต้นการ|เริ่มต้น|สวัสดีครับ|สวัสดีค่ะ|ยินดีต้อนรับ|วันนี้เรา)/.test(s);
}

function extractCleanShortHeadline(rawText) {
  if (state.script?.short_headline && !isBogusHeadline(state.script.short_headline)) {
    return state.script.short_headline.trim();
  }
  if (state.template?.short_headline && !isBogusHeadline(state.template.short_headline)) {
    return state.template.short_headline.trim();
  }
  if (!rawText) return 'หัวข้อคลิป';
  let t = String(rawText).trim();

  const quoteMatch = t.match(/["']([^"']{2,20})["']/);
  if (quoteMatch && quoteMatch[1].trim().length >= 2) {
    return quoteMatch[1].trim();
  }

  const delims = t.split(/[:\?\!\—\–\|]/);
  if (delims.length > 1 && delims[0].trim().length >= 3 && delims[0].trim().length <= 24) {
    const first = delims[0].trim().replace(/^(เรื่องเล่า|เรื่อง|สปอยหนังเรื่อง|สปอยหนัง|สปอย|วิเคราะห์|สรุป|เจาะลึก|ทำความเข้าใจ|ความลับของ)\s*/, '');
    return first.length >= 3 ? first : delims[0].trim();
  }

  let cleaned = t.replace(/^(เริ่มต้นการเดินทางสู่|เริ่มต้นการเดินทาง|เริ่มต้น|เรื่องราวของ|เจาะลึก|ทำความเข้าใจ|สปอยหนังเรื่อง|ความลับของ|ยินดีต้อนรับสู่)\s*/, '').trim();

  const words = cleaned.split(/[\s,\.!\?]+/).filter(Boolean);
  if (words.length > 1) {
    let acc = '';
    for (const w of words) {
      if ((acc + ' ' + w).trim().length > 18) break;
      acc = (acc + ' ' + w).trim();
    }
    if (acc) return acc;
  }

  if (cleaned.length <= 18) return cleaned;

  let safeEnd = 16;
  const vowelsTones = '\u0E30\u0E31\u0E32\u0E33\u0E34\u0E35\u0E36\u0E37\u0E38\u0E39\u0E47\u0E48\u0E49\u0E4A\u0E4B\u0E4C\u0E4D\u0E4E';
  while (safeEnd > 6 && vowelsTones.includes(cleaned[safeEnd - 1])) {
    safeEnd--;
  }
  return cleaned.slice(0, safeEnd);
}















function getSceneIndexAtTime(curTime, scenes, totalDuration) {







  if (!scenes || !scenes.length) return 0;







  if (scenes.length === 1) return 0;







  const total = (totalDuration && totalDuration > 0) ? totalDuration : (scenes.length * 4.5);







  const lengths = scenes.map(s => {







    const txt = (s.full_narration || s.narration || (s.line_top + ' ' + s.line_bottom) || s.text || '').trim();







    return Math.max(15, txt.length);







  });







  const totalChars = lengths.reduce((a, b) => a + b, 0);







  let acc = 0;







  for (let i = 0; i < scenes.length; i++) {







    const sceneDur = (lengths[i] / totalChars) * total;







    acc += sceneDur;







    if (curTime < acc) return i;







  }







  return scenes.length - 1;







}























function calcSubFitStyle(text, isBottom = false, aspect = '9:16') {
  const clean = String(text || '').replace(/<[^>]+>/g, '').trim();
  const visualLen = clean.replace(/[\u0e31\u0e34-\u0e3a\u0e47-\u0e4e]/g, '').length;
  const isWide = aspect === '16:9';
  const baseSize = isWide ? (isBottom ? 22 : 18) : (isBottom ? 16.5 : 13.5);
  const baseCqh = isWide ? (isBottom ? 4.6 : 3.8) : (isBottom ? 3.3 : 2.6);
  const strokeW = isBottom ? '0.4px' : '0.35px';
  const maxNormal = isWide ? 28 : (isBottom ? 16 : 19);
  const minSize = isWide ? 15 : (isBottom ? 12.5 : 11.0);
  const minCqh = isWide ? 3.0 : (isBottom ? 2.4 : 2.0);

  if (visualLen <= maxNormal) {
    return `font-family:'Kanit','Prompt',sans-serif;font-size:${baseSize}px;font-size:${baseCqh}cqh;-webkit-font-smoothing:antialiased;-webkit-text-stroke:${strokeW} rgba(0,0,0,0.7);white-space:nowrap;`;
  }

  const scale = Math.max(0.68, Math.min(1.0, maxNormal / visualLen));
  const scaledSize = Math.max(minSize, Math.round(baseSize * scale * 10) / 10);
  const scaledCqh = Math.max(minCqh, Math.round(baseCqh * scale * 100) / 100);
  return `font-family:'Kanit','Prompt',sans-serif;font-size:${scaledSize}px;font-size:${scaledCqh}cqh;-webkit-font-smoothing:antialiased;-webkit-text-stroke:${strokeW} rgba(0,0,0,0.7);white-space:nowrap;`;
}















function renderLiveCanvas(transitionNow = false) {







  window.renderLiveCanvas = renderLiveCanvas;







  const screen = $('#live-canvas-screen');







  if (!screen) return;







  const style = refTemplateStyles.find(x => x.id === state.template.refPreset) || refTemplateStyles[0];







  const aspect = state.template.aspect || '9:16';







    const font = state.template.font || 'Kanit';







  const backdrop = $('#live-canvas-backdrop');







  const overlays = $('#live-canvas-overlays');















  stopActiveChromaPlayer();















  screen.className = 'live-canvas-screen';







  screen.dataset.style = style.id;







  screen.dataset.transition = activeTransition(style);







  screen.dataset.aspect = aspect;







  screen.style.aspectRatio = aspect.replace(':', ' / ');







  if (aspect === '16:9') {







    screen.style.width = '100%';







    screen.style.height = 'auto';







    screen.style.maxHeight = '100%';







    screen.style.maxWidth = '100%';







  } else {







    screen.style.width = 'auto';







    screen.style.height = '100%';







    screen.style.maxHeight = '100%';







    screen.style.maxWidth = '100%';







  }







  screen.style.background = style.background || `linear-gradient(145deg, ${style.accentColor}, ${style.secondaryColor})`;







  screen.style.fontFamily = `'${font}', sans-serif`;















  const metaEl = $('#live-canvas-meta');







  if (metaEl) metaEl.textContent = `${aspect} · ${state.template.outputWidth}×${state.template.outputHeight} · 30fps`;















  // Calculate current scene index based on playback time & pacing







  const pacing = state.template.pacingMode === 'custom' ? (Number(state.template.pacingSeconds) || 4.5) : 4.5;







  const curTime = Number(state.template.previewTime) || 0;







  const captions = (style.defaultCaptions && style.defaultCaptions.length) ? style.defaultCaptions : ['หัวข้อพาดหัวคลิป'];







  const subtitles = (style.defaultSubtitles && style.defaultSubtitles.length) ? style.defaultSubtitles : ['ซับไตเติลเนื้อหาบรรยายคลิป'];







  const mediaList = state.template.previewPlaylist?.length ? state.template.previewPlaylist : (state.media?.length ? state.media : []);







  const scenesList = state.script?.scenes?.length ? state.script.scenes : (state.template?.twoLineSubtitles?.length ? state.template.twoLineSubtitles : []);







  const sceneCount = Math.max(scenesList.length, captions.length, subtitles.length, mediaList.length, 4);







  const total = getMasterClipDuration();















  let sceneIdx = 0;







  if (state.script?.scenes && state.script.scenes.length > 0) {







    sceneIdx = getSceneIndexAtTime(curTime, state.script.scenes, total);







  } else {







    sceneIdx = Math.floor(curTime / pacing) % sceneCount;







  }















  const sceneLabel = $('#live-canvas-scene');







  if (sceneLabel) sceneLabel.textContent = String(sceneIdx + 1).padStart(2, '0');















  // Render backdrop media if available







  const activeMedia = mediaList.length ? mediaList[sceneIdx % mediaList.length] : null;







  const isChroma = Boolean(activeMedia && (activeMedia.chromaKey || isGreenScreenDetected(activeMedia)));















  // Chroma badge pill on live canvas







  let chromaBadge = screen.querySelector('.chroma-badge-pill');







  if (isChroma) {







    if (!chromaBadge) {







      chromaBadge = document.createElement('div');







      chromaBadge.className = 'chroma-badge-pill';







      chromaBadge.innerHTML = '<i></i> ตัดฉากเขียว (Chroma Key)';







      screen.appendChild(chromaBadge);







    }







  } else if (chromaBadge) {







    chromaBadge.remove();







  }















  const useFrame = (state.template.useFrame !== false);







  const isFullBleed = !useFrame || ['slide-zoom', 'cinematic-letterbox'].includes(style.id);







  screen.dataset.useFrame = useFrame ? 'true' : 'false';















  if (backdrop) {







    backdrop.innerHTML = '';







    // Only inject media into backdrop for full-bleed templates (e.g. slide-zoom, cinematic-letterbox)







    // For card-frame templates, media belongs strictly inside the card frame in overlays.







    // Putting media in backdrop for card templates caused giant background images to flash/appear during slide transitions.







    if (isFullBleed && (activeMedia?.src || activeMedia?.previewUrl || activeMedia?.url)) {







      const src = activeMedia.src || activeMedia.previewUrl || activeMedia.url;







      const isVideo = activeMedia.type === 'video' || (activeMedia.videos && !activeMedia.type);















      if (isChroma) {







        const ctrl = registerChromaController(







          isVideo ?







            createChromaVideoCanvas(src, { className: 'live-canvas-media live-canvas-media-item chroma-canvas' }) :







            createChromaImageCanvas(src, { className: 'live-canvas-media live-canvas-media-item chroma-canvas' })







        );







        backdrop.append(ctrl.element);







      } else {







        const el = document.createElement(isVideo ? 'video' : 'img');







        el.src = src;







        el.className = 'live-canvas-media live-canvas-media-item';







        if (isVideo) {







          el.autoplay = true;







          el.loop = true;







          el.muted = true;







          el.playsInline = true;







        }







        backdrop.append(el);







        if (isVideo) el.play?.().catch(() => {});







      }







    }







  }















  // Render overlays







  if (overlays) {







    overlays.innerHTML = '';















    const layout = style.templateLayout || style.id;







    const accent = style.accentColor || '#fde047';







    const secondary = style.secondaryColor || '#6366f1';















    let mediaInnerHtml = '';







    if (activeMedia?.src || activeMedia?.previewUrl || activeMedia?.url) {







      const src = activeMedia.src || activeMedia.previewUrl || activeMedia.url;







      const isVideo = activeMedia.type === 'video' || (activeMedia.videos && !activeMedia.type);







      if (isChroma && !isFullBleed) {







        mediaInnerHtml = `<canvas id="live-canvas-inner-chroma" class="live-canvas-media-item chroma-canvas" style="width:100%;height:100%;object-fit:cover;display:block;background:transparent;"></canvas>`;







      } else if (isVideo) {







        mediaInnerHtml = `<video class="live-canvas-media-item" src="${escapeHtml(src)}" autoplay loop muted playsinline style="width:100%;height:100%;object-fit:cover;display:block;"></video>`;







      } else {







        mediaInnerHtml = `<img class="live-canvas-media-item" src="${escapeHtml(src)}" alt="Media" style="width:100%;height:100%;object-fit:cover;display:block;">`;







      }







    } else {







      mediaInnerHtml = `<div style="width:100%;height:100%;display:grid;place-items:center;background:linear-gradient(135deg, ${accent}22, ${secondary}33);color:#fff;font-size:24px;">✦</div>`;







    }















    let decorHtml = '';















    if (layout === 'slide-zoom') {







      decorHtml = `







        <div class="live-top-progress"><div class="live-top-progress-fill" style="width:${((curTime % pacing) / pacing) * 100}%;background:${accent};"></div></div>







        <div style="position:absolute;top:7px;right:12px;background:rgba(15,23,42,0.85);border:1px solid ${accent};border-radius:10px;padding:2px 7px;font-size:8px;font-weight:800;color:#fff;z-index:7;">







          SCENE 0${sceneIdx + 1} / 0${sceneCount}







        </div>







        <div class="live-canvas-audio-wave" style="position:absolute;bottom:12px;left:50%;transform:translateX(-50%);display:flex;align-items:flex-end;gap:2px;height:14px;z-index:6;opacity:0.75;">







          ${Array.from({length: 20}, (_, i) => `<i style="width:2.5px;background:${accent};height:${20 + (i * 19 % 65)}%;border-radius:2px;opacity:0.85;"></i>`).join('')}







        </div>







      `;







    } else if (layout === 'podcast-audiogram') {







      decorHtml = `







        <div style="position:absolute;top:7px;left:12px;background:#ef4444;color:#fff;font-size:8px;font-weight:900;padding:2px 8px;border-radius:10px;z-index:7;display:flex;align-items:center;gap:4px;box-shadow:0 0 8px rgba(239,68,68,0.5);">







          <span style="width:4px;height:4px;border-radius:50%;background:#fff;display:inline-block;animation:pulseDot 1s infinite alternate;"></span> ON AIR • PODCAST







        </div>







        <div style="position:absolute;top:7px;right:12px;background:rgba(15,23,42,0.85);border:1px solid ${accent};border-radius:10px;padding:2px 7px;font-size:8px;font-weight:800;color:${accent};z-index:7;">







          EPISODE 0${sceneIdx + 1}







        </div>







        ${useFrame ? `







          <div class="live-podcast-waves" style="border-color:${accent};"></div>







          <div class="live-podcast-disc" style="border-color:${accent};box-shadow:0 0 25px ${accent}66;">







            ${mediaInnerHtml}







          </div>







        ` : `







          <div class="live-canvas-audio-wave" style="position:absolute;bottom:12px;left:50%;transform:translateX(-50%);display:flex;align-items:flex-end;gap:2.5px;height:16px;z-index:6;opacity:0.85;">







            ${Array.from({length: 24}, (_, i) => `<i style="width:3px;background:${accent};height:${25 + (i * 17 % 60)}%;border-radius:2px;"></i>`).join('')}







          </div>







        `}







      `;







    } else if (layout === 'breaking-news-hud') {







      decorHtml = `







        <div style="position:absolute;top:7px;left:12px;background:#ef4444;color:#fff;font-size:8px;font-weight:900;padding:2px 7px;border-radius:4px;display:flex;align-items:center;gap:4px;z-index:7;box-shadow:0 0 8px rgba(239,68,68,0.5);">







          <span style="width:4px;height:4px;border-radius:50%;background:#fff;display:inline-block;animation:pulseDot 0.8s infinite alternate;"></span> LIVE BREAKING







        </div>







        <div style="position:absolute;top:7px;right:12px;background:rgba(0,0,0,0.75);color:#f59e0b;font-size:7.5px;font-weight:800;padding:2px 6px;border-radius:4px;border:1px solid #f59e0b;z-index:7;">







          ALERT 0${sceneIdx + 1}







        </div>







        ${useFrame ? `







          <div style="position:absolute;left:6%;top:23.5%;width:88%;height:46%;border:2px solid #ef4444;border-radius:8px;overflow:hidden;box-shadow:0 10px 28px rgba(0,0,0,0.7);z-index:4;">







            ${mediaInnerHtml}







          </div>







        ` : ''}







        <div class="live-news-ticker" style="position:absolute;bottom:0;left:0;right:0;height:22px;background:#dc2626;color:#fff;font-size:8.5px;font-weight:800;line-height:22px;overflow:hidden;white-space:nowrap;z-index:6;">







          <span style="animation:tickerScroll 14s linear infinite;display:inline-block;">● เกาะติดประเด็นร้อน สรุปเนื้อหาสำคัญที่คุณต้องรู้ ● ข่าวด่วนวันนี้ อัปเดตล่าสุด 24/7 ●</span>







        </div>







      `;







    } else if (layout === 'creator-kinetic-pop') {







      decorHtml = `







        <div style="position:absolute;top:7px;left:12px;background:${accent};color:#090d16;font-size:8px;font-weight:900;padding:2px 6px;border-radius:4px;z-index:7;transform:rotate(-2deg);box-shadow:1.5px 1.5px 0 ${secondary};">







          ✦ CREATOR POP







        </div>







        <div style="position:absolute;top:7px;right:12px;background:rgba(9,13,22,0.85);border:1px solid ${accent};color:${accent};font-size:7.5px;font-weight:800;padding:2px 6px;border-radius:10px;z-index:7;">







          ⏱ 4.5s







        </div>







        ${useFrame ? `







          <div style="position:absolute;left:6%;top:24%;width:88%;height:48%;border:2.5px solid ${accent};border-radius:12px;overflow:hidden;transform:rotate(-1deg);box-shadow:5px 7px 0 ${secondary};z-index:4;">







            ${mediaInnerHtml}







          </div>







        ` : ''}







      `;







    } else if (layout === 'cyberpunk-tech-hud') {







      decorHtml = `







        <div class="live-cyber-scanline"></div>







        <div style="position:absolute;top:6px;right:12px;width:28px;height:28px;border:1px dashed rgba(34,211,238,0.25);border-radius:50%;opacity:0.22;pointer-events:none;z-index:3;">







          <div style="position:absolute;inset:0;border-top:1.5px solid #22d3ee;animation:rotateDisc 4s linear infinite;border-radius:50%;"></div>







        </div>







        <div style="position:absolute;top:7px;left:12px;color:#22d3ee;font-size:7.5px;font-family:monospace;font-weight:700;z-index:7;">







          [ SYS // DATA_SCAN ]







        </div>







        ${useFrame ? `







          <div style="position:absolute;left:6%;top:24%;width:88%;height:48%;border:1.5px solid #22d3ee;border-radius:8px;overflow:hidden;box-shadow:0 0 16px rgba(34,211,238,0.35), inset 0 0 10px rgba(34,211,238,0.15);z-index:4;">







            ${mediaInnerHtml}







          </div>







        ` : ''}







      `;







    } else if (layout === 'polaroid-film-showcase') {







      decorHtml = `







        <div style="position:absolute;left:6px;top:0;bottom:0;width:14px;background:#1c1917;z-index:5;display:flex;flex-direction:column;justify-content:space-around;padding:8px 0;">







          ${Array.from({length: 12}, () => `<span style="width:7px;height:9px;background:#fdfbf7;border-radius:1.5px;margin:0 auto;display:block;"></span>`).join('')}







        </div>







        <div style="position:absolute;top:7px;left:26px;color:#fdfbf7;font-size:8px;font-family:monospace;letter-spacing:1px;z-index:7;background:rgba(0,0,0,0.65);padding:1.5px 6px;border-radius:3px;">







          🎞 35MM STORY 0${sceneIdx + 1}







        </div>







        ${useFrame ? `







          <div class="live-polaroid-frame" style="top:24%;left:24px;right:10px;width:auto;height:48%;background:#eee6d5;border:6px solid #eee6d5;border-bottom-width:20px;border-radius:4px;box-shadow:0 10px 24px rgba(0,0,0,0.5);transform:rotate(-1.5deg);">







            <div class="live-polaroid-tape" style="top:-10px;"></div>







            <div style="width:100%;height:100%;overflow:hidden;border-radius:2px;">







              ${mediaInnerHtml}







            </div>







            <div style="position:absolute;bottom:-18px;left:0;right:0;text-align:center;font-size:8.5px;font-weight:700;color:#57534e;font-family:'Pridi',serif;">







              Story 0${sceneIdx + 1}







            </div>







          </div>







        ` : ''}







      `;







    } else if (layout === 'cinematic-letterbox') {







      decorHtml = `







        <div class="live-cinema-bar-top" style="height:7%;"></div>







        <div class="live-cinema-bar-bottom" style="height:7%;"></div>







        <div class="live-cinema-rec" style="top:7px;left:14px;font-size:7.5px;">







          <i></i> REC 4K [● 00:0${sceneIdx + 1}:12]







        </div>







        <div style="position:absolute;top:7px;right:14px;color:rgba(255,255,255,0.7);font-size:7.5px;font-family:monospace;z-index:7;">







          ISO 400 • 24FPS







        </div>







      `;







    } else if (layout === 'infographic-timeline') {







      decorHtml = `







        <div style="position:absolute;top:7px;left:10%;right:10%;display:flex;align-items:center;justify-content:space-between;z-index:7;">







          ${[1, 2, 3, 4].map(n => `







            <div style="display:flex;align-items:center;gap:3px;">







              <span style="width:16px;height:16px;border-radius:50%;background:${n <= sceneIdx + 1 ? accent : 'rgba(255,255,255,0.2)'};color:#0f172a;font-size:8px;font-weight:800;display:grid;place-items:center;">







                0${n}







              </span>







              ${n < 4 ? `<i style="width:16px;height:2px;background:${n < sceneIdx + 1 ? accent : 'rgba(255,255,255,0.2)'};display:inline-block;"></i>` : ''}







            </div>







          `).join('')}







        </div>







        ${useFrame ? `







          <div style="position:absolute;left:6%;top:24%;width:88%;height:48%;border:1.5px solid ${accent};border-radius:8px;overflow:hidden;box-shadow:0 8px 20px rgba(0,0,0,0.5);z-index:4;">







            ${mediaInnerHtml}







          </div>







        ` : ''}







      `;







    } else if (layout === 'tiktok-pop-sticker') {







      decorHtml = `







        <div style="position:absolute;top:6px;left:10%;right:10%;background:#fde047;color:#090d16;font-size:8px;font-weight:900;padding:2px 0;text-align:center;border-radius:3px;transform:rotate(-2deg);z-index:7;box-shadow:0 2px 6px rgba(0,0,0,0.3);">







          ⚡ TIKTOK VIRAL • TRENDING NOW ⚡







        </div>







        ${useFrame ? `







          <div style="position:absolute;left:6%;top:24%;width:88%;height:48%;border:2.5px solid #fff;border-radius:14px;overflow:hidden;transform:rotate(1deg);box-shadow:5px 5px 0 #18181b;z-index:4;">







            ${mediaInnerHtml}







          </div>







        ` : ''}







      `;







    } else if (layout === 'minimal-video-player') {







      decorHtml = `







        <div style="position:absolute;top:7px;left:14px;display:flex;align-items:center;gap:4px;z-index:7;">







          <span style="width:6px;height:6px;border-radius:50%;background:#ef4444;display:inline-block;"></span>







          <span style="width:6px;height:6px;border-radius:50%;background:#f59e0b;display:inline-block;"></span>







          <span style="width:6px;height:6px;border-radius:50%;background:#10b981;display:inline-block;"></span>







          <small style="margin-left:4px;font-size:7.5px;color:#a1a1aa;font-family:monospace;">player.mp4</small>







        </div>







        ${useFrame ? `







          <div style="position:absolute;left:6%;top:23.5%;width:88%;height:48%;border-radius:10px;background:#18181b;border:1px solid rgba(255,255,255,0.15);overflow:hidden;box-shadow:0 12px 28px rgba(0,0,0,0.6);z-index:4;display:flex;flex-direction:column;">







            <div style="flex:1;position:relative;overflow:hidden;">







              ${mediaInnerHtml}







            </div>







          </div>







        ` : ''}







      `;







    } else if (layout === 'youtube-social-watch') {







      decorHtml = `







        <div style="position:absolute;top:6px;left:12px;right:12px;height:18px;background:rgba(255,255,255,0.12);border-radius:9px;display:flex;align-items:center;padding:0 7px;gap:5px;z-index:7;">







          <span style="color:#ef4444;font-size:9px;font-weight:900;">▶</span>







          <span style="font-size:8px;color:#e2e8f0;">Search YouTube...</span>







        </div>







        ${useFrame ? `







          <div style="position:absolute;left:6%;top:23.5%;width:88%;height:48%;border-radius:8px;overflow:hidden;box-shadow:0 8px 24px rgba(0,0,0,0.6);z-index:4;">







            ${mediaInnerHtml}







          </div>







          <div style="position:absolute;top:70.5%;left:6%;right:6%;height:18px;display:flex;align-items:center;justify-content:space-between;z-index:6;">







            <span style="font-size:8px;color:#cbd5e1;font-weight:600;">1.2M views • 2h ago</span>







            <button type="button" style="background:#ef4444;color:#fff;font-size:7.5px;font-weight:800;padding:1.5px 6px;border-radius:4px;border:none;">SUBSCRIBE</button>







          </div>







        ` : `







          <div style="position:absolute;top:68%;left:6%;right:6%;height:18px;display:flex;align-items:center;justify-content:space-between;z-index:6;background:rgba(15,23,42,0.65);padding:2px 8px;border-radius:10px;">







            <span style="font-size:8px;color:#cbd5e1;font-weight:600;">1.2M views • 2h ago</span>







            <button type="button" style="background:#ef4444;color:#fff;font-size:7.5px;font-weight:800;padding:1.5px 6px;border-radius:4px;border:none;">SUBSCRIBE</button>







          </div>







        `}







      `;







    } else if (layout === 'editorial-arch-lookbook') {







      decorHtml = `







        <div style="position:absolute;top:7px;left:14px;color:${accent};font-size:8px;font-weight:800;letter-spacing:1px;z-index:7;">







          LOOKBOOK // 01







        </div>







        <div style="position:absolute;top:7px;right:14px;color:#cbd5e1;font-size:7.5px;font-weight:600;z-index:7;">







          EDITORIAL







        </div>







        ${useFrame ? `







          <div style="position:absolute;left:10%;top:24%;width:80%;height:48%;border-radius:999px 999px 12px 12px;border:1.5px solid ${accent};overflow:hidden;box-shadow:0 12px 28px rgba(0,0,0,0.5);z-index:4;">







            ${mediaInnerHtml}







          </div>







        ` : ''}







      `;







    } else if (layout === 'duotone-split-geometric') {







      decorHtml = `







        <div style="position:absolute;top:7px;left:14px;background:#090d16;color:${accent};font-size:8px;font-weight:900;padding:2px 7px;border-radius:4px;border:1px solid ${accent};z-index:7;">







          DUO // SPLIT 01







        </div>







        ${useFrame ? `







          <div style="position:absolute;left:6%;top:24%;width:88%;height:48%;border:2px solid ${accent};border-radius:10px;overflow:hidden;box-shadow:0 10px 25px rgba(0,0,0,0.5);z-index:4;">







            ${mediaInnerHtml}







          </div>







        ` : ''}







      `;







    } else if (layout === 'y2k-comic-speech') {







      decorHtml = `







        <div style="position:absolute;top:7px;left:14px;background:#fde047;color:#090d16;font-size:8px;font-weight:900;padding:2px 7px;border-radius:4px;border:1.5px solid #000;box-shadow:2px 2px 0 #000;z-index:7;">







          ★ WOW! COMIC ★







        </div>







        <div style="position:absolute;top:7px;right:14px;background:#fff;color:#000;font-size:7.5px;font-weight:900;padding:2px 6px;border-radius:10px;border:1.5px solid #000;z-index:7;">







          EP. 01







        </div>







        ${useFrame ? `







          <div style="position:absolute;left:6%;top:24%;width:88%;height:48%;border:3px solid #000;border-radius:8px;box-shadow:6px 6px 0 #000;overflow:hidden;z-index:4;">







            ${mediaInnerHtml}







          </div>







        ` : ''}







      `;







    } else {







      decorHtml = `







        ${useFrame ? `







          <div style="position:absolute;left:6%;top:24%;width:88%;height:48%;border-radius:10px;overflow:hidden;box-shadow:0 10px 25px rgba(0,0,0,0.5);border:1.5px solid ${accent};z-index:4;">







            ${mediaInnerHtml}







          </div>







        ` : ''}







      `;







    }















    const rawHeadline = (state.script?.short_headline || state.template?.short_headline || extractCleanShortHeadline(state.script?.title || captions[sceneIdx % captions.length] || 'หัวข้อพาดหัวคลิป'));







    const formattedHeadline = formatAIPostCaption(rawHeadline);















    // Two-line subtitle resolution: Always match the exact spoken words verbatim







    const curScene = state.script?.scenes?.[sceneIdx];







    const activeNarration = (curScene?.full_narration ||







      curScene?.narration ||







      subtitles[sceneIdx % subtitles.length] || 'ซับไตเติลเนื้อหาบรรยาย');















    let rawTop = (curScene?.line_top || '').trim();







    let rawBottom = (curScene?.line_bottom || '').trim();















    if (!rawTop || !rawBottom) {







      const splitSub = splitSubtitleIntoTwoLines(activeNarration);







      rawTop = rawTop || splitSub.top || '';







      rawBottom = rawBottom || splitSub.bottom || '';







    }















    // Strictly ensure no newlines exist inside top or bottom lines to prevent wrapping into 4 rows







    rawTop = rawTop.replace(/[\r\n]+/g, ' ').trim();







    rawBottom = rawBottom.replace(/[\r\n]+/g, ' ').trim();















    // Guard against mid-word break (e.g. 'สู่ห้' / 'วงอวกาศ')







    if (rawTop.endsWith('ห้') && rawBottom.startsWith('วง')) {







      rawTop = rawTop.slice(0, -1);







      rawBottom = 'ห้' + rawBottom;







    }















    const subLineTop = formatAIPostCaption(rawTop);







    const subLineBottom = formatAIPostCaption(rawBottom);















    const aspect = state.template?.aspectRatio || '9:16';







    const topFitStyle = calcSubFitStyle(rawTop, false, aspect);







    const bottomFitStyle = calcSubFitStyle(rawBottom, true, aspect);















    // Prominent Headline at Row 2 (fixed 30px top position, below Row 1 meta badges)







    const headCleanText = (formattedHeadline || '').replace(/<[^>]+>/g, '').trim();
    let headCqh = 3.4;
    let headFontSize = '16px';
    if (headCleanText.length > 34) {
      headCqh = 2.4;
      headFontSize = '12.5px';
    } else if (headCleanText.length > 26) {
      headCqh = 2.7;
      headFontSize = '13.8px';
    } else if (headCleanText.length > 18) {
      headCqh = 3.0;
      headFontSize = '14.8px';
    } else if (headCleanText.length > 12) {
      headCqh = 3.2;
      headFontSize = '15.5px';
    }
    const headlineTop = '7.2%';

    const headlineHtml = `
      <div class="live-canvas-headline" style="top:${headlineTop};">
        <div class="headline-pill-badge" style="font-size:${headFontSize};font-size:${headCqh}cqh;">
          ${formattedHeadline}
        </div>
      </div>
    `;















    // Clean Frameless Stroke Subtitles at Row 4 (bottom safe zone)







        let subtitleBottom = '11.5%';
    if (layout === 'breaking-news-hud') {
      subtitleBottom = '42px';
    } else if (layout === 'youtube-social-watch') {
      subtitleBottom = '11%';
    } else if (layout === 'cinematic-letterbox') {
      subtitleBottom = '12%';
    }















    const subtitleHtml = `







      <div class="live-canvas-subtitle-2layer" style="bottom:${subtitleBottom};">







        <div class="sub-2layer-box">







          <div class="sub-line-top" style="${topFitStyle}">${subLineTop}</div>







          <div class="sub-line-bottom" style="${bottomFitStyle}">${subLineBottom}</div>







        </div>







      </div>







    `;















    overlays.innerHTML = decorHtml + headlineHtml + subtitleHtml;















    if (isChroma && !isFullBleed) {







      const innerCanvas = overlays.querySelector('#live-canvas-inner-chroma');







      if (innerCanvas && activeMedia) {







        const src = activeMedia.src || activeMedia.previewUrl || activeMedia.url;







        const isVideo = activeMedia.type === 'video' || (activeMedia.videos && !activeMedia.type);







        const innerCtrl = registerChromaController(







          isVideo ?







            createChromaVideoCanvas(src, { className: 'live-canvas-media-item chroma-canvas' }) :







            createChromaImageCanvas(src, { className: 'live-canvas-media-item chroma-canvas' })







        );







        innerCanvas.replaceWith(innerCtrl.element);







      }







    }







  }















  paintLiveClock();







  if (transitionNow) triggerLiveTransition(true);







}















function updatePreviewReadiness() {
  const audioReady = Boolean(currentTtsAudio && currentTtsAudio.src && (currentTtsAudio.duration > 0.5 || Number(state.template.audioDuration) > 0.5));
  const mediaReady = Boolean(state.template.previewPlaylist && state.template.previewPlaylist.length);
  const warning = $('#preview-readiness-warning');
  const title = $('#preview-readiness-title');
  const message = $('#preview-readiness-message');
  const details = $('#preview-readiness-details');
  const playBtn = $('#live-canvas-play');
  const restartBtn = $('#live-canvas-restart');
  const scrub = $('#live-canvas-scrub');

  if (warning) warning.classList.toggle('hidden', audioReady && mediaReady);
  if (title) title.textContent = !audioReady ? 'กรุณาสร้างเสียงพากย์ก่อน' : 'กรุณาดึงรูปภาพ/วิดีโอก่อน';
  if (message) message.textContent = !audioReady
    ? 'สร้างเสียงพากย์ก่อนเพื่อให้เล่นเสียงในพรีวิวได้ จากนั้นดึงรูปภาพหรือวิดีโอเพื่อแสดงภาพประกอบ'
    : 'เล่นเสียงพากย์ได้แล้ว กดดึงรูปภาพหรือวิดีโอเพื่อแสดงภาพประกอบในจอพรีวิว';
  if (details) details.textContent = `เสียงพากย์: ${audioReady ? 'พร้อมแล้ว' : 'รอสร้าง'} · รูป/วิดีโอ: ${mediaReady ? `พร้อมแล้ว ${state.template.previewPlaylist.length} รายการ` : 'รอดึง'}`;
  if (playBtn) playBtn.disabled = !audioReady;
  if (restartBtn) restartBtn.disabled = !audioReady;
  if (scrub) scrub.disabled = !audioReady;
  if (!audioReady) {
    state.template.previewPlaying = false;
    if (playBtn) playBtn.textContent = 'Play';
  }
  return audioReady;
}

function initLiveCanvas() {







  if (!$('#live-canvas-screen')) return;







  const playBtn = $('#live-canvas-play');







  if (playBtn) {







    playBtn.onclick = () => {
      if (!updatePreviewReadiness()) { toast('กรุณาสร้างเสียงพากย์ก่อนเล่นพรีวิว'); return; }
      state.template.previewPlaying = !state.template.previewPlaying;







      playBtn.textContent = state.template.previewPlaying ? 'Pause' : 'Play';







      if (currentTtsAudio) {







        if (state.template.previewPlaying) {







          if (currentTtsAudio.ended || currentTtsAudio.currentTime >= (currentTtsAudio.duration - 0.15)) {







            currentTtsAudio.currentTime = state.template.previewTime || 0;







          } else {







            currentTtsAudio.currentTime = Math.min(state.template.previewTime || 0, currentTtsAudio.duration || 0);







          }







          currentTtsAudio.play().catch(() => {});







        } else {







          currentTtsAudio.pause();







        }







      }







      renderLiveCanvas();







    };







  }







  const restartBtn = $('#live-canvas-restart');







  if (restartBtn) {







    restartBtn.onclick = () => {
      if (!updatePreviewReadiness()) { toast('กรุณาสร้างเสียงพากย์ก่อนเล่นพรีวิว'); return; }
      state.template.previewTime = 0;







      state.template.previewPlaying = true;







      if (playBtn) playBtn.textContent = 'Pause';







      if (currentTtsAudio) {







        currentTtsAudio.currentTime = 0;







        currentTtsAudio.play().catch(() => {});







      }







      liveCanvasLastScene = -1;







      renderLiveCanvas(true);







    };







  }







  const scrub = $('#live-canvas-scrub');







  if (scrub) {







    scrub.oninput = e => {







      const total = getMasterClipDuration();







      state.template.previewTime = Math.max(0, Math.min(total, Number(e.target.value)));







      if (currentTtsAudio && !isNaN(currentTtsAudio.duration)) {







        currentTtsAudio.currentTime = Math.min(state.template.previewTime, currentTtsAudio.duration);







      }







      liveCanvasLastScene = -1;







      paintLiveClock();







      renderLiveCanvas();







    };







  }







  const randomBtn = $('#random-template-button');







  if (randomBtn) {







    randomBtn.onclick = () => {







      const pool = refTemplateStyles.filter(item => item.id !== state.template.refPreset);







      const item = pool[Math.floor(Math.random() * pool.length)];







      if (item) {







        applyReadyTemplate(item.id);







        state.template.presentationMode = 'random';







        queueTemplateSave();







      }







    };







  }















  if (liveCanvasTimer) clearInterval(liveCanvasTimer);







  liveCanvasTimer = setInterval(() => {







    if (state.view !== 'templates' || !state.template.previewPlaying) return;
    if (!updatePreviewReadiness()) return;
    if (currentTtsAudio && !currentTtsAudio.paused && !currentTtsAudio.ended) return;







    const mediaList = state.template.previewPlaylist?.length ? state.template.previewPlaylist : (state.media?.length ? state.media : []);







    const pacing = state.template.pacingMode === 'custom' ? (Number(state.template.pacingSeconds) || 4.5) : 4.5;







    const style = refTemplateStyles.find(x => x.id === state.template.refPreset) || refTemplateStyles[0];







    const captions = (style.defaultCaptions && style.defaultCaptions.length) ? style.defaultCaptions : ['หัวข้อพาดหัวคลิป'];







    const total = getMasterClipDuration();







    state.template.previewTime = (Number(state.template.previewTime) || 0) + 0.1;







    if (state.template.previewTime >= total) {







      state.template.previewTime = 0;







      if (currentTtsAudio) {







        try { currentTtsAudio.currentTime = 0; } catch (_) {}







      }







    }







    paintLiveClock();







  }, 100);















  renderTransitionOptions();







  
}















function renderSavedTemplates() {







  const rows = savedTemplateRows();







  const countEl = $('#template-count');







  if (countEl) countEl.textContent = rows.length;







  const emptyEl = $('#saved-template-empty');







  if (emptyEl) emptyEl.classList.toggle('hidden', rows.length > 0);







  const grid = $('#saved-template-grid');







  if (!grid) return;















  grid.innerHTML = rows.map(x => {







    const ref = refTemplateStyles.find(p => p.id === x.data.refPreset) || refTemplateStyles[0];







    return `<article class="saved-template-card">







      <div class="ready-template-art" style="--c1:${ref.colors[0]};--c2:${ref.colors[1]};--c3:${ref.colors[2]}">







        <span> Aa </span>







        <small>${escapeHtml(x.data.platform || 'Facebook')} · ${escapeHtml(x.data.aspect || '9:16')}</small>







      </div>







      <div class="saved-template-info">







        <b>${escapeHtml(x.name)}</b>







        <small>บันทึก ${new Date(x.updatedAt).toLocaleString('th-TH')}</small>







        <p>${escapeHtml(ref.name)} · ${escapeHtml(x.data.outputWidth)} × ${escapeHtml(x.data.outputHeight)} px</p>







        <div>







          <button type="button" class="primary-button" data-use-saved="${x.id}">เตรียมไปใช้ →</button>







          <button type="button" class="outline-button" data-delete-saved="${x.id}">ลบ</button>







        </div>







      </div>







    </article>`;







  }).join('');















  grid.querySelectorAll('[data-use-saved]').forEach(b => b.onclick = () => useSavedTemplate(b.dataset.useSaved));







  grid.querySelectorAll('[data-delete-saved]').forEach(b => b.onclick = () => deleteSavedTemplate(b.dataset.deleteSaved));







}















async function openSaveTemplate() {







  const m = $('#save-template-modal');







  if (!m) return;







  const nameInput = $('#saved-template-name');







  if (nameInput) nameInput.value = '';







  m.classList.remove('hidden');







  setTimeout(() => nameInput?.focus(), 20);







}















function closeSaveTemplate() {







  const m = $('#save-template-modal');







  if (m) m.classList.add('hidden');







}















async function saveNamedTemplate() {







  const name = $('#saved-template-name')?.value?.trim();







  if (!name) return toast('กรุณาระบุชื่อรูปแบบก่อนบันทึก');







  const id = crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(36).slice(2)}`;







  const data = JSON.parse(JSON.stringify(state.template));







  delete data.zoom;















  const rows = savedTemplateRows();







  rows.unshift({ id, name, data, updatedAt: new Date().toISOString() });







  localStorage.setItem('makeVsoSavedTemplates', JSON.stringify(rows));







  closeSaveTemplate();







  go('savedTemplates');







  toast('บันทึกรูปแบบแล้ว พร้อมเลือกใช้ในหน้ารูปแบบที่บันทึกไว้');







}















async function useSavedTemplate(id) {







  const row = savedTemplateRows().find(x => x.id === id);







  if (!row) return;







  Object.assign(state.template, JSON.parse(JSON.stringify(row.data)));







  state.template.zoom = 100;















  syncPreviewProfile(state.template.platform);







  if ($('#template-font')) $('#template-font').value = state.template.font || 'Kanit';







    const isFrameChecked = state.template.useFrame !== false;







    if ($('#toggle-canvas-frame')) $('#toggle-canvas-frame').checked = isFrameChecked;







    if ($('#toggle-template-frame')) $('#toggle-template-frame').checked = isFrameChecked;







    const fTxt = isFrameChecked ? 'ใช้กรอบวิดีโอ (Card Frame)' : 'ภาพ/วิดีโอสไลด์เต็มจอ (Full Bleed)';







    if ($('#canvas-frame-text')) $('#canvas-frame-text').textContent = fTxt;







    initFrameToggleControls();







  renderTemplate();







  queueTemplateSave();







  go('templates');







  toast(`โหลด “${row.name}” เข้า Template Editor แล้ว`);







}















async function deleteSavedTemplate(id) {







  const rows = savedTemplateRows(), row = rows.find(x => x.id === id);







  if (!row) return;







  if (!confirm(`ลบรูปแบบ “${row.name}” หรือไม่?`)) return;







  localStorage.setItem('makeVsoSavedTemplates', JSON.stringify(rows.filter(x => x.id !== id)));







  renderSavedTemplates();







  toast('ลบรูปแบบแล้ว');







}















const TEMPLATE_STORAGE_KEY = 'makeVsoTemplate';







let templateSaveTimer, templatePixResults = [], previewPlaylistTimer = null;















function syncPreviewProfile(preferredPlatform = null) {







  let platform = preferredPlatform || $('#preview-platform')?.value || state.template.platform || 'Facebook';















  if (platform === 'YouTube' || platform === '16:9') {







    state.template.aspect = '16:9';







    state.template.outputWidth = 1920;







    state.template.outputHeight = 1080;







    state.template.platform = 'YouTube';







  } else if (platform === 'Square' || platform === '1:1') {







    state.template.aspect = '1:1';







    state.template.outputWidth = 1080;







    state.template.outputHeight = 1080;







    state.template.platform = 'Square';







  } else if (platform === 'Portrait' || platform === '4:5') {







    state.template.aspect = '4:5';







    state.template.outputWidth = 1080;







    state.template.outputHeight = 1350;







    state.template.platform = 'Portrait';







  } else if (platform === 'TikTok') {







    state.template.aspect = '9:16';







    state.template.outputWidth = 1080;







    state.template.outputHeight = 1920;







    state.template.platform = 'TikTok';







  } else {







    // Facebook (9:16)







    state.template.aspect = '9:16';







    state.template.outputWidth = 1080;







    state.template.outputHeight = 1920;







    state.template.platform = 'Facebook';







  }















  if ($('#preview-platform')) $('#preview-platform').value = state.template.platform;







  if ($('#preview-aspect-label')) $('#preview-aspect-label').textContent = state.template.aspect;







  if ($('#preview-resolution-label')) $('#preview-resolution-label').textContent = `${state.template.outputWidth} × ${state.template.outputHeight} px`;







  if ($('#template-format-summary')) $('#template-format-summary').textContent = `${state.template.platform} · ${state.template.outputWidth} × ${state.template.outputHeight} (${state.template.aspect})`;















  document.querySelectorAll('.aspect-pill').forEach(btn => {







    btn.classList.toggle('active', btn.dataset.aspect === state.template.aspect);







  });















  renderLiveCanvas();







}























function initFrameToggleControls() {







  function syncFrame(checked) {







    state.template.useFrame = checked;







    if ($('#toggle-canvas-frame')) $('#toggle-canvas-frame').checked = checked;







    if ($('#toggle-template-frame')) $('#toggle-template-frame').checked = checked;







    const txt = checked ? 'ใช้กรอบวิดีโอ (Card Frame)' : 'ภาพ/วิดีโอสไลด์เต็มจอ (Full Bleed)';







    const sub = checked ? 'ติ๊กเพื่อแสดงกรอบการ์ด • ปลดออกเพื่อสไลด์ภาพเต็มจอ (Full Bleed)' : 'โหมดภาพสไลด์เต็มจอ 100% ไร้กรอบการ์ดลอย';







    if ($('#canvas-frame-text')) $('#canvas-frame-text').textContent = txt;







    if ($('#frame-toggle-sub')) $('#frame-toggle-sub').textContent = sub;







    renderLiveCanvas(true);







    queueTemplateSave();







    toast(txt);







  }















  const chk1 = $('#toggle-canvas-frame');







  if (chk1) {







    chk1.onchange = (e) => syncFrame(e.target.checked);







  }







  const chk2 = $('#toggle-template-frame');







  if (chk2) {







    chk2.onchange = (e) => syncFrame(e.target.checked);







  }







}















function saveTemplateState() {







  const clean = {







    platform: state.template.platform,







    formatId: state.template.formatId,







    aspect: state.template.aspect,







    outputWidth: state.template.outputWidth,







    outputHeight: state.template.outputHeight,







    zoom: state.template.zoom,







    font: state.template.font,







    preset: state.template.preset,







    refPreset: state.template.refPreset,







    useFrame: state.template.useFrame !== false,







    presentationMode: state.template.presentationMode,







    transitionMode: state.template.transitionMode,







    previewPlaylist: state.template.previewPlaylist,







    previewIndex: state.template.previewIndex,







    pacingMode: state.template.pacingMode,







    pacingSeconds: state.template.pacingSeconds,







    previewMedia: state.template.previewMedia,







    







    transform: state.template.transform,







    pixabaySearch: state.template.pixabaySearch







  };







  try {







    localStorage.setItem(TEMPLATE_STORAGE_KEY, JSON.stringify(clean));







    const st = $('#template-save-status');







    if (st) st.innerHTML = '<i></i> บันทึกอัตโนมัติแล้ว';







  } catch (e) {







    const st = $('#template-save-status');







    if (st) st.textContent = 'บันทึกไม่ได้ · พื้นที่เต็ม';







    console.error(e);







  }







}















function queueTemplateSave() {







  clearTimeout(templateSaveTimer);







  const st = $('#template-save-status');







  if (st) st.innerHTML = '<i class="saving-dot"></i> กำลังบันทึก…';







  templateSaveTimer = setTimeout(saveTemplateState, 220);







}















async function loadTemplate() {







  try {







    const saved = JSON.parse(localStorage.getItem(TEMPLATE_STORAGE_KEY) || 'null');
    if (saved && (!saved.transitionMode || saved.transitionMode === 'cross-zoom')) {
      saved.transitionMode = 'random-dynamic';
    }







    if (saved) {







      state.template = {







        ...state.template,







        ...saved,







        







        transform: { ...state.template.transform, ...(saved.transform || {}) },







        pixabaySearch: { ...state.template.pixabaySearch, ...(saved.pixabaySearch || {}) }







      };







    } else {







      







    }















    state.template.platform = state.template.platform || 'Facebook';







    if ($('#preview-platform')) $('#preview-platform').value = state.template.platform;







    syncPreviewProfile(state.template.platform);















    state.template.zoom = Number(state.template.zoom) || 100;







    if ($('#template-font')) $('#template-font').value = state.template.font || 'Kanit';















    if ($('#template-hashtags')) $('#template-hashtags').value = state.template.pixabaySearch?.hashtags || '';







    if ($('#template-image-count')) $('#template-image-count').value = state.template.pixabaySearch?.imageCount || 6;







    if ($('#template-video-count')) $('#template-video-count').value = state.template.pixabaySearch?.videoCount || 2;







    renderTemplate();







    refreshPlaylistUi();







  } catch (e) {







    console.warn('Template settings could not be restored', e);







  }







}















// =============================================================================







// GOOGLE AI VOICES & STUDIO VOICE ENGINE







// =============================================================================







const GOOGLE_AI_VOICE_GROUPS = [







  {







    category: 'Google Voice & AI (เสียงพากย์ Google • แนะนำ)',







    voices: [







      {







        id: 'Google-Thai',







        name: 'Google Thai Voice (เสียง Google ภาษาไทยแท้ • ไร้โควตา 100% • แนะนำ)',







        gender: 'Female',







        type: 'Google TTS',







        description: 'เสียงภาษาไทยทางการของ Google แท้ ใช้งานได้ไม่จำกัด'







      },







      {







        id: 'Puck',







        name: 'Puck (ชาย: กระฉับกระเฉง มีพลัง ครีเอเตอร์สายเทค • Google AI)',







        gender: 'Male',







        type: 'Google Gemini Live',







        description: 'Energetic, fast-paced creator and tech review voice'







      },







      {







        id: 'Kore',







        name: 'Kore (หญิง: สุภาพ ชัดเจน เป็นกันเอง)',







        gender: 'Female',







        type: 'Google Gemini Live',







        description: 'Clear, polite and engaging narrator voice'







      },







      {







        id: 'Aoede',







        name: 'Aoede (หญิง: สดใส เล่าเรื่อง Storyteller / Reels)',







        gender: 'Female',







        type: 'Google Gemini Live',







        description: 'Bright, lively storytelling and viral Reels voice'







      },







      {







        id: 'Fenrir',







        name: 'Fenrir (ชาย: หนักแน่น ฉะฉาน ทรงพลัง)',







        gender: 'Male',







        type: 'Google Gemini Live',







        description: 'Dynamic, bold and impactful announcer voice'







      },







      {







        id: 'Charon',







        name: 'Charon (ชาย: ทุ้มลึก สุขุม บรรยายสารคดี)',







        gender: 'Male',







        type: 'Google Gemini Live',







        description: 'Deep, calm authoritative documentary narrator'







      }







    ]







  },







  {







    category: 'Microsoft Edge Neural (เสียงธรรมชาติระดับสตูดิโอ • ไร้โควตา 100% แนะนำคลิปยาว)',







    voices: [







      {







        id: 'th-TH-NiwatNeural',







        name: 'คุณนิวัฒน์ (ชาย: เสียงฉะฉาน คมชัด พูดเร็ว สไตล์ครีเอเตอร์/ผู้ประกาศ)',







        gender: 'Male',







        type: 'Studio Neural',







        description: 'คมชัด ฉะฉาน เป็นธรรมชาติมากระดับมนุษย์ ไม่ติดโควตา'







      },







      {







        id: 'th-TH-PremwadeeNeural',







        name: 'คุณเปรมวดี (หญิง: เสียงนุ่มนวล สดใส ไพเราะ ชัดเจน)',







        gender: 'Female',







        type: 'Studio Neural',







        description: 'นุ่มนวล สดใส เป็นมิตร ไร้เสียงหลอน 100%'







      },







      {







        id: 'en-US-JennyNeural',







        name: 'Jenny (English US: Clear & Natural)',







        gender: 'Female',







        type: 'Studio Neural',







        description: 'Natural English female narrator'







      },







      {







        id: 'en-US-GuyNeural',







        name: 'Guy (English US: Confident & Energetic)',







        gender: 'Male',







        type: 'Studio Neural',







        description: 'Dynamic English male narrator'







      }







    ]







  }







];















const GOOGLE_AI_VOICES = GOOGLE_AI_VOICE_GROUPS.flatMap(g => g.voices);















// Default sample drafts for testing video templates







const SAMPLE_DRAFTS = [







  {







    id: 'sample-fermi-paradox',







    short_headline: 'ปริศนาดาวเงียบ',







    topic: 'ปริศนา "ดาวเงียบ" ในจักรวาลกว้าง: มนุษย์ต่างดาวหายไปไหน? ไข 5 ข้ออ้างสุดปัง ทำไมเรายังหา "เพื่อนต่างดาว" ไม่เจอ!',







    content: 'จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงดูเหมือนจะมีสูงมาก แต่ทำไมจนถึงทุกวันนี้ เราถึงยังไม่เคยได้รับการติดต่อใดๆ เลย? นี่คือสิ่งที่นักวิทยาศาสตร์เรียกว่า Fermi Paradox หรือ ปริศนาดาวเงียบ...',







    type: 'ร่าง',







    scenes: [







      { narration: 'จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง', visual: 'deep space galaxy universe stars' },







      { narration: 'แต่ทำไมจนถึงทุกวันนี้ เราถึงยังไม่เคยพบเจอร่องรอยของสิ่งมีชีวิตต่างดาวเลยแม้แต่น้อย?', visual: 'telescope observatory astronomy' },







      { narration: 'นักวิทยาศาสตร์ตั้งทฤษฎี Fermi Paradox ไขคำตอบว่าพวกเขากำลังซ่อนตัว หรือเรายังหาไม่ถูกวิธีกันแน่', visual: 'alien planet extraterrestrial cosmos' }







    ]







  },







  {







    id: 'sample-moon-lost',







    short_headline: 'โลกไร้เงาจันทร์',







    topic: 'โลกไร้เงาจันทร์: เมื่อเพื่อนซี้ "โลก-ดวงจันทร์" เลิกคบ ชีวิตเราจะป่วนแค่ไหน? เตรียมรับมือหายนะสุดกาว!',







    content: 'ลองจินตนาการดูสิครับ ถ้าวันดีคืนดี "ดวงจันทร์" เพื่อนซี้ตลอดกาลของโลก เกิดอันตรธานหายไปเฉยๆ ชีวิตบนโลกของเราจะเป็นอย่างไร? ไม่ใช่แค่กลางคืนจะมืดสนิท แต่น้ำขึ้นน้ำลงจะหยุดชะงัก แกนโลกจะแกว่งจนสภาพอากาศแปรปรวนสุดขั้ว!',







    type: 'ร่าง',







    scenes: [







      { narration: 'ลองจินตนาการดูสิครับ ถ้าวันดีคืนดี ดวงจันทร์เพื่อนซี้ตลอดกาลของโลก เกิดอันตรธานหายไปเฉยๆ', visual: 'full moon night sky glowing' },







      { narration: 'ไม่ใช่แค่ท้องฟ้ายามค่ำคืนจะมืดมิด แต่น้ำขึ้นน้ำลงของมหาสมุทรจะลดฮวบลงอย่างรุนแรง', visual: 'ocean wave tides dark night' },







      { narration: 'แกนหมุนของโลกจะสูญเสียเสถียรภาพ ส่งผลให้สภาพอากาศทั่วโลกปั่นป่วนแบบคาดเดาไม่ได้', visual: 'storm extreme weather earth' }







    ]







  },







  {







    id: 'sample-solar-aliens',







    short_headline: 'เอเลี่ยนใกล้ตัวเรา',







    topic: 'เอเลี่ยนอาจจะอยู่ใกล้กว่าที่คิด! 4 ดาวเคราะห์ในระบบสุริยะที่เราอาจมองข้ามการมีอยู่ของสิ่งมีชีวิตต่างดาว',







    content: 'ท่ามกลางการค้นหาสิ่งมีชีวิตต่างดาวในกาแล็กซีอันไกลโพ้น เราอาจลืมสำรวจเพื่อนบ้านใกล้เคียงในระบบสุริยะของเราเอง เช่น ดวงจันทร์ยูโรปาของดาวพฤหัส หรือเอนเซลาดัสของดาวเสาร์ ที่ซ่อนมหาสมุทรน้ำอุ่นไว้ใต้ผิวน้ำแข็งหนา!',







    type: 'ร่าง',







    scenes: [







      { narration: 'เอเลี่ยนอาจจะอยู่ใกล้กว่าที่เราคิด ท่ามกลางเพื่อนบ้านในระบบสุริยะของเราเอง', visual: 'solar system planets orbit space' },







      { narration: 'ดวงจันทร์ยูโรปาของดาวพฤหัส ซ่อนมหาสมุทรน้ำเหลวขนาดใหญ่ไว้ใต้เปลือกน้ำแข็งหนา', visual: 'jupiter europa icy moon ocean' },







      { narration: 'และใต้พวยน้ำแข็งของดวงจันทร์เอนเซลาดัส อาจมีสภาพแวดล้อมที่เหมาะสมต่อสิ่งมีชีวิตจุลินทรีย์', visual: 'saturn enceladus geyser ice' }







    ]







  }







];















let currentDraftsList = [];







let activeDraftId = null;







let currentTtsAudio = null;
updatePreviewReadiness();







let isVoiceStudioInitialized = false;















function getAllDrafts() {







  const userScripts = allScripts() || [];







  return userScripts.map((item, i) => ({







    id: item.id || ('draft-' + i),







    topic: item.topic || item.title || 'สคริปต์ไม่มีชื่อ',







    title: item.title || item.topic || 'สคริปต์ไม่มีชื่อ',







    short_headline: item.short_headline || item.title || extractCleanShortHeadline(item.topic || ''),







    content: item.body || item.content || '',







    type: item.type || 'ร่าง',







    mood: item.mood || 'อบอุ่น เป็นกันเอง',







    duration: item.duration || 30,
    hashtags: item.hashtags || '',
    hashtags_en: Array.isArray(item.hashtags_en) ? item.hashtags_en : [],
    hashtags_th: Array.isArray(item.hashtags_th) ? item.hashtags_th : [],
    scenes: item.scenes || []







  }));







}















function renderDraftLibrary(autoSelect = false) {







  const listEl = $('#draft-library-list');







  if (!listEl) return;















  currentDraftsList = getAllDrafts();







  if (!currentDraftsList.length) {







    listEl.innerHTML = '<p class="text-xs text-slate-500 p-3">ยังไม่มีเนื้อหาในคลัง กด “โหลดคลังเนื้อหา” เพื่อรีเฟรช</p>';







    return;







  }















  // Auto select first draft if none selected







  if (!activeDraftId && autoSelect && currentDraftsList.length > 0) {







    activeDraftId = currentDraftsList[0].id;
    applyDraftToCanvas(currentDraftsList[0]);
    const firstDraftTags = getEnglishHashtags(currentDraftsList[0]);
    if (firstDraftTags.length && $('#template-hashtags')) {
      const query = firstDraftTags.join(' ');
      $('#template-hashtags').value = query;
      state.template.pixabaySearch = state.template.pixabaySearch || {};
      state.template.pixabaySearch.hashtags = query;
      queueTemplateSave();
    }







  }















  listEl.innerHTML = currentDraftsList.map((item, idx) => {







    const isAct = item.id === activeDraftId;







    const cleanSnippet = (item.content || '').replace(/\s+/g, ' ').trim().slice(0, 160) + '...';







    return `







      <div class="draft-card ${isAct ? 'active' : ''}" data-draft-id="${escapeHtml(item.id)}">







        <input type="checkbox" class="draft-card-checkbox" data-index="${idx}" ${isAct ? 'checked' : ''}>







        <div class="draft-card-content">







          <b class="draft-card-topic">${escapeHtml(item.topic || item.title)}</b>







          <div class="draft-card-snippet">ร่าง • ${escapeHtml(cleanSnippet)}</div>







        </div>







        <div class="draft-card-actions">







          <button type="button" class="draft-card-edit-btn" title="เปิดแก้ไขเนื้อหาสคริปนี้" onclick="event.stopPropagation(); window.openScriptFromRepository('${escapeHtml(item.id)}')">







            ✏️ แก้ไข







          </button>







        </div>







      </div>







    `;







  }).join('');















  listEl.querySelectorAll('.draft-card').forEach(card => {







    card.addEventListener('click', (e) => {







      if (e.target.closest('.draft-card-actions') || e.target.closest('.draft-card-edit-btn')) return;







      const draftId = card.dataset.draftId;







      const chk = card.querySelector('.draft-card-checkbox');







      if (e.target !== chk && chk) {







        chk.checked = true;







      }







      selectDraftById(draftId);







    });







  });







}















function selectDraftById(id) {







  activeDraftId = id;







  const draft = currentDraftsList.find(d => d.id === id);







  if (!draft) return;















  const listEl = $('#draft-library-list');







  if (listEl) {







    listEl.querySelectorAll('.draft-card').forEach(c => {







      const isMatch = c.dataset.draftId === id;







      c.classList.toggle('active', isMatch);







      const chk = c.querySelector('.draft-card-checkbox');







      if (chk) chk.checked = isMatch;







    });







  }















  applyDraftToCanvas(draft);
  if (currentTtsAudio) {
    try { currentTtsAudio.pause(); currentTtsAudio.currentTime = 0; } catch (_) {}
    currentTtsAudio = null;
  }
  state.template.activeAudioUrl = '';
  state.template.audioDuration = null;
  state.template.previewTime = 0;
  state.template.previewPlaying = false;
  setPreviewPlaylist([], 0);


  const draftTags = getEnglishHashtags(draft);
  if (draftTags.length && $('#template-hashtags')) {
    const query = draftTags.join(' ');
    $('#template-hashtags').value = query;
    state.template.pixabaySearch = state.template.pixabaySearch || {};
    state.template.pixabaySearch.hashtags = query;
    queueTemplateSave();
  }








  toast(`ดึงเนื้อหา "${draft.topic.slice(0, 32)}..." มาใส่ Live Preview แล้ว`);







}















function applyDraftToCanvas(draft) {







  let scenes = draft.scenes;







  if (!scenes || !scenes.length) {







    const rawLines = (draft.content || draft.topic)







      .split(/[\n\.\!\?]+/)







      .map(s => s.trim())







      .filter(s => s.length > 5);







    scenes = rawLines.length ? rawLines.map(line => ({







      narration: line,







      visual: line.slice(0, 24)







    })) : [







      { narration: draft.content || draft.topic, visual: 'background abstract' }







    ];







  }















  const shortHeadline = (!isBogusHeadline(draft.short_headline) ? draft.short_headline : '') || extractCleanShortHeadline(draft.title || draft.topic || '');

  state.script = {
    title: draft.title || draft.topic || 'เรื่องน่ารู้',
    short_headline: shortHeadline,







    content: draft.content,







    scenes: scenes







  };















  if (!state.template) state.template = {};







  state.template.short_headline = shortHeadline;







  state.template.currentDraft = {







    ...draft,







    short_headline: shortHeadline,







    scenes: scenes







  };















  renderLiveCanvas(true);







}















function initVoiceStudio() {







  if (isVoiceStudioInitialized) return;







  isVoiceStudioInitialized = true;















  const voiceSelect = $('#vdo-voice-select');







  const voiceEnableCheck = $('#vdo-enable-voice');







  const statusPill = $('#voice-tts-status-pill');















  if (voiceSelect) {







    voiceSelect.innerHTML = GOOGLE_AI_VOICE_GROUPS.map(group => `







      <optgroup label="${escapeHtml(group.category)}">







        ${group.voices.map(v => `<option value="${v.id}" ${v.id === 'Puck' ? 'selected' : ''}>${escapeHtml(v.name)}</option>`).join('')}







      </optgroup>







    `).join('');















    voiceSelect.onchange = () => {







      const v = voiceSelect.value;







      const isGoogle = ['Google-Thai', 'Aoede', 'Kore', 'Puck', 'Fenrir', 'Charon'].includes(v);







      if (isGoogle && voiceEnableCheck) {







        voiceEnableCheck.checked = true;







      }







      if (statusPill) {







        if (v === 'Google-Thai') {







          statusPill.innerHTML = `<i class="dot-online"></i> Google Thai Voice (Google TTS) พร้อมใช้งาน`;







        } else if (isGoogle) {







          statusPill.innerHTML = `<i class="dot-online"></i> Google AI Live Voice (${escapeHtml(v)}) พร้อมใช้งาน`;







        } else {







          statusPill.innerHTML = `<i class="dot-online"></i> Microsoft Edge Neural พร้อมใช้งาน`;







        }







      }







    };







    if (statusPill) {







      statusPill.innerHTML = `<i class="dot-online"></i> Google AI Live Voice (Puck) พร้อมใช้งาน`;







    }







  }















  if (voiceEnableCheck) {







    voiceEnableCheck.onchange = () => {







      if (!voiceEnableCheck.checked) {







        const v = voiceSelect?.value;







        if (['Aoede', 'Kore', 'Puck', 'Fenrir', 'Charon'].includes(v)) {







          if (voiceSelect) voiceSelect.value = 'th-TH-NiwatNeural';







        }







        if (statusPill) statusPill.innerHTML = `<i class="dot-online" style="background:#64748b;"></i> Microsoft Edge Neural (ปิด Google AI)`;







      } else {







        if (statusPill) statusPill.innerHTML = `<i class="dot-online"></i> Google AI Live Voice พร้อมใช้งาน`;







      }







    };







  }















  // Sync font selection between Studio & Visual Style







  const vdoFont = $('#vdo-font-select');
  const tplFont = $('#template-font');

  if (vdoFont && tplFont) {
    vdoFont.onchange = () => {
      tplFont.value = vdoFont.value;
      if (state.template) {
        state.template.font = vdoFont.value;
        state.template.fontFamily = vdoFont.value;
      }
      renderLiveCanvas(true);
      queueTemplateSave();
    };
  }

  if (tplFont) {
    tplFont.onchange = () => {
      if (vdoFont) vdoFont.value = tplFont.value;
      if (state.template) {
        state.template.font = tplFont.value;
        state.template.fontFamily = tplFont.value;
      }
      renderLiveCanvas(true);
      queueTemplateSave();
    };
  }

  // Duration Controls







  const durSelect = $('#vdo-story-duration');







  const customPop = $('#custom-duration-popover');







  const btnToggleCustom = $('#btn-toggle-custom-duration');







  const btnSaveCustom = $('#btn-save-custom-duration');







  const btnCloseCustom = $('#btn-close-custom-duration');







  const customVal = $('#vdo-custom-duration-input');







  const customUnit = $('#vdo-custom-duration-unit');















  if (durSelect) {







    durSelect.onchange = () => {







      if (durSelect.value === 'custom') {







        if (customPop) customPop.classList.remove('hidden');







        if (customVal) customVal.focus();







      } else {







        if (customPop) customPop.classList.add('hidden');







        applyStoryDuration(Number(durSelect.value) || 20);







      }







    };







  }















  if (btnToggleCustom && customPop) {







    btnToggleCustom.onclick = () => {







      customPop.classList.toggle('hidden');







      if (!customPop.classList.contains('hidden') && customVal) customVal.focus();







    };







  }















  if (btnCloseCustom && customPop) {







    btnCloseCustom.onclick = () => customPop.classList.add('hidden');







  }















  if (btnSaveCustom && customPop && durSelect) {







    btnSaveCustom.onclick = () => {







      const val = Math.max(5, Math.min(600, Number(customVal?.value) || 30));







      const unit = customUnit?.value === 'min' ? 60 : 1;







      const totalSec = val * unit;







      const optLabel = `${totalSec} วินาที (${val} ${customUnit?.value === 'min' ? 'นาที' : 'วิ'} • กำหนดเอง)`;















      let opt = Array.from(durSelect.options).find(o => o.value === String(totalSec));







      if (!opt) {







        opt = document.createElement('option');







        opt.value = String(totalSec);







        opt.textContent = optLabel;







        durSelect.insertBefore(opt, durSelect.lastElementChild);







      }







      durSelect.value = String(totalSec);







      customPop.classList.add('hidden');







      applyStoryDuration(totalSec);







      toast(`กำหนดความยาวคลิป ${totalSec} วินาทีแล้ว`);







    };







  }















  // TTS Preview playback







  const btnTestVoice = $('#btn-test-voice');







  const btnStopVoice = $('#btn-stop-voice');







  const btnQuickTest = $('#btn-quick-test-voice');







  const btnQuickStop = $('#btn-quick-stop-voice');















  if (btnTestVoice) {







    btnTestVoice.onclick = async () => {







      await playVoicePreview();







    };







  }















  if (btnStopVoice) {







    btnStopVoice.onclick = () => {







      stopVoicePreview();







    };







  }















  if (btnQuickTest) {







    btnQuickTest.onclick = async () => {







      await quickTestVoicePreview();







    };







  }















  if (btnQuickStop) {







    btnQuickStop.onclick = () => {







      stopVoicePreview();







    };







  }















  // Draft Library buttons







  const btnLoadDrafts = $('#btn-load-drafts');







  if (btnLoadDrafts) {







    btnLoadDrafts.onclick = () => {







      renderDraftLibrary(false);







      toast(`โหลดคลังเนื้อหาสำเร็จ (${currentDraftsList.length} รายการ)`);







    };







  }















  const btnSelectAll = $('#btn-select-all-drafts');







  if (btnSelectAll) {







    btnSelectAll.onclick = () => {







      const checkboxes = $$('#draft-library-list .draft-card-checkbox');







      checkboxes.forEach(c => c.checked = true);







      toast('เลือกเนื้อหาทั้งหมดแล้ว');







    };







  }















  const btnClearAll = $('#btn-clear-drafts');







  if (btnClearAll) {







    btnClearAll.onclick = () => {







      const checkboxes = $$('#draft-library-list .draft-card-checkbox');







      checkboxes.forEach(c => c.checked = false);







      const cards = $$('#draft-library-list .draft-card');







      cards.forEach(c => c.classList.remove('active'));







      toast('ล้างการเลือกแล้ว');







    };







  }







}















function applyStoryDuration(seconds) {
  if (state.template) {
    state.template.storyDuration = seconds;
    if (state.template.audioDuration && Math.abs(state.template.audioDuration - seconds) > 3) {
      state.template.audioDuration = null;
    }
  }
  if (currentTtsAudio && Math.abs(currentTtsAudio.duration - seconds) > 3) {
    try { currentTtsAudio.pause(); } catch (_) {}
    currentTtsAudio = null;
  }
  paintLiveClock();
  renderLiveCanvas(false);
}















let quickSampleAudio = null;















async function quickTestVoicePreview() {







  const btnQuickTest = $('#btn-quick-test-voice');







  const btnQuickStop = $('#btn-quick-stop-voice');







  const statusPill = $('#voice-tts-status-pill');







  const playingIndicator = $('#voice-playing-indicator');















  // Pause main video audio if currently playing so they don't clash, but keep it intact







  if (currentTtsAudio && !currentTtsAudio.paused) {







    try { currentTtsAudio.pause(); } catch (_) {}







  }







  if (quickSampleAudio) {







    try { quickSampleAudio.pause(); quickSampleAudio = null; } catch (_) {}







  }















  const voiceName = $('#vdo-voice-select')?.value || 'Puck';







  const toneStyle = $('#vdo-voice-tone')?.value || 'fast_crisp';







  const speedRate = $('#vdo-voice-speed')?.value || '1.15x';







  const enableGoogleAi = $('#vdo-enable-voice') ? $('#vdo-enable-voice').checked : true;















  // Short sample sentence for quick voice testing







  let textToSpeak = state.script?.scenes?.[0]?.narration || state.script?.title;







  if (!textToSpeak || textToSpeak.length < 5) {







    textToSpeak = 'สวัสดีครับ ทดสอบระบบเสียงพากย์ AI คมชัดระดับสตูดิโอ พร้อมใช้งานสร้างคลิปวิดีโอทันที';







  } else if (textToSpeak.length > 120) {







    textToSpeak = textToSpeak.slice(0, 120);







  }















  if (btnQuickTest) {







    btnQuickTest.classList.add('loading');







    const txt = btnQuickTest.querySelector('.voice-test-label');







    if (txt) txt.textContent = 'กำลังโหลด...';







  }







  if (statusPill) statusPill.innerHTML = '<i class="dot-online" style="background:#f59e0b;"></i> กำลังประมวลผลเสียงพากย์ AI...';















  try {







    const res = await fetch('/api/video/tts', {







      method: 'POST',







      headers: { 'Content-Type': 'application/json' },







      body: JSON.stringify({







        text: textToSpeak,







        voice_name: voiceName,







        tone_style: toneStyle,







        speed_rate: speedRate,







        enable_google_ai: enableGoogleAi







      })







    });















    if (!res.ok) {







      const err = await res.json().catch(() => ({}));







      throw new Error(err.error || `TTS Error (${res.status})`);







    }















    const data = await res.json();







    if (!data.audio_base64) throw new Error('ไม่พบข้อมูลเสียงจากระบบ');















    if (data.fallback_notice) {







      toast(`ℹ️ ${data.fallback_notice}`);







    }















    const mime = data.mime_type || 'audio/wav';







    const audioUrl = `data:${mime};base64,${data.audio_base64}`;







    quickSampleAudio = new Audio(audioUrl);















    quickSampleAudio.onplay = () => {







      if (btnQuickTest) {







        btnQuickTest.classList.remove('loading');







        btnQuickTest.classList.add('playing');







        const txt = btnQuickTest.querySelector('.voice-test-label');







        if (txt) txt.textContent = 'กำลังเล่น...';







      }







      if (btnQuickStop) btnQuickStop.classList.remove('hidden');







      if (playingIndicator) playingIndicator.classList.remove('hidden');







      if (statusPill) statusPill.innerHTML = `<i class="dot-online"></i> กำลังทดสอบเสียง: ${escapeHtml(data.engine || voiceName)}`;







    };















    quickSampleAudio.onended = () => {







      if (btnQuickTest) {







        btnQuickTest.classList.remove('loading', 'playing');







        const txt = btnQuickTest.querySelector('.voice-test-label');







        if (txt) txt.textContent = 'ทดสอบเสียง';







      }







      if (btnQuickStop) btnQuickStop.classList.add('hidden');







      if (playingIndicator) playingIndicator.classList.add('hidden');







      if (statusPill) statusPill.innerHTML = '<i class="dot-online"></i> ทดสอบเสียงเสร็จสิ้น (พร้อมใช้งาน)';







    };















    quickSampleAudio.onerror = () => {







      if (btnQuickTest) {







        btnQuickTest.classList.remove('loading', 'playing');







        const txt = btnQuickTest.querySelector('.voice-test-label');







        if (txt) txt.textContent = 'ทดสอบเสียง';







      }







      if (btnQuickStop) btnQuickStop.classList.add('hidden');







      toast('เกิดข้อผิดพลาดในการเล่นเสียง');







    };















    await quickSampleAudio.play();







  } catch (err) {







    if (btnQuickTest) {







      btnQuickTest.classList.remove('loading', 'playing');







      const txt = btnQuickTest.querySelector('.voice-test-label');







      if (txt) txt.textContent = 'ทดสอบเสียง';







    }







    if (btnQuickStop) btnQuickStop.classList.add('hidden');







    toast(`เกิดข้อผิดพลาดในการทดสอบเสียง: ${err.message}`);







    if (statusPill) statusPill.innerHTML = `<i class="dot-online" style="background:#ef4444;"></i> ผิดพลาด: ${escapeHtml(err.message)}`;







  }







}















async function playVoicePreview() {







  const btnTestVoice = $('#btn-test-voice');







  const btnStopVoice = $('#btn-stop-voice');







  const statusPill = $('#voice-tts-status-pill');
  const generationStatus = $('#voice-generation-status');
  const generationTaskId = (crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(36).slice(2)}`);
  let generationPollTimer = null;
  const showGenerationStatus = (message, state = 'running') => {
    if (!generationStatus) return;
    generationStatus.classList.remove('hidden', 'done', 'error');
    if (state === 'done') generationStatus.classList.add('done');
    if (state === 'error') generationStatus.classList.add('error');
    const label = generationStatus.querySelector('span');
    if (label) label.textContent = message;
  };







  const playingIndicator = $('#voice-playing-indicator');















  // Stop previous playback if currently playing







  if (currentTtsAudio) {







    try {







      currentTtsAudio.pause();







      currentTtsAudio.currentTime = 0;







    } catch (_) {}







  }







  if (quickSampleAudio) {







    try { quickSampleAudio.pause(); quickSampleAudio = null; } catch (_) {}







  }















  const voiceName = $('#vdo-voice-select')?.value || 'Puck';







  const toneStyle = $('#vdo-voice-tone')?.value || 'fast_crisp';







  const speedRate = $('#vdo-voice-speed')?.value || '1.15x';







  const enableGoogleAi = $('#vdo-enable-voice') ? $('#vdo-enable-voice').checked : true;















  // 1. Get selected duration from #vdo-story-duration







  let targetDuration = 20;







  const durSelect = $('#vdo-story-duration');







  if (durSelect) {







    if (durSelect.value === 'custom') {







      const customIn = Number($('#vdo-custom-duration-input')?.value) || 30;







      const unit = $('#vdo-custom-duration-unit')?.value || 'sec';







      targetDuration = unit === 'min' ? customIn * 60 : customIn;







    } else {







      targetDuration = Number(durSelect.value) || 20;







    }







  }















  // 2. Retrieve source article text from selected draft in repository or script studio







  let textToSpeak = '';







  if (state.template?.currentDraft?.content) {







    textToSpeak = state.template.currentDraft.content;







  } else if (state.template?.currentDraft?.body) {







    textToSpeak = state.template.currentDraft.body;







  }















  if (!textToSpeak) {







    const scriptBodyEl = $('#script-body');







    if (scriptBodyEl && scriptBodyEl.value.trim().length > 10) {







      textToSpeak = scriptBodyEl.value.trim();







    } else if (state.script?.content) {







      textToSpeak = state.script.content;







    } else if (state.script?.scenes?.length) {







      textToSpeak = state.script.scenes.map(s => s.narration || s.text || '').join(' ');







    } else if (state.script?.title) {







      textToSpeak = state.script.title;







    }







  }















  if (!textToSpeak || textToSpeak.length < 5) {







    textToSpeak = 'จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงดูเหมือนจะมีสูงมาก';







  }















  // Limit to 4000 characters for rich speech synthesis







  if (textToSpeak.length > 4000) {







    textToSpeak = textToSpeak.slice(0, 4000);







  }















  if (btnTestVoice) {







    btnTestVoice.classList.add('loading');







    const txt = btnTestVoice.querySelector('.btn-tts-text');







    if (txt) txt.textContent = `⏳ แปลงบทพูด ${targetDuration} วิ & สร้างเสียง...`;







  }







  if (statusPill) statusPill.innerHTML = `<i class="dot-online" style="background:#f59e0b;"></i> Google AI กำลังแปลงบทความสู่บทพูด ${targetDuration} วินาที...`;
  showGenerationStatus('กำลังสร้างบทและซับไตเติล...');
  generationPollTimer = setInterval(async () => {
    try {
      const response = await fetch(`/api/video/voice-progress?task_id=${encodeURIComponent(generationTaskId)}`);
      if (!response.ok) return;
      const progress = await response.json();
      if (progress.message) showGenerationStatus(progress.message, progress.state);
      if (progress.state === 'done' && generationPollTimer) { clearInterval(generationPollTimer); generationPollTimer = null; }
    } catch (_) {}
  }, 600);















  try {







    const curDraft = state.template?.currentDraft || {};
    const sendTitle = curDraft.title || state.script?.title || $('#script-title')?.value || '';
    const sendTopic = curDraft.topic || state.script?.topic || $('#topic')?.value || '';
    const sendHeadline = curDraft.short_headline || state.script?.short_headline || $('#script-short-headline')?.value || extractCleanShortHeadline(sendTitle || sendTopic);

    const res = await fetch('/api/video/generate-voice-subtitles', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        text: textToSpeak,
        topic: sendTopic || sendTitle,
        title: sendTitle,
        short_headline: sendHeadline,
        voice_name: voiceName,
        tone_style: toneStyle,
        speed_rate: speedRate,
        enable_google_ai: enableGoogleAi,
        target_duration: targetDuration,
        task_id: generationTaskId
      })
    });















    if (!res.ok) {







      const err = await res.json().catch(() => ({}));







      throw new Error(err.error || `TTS Error (${res.status})`);







    }















    const data = await res.json();







    if (!data.audio_base64) throw new Error('ไม่พบข้อมูลเสียงจากระบบ');















    if (data.fallback_notice) {







      toast(`ℹ️ ${data.fallback_notice}`);







    }















    // Keep the actual generated narration with the project, separately from source text.
    if (data.spoken_script) {
      if (!state.script) state.script = {};
      state.script.spoken_script = data.spoken_script;
      if (state.template.currentDraft) state.template.currentDraft.spoken_script = data.spoken_script;
    }







    // Apply short headline







    if (data.short_headline) {







      state.template.shortHeadline = data.short_headline;







      if (state.template.components?.header) {







        state.template.components.header.text = data.short_headline;







      }







      if (state.script) {







        state.script.short_headline = data.short_headline;







      }







    }















    // Apply verbatim 2-line subtitles per scene







    if (data.scenes && Array.isArray(data.scenes) && data.scenes.length > 0) {







      if (!state.script) state.script = {};







      const generatedNarration = String(data.spoken_script || data.scenes.map(s => s.full_narration || s.narration || [s.line_top, s.line_bottom].filter(Boolean).join(' ')).join(' ')).trim();
      const actualAudioDuration = Number(data.audio_duration) || targetDuration;
      state.script.scenes = buildDropClipSubtitleScenes(generatedNarration, actualAudioDuration);
      state.script.spoken_script = generatedNarration;
      state.script.audio_duration = actualAudioDuration;















      if (state.template.currentDraft) {







        state.template.currentDraft.scenes = state.script.scenes;







        if (data.short_headline) state.template.currentDraft.short_headline = data.short_headline;







      }















      renderLiveCanvas(true);







    }















    const mime = data.mime_type || 'audio/wav';







    const audioUrl = `data:${mime};base64,${data.audio_base64}`;















    // Create and store persistent audio







    currentTtsAudio = new Audio(audioUrl);







    state.template.activeAudioUrl = audioUrl;







    state.template.activeAudioEngine = data.engine || voiceName;















    if (data.audio_duration && Number(data.audio_duration) > 0) {







      state.template.audioDuration = Number(data.audio_duration);







      if (state.script) state.script.audio_duration = Number(data.audio_duration);







      if (state.template.currentDraft) state.template.currentDraft.audio_duration = Number(data.audio_duration);







    }















    state.template.previewTime = 0;







    state.template.previewPlaying = true;







    const playBtn = $('#live-canvas-play');







    if (playBtn) playBtn.textContent = 'Pause';















    currentTtsAudio.onloadedmetadata = () => {
      updatePreviewReadiness();







      const dur = currentTtsAudio.duration;







      if (dur && !isNaN(dur) && dur > 0.5) {







        state.template.audioDuration = dur;







        if (state.script) state.script.audio_duration = dur;







        if (state.template.currentDraft) state.template.currentDraft.audio_duration = dur;







      }







      paintLiveClock();







      renderLiveCanvas(false);







    };















    currentTtsAudio.ontimeupdate = () => {







      if (!currentTtsAudio) return;







      state.template.previewTime = currentTtsAudio.currentTime;







      paintLiveClock();







    };















    currentTtsAudio.onplay = () => {







      state.template.previewPlaying = true;







      if (playBtn) playBtn.textContent = 'Pause';







      if (btnTestVoice) {







        btnTestVoice.classList.remove('loading');







        btnTestVoice.classList.add('playing');







        const txt = btnTestVoice.querySelector('.btn-tts-text');







        if (txt) txt.textContent = '🔊 กำลังเล่นเสียง & ซับไตเติล...';







      }







      if (btnStopVoice) btnStopVoice.classList.remove('hidden');







      if (playingIndicator) playingIndicator.classList.remove('hidden');







      const durSec = Math.round(currentTtsAudio.duration || targetDuration);







      const durFmt = durSec >= 60 ? `${Math.floor(durSec / 60)} นาที ${durSec % 60} วิ` : `${durSec} วินาที`;







      if (statusPill) statusPill.innerHTML = `<i class="dot-online"></i> กำลังเล่น: ${escapeHtml(data.engine || voiceName)} (${durFmt}) + ซับตรงเสียงพากย์`;







    };















    currentTtsAudio.onpause = () => {







      if (!currentTtsAudio || currentTtsAudio.ended) return;







      state.template.previewPlaying = false;







      if (playBtn) playBtn.textContent = 'Play';







      if (btnTestVoice) {







        btnTestVoice.classList.remove('loading', 'playing');







        const txt = btnTestVoice.querySelector('.btn-tts-text');







        if (txt) txt.textContent = 'สร้างเสียงและซับไตเติล AI';







      }







      if (btnStopVoice) btnStopVoice.classList.add('hidden');







      if (playingIndicator) playingIndicator.classList.add('hidden');







    };















    // PERSISTENCE FIX: Never delete currentTtsAudio onended! Keep it ready for replay anytime!







    currentTtsAudio.onended = () => {







      state.template.previewPlaying = false;







      state.template.previewTime = 0;







      try {







        currentTtsAudio.pause();







        currentTtsAudio.currentTime = 0;







      } catch (_) {}















      if (playBtn) playBtn.textContent = 'Play';







      if (btnTestVoice) {







        btnTestVoice.classList.remove('loading', 'playing');







        const txt = btnTestVoice.querySelector('.btn-tts-text');







        if (txt) txt.textContent = 'สร้างเสียงและซับไตเติล AI';







      }







      if (btnStopVoice) btnStopVoice.classList.add('hidden');







      if (playingIndicator) playingIndicator.classList.add('hidden');















      paintLiveClock();







      renderLiveCanvas(false);







      if (statusPill) statusPill.innerHTML = '<i class="dot-online"></i> เสียงพากย์ &amp; ซับไตเติลพร้อมใช้งาน (กด Play / Restart เพื่อฟังซ้ำได้ตลอด)';







    };















    currentTtsAudio.onerror = () => {







      if (btnTestVoice) {







        btnTestVoice.classList.remove('loading', 'playing');







        const txt = btnTestVoice.querySelector('.btn-tts-text');







        if (txt) txt.textContent = 'สร้างเสียงและซับไตเติล AI';







      }







      if (btnStopVoice) btnStopVoice.classList.add('hidden');







      if (playingIndicator) playingIndicator.classList.add('hidden');







      toast('เกิดข้อผิดพลาดในการเล่นเสียง');







    };















    await currentTtsAudio.play();







    if (generationPollTimer) clearInterval(generationPollTimer);
    generationPollTimer = null;
    showGenerationStatus('สร้างบท เสียงพากย์ และซับไตเติลเสร็จแล้ว', 'done');
    toast(`✨ สร้างเสียงและซับไตเติลสำเร็จ เสียงจะอยู่ตลอดพร้อมกดฟังซ้ำได้ทุกเวลา`);







  } catch (err) {
    if (generationPollTimer) clearInterval(generationPollTimer);
    generationPollTimer = null;
    showGenerationStatus(`สร้างไม่สำเร็จ: ${err.message}`, 'error');







    if (btnTestVoice) {







      btnTestVoice.classList.remove('loading', 'playing');







      const txt = btnTestVoice.querySelector('.btn-tts-text');







      if (txt) txt.textContent = 'สร้างเสียงและซับไตเติล AI';







    }







    if (btnStopVoice) btnStopVoice.classList.add('hidden');







    if (playingIndicator) playingIndicator.classList.add('hidden');







    toast(`เกิดข้อผิดพลาด: ${err.message}`);







    if (statusPill) statusPill.innerHTML = `<i class="dot-online" style="background:#ef4444;"></i> ผิดพลาด: ${escapeHtml(err.message)}`;







  }







}















// PERSISTENCE FIX: stopVoicePreview pauses and rewinds to 0 without deleting currentTtsAudio







function stopVoicePreview() {







  if (currentTtsAudio) {







    try {







      currentTtsAudio.pause();







      currentTtsAudio.currentTime = 0;







    } catch (_) {}







  }







  if (quickSampleAudio) {







    try {







      quickSampleAudio.pause();







      quickSampleAudio.currentTime = 0;







    } catch (_) {}







  }







  state.template.previewPlaying = false;







  state.template.previewTime = 0;















  const playBtn = $('#live-canvas-play');







  if (playBtn) playBtn.textContent = 'Play';















  const btnTestVoice = $('#btn-test-voice');







  const btnStopVoice = $('#btn-stop-voice');







  const btnQuickTest = $('#btn-quick-test-voice');







  const btnQuickStop = $('#btn-quick-stop-voice');







  const playingIndicator = $('#voice-playing-indicator');







  const statusPill = $('#voice-tts-status-pill');















  if (btnTestVoice) {







    btnTestVoice.classList.remove('loading', 'playing');







    const txt = btnTestVoice.querySelector('.btn-tts-text');







    if (txt) txt.textContent = 'สร้างเสียงและซับไตเติล AI';







  }







  if (btnQuickTest) {







    btnQuickTest.classList.remove('loading', 'playing');







    const txt = btnQuickTest.querySelector('.voice-test-label');







    if (txt) txt.textContent = 'ทดสอบเสียง';







  }







  if (btnStopVoice) btnStopVoice.classList.add('hidden');







  if (btnQuickStop) btnQuickStop.classList.add('hidden');







  if (playingIndicator) playingIndicator.classList.add('hidden');















  paintLiveClock();







  renderLiveCanvas(false);







}







function renderTemplate() {







  initVoiceStudio();







  renderDraftLibrary();







  renderPresetLibrary();







  renderTransitionOptions();







  renderTemplateStage();







  renderSavedTemplates();







}















function getActivePreviewMedia() {







  const list = state.template.previewPlaylist || [];







  if (list.length) return list[Math.max(0, Math.min(list.length - 1, Number(state.template.previewIndex) || 0))] || list[0];







  return state.template.previewMedia || null;







}















function previewMediaFromPixabay(item) {







  const isChroma = isGreenScreenDetected(item);







  return {







    type: item.type,







    src: item.type === 'video' ? item.preview : item.image,







    poster: item.image,







    sourceUrl: item.link,







    title: item.title || '',







    user: item.user || '',







    searchTerm: item.searchTerm || '',







    chromaKey: isChroma







  };







}















function currentPacingSeconds() {







  return state.template.pacingMode === 'custom' ? Math.max(1, Math.min(60, Number(state.template.pacingSeconds) || 4.5)) : 4.5;







}















function refreshPlaylistUi() {







  const list = state.template.previewPlaylist || [], seconds = currentPacingSeconds();







  const autoBtn = $('#pacing-auto'), custBtn = $('#pacing-custom'), wrap = $('#pacing-seconds-wrap'), inp = $('#pacing-seconds');







  if (autoBtn) autoBtn.classList.toggle('active', state.template.pacingMode !== 'custom');







  if (custBtn) custBtn.classList.toggle('active', state.template.pacingMode === 'custom');







  if (wrap) wrap.classList.toggle('hidden', state.template.pacingMode !== 'custom');







  if (inp) inp.value = state.template.pacingSeconds || 4.5;















  document.querySelectorAll('.template-preview-select').forEach(button => {







    const selected = list.some(item => item.sourceUrl === button.dataset.link);







    button.classList.toggle('selected', selected);







    button.textContent = selected ? '✓ อยู่ในสไลด์' : '＋ เพิ่มในสไลด์';







  });















  document.querySelectorAll('.chroma-toggle-select').forEach(button => {







    const link = button.dataset.link;







    const item = list.find(x => x.sourceUrl === link) || (templatePixResults && templatePixResults.find(x => x.link === link));







    if (item) {







      button.classList.toggle('off', !item.chromaKey);







      button.textContent = item.chromaKey ? '🟢 ตัดฉากเขียว' : '⚪ ฉากเขียว';







    }







  });















  const ps = $('#playlist-status');







  if (ps) {







    ps.textContent = list.length ?







      `${list.length} รายการในสไลด์โชว์ · แสดง ${Math.min((state.template.previewIndex || 0) + 1, list.length)}/${list.length} · เปลี่ยนทุก ${seconds.toFixed(seconds % 1 ? 1 : 0)} วินาที` :







      'ยังไม่มีสื่อในสไลด์โชว์ · กด “แสดงบนจอ” หรือ “เพิ่มในสไลด์” เพื่อดึงมาแสดง';







  }















  if (previewPlaylistTimer) clearInterval(previewPlaylistTimer);







  previewPlaylistTimer = null;







}















function setPreviewPlaylist(list, index = 0) {
  const randomized = list.map(item => ({ item, sort: Math.random() })).sort((a, b) => a.sort - b.sort).map(entry => entry.item);
  state.template.previewPlaylist = randomized;
  list = randomized;







  state.template.previewIndex = list.length ? Math.max(0, Math.min(index, list.length - 1)) : 0;







  state.template.previewMedia = list[state.template.previewIndex] || null;
  updatePreviewReadiness();

  refreshPlaylistUi();







  renderTemplateStage();







  queueTemplateSave();







}















function togglePreviewMedia(item) {







  if (!item) return;







  const media = previewMediaFromPixabay(item), list = [...(state.template.previewPlaylist || [])];







  const at = list.findIndex(x => x.sourceUrl === media.sourceUrl);







  if (at >= 0) {







    list.splice(at, 1);







    setPreviewPlaylist(list, Math.min(at, Math.max(0, list.length - 1)));







    toast('นำสื่อออกจากสไลด์แล้ว');







  } else {







    list.push(media);







    setPreviewPlaylist(list, list.length - 1);







    toast(list.length > 1 ? 'เพิ่มเข้าสไลด์แล้ว · ระบบจะสลับสไลด์อัตโนมัติ' : 'เพิ่มเข้าสไลด์แล้ว');







  }







}















function renderTemplateStage() {







  renderLiveCanvas();







}















// Platform & Aspect Ratio Handlers







if ($('#preview-platform')) {







  $('#preview-platform').onchange = e => {







    syncPreviewProfile(e.target.value);







    queueTemplateSave();







  };







}















document.querySelectorAll('.aspect-pill').forEach(btn => {







  btn.onclick = () => {







    const asp = btn.dataset.aspect;







    const platMap = {







      '9:16': 'Facebook',







      '16:9': 'YouTube',







      '1:1': 'Square',







      '4:5': 'Portrait'







    };







    syncPreviewProfile(platMap[asp] || 'Facebook');







    queueTemplateSave();







  };







});























// Slide Pacing







if ($('#pacing-auto')) {







  $('#pacing-auto').onclick = () => {







    state.template.pacingMode = 'auto';







    refreshPlaylistUi();







    renderLiveCanvas();







    queueTemplateSave();







  };







}







if ($('#pacing-custom')) {







  $('#pacing-custom').onclick = () => {







    state.template.pacingMode = 'custom';







    refreshPlaylistUi();







    renderLiveCanvas();







    queueTemplateSave();







  };







}







if ($('#pacing-seconds')) {







  $('#pacing-seconds').oninput = e => {







    state.template.pacingSeconds = Math.max(1, Math.min(60, Number(e.target.value) || 4.5));







    refreshPlaylistUi();







    renderLiveCanvas();







    queueTemplateSave();







  };







}







if ($('#clear-template-preview')) {







  $('#clear-template-preview').onclick = () => {







    setPreviewPlaylist([]);







    const hint = $('#template-pix-hint');







    if (hint) hint.textContent = 'ล้างรายการ Preview แล้ว';







    renderLiveCanvas();







  };







}















// ==========================================







// Video Rendering & MP4 Export Studio







// ==========================================







function getExportDimensions(quality = '1080p', aspect = '9:16') {







  let w = 1080, h = 1920;







  if (aspect === '9:16') {







    if (quality === '720p') { w = 720; h = 1280; }







    else if (quality === '1080p') { w = 1080; h = 1920; }







    else if (quality === '2k') { w = 1440; h = 2560; }







    else if (quality === '4k') { w = 2160; h = 3840; }







  } else if (aspect === '16:9') {







    if (quality === '720p') { w = 1280; h = 720; }







    else if (quality === '1080p') { w = 1920; h = 1080; }







    else if (quality === '2k') { w = 2560; h = 1440; }







    else if (quality === '4k') { w = 3840; h = 2160; }







  } else { // 1:1 square







    if (quality === '720p') { w = 720; h = 720; }







    else if (quality === '1080p') { w = 1080; h = 1080; }







    else if (quality === '2k') { w = 1440; h = 1440; }







    else if (quality === '4k') { w = 2160; h = 2160; }







  }







  return { width: w, height: h };







}















function wrapCanvasText(ctx, text, maxWidth) {







  if (!text) return [];







  const clean = String(text).replace(/\{#[a-fA-F0-9]+:([^}]+)\}/g, '$1').trim();







  const words = clean.split(/\s+/);







  const lines = [];







  let cur = '';















  for (let w of words) {







    const test = cur ? cur + ' ' + w : w;







    if (ctx.measureText(test).width <= maxWidth) {







      cur = test;







    } else {







      if (cur) lines.push(cur);







      if (ctx.measureText(w).width > maxWidth) {







        let chunk = '';







        for (let char of w) {







          if (ctx.measureText(chunk + char).width <= maxWidth) {







            chunk += char;







          } else {







            if (chunk) lines.push(chunk);







            chunk = char;







          }







        }







        cur = chunk;







      } else {







        cur = w;







      }







    }







  }







  if (cur) lines.push(cur);







  return lines.slice(0, 4);







}















function drawMediaWithTransitionLayer(ctx, x, y, w, h, incomingMedia, outgoingMedia, progress = 1, transType = 'crossfade', curTime = 0, pacing = 4.5) {
  const targetW = w;
  const targetH = h;
  const cardRatio = targetW / targetH;

  function drawSingle(media, scaleMul = 1, offsetX = 0, offsetY = 0, alpha = 1) {
    if (!media) return;
    const mW = media.naturalWidth || media.videoWidth || media.width || 0;
    const mH = media.naturalHeight || media.videoHeight || media.height || 0;
    if (mW <= 0 || mH <= 0) return;
    const mediaRatio = mW / mH;
    let dw = targetW, dh = targetH;
    if (mediaRatio > cardRatio) {
      dw = targetH * mediaRatio;
    } else {
      dh = targetW / mediaRatio;
    }
    ctx.save();
    if (alpha !== 1) ctx.globalAlpha = Math.max(0, Math.min(1, alpha));
    ctx.translate(x + targetW / 2 + offsetX, y + targetH / 2 + offsetY);
    if (scaleMul !== 1) ctx.scale(scaleMul, scaleMul);
    ctx.drawImage(media, -dw / 2, -dh / 2, dw, dh);
    ctx.restore();
  }

  const p = Math.max(0, Math.min(1, typeof progress === 'number' ? progress : 1));
  const zoomProgress = (curTime % pacing) / pacing;
  const normalScale = 1.0 + (zoomProgress * 0.025);

  if (!outgoingMedia || p >= 1 || !transType) {
    if (incomingMedia) {
      drawSingle(incomingMedia, normalScale, 0, 0, 1);
    }
    return;
  }

  // Smooth ease curve
  const ep = p < 0.5 ? 2 * p * p : -1 + (4 - 2 * p) * p;

  switch (transType) {
    case 'whip-slide':
    case 'slide':
    case 'slide-left':
      drawSingle(outgoingMedia, 1, -ep * targetW, 0, 1);
      drawSingle(incomingMedia, 1, (1 - ep) * targetW, 0, 1);
      break;

    case 'slide-right':
      drawSingle(outgoingMedia, 1, ep * targetW, 0, 1);
      drawSingle(incomingMedia, 1, -(1 - ep) * targetW, 0, 1);
      break;

    case 'slide-up':
      drawSingle(outgoingMedia, 1, 0, -ep * targetH, 1);
      drawSingle(incomingMedia, 1, 0, (1 - ep) * targetH, 1);
      break;

    case 'cross-zoom':
    case 'zoom': {
      const outScale = 1.0 + p * 0.18;
      const inScale = 0.88 + p * 0.12;
      drawSingle(outgoingMedia, outScale, 0, 0, 1 - p);
      drawSingle(incomingMedia, inScale, 0, 0, p);
      break;
    }

    case 'circle-iris': {
      drawSingle(outgoingMedia, 1, 0, 0, 1);
      ctx.save();
      ctx.beginPath();
      const maxR = Math.hypot(targetW / 2, targetH / 2);
      ctx.arc(x + targetW / 2, y + targetH / 2, maxR * ep, 0, Math.PI * 2);
      ctx.clip();
      drawSingle(incomingMedia, 1, 0, 0, 1);
      ctx.restore();
      break;
    }

    case 'diagonal-wipe':
    case 'wipe': {
      drawSingle(outgoingMedia, 1, 0, 0, 1);
      ctx.save();
      ctx.beginPath();
      ctx.rect(x, y, targetW * ep, targetH);
      ctx.clip();
      drawSingle(incomingMedia, 1, 0, 0, 1);
      ctx.restore();
      break;
    }

    case 'flash-pop': {
      const flash = p < 0.5 ? p * 2 : (1 - p) * 2;
      drawSingle(p < 0.5 ? outgoingMedia : incomingMedia, 1, 0, 0, 1);
      ctx.save();
      ctx.fillStyle = 'rgba(255, 255, 255, ' + (flash * 0.85) + ')';
      ctx.fillRect(x, y, targetW, targetH);
      ctx.restore();
      break;
    }

    case 'crossfade':
    default:
      drawSingle(outgoingMedia, 1, 0, 0, 1 - p);
      drawSingle(incomingMedia, 1, 0, 0, p);
      break;
  }
}

function drawTemplateCanvasBackground(ctx, width, height, style, accentColor, secondaryColor) {
  if (style && style.background) {
    const bgStr = String(style.background).trim();
    if (bgStr.startsWith('linear-gradient')) {
      const colorMatches = bgStr.match(/(#(?:[0-9a-fA-F]{3,8})|rgba?\([^)]+\))/g);
      if (colorMatches && colorMatches.length >= 2) {
        const grad = ctx.createLinearGradient(0, 0, width, height);
        colorMatches.forEach((col, idx) => {
          const stop = idx / (colorMatches.length - 1);
          grad.addColorStop(stop, col);
        });
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, width, height);
        return;
      }
    } else if (bgStr.startsWith('#') || bgStr.startsWith('rgb')) {
      ctx.fillStyle = bgStr;
      ctx.fillRect(0, 0, width, height);
      return;
    }
  }

  const grad = ctx.createLinearGradient(0, 0, width, height);
  grad.addColorStop(0, accentColor + '22');
  grad.addColorStop(0.45, '#090d16');
  grad.addColorStop(1, secondaryColor + '44');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, width, height);
}

function drawFrameToCanvas(ctx, opts) {
  window.drawFrameToCanvas = drawFrameToCanvas;
  const {
    width, height, curTime, totalDuration, pacing,
    sceneIdx, sceneCount, style, font,
    activeCaption, activeSubtitle, mediaEl, mediaImg, isChroma, useFrame,
    scenesList, skipStudioText,
    outgoingMedia, transitionProgress, transitionType
  } = opts;

  // Clear canvas
  ctx.clearRect(0, 0, width, height);

  const canvasRatio = width / height;
  const isCardFrame = (useFrame !== false) && !['slide-zoom', 'cinematic-letterbox'].includes(style?.id);
  const media = mediaEl || mediaImg;
  const mediaW = media ? (media.naturalWidth || media.videoWidth || media.width || 0) : 0;
  const mediaH = media ? (media.naturalHeight || media.videoHeight || media.height || 0) : 0;
  const hasMedia = mediaW > 0 && mediaH > 0;
  const accentColor = style?.accentColor || '#fde047';
  const secondaryColor = style?.secondaryColor || '#6366f1';
  const fontFamily = font || 'Kanit';

  // 1. Draw Background & Media Transition Layer
  if (!isCardFrame) {
    // Full-Bleed Background
    if (hasMedia || outgoingMedia) {
      drawMediaWithTransitionLayer(ctx, 0, 0, width, height, media, outgoingMedia, transitionProgress, transitionType, curTime, pacing);

      // Top gradient overlay for headline legibility
      const topGrad = ctx.createLinearGradient(0, 0, 0, height * 0.24);
      topGrad.addColorStop(0, 'rgba(10, 15, 29, 0.78)');
      topGrad.addColorStop(1, 'rgba(10, 15, 29, 0)');
      ctx.fillStyle = topGrad;
      ctx.fillRect(0, 0, width, height * 0.24);

      // Bottom gradient overlay for subtitle legibility
      const botGrad = ctx.createLinearGradient(0, height * 0.65, 0, height);
      botGrad.addColorStop(0, 'rgba(10, 15, 29, 0)');
      botGrad.addColorStop(1, 'rgba(10, 15, 29, 0.88)');
      ctx.fillStyle = botGrad;
      ctx.fillRect(0, height * 0.65, width, height * 0.35);
    } else {
      drawTemplateCanvasBackground(ctx, width, height, style, accentColor, secondaryColor);
    }
  } else {
    // Studio Card-Frame Background: Render real template background matching live preview 1:1
    drawTemplateCanvasBackground(ctx, width, height, style, accentColor, secondaryColor);

    // Card frame specifications (matching renderLiveCanvas: left 6%, top 23.5%, width 88%, height 48%)
    const cardX = Math.round(width * 0.06);
    const cardY = Math.round(height * 0.235);
    const cardW = Math.round(width * 0.88);
    const cardH = Math.round(height * 0.48);
    const cardR = Math.round(width * 0.024);

    // Card drop shadow
    ctx.save();
    ctx.shadowColor = 'rgba(0, 0, 0, 0.65)';
    ctx.shadowBlur = Math.round(height * 0.025);
    ctx.shadowOffsetY = Math.round(height * 0.012);
    ctx.fillStyle = '#0a0d14';
    ctx.beginPath();
    ctx.roundRect(cardX, cardY, cardW, cardH, cardR);
    ctx.fill();
    ctx.restore();

    // Draw media inside card with object-fit: cover and transition (strictly clipped inside card)
    if (hasMedia || outgoingMedia) {
      ctx.save();
      ctx.beginPath();
      ctx.roundRect(cardX, cardY, cardW, cardH, cardR);
      ctx.clip();
      drawMediaWithTransitionLayer(ctx, cardX, cardY, cardW, cardH, media, outgoingMedia, transitionProgress, transitionType, curTime, pacing);
      ctx.restore();
    } else {
      ctx.save();
      ctx.beginPath();
      ctx.roundRect(cardX, cardY, cardW, cardH, cardR);
      ctx.clip();
      const phGrad = ctx.createLinearGradient(cardX, cardY, cardX + cardW, cardY + cardH);
      phGrad.addColorStop(0, '#1e293b');
      phGrad.addColorStop(1, '#0f172a');
      ctx.fillStyle = phGrad;
      ctx.fillRect(cardX, cardY, cardW, cardH);
      ctx.fillStyle = accentColor;
      ctx.font = 'bold ' + Math.round(cardH * 0.14) + 'px "' + fontFamily + '", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('✦ MAKE VSO ✦', cardX + cardW / 2, cardY + cardH / 2);
      ctx.restore();
    }

    // Card border
    ctx.save();
    ctx.strokeStyle = accentColor;
    ctx.lineWidth = Math.max(2, Math.round(width * 0.0035));
    ctx.beginPath();
    ctx.roundRect(cardX, cardY, cardW, cardH, cardR);
    ctx.stroke();
    ctx.restore();
  }

  // 2. Row 1: Top HUD & Badges
  // Thin scene progress bar at very top
  const sceneProgress = (curTime % pacing) / pacing;
  ctx.fillStyle = accentColor;
  ctx.fillRect(0, 0, width * sceneProgress, Math.max(4, height * 0.005));

  if (style?.templateLayout === 'minimal-video-player' || style?.id === 'minimal-video-player') {
    // 3 Mac window dots + player.mp4 matching minimal-video-player live preview
    const dotR = Math.max(3, Math.round(width * 0.009));
    const dotY = Math.round(height * 0.035);
    const dotX0 = Math.round(width * 0.06);
    const dotGap = Math.round(dotR * 2.8);
    const dotColors = ['#ef4444', '#f59e0b', '#10b981'];
    ctx.save();
    dotColors.forEach((c, idx) => {
      ctx.beginPath();
      ctx.arc(dotX0 + idx * dotGap, dotY, dotR, 0, Math.PI * 2);
      ctx.fillStyle = c;
      ctx.fill();
    });
    ctx.font = 'bold ' + Math.round(height * 0.013) + 'px monospace';
    ctx.fillStyle = '#a1a1aa';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('player.mp4', dotX0 + 3 * dotGap + Math.round(dotR * 0.5), dotY);
    ctx.restore();
  } else if (style?.templateLayout === 'youtube-social-watch' || style?.id === 'youtube-social-watch') {
    // YouTube search pill at top matching youtube-social-watch live preview
    const barX = Math.round(width * 0.06);
    const barY = Math.round(height * 0.024);
    const barW = Math.round(width * 0.88);
    const barH = Math.round(height * 0.032);
    ctx.save();
    ctx.fillStyle = 'rgba(255, 255, 255, 0.12)';
    ctx.beginPath();
    ctx.roundRect(barX, barY, barW, barH, Math.round(barH / 2));
    ctx.fill();
    ctx.font = '900 ' + Math.round(barH * 0.52) + 'px sans-serif';
    ctx.fillStyle = '#ef4444';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('▶', barX + Math.round(barW * 0.03), barY + barH / 2);
    ctx.font = '600 ' + Math.round(barH * 0.45) + 'px "' + fontFamily + '", sans-serif';
    ctx.fillStyle = '#e2e8f0';
    ctx.fillText('Search YouTube...', barX + Math.round(barW * 0.08), barY + barH / 2);
    ctx.restore();

    // YouTube 1.2M views & subscribe button below card (y ~ 72.5%)
    const statY = Math.round(height * 0.725);
    const statX = Math.round(width * 0.06);
    const statW = Math.round(width * 0.88);
    ctx.save();
    ctx.font = '600 ' + Math.round(height * 0.014) + 'px "' + fontFamily + '", sans-serif';
    ctx.fillStyle = '#cbd5e1';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('1.2M views • 2h ago', statX, statY);

    const subBtnW = Math.round(width * 0.22);
    const subBtnH = Math.round(height * 0.026);
    const subBtnX = statX + statW - subBtnW;
    ctx.fillStyle = '#ef4444';
    ctx.beginPath();
    ctx.roundRect(subBtnX, statY - subBtnH / 2, subBtnW, subBtnH, 4);
    ctx.fill();
    ctx.font = '900 ' + Math.round(subBtnH * 0.52) + 'px sans-serif';
    ctx.fillStyle = '#ffffff';
    ctx.textAlign = 'center';
    ctx.fillText('SUBSCRIBE', subBtnX + subBtnW / 2, statY);
    ctx.restore();
  } else {
    // Top-Right: Scene Badge (e.g. SCENE 01 / 04)
    const badgeText = 'SCENE ' + String(sceneIdx + 1).padStart(2, '0') + ' / ' + String(sceneCount).padStart(2, '0');
    const badgeFontSize = Math.round(height * 0.015);
    ctx.font = 'bold ' + badgeFontSize + 'px "' + fontFamily + '", sans-serif';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    const bTextW = ctx.measureText(badgeText).width;
    const bPadX = Math.round(width * 0.022);
    const bW = bTextW + bPadX * 2;
    const bH = Math.round(height * 0.028);
    const bX = width - Math.round(width * 0.04);
    const bY = Math.round(height * 0.024);

    ctx.save();
    ctx.fillStyle = 'rgba(15, 23, 42, 0.85)';
    ctx.beginPath();
    ctx.roundRect(bX - bW, bY, bW, bH, Math.round(bH / 2));
    ctx.fill();
    ctx.strokeStyle = accentColor;
    ctx.lineWidth = 1.2;
    ctx.stroke();
    ctx.fillStyle = '#ffffff';
    ctx.fillText(badgeText, bX - bPadX, bY + bH / 2);
    ctx.restore();
  }

  if (!skipStudioText) {
    // 3. Row 2: Headline Pill Badge (Top Position: y ~ 7.2% from top)
    ctx.save();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    const cleanHeadline = (activeCaption || 'สรุปประเด็นสำคัญ')
      .replace(/\{#[0-9a-fA-F]{3,6}:([^}]+)\}/g, '$1')
      .replace(/[\r\n]+/g, ' ')
      .trim();

    let headFontSize = Math.round(height * 0.034);
    ctx.font = '900 ' + headFontSize + 'px "' + fontFamily + '", sans-serif';
    let headW = ctx.measureText(cleanHeadline).width;
    const maxHeadW = width * 0.84;
    if (headW > maxHeadW) {
      headFontSize = Math.max(Math.round(height * 0.024), Math.round(headFontSize * (maxHeadW / headW)));
      ctx.font = '900 ' + headFontSize + 'px "' + fontFamily + '", sans-serif';
      headW = ctx.measureText(cleanHeadline).width;
    }

    const hPadX = Math.round(width * 0.035);
    const hPadY = Math.round(height * 0.012);
    const pillW = headW + hPadX * 2;
    const pillH = headFontSize + hPadY * 2;
    const pillX = (width - pillW) / 2;
    const pillY = Math.round(height * 0.072);

    // Pill Drop Shadow
    ctx.shadowColor = 'rgba(0, 0, 0, 0.7)';
    ctx.shadowBlur = Math.round(height * 0.018);
    ctx.shadowOffsetY = Math.round(height * 0.006);

    // Pill Background
    ctx.fillStyle = 'rgba(15, 23, 42, 0.90)';
    ctx.beginPath();
    ctx.roundRect(pillX, pillY, pillW, pillH, Math.round(pillH * 0.28));
    ctx.fill();

    // Reset shadow for border & text
    ctx.shadowColor = 'transparent';
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.28)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Pill Text
    ctx.fillStyle = '#ffffff';
    ctx.fillText(cleanHeadline, width / 2, pillY + pillH / 2);
    ctx.restore();

    // 4. Row 4: Two-Line Subtitles (Bottom Position: y ~ 80.5% from top, matching Page 5)
    ctx.save();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    let curScene = null;
    if (Array.isArray(scenesList) && scenesList.length > 0) {
      if (typeof curTime === 'number') {
        curScene = scenesList.find(s => curTime >= (s.start ?? 0) && curTime < (s.end ?? 999999));
      }
      if (!curScene && typeof sceneIdx === 'number' && scenesList[sceneIdx]) {
        curScene = scenesList[sceneIdx];
      }
      if (!curScene) {
        curScene = scenesList[scenesList.length - 1];
      }
    } else if (state.script?.scenes?.[sceneIdx]) {
      curScene = state.script.scenes[sceneIdx];
    }

    const activeNarration = (curScene?.full_narration ||
      curScene?.narration ||
      activeSubtitle || '');
    let subTop = (curScene?.line_top || '').replace(/[\r\n]+/g, ' ').trim();
    let subBottom = (curScene?.line_bottom || '').replace(/[\r\n]+/g, ' ').trim();
    if ((!subTop || !subBottom) && activeNarration) {
      const splitSub = splitSubtitleIntoTwoLines(activeNarration);
      subTop = subTop || splitSub.top || '';
      subBottom = subBottom || splitSub.bottom || '';
    }
    subTop = subTop.replace(/\{#[0-9a-fA-F]{3,6}:([^}]+)\}/g, '$1').trim();
    subBottom = subBottom.replace(/\{#[0-9a-fA-F]{3,6}:([^}]+)\}/g, '$1').trim();

    if (subTop || subBottom) {
      const isVertical = (height / width) >= 1.2;
      let topFontSize = isVertical ? Math.round(height * 0.026) : Math.round(height * 0.038);
      let botFontSize = isVertical ? Math.round(height * 0.033) : Math.round(height * 0.046);
      const maxSubW = width * 0.88;

      // Measure and auto-fit top line
      if (subTop) {
        ctx.font = 'bold ' + topFontSize + 'px "' + fontFamily + '", sans-serif';
        let topW = ctx.measureText(subTop).width;
        if (topW > maxSubW) {
          topFontSize = Math.max(Math.round(height * 0.016), Math.round(topFontSize * (maxSubW / topW)));
          ctx.font = 'bold ' + topFontSize + 'px "' + fontFamily + '", sans-serif';
        }
      }

      // Measure and auto-fit bottom line
      if (subBottom) {
        ctx.font = '900 ' + botFontSize + 'px "' + fontFamily + '", sans-serif';
        let botW = ctx.measureText(subBottom).width;
        if (botW > maxSubW) {
          botFontSize = Math.max(Math.round(height * 0.018), Math.round(botFontSize * (maxSubW / botW)));
          ctx.font = '900 ' + botFontSize + 'px "' + fontFamily + '", sans-serif';
        }
      }

      const lineGap = Math.round(Math.max(topFontSize, botFontSize) * 1.35);
      // Lock subtitle bottom edge to 11.5% from bottom (matching preview subtitleBottom = 11.5% exactly)
      const bottomEdgeY = Math.round(height * 0.885);
      const botY = subBottom ? Math.round(bottomEdgeY - (botFontSize * 0.5)) : bottomEdgeY;
      const topY = subTop ? (subBottom ? Math.round(botY - lineGap) : botY) : botY;

      // Line 1 (Top): Crisp White with Modern Drop Shadow & Subtle Outline
      if (subTop) {
        ctx.save();
        ctx.font = 'bold ' + topFontSize + 'px "' + fontFamily + '", sans-serif';
        ctx.shadowColor = 'rgba(0, 0, 0, 0.95)';
        ctx.shadowBlur = Math.round(topFontSize * 0.22);
        ctx.shadowOffsetY = Math.round(topFontSize * 0.08);
        ctx.lineJoin = 'round';
        ctx.miterLimit = 2;
        ctx.strokeStyle = 'rgba(0, 0, 0, 0.85)';
        ctx.lineWidth = Math.max(1.5, Math.round(topFontSize * 0.04));
        ctx.strokeText(subTop, width / 2, topY);
        ctx.fillStyle = '#ffffff';
        ctx.fillText(subTop, width / 2, topY);
        ctx.restore();
      }

      // Line 2 (Bottom): Highlight Accent Yellow with Modern Drop Shadow & Subtle Outline
      if (subBottom) {
        ctx.save();
        ctx.font = '900 ' + botFontSize + 'px "' + fontFamily + '", sans-serif';
        ctx.shadowColor = 'rgba(0, 0, 0, 0.95)';
        ctx.shadowBlur = Math.round(botFontSize * 0.25);
        ctx.shadowOffsetY = Math.round(botFontSize * 0.09);
        ctx.lineJoin = 'round';
        ctx.miterLimit = 2;
        ctx.strokeStyle = 'rgba(0, 0, 0, 0.85)';
        ctx.lineWidth = Math.max(1.8, Math.round(botFontSize * 0.045));
        ctx.strokeText(subBottom, width / 2, botY);
        ctx.fillStyle = accentColor || '#fde047';
        ctx.fillText(subBottom, width / 2, botY);
        ctx.restore();
      }
    }

    ctx.restore();
  }
}

let isRenderingVideo = false;
let cancelRenderRequested = false;
let renderAbortController = null;

async function renderAndExportMp4() {
  if (isRenderingVideo) return;
  const btn = $('#btn-render-mp4');
  const btnTop = $('#btn-quick-render-top');
  const progressBox = $('#render-progress-box');
  const statusText = $('#render-status-text');
  const percentText = $('#render-percent-text');
  const fillBar = $('#render-progress-fill');
  const cancelBtn = $('#btn-cancel-single-render');
  let renderTaskId = null;

  isRenderingVideo = true;
  cancelRenderRequested = false;
  renderAbortController = null;
  if (cancelBtn) {
    cancelBtn.classList.remove('hidden');
    cancelBtn.disabled = false;
    cancelBtn.textContent = 'ยกเลิก';
    cancelBtn.onclick = () => {
      if (!isRenderingVideo || cancelRenderRequested) return;
      cancelRenderRequested = true;
      cancelBtn.disabled = true;
      cancelBtn.textContent = 'กำลังยกเลิก…';
      if (renderTaskId) fetch('/api/video/cancel-convert', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task_id: renderTaskId })
      }).catch(() => {});
      if (renderAbortController) renderAbortController.abort();
    };
  }
  if (btn) { btn.disabled = true; btn.innerHTML = '⏳ กำลังเรนเดอร์วิดีโอ...'; }
  if (btnTop) { btnTop.disabled = true; btnTop.innerHTML = '⏳ กำลังเรนเดอร์...'; }
  if (progressBox) progressBox.classList.remove('hidden');

  function updateProgress(pct, status) {
    if (fillBar) fillBar.style.width = Math.min(100, Math.max(0, pct)) + '%';
    if (percentText) percentText.textContent = Math.min(100, Math.max(0, Math.round(pct))) + '%';
    if (statusText) statusText.textContent = status;
  }

  updateProgress(2, 'กำลังเตรียมองค์ประกอบและสัดส่วนวิดีโอ...');

  try {
    const quality = $('#vdo-render-quality')?.value || '1080p';
    const aspect = state.template.aspect || '9:16';
    const dims = getExportDimensions(quality, aspect);
    const width = dims.width;
    const height = dims.height;
    const fps = Number($('#vdo-render-fps')?.value) === 60 ? 60 : 30;

    const style = refTemplateStyles.find(x => x.id === state.template.refPreset) || refTemplateStyles[0];
    const font = state.template.font || 'Kanit';
    const pacing = state.template.pacingMode === 'custom' ? (Number(state.template.pacingSeconds) || 4.5) : 4.5;

    let captions = (style.defaultCaptions && style.defaultCaptions.length) ? style.defaultCaptions : ['หัวข้อพาดหัวคลิป'];
    let subtitles = (style.defaultSubtitles && style.defaultSubtitles.length) ? style.defaultSubtitles : ['ซับไตเติลเนื้อหาบรรยายคลิป'];

    const scenesList = (state.script?.scenes && state.script.scenes.length > 0)
      ? state.script.scenes
      : (state.template?.twoLineSubtitles?.length ? state.template.twoLineSubtitles : []);

    if (state.template.currentDraft) {
      const d = state.template.currentDraft;
      if (d.scenes && d.scenes.length) {
        captions = d.scenes.map((s, i) => s.title || d.title || ('ฉากที่ ' + (i + 1)));
        subtitles = d.scenes.map(s => s.narration || s.text || '');
      } else if (d.title || d.body) {
        const lines = (d.body || '').split(/\n\n+/).filter(l => l.trim().length > 3);
        captions = lines.map((_, i) => (d.title || 'เนื้อหาคลิป') + ' (ตอนที่ ' + (i + 1) + ')');
        subtitles = lines;
      }
    }

    const mediaList = state.template.previewPlaylist?.length ? state.template.previewPlaylist : (state.media?.length ? state.media : []);
    const sceneCount = Math.max(scenesList.length, captions.length, subtitles.length, mediaList.length, 3);

    // 1. Determine Target Duration accurately
    let targetDuration = 20;
    const durSelect = $('#vdo-story-duration');
    if (durSelect) {
      if (durSelect.value === 'custom') {
        const customIn = Number($('#vdo-custom-duration-input')?.value) || 30;
        const unit = $('#vdo-custom-duration-unit')?.value || 'sec';
        targetDuration = unit === 'min' ? customIn * 60 : customIn;
      } else {
        targetDuration = Number(durSelect.value) || 20;
      }
    } else if (state.template?.storyDuration) {
      targetDuration = Number(state.template.storyDuration) || 20;
    }

    // 2. Preload Media Assets (Both Images & Videos)
    updateProgress(8, 'กำลังโหลดรูปภาพและวิดีโอสำหรับเรนเดอร์...');
    const loadedMedia = new Map();
    for (const m of mediaList) {
      if (cancelRenderRequested) throw new Error('__RENDER_CANCELLED__');
      const src = m.src || m.previewUrl || m.url;
      if (src && !loadedMedia.has(src)) {
        const isVideo = m.type === 'video' || (m.videos && !m.type) || /\.(mp4|webm|mov|mkv)(\?.*)?$/i.test(src);
        if (isVideo) {
          try {
            const vid = document.createElement('video');
            vid.crossOrigin = 'anonymous';
            vid.src = getSafeMediaUrl(src);
            vid.muted = true;
            vid.defaultMuted = true;
            vid.volume = 0;
            vid.playsInline = true;
            vid.preload = 'auto';
            await new Promise(res => {
              vid.onloadeddata = res;
              vid.onerror = res;
              setTimeout(res, 3500);
            });
            loadedMedia.set(src, vid);
          } catch (_) {}
        } else {
          try {
            const img = new Image();
            img.crossOrigin = 'anonymous';
            img.src = getSafeMediaUrl(src);
            await new Promise(res => {
              img.onload = res;
              img.onerror = res;
              setTimeout(res, 3000);
            });
            if (img.naturalWidth) {
              const isChroma = Boolean(m.chromaKey || isGreenScreenDetected(m));
              if (isChroma) {
                const cutout = processImageWithChromaKey(img);
                loadedMedia.set(src, cutout);
              } else {
                loadedMedia.set(src, img);
              }
            }
          } catch (_) {}
        }
      }
    }

    // 3. Audio Track Setup & Decoding
    updateProgress(14, 'กำลังประมวลผลระบบเสียงพากย์...');
    let audioBuffer = null;
    let audioDuration = 0;
    if (currentTtsAudio && currentTtsAudio.src) {
      if (cancelRenderRequested) throw new Error('__RENDER_CANCELLED__');
      try {
        const audioRes = await fetch(currentTtsAudio.src);
        const arrayBuf = await audioRes.arrayBuffer();
        const tempActx = new (window.AudioContext || window.webkitAudioContext)();
        audioBuffer = await tempActx.decodeAudioData(arrayBuf);
        audioDuration = audioBuffer.duration;
        tempActx.close();
      } catch (e) {
        console.warn('Audio decode notice:', e);
      }
    }

    // If audio is longer than selected duration, extend target duration so voice isn't cut off
    if (audioDuration > 0.5) {
      targetDuration = audioDuration;
    }

    // 4. Setup Offscreen Canvas & CaptureStream (AIPostFB Standard)
    const offCanvas = document.createElement('canvas');
    offCanvas.width = width;
    offCanvas.height = height;
    const ctx = offCanvas.getContext('2d', { alpha: false });
    const canvasStream = offCanvas.captureStream(fps);
    const videoTrack = (canvasStream && canvasStream.getVideoTracks) ? canvasStream.getVideoTracks()[0] : null;

    let audioCtx = null;
    let audioSource = null;
    let dest = null;

    if (audioBuffer) {
      try {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)({
          sampleRate: audioBuffer.sampleRate || 48000
        });
        if (audioCtx.state === 'suspended') {
          await audioCtx.resume();
        }
        dest = audioCtx.createMediaStreamDestination();
        audioSource = audioCtx.createBufferSource();
        audioSource.buffer = audioBuffer;
        audioSource.connect(dest);
      } catch (e) {
        console.warn('Audio stream mix notice:', e);
      }
    }

    const audioTracks = (dest && dest.stream) ? dest.stream.getAudioTracks() : [];
    const combinedStream = new MediaStream([
      ...canvasStream.getVideoTracks(),
      ...audioTracks
    ]);

    // 5. MediaRecorder Setup
    const mimeCandidates = [
      'video/webm;codecs=vp9,opus',
      'video/webm;codecs=vp8,opus',
      'video/webm',
      'video/mp4;codecs=avc1,mp4a.40.2',
      'video/mp4'
    ];
    let chosenMime = 'video/webm';
    for (const m of mimeCandidates) {
      if (typeof MediaRecorder !== 'undefined' && MediaRecorder.isTypeSupported(m)) {
        chosenMime = m;
        break;
      }
    }

    let bitrate = 6_000_000; // 6 Mbps default for 1080p Full HD
    if (quality === '720p') bitrate = 3_500_000;
    else if (quality === '2k') bitrate = 12_000_000;
    else if (quality === '4k') bitrate = 24_000_000;
    if (fps === 60) bitrate = Math.round(bitrate * 1.5);

    const recorder = new MediaRecorder(combinedStream, {
      mimeType: chosenMime,
      videoBitsPerSecond: bitrate,
      audioBitsPerSecond: 192_000
    });

    const chunks = [];
    recorder.ondataavailable = e => {
      if (e.data && e.data.size > 0) chunks.push(e.data);
    };

    const stopPromise = new Promise((resolve, reject) => {
      recorder.onstop = () => {
        if (audioCtx) audioCtx.close().catch(() => {});
        resolve(new Blob(chunks, { type: chosenMime }));
      };
      recorder.onerror = reject;
    });

    // 6. Real-Time RAF Recording Loop (AIPostFB Reference Standard)
    // Synchronize recorder and Web Audio at exact T=0
    recorder.start(100);
    if (audioSource) audioSource.start(0);
    const startTime = performance.now();

    const poolTrans = transitionPresets.filter(t => !['random-dynamic', 'auto'].includes(t.id)).map(t => t.id);
    const transitionDuration = 0.5;
    let activeMediaIndex = -1;
    let activeTransitionStart = -999;
    let activeSlideTransition = poolTrans[Math.floor(Math.random() * poolTrans.length)];
    let prevMediaEl = null;

    function renderAtTime(t) {
      const sIdx = (scenesList.length > 0)
        ? getSceneIndexAtTime(t, scenesList, targetDuration)
        : Math.floor(t / pacing) % sceneCount;

      const activeCaption = state.script?.short_headline || state.template?.short_headline || extractCleanShortHeadline(captions[sIdx % captions.length] || '');
      const activeSubtitle = subtitles[sIdx % subtitles.length] || '';
      const mediaIndex = mediaList.length ? (sIdx % mediaList.length) : -1;
      const activeMedia = mediaIndex >= 0 ? mediaList[mediaIndex] : null;
      const mediaEl = activeMedia ? loadedMedia.get(activeMedia.src || activeMedia.previewUrl || activeMedia.url) : null;

      if (mediaIndex !== activeMediaIndex) {
        if (activeMediaIndex >= 0) {
          const lastMedia = mediaList[activeMediaIndex];
          prevMediaEl = lastMedia ? loadedMedia.get(lastMedia.src || lastMedia.previewUrl || lastMedia.url) : null;
          activeTransitionStart = t;
          if (state.template.transitionMode === 'random-dynamic' || !state.template.transitionMode) {
            activeSlideTransition = poolTrans[Math.floor(Math.random() * poolTrans.length)];
          } else if (state.template.transitionMode === 'auto') {
            activeSlideTransition = style.defaultTransition || style.transition || 'cross-zoom';
          } else {
            activeSlideTransition = state.template.transitionMode;
          }
        }
        activeMediaIndex = mediaIndex;
      }

      const elapsedTrans = t - activeTransitionStart;
      const transProgress = (prevMediaEl && elapsedTrans < transitionDuration)
        ? Math.max(0, Math.min(1, elapsedTrans / transitionDuration))
        : 1.0;

      if (transProgress >= 1.0) {
        prevMediaEl = null;
      }

      // Synchronize video element playback with elapsed timeline
      if (mediaEl instanceof HTMLVideoElement) {
        if (mediaEl.readyState >= 2) {
          const targetT = t % (mediaEl.duration || 1);
          if (!mediaEl.seeking && Math.abs(mediaEl.currentTime - targetT) > 0.5) {
            try { mediaEl.currentTime = targetT; } catch (_) {}
          }
          if (mediaEl.paused && mediaEl.readyState >= 2) {
            mediaEl.play().catch(() => {});
          }
        }
      }

      drawFrameToCanvas(ctx, {
        width, height, curTime: t, totalDuration: targetDuration, pacing,
        sceneIdx: sIdx, sceneCount, style, font,
        activeCaption, activeSubtitle,
        mediaImg: mediaEl,
        outgoingMedia: (transProgress < 1.0 ? prevMediaEl : null),
        transitionProgress: transProgress,
        transitionType: activeSlideTransition,
        isChroma: Boolean(activeMedia && (activeMedia.chromaKey || isGreenScreenDetected(activeMedia))),
        useFrame: state.template.useFrame !== false,
        scenesList
      });
    }

    await new Promise(resolve => {
      let isDone = false;
      let animId = null;
      let timerId = null;
      let lastRenderTime = -1;
      let lastRafTime = performance.now();
      const minFrameDelta = 0.85 / fps;

      function recordTick(isRaf = true) {
        if (isDone) return;
        if (cancelRenderRequested) {
          isDone = true;
          if (animId) cancelAnimationFrame(animId);
          if (timerId) clearInterval(timerId);
          resolve();
          return;
        }
        if (isRaf) lastRafTime = performance.now();
        const now = performance.now();
        const elapsed = (now - startTime) / 1000;

        if (elapsed >= targetDuration) {
          isDone = true;
          if (animId) cancelAnimationFrame(animId);
          if (timerId) clearInterval(timerId);

          // Draw final frame at exact target duration
          renderAtTime(targetDuration);
          if (videoTrack && typeof videoTrack.requestFrame === 'function') {
            try { videoTrack.requestFrame(); } catch (_) {}
          }
          setTimeout(resolve, 350);
          return;
        }

        if (elapsed - lastRenderTime < minFrameDelta) {
          animId = requestAnimationFrame(recordTick);
          return;
        }
        lastRenderTime = elapsed;

        renderAtTime(elapsed);
        if (videoTrack && typeof videoTrack.requestFrame === 'function') {
          try { videoTrack.requestFrame(); } catch (_) {}
        }

        const pct = Math.min(100, Math.round((elapsed / targetDuration) * 100));
        updateProgress(18 + Math.round(pct * 0.58), 'กำลังบันทึกภาพวิดีโอ... (' + elapsed.toFixed(1) + 's / ' + targetDuration.toFixed(1) + 's) • ' + quality);

        animId = requestAnimationFrame(recordTick);
      }

      // Backup timer in case the browser tab is unfocused or throttled
      timerId = setInterval(() => {
        if (!isDone && performance.now() - lastRafTime > 80) {
          recordTick(false);
        }
      }, Math.max(25, Math.floor(1000 / fps)));

      animId = requestAnimationFrame(recordTick);
    });

    if (cancelRenderRequested) {
      loadedMedia.forEach(el => { if (el instanceof HTMLVideoElement) { try { el.pause(); } catch (_) {} } });
      if (recorder.state !== 'inactive') recorder.stop();
      await stopPromise;
      toast('ยกเลิกการเรนเดอร์แล้ว');
      return;
    }

    // Pause all loaded videos
    loadedMedia.forEach(el => {
      if (el instanceof HTMLVideoElement && !el.paused) {
        try { el.pause(); } catch (_) {}
      }
    });

    // 7. Stop Recording & Convert to MP4
    recorder.stop();
    updateProgress(78, 'บันทึกภาพเสร็จแล้ว กำลังแปลงเป็นไฟล์ MP4 คุณภาพสูง...');
    const webmBlob = await stopPromise;

    const reader = new FileReader();
    const dataUrl = await new Promise(resolve => {
      reader.onloadend = () => resolve(reader.result);
      reader.readAsDataURL(webmBlob);
    });

    updateProgress(84, 'กำลังแปลงไฟล์ด้วย FFmpeg (H.264 / AAC 192k · ' + fps + ' FPS)...');
    renderAbortController = new AbortController();
    renderTaskId = (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : ('render-' + Date.now() + '-' + Math.random().toString(36).slice(2));
    const convertRes = await fetch('/api/video/convert-mp4', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ video_data_url: dataUrl, fps, task_id: renderTaskId }),
      signal: renderAbortController.signal
    });
    renderAbortController = null;
    renderTaskId = null;

    if (!convertRes.ok) {
      const err = await convertRes.json().catch(() => ({}));
      throw new Error(err.error || ('MP4 Conversion error (' + convertRes.status + ')'));
    }

    updateProgress(96, 'แปลงไฟล์ MP4 สำเร็จ! กำลังเตรียมดาวน์โหลด...');
    const mp4Blob = await convertRes.blob();
    const downloadUrl = URL.createObjectURL(mp4Blob);
    const filename = 'MakeVSO_' + style.id + '_' + quality + '_' + Date.now() + '.mp4';
    const a = document.createElement('a');
    a.href = downloadUrl;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);

    updateProgress(100, '✨ เรนเดอร์เสร็จสมบูรณ์! ดาวน์โหลดไฟล์ ' + filename);
    toast('เรนเดอร์วิดีโอ MP4 (' + quality + ' · ' + fps + ' FPS) ความยาว ' + targetDuration + 's สำเร็จเรียบร้อย!');

  } catch (err) {
    if (cancelRenderRequested || err?.name === 'AbortError' || err?.message === '__RENDER_CANCELLED__') {
      toast('ยกเลิกการเรนเดอร์แล้ว');
      return;
    }
    console.error('Export video error:', err);
    updateProgress(0, 'เกิดข้อผิดพลาดในการเรนเดอร์: ' + (err.message || err));
    toast('เรนเดอร์วิดีโอล้มเหลว: ' + (err.message || err));
  } finally {
    isRenderingVideo = false;
    renderAbortController = null;
    renderTaskId = null;
    cancelRenderRequested = false;
    if (cancelBtn) { cancelBtn.classList.add('hidden'); cancelBtn.disabled = false; cancelBtn.onclick = null; }
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = '🎬 เรนเดอร์ & ดาวน์โหลด MP4';
    }
    if (btnTop) {
      btnTop.disabled = false;
      btnTop.innerHTML = '🎬 เรนเดอร์วิดีโอ MP4 <span>↓</span>';
    }
  }
}















// Render Button Listeners







if ($('#btn-render-mp4')) $('#btn-render-mp4').onclick = renderAndExportMp4;







if ($('#btn-quick-render-top')) $('#btn-quick-render-top').onclick = renderAndExportMp4;







if ($('#preset-search')) $('#preset-search').oninput = renderPresetLibrary;















// Pixabay Search on Page 3







function getPixabayTerms() {
  const value = $('#template-hashtags')?.value?.trim() || '';
  const tags = value.match(/#[^\s,;]+/g);
  const items = tags?.length ? tags.map(x => x.replace(/^#+/, '')) : value.split(/[,;\s]+/);
  const terms = [];
  for (const it of items) {
    for (const w of splitCamelCaseTag(it)) {
      const clean = w.trim().replace(/[^a-zA-Z0-9]/g, '');
      if (clean && clean.length >= 2 && !terms.some(t => t.toLowerCase() === clean.toLowerCase())) {
        terms.push(clean);
      }
    }
  }
  return terms.slice(0, 8);
}















function savePixabaySearch() {







  state.template.pixabaySearch = {







    hashtags: $('#template-hashtags')?.value || '',







    imageCount: Math.max(0, Math.min(30, +($('#template-image-count')?.value || 0))),







    videoCount: Math.max(0, Math.min(30, +($('#template-video-count')?.value || 0)))







  };







  queueTemplateSave();







}















['template-hashtags', 'template-image-count', 'template-video-count'].forEach(id => {







  const el = $('#' + id);







  if (el) el.addEventListener('input', savePixabaySearch);







});















const chromaAutoToggle = $('#chroma-auto-detect');







if (chromaAutoToggle) {







  chromaAutoToggle.onchange = () => {







    const isAuto = chromaAutoToggle.checked;







    if (Array.isArray(templatePixResults)) {







      templatePixResults.forEach(item => {







        if (isAuto) item.chromaKey = isGreenScreenDetected(item);







      });







    }







    const list = state.template.previewPlaylist || [];







    list.forEach(m => {







      if (isAuto) m.chromaKey = isGreenScreenDetected(m);







    });







    refreshPlaylistUi();







    renderLiveCanvas(false);







    toast(isAuto ? 'เปิดตรวจจับและตัดฉากเขียวอัตโนมัติแล้ว' : 'ปิดการตรวจจับอัตโนมัติ (สามารถเปิด/ปิดแยกรายคลิปได้)');







  };







}















if ($('#template-pix-fetch')) {







  $('#template-pix-fetch').onclick = async () => {







    const terms = getPixabayTerms();







    const images = Math.max(0, Math.min(30, +($('#template-image-count')?.value || 0)));







    const videos = Math.max(0, Math.min(30, +($('#template-video-count')?.value || 0)));







    if (!terms.length) return toast('ใส่ hashtag อย่างน้อย 1 คำ เช่น #nature #travel');







    if (!images && !videos) return toast('กำหนดจำนวนรูปหรือวิดีโออย่างน้อย 1 รายการ');







    savePixabaySearch();















    const btn = $('#template-pix-fetch'), root = $('#template-media-results'), hint = $('#template-pix-hint');







    btn.disabled = true;







    btn.innerHTML = 'กำลังดึงสื่อ…';







    if (root) root.innerHTML = '';







    const gathered = [];















    try {







      for (const [kind, target] of [['image', images], ['video', videos]]) {







        for (const term of terms) {







          if (gathered.filter(x => x.type === kind).length >= target) break;







          const remaining = target - gathered.filter(x => x.type === kind).length;







          const result = await post('/api/media', { source: 'pixabay', mediaType: kind, query: term, count: remaining });







          for (const item of result.items.slice(0, remaining)) {







            if (!gathered.some(x => x.link === item.link)) gathered.push({ ...item, searchTerm: term });







          }







        }







      }







      for (const item of gathered) {







        item.chromaKey = isGreenScreenDetected(item);







      }







      templatePixResults = gathered;







      const imageResults = gathered.filter(x => x.type === 'image'), videoResults = gathered.filter(x => x.type === 'video');







      if (hint) hint.textContent = `ตัวอย่างจาก Pixabay · รูป ${imageResults.length}/${images} · วิดีโอ ${videoResults.length}/${videos}`;















      if (root) {







        root.innerHTML = gathered.map(item => `







          <article class="template-media-card">







            ${item.type === 'video' ?







              `<video controls preload="none" poster="${escapeHtml(item.image)}"><source src="${escapeHtml(item.preview)}" type="video/mp4"></video>` :







              `<img loading="lazy" src="${escapeHtml(item.image)}" alt="Pixabay ${escapeHtml(item.title)}">`







            }







            <div>







              <b>${item.type === 'video' ? 'วิดีโอ' : 'รูปภาพ'} · #${escapeHtml(item.searchTerm)}</b>







              <a href="${escapeHtml(item.link)}" target="_blank" rel="noopener">Pixabay ↗</a>







              <div class="template-card-actions" style="display:flex;align-items:center;justify-content:space-between;gap:5px;margin-top:6px;width:100%;">







                <button type="button" class="chroma-toggle-select ${item.chromaKey ? '' : 'off'}" data-link="${escapeHtml(item.link)}" title="คลิกเพื่อเปิด/ปิดตัดฉากเขียว">







                  ${item.chromaKey ? '🟢 ตัดฉากเขียว' : '⚪ ฉากเขียว'}







                </button>







                <button type="button" class="template-preview-select" data-link="${escapeHtml(item.link)}">แสดงบนจอ</button>







              </div>







            </div>







          </article>







        `).join('');















        root.querySelectorAll('.template-preview-select').forEach(button => {







          button.onclick = () => togglePreviewMedia(gathered.find(x => x.link === button.dataset.link));







        });















        root.querySelectorAll('.chroma-toggle-select').forEach(button => {







          button.onclick = (e) => {







            e.stopPropagation();







            const link = button.dataset.link;







            const item = gathered.find(x => x.link === link);







            if (!item) return;







            item.chromaKey = !item.chromaKey;







            button.classList.toggle('off', !item.chromaKey);







            button.textContent = item.chromaKey ? '🟢 ตัดฉากเขียว' : '⚪ ฉากเขียว';







            const playlist = state.template.previewPlaylist || [];







            const inList = playlist.find(x => x.sourceUrl === link);







            if (inList) inList.chromaKey = item.chromaKey;







            renderLiveCanvas(false);







            toast(item.chromaKey ? 'เปิดตัดฉากเขียว (Chroma Key)' : 'ปิดการตัดฉากเขียว');







          };







        });







      }















      if (gathered.length) {







        const allMedia = gathered.map(previewMediaFromPixabay);







        setPreviewPlaylist(allMedia, 0);







        state.template.previewTime = 0;







        state.template.previewPlaying = Boolean(currentTtsAudio && currentTtsAudio.src);
        updatePreviewReadiness();







        refreshPlaylistUi();







        renderLiveCanvas(true);







        toast(`ดึงสื่อ ${allMedia.length} รายการเข้าสไลด์โชว์ทั้งหมดแล้ว`);







      } else {







        if (hint) hint.textContent = 'ไม่พบสื่อ ลอง hashtag อื่น';







      }







    } catch (e) {







      if (hint) hint.textContent = 'ดึงสื่อไม่สำเร็จ';







      toast(e.message);







    } finally {







      btn.disabled = false;







      btn.innerHTML = 'ดึงภาพ/วิดีโอจาก Pixabay <span>↓</span>';







    }







  };







}















// Settings







async function loadSettings() {







  try {







    const res = await fetch('/api/settings');







    const data = await res.json();







    if ($('#key-gemini') && data.GEMINI_API_KEY) $('#key-gemini').placeholder = '●●●●●●●● (ตั้งค่าแล้ว)';
    if ($('#key-openrouter') && data.OPENROUTER_API_KEY) $('#key-openrouter').placeholder = '●●●●●●●● (ตั้งค่าแล้ว)';
    if ($('#key-pixabay') && data.PIXABAY_API_KEY) $('#key-pixabay').placeholder = '●●●●●●●● (ตั้งค่าแล้ว)';
    if ($('#openrouter-model') && data.OPENROUTER_MODEL) {
      const sel = $('#openrouter-model');
      if (![...sel.options].some(o => o.value === data.OPENROUTER_MODEL)) {
        const opt = document.createElement('option');
        opt.value = data.OPENROUTER_MODEL;
        opt.textContent = data.OPENROUTER_MODEL;
        sel.appendChild(opt);
      }
      sel.value = data.OPENROUTER_MODEL;
    }
    if ($('#ai-provider') && data.AI_PROVIDER) $('#ai-provider').value = data.AI_PROVIDER;
  } catch (e) {}
}

if ($('#btn-refresh-openrouter')) {
  $('#btn-refresh-openrouter').onclick = async () => {
    const btn = $('#btn-refresh-openrouter');
    const sel = $('#openrouter-model');
    const countEl = $('#openrouter-model-count');
    const prev = sel?.value || 'openrouter/free';
    btn.disabled = true;
    btn.textContent = '⏳ กำลังดึงข้อมูล...';
    try {
      const r = await fetch('/api/openrouter/free-models?refresh=1');
      const j = await r.json();
      const models = j.models || [];
      if (sel && models.length) {
        sel.innerHTML = '';
        models.forEach(m => {
          const opt = document.createElement('option');
          opt.value = m.id;
          opt.textContent = `${m.name}${m.context_length ? ` (${Math.round(m.context_length/1000)}k)` : ''}`;
          sel.appendChild(opt);
        });
        if ([...sel.options].some(o => o.value === prev)) sel.value = prev;
      }
      if (countEl) countEl.textContent = `พบโมเดลฟรีทั้งหมด ${models.length} ตัวจาก OpenRouter`;
      toast(`อัปเดตโมเดลฟรี OpenRouter แล้ว ${models.length} ตัว`);
    } catch (e) {
      toast('ดึงรายชื่อโมเดลฟรีไม่สำเร็จ', true);
    } finally {
      btn.disabled = false;
      btn.textContent = '🔄 ดึงโมเดลฟรีล่าสุด';
    }
  };
}















if ($('#save-settings')) {







  $('#save-settings').onclick = async () => {







    const gemini = $('#key-gemini')?.value?.trim();
    const openrouter = $('#key-openrouter')?.value?.trim();
    const openrouterModel = $('#openrouter-model')?.value?.trim();
    const aiProvider = $('#ai-provider')?.value?.trim();
    const pixabay = $('#key-pixabay')?.value?.trim();
    const btn = $('#save-settings');
    btn.disabled = true;
    try {
      await post('/api/settings', {
        GEMINI_API_KEY: gemini || undefined,
        OPENROUTER_API_KEY: openrouter || undefined,
        OPENROUTER_MODEL: openrouterModel || undefined,
        AI_PROVIDER: aiProvider || undefined,
        PIXABAY_API_KEY: pixabay || undefined
      });







      const statusEl = $('#settings-status');







      if (statusEl) statusEl.textContent = 'บันทึกเรียบร้อยแล้ว';







      toast('บันทึกการตั้งค่าแล้ว');







    } catch (e) {







      toast(e.message);







    } finally {







      btn.disabled = false;







    }







  };







}















// Script to Video Studio Bridge







window.sendCurrentScriptToVideoStudio = function() {







  const topic = $('#topic')?.value?.trim() || '';







  const title = $('#script-title')?.value?.trim() || topic || 'หัวข้อพาดหัวคลิปวิดีโอ';







  const body = $('#script-body')?.value?.trim() || '';
  const articleHashtags = getEnglishHashtags({ hashtags: $('#script-hashtags')?.value || '', title, topic, scenes: state.scenes || [] });















  if (!body && !topic) {







    return toast('กรุณาสร้างหรือเขียนบทความสคริปต์ก่อนครับ');







  }















  // Prefill the manual stock-image search field from the article's English hashtags.
  if (articleHashtags.length) {
    const hashtagQuery = articleHashtags.join(' ');
    if ($('#template-hashtags')) $('#template-hashtags').value = hashtagQuery;
    state.template.pixabaySearch = state.template.pixabaySearch || {};
    state.template.pixabaySearch.hashtags = hashtagQuery;
    if (typeof queueTemplateSave === 'function') queueTemplateSave();
  }

  // Populate slots with script content







  const paras = body.split(/\n+/).map(p => p.trim()).filter(Boolean);







  const mainBody = paras[0] || body.slice(0, 80);







  const sub1 = paras[1] || (paras[0] ? paras[0].slice(0, 45) : 'ซับไตเติลบรรทัดแรก');







  const sub2 = paras[2] || (paras[1] ? paras[1].slice(0, 40) : 'ข้อความไฮไลต์หรือขยายความ');















  state.template.components.header = {







    type: 'text',







    text: title,







    x: 8,







    y: 8,







    size: 28,







    align: 'center',







    enabled: true







  };







  state.template.components.body = {







    type: 'text',







    text: mainBody,







    x: 8,







    y: 38,







    size: 22,







    align: 'center',







    enabled: true







  };







  state.template.components.subtitle1 = {







    type: 'text',







    text: sub1,







    x: 8,







    y: 72,







    size: 20,







    align: 'center',







    enabled: true







  };







  state.template.components.subtitle2 = {







    type: 'text',







    text: sub2,







    x: 8,







    y: 82,







    size: 18,







    align: 'center',







    enabled: true







  };















  go('templates');







  renderTemplate();







  queueTemplateSave();







  toast('ส่งสคริปต์มาจัดวาง Template วิดีโอแล้ว!');







};















window.sendLibraryItemToVideoStudio = function(id) {







  const item = allScripts().find(x => x.id === id);







  if (!item) return;







  openScript(id);







  window.sendCurrentScriptToVideoStudio();







};















// Global Toast helper







window.showToast = function(msg) {







  toast(msg);







};















async function syncScriptsFromServer() {







  try {







    const res = await fetch('/api/scripts');







    if (res.ok) {







      const serverScripts = await res.json();







      if (Array.isArray(serverScripts) && serverScripts.length > 0) {







        if (localStorage.getItem('makeVsoScripts') === null) {







          putScripts(serverScripts, false);







        }







      }







    }







  } catch (e) {







    console.warn('Backend scripts sync error:', e);







  }







  updateCount();







  if (typeof renderLibrary === 'function') renderLibrary();







  if (typeof renderDraftLibrary === 'function') renderDraftLibrary(false);







}















// App Initialization







syncScriptsFromServer();







restoreUiState();







updateCount();







if ($('#template-count')) $('#template-count').textContent = savedTemplateRows().length;







loadSettings();







setDirty();







loadTemplate().then(() => {
  // Ensure all videos across all views are strictly muted by default
  document.querySelectorAll('video').forEach(v => {
    v.muted = true;
    v.defaultMuted = true;
    v.volume = 0;
  });







  







  go(state.view);







});















// ==========================================================================
// ==========================================================================
// 4. BATCH VIDEO STUDIO ENGINE (สร้างทีละหลายคลิป)
// ==========================================================================

const BATCH_STAGES = [
  ['template', 'สุ่มเทมเพลต'],
  ['media', 'โหลดภาพและวิดีโอ'],
  ['script', 'เจนบท'],
  ['voice', 'เจนเสียงพากย์'],
  ['assemble', 'รวมคลิป'],
  ['export', 'Export']
];

const BATCH_VOICE_LIST = [
  { id: 'Puck', label: '✨ Puck (Google AI • ชาย • สดใส มีพลัง)', checked: true },
  { id: 'Aoede', label: '✨ Aoede (Google AI • หญิง • สดใส มีเสน่ห์)', checked: true },
  { id: 'Kore', label: '✨ Kore (Google AI • หญิง • นุ่มนวล ชัดเจน)', checked: true },
  { id: 'Fenrir', label: '⚡ Fenrir (Google AI • ชาย • หนักแน่น ทรงพลัง)', checked: false },
  { id: 'Charon', label: '☕ Charon (Google AI • ชาย • ทุ้มลึก สุขุม)', checked: true },
  { id: 'th-TH-NiwatNeural', label: '🎙️ คุณนิวัฒน์ (ชาย • Edge TTS) (ฟรี)', checked: false },
  { id: 'th-TH-PremwadeeNeural', label: '🎙️ คุณเปรมวดี (หญิง • Edge TTS) (ฟรี)', checked: false },
  { id: 'Google-Thai', label: '🔊 Google Thai (หญิง • เสียงพื้นฐาน) (ฟรี)', checked: true },
  { id: 'en-US-AndrewMultilingualNeural', label: '🎬 Andrew (ชาย • Edge Multilingual) (ฟรี)', checked: false },
  { id: 'en-US-BrianMultilingualNeural', label: '🎬 Brian (ชาย • Edge Multilingual) (ฟรี)', checked: false },
  { id: 'en-AU-WilliamMultilingualNeural', label: '🎬 William (ชาย • Edge Multilingual) (ฟรี)', checked: false },
  { id: 'en-US-AvaMultilingualNeural', label: '🎬 Ava (หญิง • Edge Multilingual) (ฟรี)', checked: false },
  { id: 'en-US-EmmaMultilingualNeural', label: '🎬 Emma (หญิง • Edge Multilingual) (ฟรี)', checked: false },
  { id: 'fr-FR-VivienneMultilingualNeural', label: '🎬 Vivienne (หญิง • Edge Multilingual) (ฟรี)', checked: false }
];

const BATCH_FALLBACK_IMAGES = [
  'https://images.unsplash.com/photo-1518709268805-4e9042af9f23',
  'https://images.unsplash.com/photo-1451187580459-43490279c0fa',
  'https://images.unsplash.com/photo-1506744038136-46273834b3fb',
  'https://images.unsplash.com/photo-1519681393784-d120267933ba',
  'https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05',
  'https://images.unsplash.com/photo-1446776811953-b23d57bd21aa',
  'https://images.unsplash.com/photo-1534447677768-be436bb09401',
  'https://images.unsplash.com/photo-1498050108023-c5249f4df085'
];

let batchLibraryItems = [];
let batchSelectedIndices = new Set();
let batchDashboardItems = [];
let batchDirectoryHandle = null;
let batchIsRunning = false;
let batchCancelRequested = false;
let batchActiveRecorder = null;
let batchSelectedResolution = { aspect: '9:16', width: 1080, height: 1920, label: '9:16 Vertical (TikTok / Reels)' };
let batchCustomMediaList = [];

function initBatchStudio() {
  renderBatchResolutionGrid();
  renderBatchVoiceChoices();
  loadBatchClipLibrary();
  bindBatchEvents();
}

function renderBatchResolutionGrid() {
  const cards = $$('.batch-res-card');
  cards.forEach(card => {
    card.onclick = () => {
      cards.forEach(c => {
        c.classList.remove('selected');
        const badge = c.querySelector('.res-badge');
        if (badge) badge.textContent = 'Select';
      });
      card.classList.add('selected');
      const badge = card.querySelector('.res-badge');
      if (badge) badge.textContent = 'Selected';

      batchSelectedResolution = {
        aspect: card.dataset.aspect || '9:16',
        width: Number(card.dataset.width) || 1080,
        height: Number(card.dataset.height) || 1920,
        label: card.querySelector('b')?.textContent?.trim() || '9:16'
      };
    };
  });
}

function renderBatchVoiceChoices() {
  const container = $('#batch-voice-choices');
  if (!container) return;
  container.innerHTML = BATCH_VOICE_LIST.map(v => `
    <label class="batch-voice-item">
      <input type="checkbox" class="batch-voice-check" value="${escapeHtml(v.id)}" ${v.checked ? 'checked' : ''}>
      <span>${escapeHtml(v.label)}</span>
    </label>
  `).join('');
}

async function loadBatchClipLibrary() {
  const listEl = $('#batch-clip-library-list');
  if (!listEl) return;
  listEl.innerHTML = '<p class="batch-empty-hint">⏳ กำลังโหลดคลังสคริปต์...</p>';

  try {
    let scripts = [];
    if (typeof allScripts === 'function') {
      scripts = allScripts();
    }
    if (!scripts || !scripts.length) {
      const res = await fetch('/api/scripts');
      if (res.ok) {
        const data = await res.json();
        scripts = Array.isArray(data) ? data : (data.scripts || []);
      }
    }
    batchLibraryItems = Array.isArray(scripts) ? scripts : [];

    if (!batchLibraryItems.length) {
      listEl.innerHTML = '<p class="batch-empty-hint">ยังไม่มีสคริปต์ในคลัง กรุณาไปที่เมนู "สร้างคอนเทนต์สคริป" เพื่อสร้างและบันทึกสคริปต์ก่อน</p>';
      updateBatchSelectedCounter();
      return;
    }

    // Auto-select up to 3 items if none selected
    if (batchSelectedIndices.size === 0) {
      const count = Math.min(3, batchLibraryItems.length);
      for (let i = 0; i < count; i++) batchSelectedIndices.add(i);
    }

    renderBatchLibraryItems();
    updateBatchSelectedCounter();
  } catch (err) {
    console.error('Error loading batch library:', err);
    listEl.innerHTML = '<p class="batch-empty-hint" style="color:#ef4444;">โหลดคลังเนื้อหาไม่สำเร็จ</p>';
  }
}

function renderBatchLibraryItems() {
  const listEl = $('#batch-clip-library-list');
  if (!listEl) return;

  listEl.innerHTML = batchLibraryItems.map((item, idx) => {
    const isChecked = batchSelectedIndices.has(idx);
    const title = item.title || item.topic || `สคริปต์ ${idx + 1}`;
    const snippet = (item.body || item.content || '').slice(0, 130) + '...';
    const dateStr = item.updatedAt ? new Date(item.updatedAt).toLocaleDateString('th-TH') : '';

    return `
      <div class="batch-library-item ${isChecked ? 'selected' : ''}" data-index="${idx}">
        <input type="checkbox" class="batch-clip-checkbox" data-index="${idx}" ${isChecked ? 'checked' : ''}>
        <div class="batch-item-content">
          <div class="batch-item-title-row">
            <span class="batch-item-title">${escapeHtml(title)}</span>
            <small style="color:#94a3b8;font-size:10px;">${escapeHtml(dateStr)}</small>
          </div>
          <p class="batch-item-snippet">${escapeHtml(snippet)}</p>
        </div>
      </div>
    `;
  }).join('');

  $$('.batch-library-item').forEach(el => {
    const idx = Number(el.dataset.index);
    const chk = el.querySelector('.batch-clip-checkbox');

    el.onclick = (e) => {
      if (e.target !== chk) {
        chk.checked = !chk.checked;
      }
      if (chk.checked) {
        if (batchSelectedIndices.size >= 8) {
          chk.checked = false;
          toast('เลือกได้สูงสุดไม่เกิน 8 คลิปต่อชุด');
          return;
        }
        batchSelectedIndices.add(idx);
        el.classList.add('selected');
      } else {
        batchSelectedIndices.delete(idx);
        el.classList.remove('selected');
      }
      updateBatchSelectedCounter();
    };
  });
}

function updateBatchSelectedCounter() {
  const label = $('#batch-selected-count-label');
  if (label) {
    label.textContent = `เลือกแล้ว ${batchSelectedIndices.size} รายการ (สูงสุด 8 คลิปต่อชุด)`;
  }
}

function selectAllBatchClipItems(checked) {
  batchSelectedIndices.clear();
  if (checked) {
    const maxItems = Math.min(8, batchLibraryItems.length);
    for (let i = 0; i < maxItems; i++) batchSelectedIndices.add(i);
    if (batchLibraryItems.length > 8) {
      toast('ระบบเลือกให้ 8 รายการแรก (สูงสุด 8 คลิปต่อชุด)');
    }
  }
  renderBatchLibraryItems();
  updateBatchSelectedCounter();
}

async function chooseBatchOutputDirectory() {
  if (typeof window.showDirectoryPicker !== 'function') {
    toast('เบราว์เซอร์นี้ไม่รองรับการเลือกโฟลเดอร์โดยตรง จะใช้การดาวน์โหลดผ่านเบราว์เซอร์แทน');
    return;
  }
  try {
    batchDirectoryHandle = await window.showDirectoryPicker({ mode: 'readwrite' });
    const label = $('#batch-folder-label');
    if (label) {
      label.textContent = `โฟลเดอร์ปลายทาง: ${batchDirectoryHandle.name}`;
      label.style.color = '#16a34a';
      label.style.fontWeight = '700';
    }
    toast(`เลือกโฟลเดอร์ ${batchDirectoryHandle.name} เรียบร้อยแล้ว`);
  } catch (err) {
    if (err.name !== 'AbortError') {
      console.warn('Folder selection error:', err);
      toast('ไม่สามารถเข้าถึงโฟลเดอร์ได้');
    }
  }
}

function renderBatchDashboard() {
  const rows = $('#batch-dashboard-rows');
  const summary = $('#batch-dashboard-summary');
  const downloadAllBtn = $('#btn-batch-download-all');
  if (!rows) return;

  if (!batchDashboardItems.length) {
    rows.innerHTML = '<div class="batch-dashboard-empty">เลือกคลิปแล้วกดสร้าง ระบบจะแสดงสถานะที่นี่</div>';
    if (summary) summary.textContent = 'รอเริ่มงาน';
    if (downloadAllBtn) downloadAllBtn.classList.add('hidden');
    return;
  }

  const doneCount = batchDashboardItems.filter(x => x.status === 'done').length;
  const failCount = batchDashboardItems.filter(x => x.status === 'failed').length;
  const activeItem = batchDashboardItems.find(x => x.status === 'active');

  if (summary) {
    if (activeItem) {
      summary.textContent = `คลิป ${activeItem.index + 1}/${batchDashboardItems.length} · กำลัง${activeItem.stageLabel}`;
      summary.style.background = '#dbeafe';
      summary.style.color = '#1d4ed8';
    } else if (doneCount === batchDashboardItems.length && doneCount > 0) {
      summary.textContent = `เสร็จสมบูรณ์ ${doneCount}/${batchDashboardItems.length} คลิป`;
      summary.style.background = '#dcfce7';
      summary.style.color = '#166534';
    } else {
      summary.textContent = `${doneCount} เสร็จ${failCount ? ` · ${failCount} ผิดพลาด` : ''} / ${batchDashboardItems.length} คลิป`;
    }
  }

  if (downloadAllBtn) {
    downloadAllBtn.classList.toggle('hidden', doneCount === 0);
  }

  rows.innerHTML = batchDashboardItems.map(item => {
    const currentStageIndex = BATCH_STAGES.findIndex(([key]) => key === item.stage);
    const stagesHtml = BATCH_STAGES.map(([key, label], idx) => {
      const isDone = item.status === 'done' || (currentStageIndex >= 0 && idx < currentStageIndex);
      const isCurrent = item.status === 'active' && key === item.stage;
      const chipClass = isDone ? 'done' : (isCurrent ? 'current' : '');
      return `<span class="batch-stage-chip ${chipClass}">${isDone ? '✓ ' : ''}${escapeHtml(label)}</span>`;
    }).join('');

    const statusBadgeText = item.status === 'done' ? '✓ เสร็จแล้ว' :
      item.status === 'failed' ? '❌ ผิดพลาด' :
      item.status === 'active' ? `กำลัง${item.stageLabel}...` : 'รอคิว';

    return `
      <article class="batch-card-item ${item.status}">
        <div class="batch-item-header">
          <span class="batch-item-topic">คลิป ${item.index + 1}: ${escapeHtml(item.topic)}</span>
          <span class="batch-item-status-pill ${item.status}">${statusBadgeText}</span>
        </div>
        <div class="batch-item-detail">${escapeHtml(item.detail || '')}</div>
        <div class="batch-stage-chips">${stagesHtml}</div>
        ${item.downloadUrl ? `
          <div style="margin-top:6px;">
            <a class="batch-download-link" href="${item.downloadUrl}" download="${escapeHtml(item.filename || 'video.mp4')}">
              ⬇️ ดาวน์โหลด MP4 (${escapeHtml(item.filename || 'คลิปนี้')})
            </a>
          </div>
        ` : ''}
        ${item.error ? `<small style="color:#ef4444;font-size:11px;">${escapeHtml(item.error)}</small>` : ''}
      </article>
    `;
  }).join('');
}

function setBatchItemStage(index, stage, detail = '') {
  const item = batchDashboardItems[index];
  if (!item) return;
  item.stage = stage;
  item.stageLabel = BATCH_STAGES.find(([k]) => k === stage)?.[1] || stage;
  if (detail) item.detail = detail;
  item.status = (stage === 'done') ? 'done' : (stage === 'failed' ? 'failed' : 'active');
  renderBatchDashboard();
}

async function startBatchClipCreation() {
  if (batchIsRunning) return;

  const selectedItems = Array.from(batchSelectedIndices).map(idx => batchLibraryItems[idx]).filter(Boolean);
  if (!selectedItems.length) {
    toast('เลือกเนื้อหาในคลังอย่างน้อย 1 รายการก่อน');
    return;
  }
  if (selectedItems.length > 8) {
    toast('สร้างได้ไม่เกิน 8 คลิปต่อชุด เพื่อให้เทมเพลตและทรานซิชันไม่ซ้ำกัน');
    return;
  }

  const checkedVoices = Array.from($$('.batch-voice-check:checked')).map(el => el.value);
  if (!checkedVoices.length) {
    toast('เลือกเสียงพากย์อย่างน้อย 1 เสียงก่อน');
    return;
  }

  // Parse options
  const durVal = Number($('#batch-duration-val')?.value) || 20;
  const durUnit = Number($('#batch-duration-unit')?.value) || 1;
  const targetDuration = durVal * durUnit;

  const options = {
    duration: targetDuration,
    voiceTone: $('#batch-voice-tone')?.value || 'fast_crisp',
    emotion: $('#batch-emotion')?.value || 'natural',
    voiceSpeed: $('#batch-voice-speed')?.value || '1.15x',
    narrationMode: $('#batch-narration-mode')?.value || 'continuous',
    font: $('#batch-font')?.value || 'Kanit',
    language: $('#batch-language')?.value || 'th',
    imageCount: Number($('#batch-image-count')?.value) || 10,
    videoCount: Number($('#batch-video-count')?.value) || 10,
    quality: $('#batch-quality')?.value || '720p',
    sources: {
      pexels: Boolean($('#batch-src-pexels')?.checked),
      pixabay: Boolean($('#batch-src-pixabay')?.checked),
      youtube: Boolean($('#batch-src-youtube')?.checked)
    },
    voices: checkedVoices,
    resolution: batchSelectedResolution,
    transitionMode: $('#batch-transition-mode')?.value || 'random-dynamic'
  };

  // 1. Shuffling for GUARANTEED UNIQUE TEMPLATES & TRANSITIONS!
  const shuffle = (list) => list.map(v => ({ v, sort: Math.random() })).sort((a,b) => a.sort - b.sort).map(e => e.v);
  const templatePool = refTemplateStyles.map(style => ({ ...style, sourcePage: 3, displayName: style.name }));
  const shuffledStyles = shuffle(templatePool.slice());
  const stylesBag = selectedItems.map((_, idx) => shuffledStyles[idx % shuffledStyles.length]);
  const allTrans = ['whip-slide', 'cross-zoom', 'circle-iris', 'diagonal-wipe', 'slide-up', 'slide-right', 'flash-pop', 'crossfade'];
  const shuffledTrans = shuffle(allTrans.slice());
  const transBag = selectedItems.map((_, idx) => shuffledTrans[idx % shuffledTrans.length]);
  const voiceBag = shuffle(options.voices.slice());
  const voiceCycle = selectedItems.map((_, i) => voiceBag[i % voiceBag.length]);

  // 2. Initialize Dashboard
  batchDashboardItems = selectedItems.map((it, idx) => ({
    index: idx,
    topic: it.title || it.topic || `คลิป ${idx + 1}`,
    content: it.body || it.content || it.title || '',
    hashtags: getEnglishHashtags(it),
    style: stylesBag[idx],
    transition: transBag[idx],
    voice: voiceCycle[idx],
    status: 'pending',
    stage: '',
    stageLabel: '',
    detail: `เทมเพลต: ${stylesBag[idx].displayName || stylesBag[idx].name} · ทรานซิชัน: ${transBag[idx]} · เสียง: ${voiceCycle[idx]}`,
    downloadUrl: null,
    filename: '',
    error: null
  }));

  batchCancelRequested = false;
  batchIsRunning = true;
  renderBatchDashboard();
  const cancelBatchBtn = $('#btn-cancel-batch-render');
  if (cancelBatchBtn) { cancelBatchBtn.classList.remove('hidden'); cancelBatchBtn.disabled = false; cancelBatchBtn.textContent = 'ยกเลิกการสร้าง'; }

  const startBtn = $('#btn-start-batch-creation');
  if (startBtn) {
    startBtn.disabled = true;
    startBtn.innerHTML = '⏳ กำลังสร้างชุดวิดีโอ...';
  }

  const completedClips = [];
  // Multi-voice quota exhaustion tracker for Menu 4 Batch
  const exhaustedVoices = new Set();

  try {
    for (let i = 0; i < selectedItems.length; i++) {
      if (batchCancelRequested) throw new Error('BATCH_CANCELLED');
      const item = batchDashboardItems[i];
      const curStyle = item.style;
      const curTemplate = item.style.dropTemplate || null;
      const curTrans = item.transition;
      let curVoice = item.voice;

      // STAGE 1: TEMPLATE
      setBatchItemStage(i, 'template', `เทมเพลต: ${curStyle.displayName || curStyle.name} · ทรานซิชัน: ${curTrans} · เสียง: ${curVoice}`);
      await new Promise(r => setTimeout(r, 200));

      // STAGE 2: MEDIA
      let mediaList = [];
      if (batchCustomMediaList && batchCustomMediaList.length > 0) {
        setBatchItemStage(i, 'media', `มัดรวมฟุตสินค้าเวอร์ชัน ${i + 1} (${batchCustomMediaList.length} ไฟล์สลับมุมภาพ)...`);
        // Unique rotation per version so angles are reordered!
        const shift = i % batchCustomMediaList.length;
        const rotated = [...batchCustomMediaList.slice(shift), ...batchCustomMediaList.slice(0, shift)];
        mediaList = rotated.map(m => ({
          id: m.id,
          src: m.url,
          url: m.url,
          type: m.type,
          file: m.file
        }));
      } else {
        setBatchItemStage(i, 'media', `กำลังค้นหารูปและวิดีโอสต็อกประกอบเนื้อหา (${options.imageCount} ภาพ)...`);
        try {
          const mRes = await fetch('/api/video/stock-media', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              topic: item.topic,
              keywords: item.hashtags.length ? item.hashtags : [item.topic],
              image_count: options.imageCount,
              video_count: options.videoCount
            })
          });
          if (mRes.ok) {
            const mData = await mRes.json();
            mediaList = mData.items || [];
          }
        } catch (me) {
          console.warn('Stock media error:', me);
        }
        if (!mediaList.length) {
          mediaList = BATCH_FALLBACK_IMAGES.map((src, fIdx) => ({
            id: `fallback-${fIdx}`,
            src,
            url: src,
            type: 'image'
          }));
        }
      }

      mediaList = mediaList.map(media => ({ media, sort: Math.random() })).sort((a, b) => a.sort - b.sort).map(entry => entry.media);

      // STAGE 3 & 4: SCRIPT & VOICE with multi-voice quota fallback
      setBatchItemStage(i, 'script', `กำลังเรียบเรียงบทพากย์วิดีโอ (${options.duration} วินาที)...`);
      await new Promise(r => setTimeout(r, 150));

      let availableVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
      if (!availableVoices.length) {
        const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\n\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียงภาษาไทยอื่น)`;
        alert(alertMsg);
        toast(`⚠️ เสียงพากย์ทั้งหมดหมดโควตาแล้ว`);
        throw new Error('QUOTA_ALL_EXHAUSTED');
      }

      let activeVoice = curVoice;
      if (!activeVoice || exhaustedVoices.has(activeVoice) || !availableVoices.includes(activeVoice)) {
        activeVoice = availableVoices[i % availableVoices.length];
      }

      let ttsData = null;
      let synthesizeSuccess = false;

      while (!synthesizeSuccess) {
        availableVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
        if (!availableVoices.length) {
          const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\n\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียงภาษาไทยอื่น)`;
          alert(alertMsg);
          toast(`⚠️ เสียงพากย์ทั้งหมดหมดโควตาแล้ว`);
          throw new Error('QUOTA_ALL_EXHAUSTED');
        }

        if (exhaustedVoices.has(activeVoice) || !availableVoices.includes(activeVoice)) {
          activeVoice = availableVoices[0];
        }

        setBatchItemStage(i, 'voice', `กำลังสร้างเสียงพากย์ (${activeVoice}) และซับไตเติล 2 ชั้น...`);

        try {
          const ttsRes = await fetch('/api/video/generate-voice-subtitles', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              text: item.content || item.topic,
              topic: item.topic,
              duration: options.duration,
              voice_name: activeVoice,
              tone_style: options.voiceTone,
              emotion: options.emotion,
              speed_rate: options.voiceSpeed,
              narration_mode: options.narrationMode,
              language: options.language,
              strict_voice: true,
              require_rewrite: true
            })
          });

          if (!ttsRes.ok) {
            const errJson = await ttsRes.json().catch(() => ({}));
            console.warn(`[Batch] Voice '${activeVoice}' error (${ttsRes.status}):`, errJson);
            if (errJson.rewrite_failed || ttsRes.status === 400) {
              throw new Error(errJson.error || 'AI ไม่สามารถเขียนบทพากย์ใหม่ได้');
            }
            exhaustedVoices.add(activeVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(`⚠️ เสียง ${activeVoice} ใช้งานไม่ได้ สลับไปใช้เสียง ${nextVoices[0]} แทน...`);
              activeVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) ไม่สามารถใช้งานได้\n\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียง Microsoft Edge)`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }

          ttsData = await ttsRes.json();
          if (ttsData.quota_exhausted || ttsData.both_models_failed) {
            exhaustedVoices.add(activeVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(`⚠️ เสียง ${activeVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง ${nextVoices[0]} ที่เลือกไว้แทน...`);
              activeVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\n\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }

          synthesizeSuccess = true;
          item.voice = activeVoice;
          curVoice = activeVoice;
        } catch (callErr) {
          if (callErr.message === 'QUOTA_ALL_EXHAUSTED') {
            throw callErr;
          }
          const isQuota = callErr.message && (callErr.message.includes('QUOTA') || callErr.message.includes('429') || callErr.message.includes('ไม่ตอบสนอง') || callErr.message.toLowerCase().includes('quota') || callErr.message.includes('ResourceExhausted'));
          if (isQuota) {
            exhaustedVoices.add(activeVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(`⚠️ เสียง ${activeVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง ${nextVoices[0]} ที่เลือกไว้แทน...`);
              activeVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\n\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }
          throw callErr;
        }
      }
      let actualDur = Number(ttsData.audio_duration) || options.duration;
      const scenes = ttsData.scenes || [];
      const shortHeadline = ttsData.short_headline || item.topic;

      // STAGE 5: ASSEMBLE
      setBatchItemStage(i, 'assemble', `โหลดมีเดียและประกอบ ${scenes.length || 4} ฉาก (ความยาวเสียง ${actualDur.toFixed(1)}s)...`);

      // Preload images & videos (strictly muted)
      const loadedImages = new Map();
      for (const m of mediaList) {
        const url = m.url || m.src;
        const isVideo = m.type === 'video' || (m.file && m.file.type && m.file.type.startsWith('video/')) || /\.(mp4|webm|mov|mkv)(\?.*)?$/i.test(url);
        if (url && !loadedImages.has(url)) {
          try {
            if (isVideo) {
              const vid = await new Promise((resolve) => {
                const el = document.createElement('video');
                el.crossOrigin = 'anonymous';
                el.muted = true;
                el.defaultMuted = true;
                el.volume = 0;
                el.playsInline = true;
                el.preload = 'auto';
                el.onloadeddata = () => resolve(el);
                el.onerror = () => resolve(null);
                setTimeout(() => resolve(el.readyState >= 1 ? el : null), 4000);
                el.src = url;
                el.load();
              });
              if (vid) loadedImages.set(url, vid);
            } else {
              const img = await new Promise((resolve) => {
                const el = new Image();
                el.crossOrigin = 'anonymous';
                el.onload = () => resolve(el);
                el.onerror = () => resolve(null);
                el.src = url;
              });
              if (img) loadedImages.set(url, img);
            }
          } catch (_) {}
        }
      }

      // Decode audio
      const audioRes = await fetch(`data:${ttsData.mime_type};base64,${ttsData.audio_base64}`);
      const audioArrayBuf = await audioRes.arrayBuffer();
      const tempActx = new (window.AudioContext || window.webkitAudioContext)();
      const audioBuffer = await tempActx.decodeAudioData(audioArrayBuf);
      tempActx.close();
      if (audioBuffer.duration > 0) actualDur = audioBuffer.duration;

      // STAGE 6: EXPORT
      if (batchCancelRequested) throw new Error('BATCH_CANCELLED');
      setBatchItemStage(i, 'export', `กำลังเรนเดอร์ Canvas และแปลงเป็น MP4 (${options.resolution.aspect})...`);

      const dims = getExportDimensions(options.quality, options.resolution.aspect);
      const width = dims.width;
      const height = dims.height;
      const fps = 30;

      const offCanvas = document.createElement('canvas');
      offCanvas.width = width;
      offCanvas.height = height;
      const ctx = offCanvas.getContext('2d', { alpha: false });

      const canvasStream = offCanvas.captureStream(fps);
      let combinedStream = canvasStream;
      let audioCtx = null;
      let audioSource = null;

      if (audioBuffer) {
        try {
          audioCtx = new (window.AudioContext || window.webkitAudioContext)({
            sampleRate: audioBuffer.sampleRate || 48000
          });
          const dest = audioCtx.createMediaStreamDestination();
          audioSource = audioCtx.createBufferSource();
          audioSource.buffer = audioBuffer;
          audioSource.connect(dest);
          combinedStream = new MediaStream([
            ...canvasStream.getVideoTracks(),
            ...dest.stream.getAudioTracks()
          ]);
        } catch (e) {
          console.warn('Audio stream mix notice:', e);
        }
      }

      const mimeCandidates = [
        'video/webm;codecs=vp9,opus',
        'video/webm;codecs=vp8,opus',
        'video/webm'
      ];
      let chosenMime = 'video/webm';
      for (const m of mimeCandidates) {
        if (typeof MediaRecorder !== 'undefined' && MediaRecorder.isTypeSupported(m)) {
          chosenMime = m;
          break;
        }
      }

      let bitrate = 8_000_000;
      if (options.quality === '720p') bitrate = 4_000_000;
      else if (options.quality === '2k') bitrate = 14_000_000;

      const recorder = new MediaRecorder(combinedStream, {
        mimeType: chosenMime,
        videoBitsPerSecond: bitrate
      });
      const chunks = [];
      recorder.ondataavailable = e => { if (e.data && e.data.size > 0) chunks.push(e.data); };

      const stopPromise = new Promise((resolve, reject) => {
        recorder.onstop = () => {
          if (audioCtx) audioCtx.close().catch(() => {});
          resolve(new Blob(chunks, { type: chosenMime }));
        };
        recorder.onerror = reject;
      });

      recorder.start(100);
      batchActiveRecorder = recorder;
      if (audioSource) audioSource.start(0);

      // Prepare scenes with proper timings and two-line subtitles (matching Page 5 standard)
      let clipScenes = (scenes && scenes.length) ? scenes : [];
      if (!clipScenes.length && (item.content || item.topic)) {
        clipScenes = buildDropClipSubtitleScenes(item.content || item.topic, actualDur);
      } else {
        clipScenes = prepareDropClipSceneTimings(clipScenes, actualDur);
      }

      const totalDuration = actualDur;
      const totalFrames = Math.max(1, Math.ceil(totalDuration * fps));
      const pacing = 4.5;
      const sceneCount = Math.max(clipScenes.length, 1);

      // Transitions pool for media switches inside card/bounds (unique per clip switch)
      const slideTransitionTypes = ['whip-slide', 'cross-zoom', 'circle-iris', 'diagonal-wipe', 'card-flip-3d', 'flash-pop', 'shutter-slices', 'glitch-cut', 'crossfade', 'slide-up'];
      const shuffledSlideTrans = shuffle(slideTransitionTypes.slice());
      const slideTransitions = mediaList.map((_, mIdx) => shuffledSlideTrans[mIdx % shuffledSlideTrans.length]);
      const transitionDuration = Math.min(0.55, Math.max(0.35, totalDuration / Math.max(2, mediaList.length)));

      let activeMediaIndex = -1;
      let activeTransitionStart = -999;
      let activeSlideTransition = curTrans || 'crossfade';
      let prevMediaImg = null;

      const renderStartedAt = performance.now();
      const batchStopTimer = setTimeout(() => {
        if (recorder.state === 'recording') {
          try { recorder.stop(); } catch (_) {}
        }
      }, Math.max(1, totalDuration * 1000));

      for (let frame = 0; frame < totalFrames; frame++) {
        if (batchCancelRequested || recorder.state !== 'recording') break;
        const frameTimeMs = renderStartedAt + (frame * 1000 / fps);
        const waitMs = frameTimeMs - performance.now();
        if (waitMs > 1) await new Promise(resolve => setTimeout(resolve, waitMs));

        const curTime = frame / fps;
        let sIdx = clipScenes.findIndex(s => curTime >= s.start && curTime < s.end);
        if (sIdx < 0) sIdx = clipScenes.length ? (clipScenes.length - 1) : (Math.floor(curTime / pacing) % sceneCount);

        const mediaIndex = mediaList.length ? (sIdx % mediaList.length) : -1;
        const activeMedia = mediaIndex >= 0 ? mediaList[mediaIndex] : null;
        const mediaImg = activeMedia ? loadedImages.get(activeMedia.url || activeMedia.src) : null;

        if (mediaIndex !== activeMediaIndex) {
          if (activeMediaIndex >= 0) {
            const lastMedia = mediaList[activeMediaIndex];
            prevMediaImg = lastMedia ? loadedImages.get(lastMedia.url || lastMedia.src) : null;
            activeTransitionStart = curTime;
            if (options.transitionMode === 'random-dynamic') {
              activeSlideTransition = slideTransitionTypes[Math.floor(Math.random() * slideTransitionTypes.length)];
            } else {
              activeSlideTransition = options.transitionMode || slideTransitions[mediaIndex % slideTransitions.length] || curTrans || 'crossfade';
            }
          }
          activeMediaIndex = mediaIndex;
        }

        if (mediaImg && mediaImg.tagName === 'VIDEO') {
          mediaImg.muted = true;
          mediaImg.defaultMuted = true;
          mediaImg.volume = 0;
          const targetTime = curTime % Math.max(1, mediaImg.duration || 10);
          if (Math.abs(mediaImg.currentTime - targetTime) > 0.3) {
            try { mediaImg.currentTime = targetTime; } catch (_) {}
          }
        }

        const elapsedTrans = curTime - activeTransitionStart;
        const transProgress = (prevMediaImg && elapsedTrans < transitionDuration)
          ? Math.max(0, Math.min(1, elapsedTrans / transitionDuration))
          : 1.0;

        if (transProgress >= 1.0) {
          prevMediaImg = null;
        }

        // Render directly onto canvas context!
        // The card frame, top HUD, headline pill, and subtitles stay 100% stationary;
        // only the photo/video transitions smoothly within its clipped frame bounds.
        drawFrameToCanvas(ctx, {
          width,
          height,
          curTime,
          totalDuration,
          pacing,
          sceneIdx: sIdx,
          sceneCount,
          style: curStyle,
          font: options.font,
          activeCaption: shortHeadline,
          activeSubtitle: (clipScenes[sIdx]?.full_narration || clipScenes[sIdx]?.narration || ''),
          mediaImg,
          outgoingMedia: (transProgress < 1.0 ? prevMediaImg : null),
          transitionProgress: transProgress,
          transitionType: activeSlideTransition,
          isChroma: false,
          useFrame: true,
          scenesList: clipScenes,
          skipStudioText: false
        });
      }

      clearTimeout(batchStopTimer);
      const remainingMs = (renderStartedAt + totalDuration * 1000) - performance.now();
      if (remainingMs > 1) await new Promise(resolve => setTimeout(resolve, remainingMs));

      recorder.stop();
      const webmBlob = await stopPromise;

      // Convert to MP4
      const reader = new FileReader();
      const dataUrl = await new Promise(resolve => {
        reader.onloadend = () => resolve(reader.result);
        reader.readAsDataURL(webmBlob);
      });

      const convertRes = await fetch('/api/video/convert-mp4', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ video_data_url: dataUrl })
      });

      if (!convertRes.ok) {
        const cErr = await convertRes.json().catch(() => ({}));
        throw new Error(cErr.error || `MP4 conversion failed (${convertRes.status})`);
      }

      const mp4Blob = await convertRes.blob();
      const safeName = item.topic.replace(/[^a-zA-Z0-9ก-๙_-]+/g, '_').slice(0, 40) || `clip_${i+1}`;
      const filename = `${safeName}_clip${i+1}_${options.resolution.aspect.replace(':', 'x')}.mp4`;

      // Save directly to folder if handle exists
      let savedFolder = false;
      if (batchDirectoryHandle) {
        try {
          const fileHandle = await batchDirectoryHandle.getFileHandle(filename, { create: true });
          const writable = await fileHandle.createWritable();
          await writable.write(mp4Blob);
          await writable.close();
          savedFolder = true;
        } catch (fhErr) {
          console.warn('File handle save error:', fhErr);
        }
      }

      const blobUrl = URL.createObjectURL(mp4Blob);
      item.downloadUrl = blobUrl;
      item.filename = filename;
      item.mp4Blob = mp4Blob;

      const finishDetail = savedFolder
        ? `✅ บันทึกไฟล์ลงโฟลเดอร์ "${batchDirectoryHandle.name}" เรียบร้อยแล้ว`
        : `✅ เรนเดอร์เสร็จแล้ว (${(mp4Blob.size / 1024 / 1024).toFixed(1)} MB)`;

      setBatchItemStage(i, 'done', `${curStyle.displayName || curStyle.name} · ${curTrans} · ${curVoice} | ${finishDetail}`);
      completedClips.push(item);
    }

    toast(`สร้างชุดวิดีโอเสร็จสมบูรณ์ทั้ง ${completedClips.length} คลิปแล้ว!`);
  } catch (err) {
    if (err.message === 'BATCH_CANCELLED' || batchCancelRequested) {
      batchDashboardItems.forEach(item => {
        if (item.status === 'active' || item.status === 'pending') {
          item.status = 'cancelled';
          item.stageLabel = 'ยกเลิกแล้ว';
          item.detail = 'ยกเลิกการสร้างโดยผู้ใช้';
        }
      });
      renderBatchDashboard();
      toast('ยกเลิกการสร้างคลิปแล้ว');
    } else if (err.message === 'QUOTA_ALL_EXHAUSTED') {
      console.error('Batch creation error:', err);
      toast('⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกหมดโควตาแล้ว');
    } else {
      console.error('Batch creation error:', err);
      toast(`เกิดข้อผิดพลาดในการสร้างวิดีโอชุด: ${err.message}`);
    }
    const activeIdx = batchCancelRequested ? -1 : batchDashboardItems.findIndex(x => x.status === 'active');
    if (activeIdx >= 0) {
      batchDashboardItems[activeIdx].status = 'failed';
      batchDashboardItems[activeIdx].error = (err.message === 'QUOTA_ALL_EXHAUSTED') ? 'เสียงพากย์ทั้งหมดหมดโควตา' : err.message;
      renderBatchDashboard();
    }
  } finally {
    batchIsRunning = false;
    batchActiveRecorder = null;
    batchCancelRequested = false;
    const cancelBatchBtn = $('#btn-cancel-batch-render');
    if (cancelBatchBtn) { cancelBatchBtn.classList.add('hidden'); cancelBatchBtn.disabled = false; cancelBatchBtn.textContent = 'ยกเลิกการสร้าง'; }
    if (startBtn) {
      startBtn.disabled = false;
      startBtn.innerHTML = 'สร้างและ Export MP4 ที่เลือก';
    }
    renderBatchDashboard();
  }
}

function downloadAllBatchClips() {
  const doneItems = batchDashboardItems.filter(x => x.status === 'done' && x.downloadUrl);
  if (!doneItems.length) return toast('ไม่มีคลิปที่สร้างเสร็จให้ดาวน์โหลด');

  doneItems.forEach((item, idx) => {
    setTimeout(() => {
      const a = document.createElement('a');
      a.href = item.downloadUrl;
      a.download = item.filename || `MakeVSO_clip_${idx+1}.mp4`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    }, idx * 600);
  });
  toast(`เริ่มดาวน์โหลด ${doneItems.length} ไฟล์แล้ว`);
}

function handleBatchCustomMediaUpload(e) {
  const files = Array.from(e.target.files || []);
  if (!files.length) return;

  for (const f of files) {
    const isVideo = f.type.startsWith('video/');
    const url = URL.createObjectURL(f);
    batchCustomMediaList.push({
      id: 'custom-' + Date.now() + '-' + Math.random().toString(36).slice(2, 6),
      type: isVideo ? 'video' : 'image',
      file: f,
      url,
      name: f.name
    });
  }

  renderBatchCustomMediaPreviews();
}

function renderBatchCustomMediaPreviews() {
  const label = $('#batch-custom-media-label');
  const previewBox = $('#batch-custom-media-previews');
  const clearBtn = $('#btn-batch-clear-media');

  if (!batchCustomMediaList.length) {
    if (label) label.textContent = 'ยังไม่ได้เลือกไฟล์ · หากไม่เลือกจะดึงภาพ/วิดีโอสต็อกอัตโนมัติ';
    if (previewBox) {
      previewBox.innerHTML = '';
      previewBox.classList.add('hidden');
    }
    if (clearBtn) clearBtn.classList.add('hidden');
    return;
  }

  const vCount = batchCustomMediaList.filter(m => m.type === 'video').length;
  const iCount = batchCustomMediaList.filter(m => m.type === 'image').length;
  if (label) {
    label.textContent = `เลือกฟุตสินค้าแล้ว ${batchCustomMediaList.length} ไฟล์ (${vCount} วิดีโอ, ${iCount} รูปภาพ) · พร้อมมัดรวมเป็นคลิปขาย`;
  }
  if (clearBtn) clearBtn.classList.remove('hidden');

  if (previewBox) {
    previewBox.classList.remove('hidden');
    previewBox.innerHTML = batchCustomMediaList.map(m => `
      <div class="batch-media-thumb" title="${escapeHtml(m.name)}">
        ${m.type === 'video'
          ? `<video src="${m.url}" muted playsinline preload="metadata" oncanplay="this.muted=true;this.volume=0;"></video>`
          : `<img src="${m.url}" alt="${escapeHtml(m.name)}">`
        }
        <span class="thumb-badge">${m.type === 'video' ? 'VIDEO' : 'IMG'}</span>
      </div>
    `).join('');
  }
}

function clearBatchCustomMedia() {
  for (const m of batchCustomMediaList) {
    try { URL.revokeObjectURL(m.url); } catch (_) {}
  }
  batchCustomMediaList = [];
  const input = $('#batch-custom-media-files');
  if (input) input.value = '';
  renderBatchCustomMediaPreviews();
}

function bindBatchEvents() {
  const customMediaBtn = $('#btn-batch-custom-media');
  const customMediaInput = $('#batch-custom-media-files');
  if (customMediaBtn && customMediaInput) {
    customMediaBtn.onclick = () => customMediaInput.click();
    customMediaInput.onchange = handleBatchCustomMediaUpload;
  }
  const clearMediaBtn = $('#btn-batch-clear-media');
  if (clearMediaBtn) clearMediaBtn.onclick = () => clearBatchCustomMedia();

  const loadBtn = $('#btn-batch-load-library');
  if (loadBtn) loadBtn.onclick = () => loadBatchClipLibrary();

  const selectAllBtn = $('#btn-batch-select-all');
  if (selectAllBtn) selectAllBtn.onclick = () => selectAllBatchClipItems(true);

  const clearBtn = $('#btn-batch-clear-select');
  if (clearBtn) clearBtn.onclick = () => selectAllBatchClipItems(false);

  const chooseFolderBtn = $('#btn-batch-choose-folder');
  if (chooseFolderBtn) chooseFolderBtn.onclick = () => chooseBatchOutputDirectory();

  const startBtn = $('#btn-start-batch-creation');
  if (startBtn) startBtn.onclick = () => startBatchClipCreation();
  const cancelBtn = $('#btn-cancel-batch-render');
  if (cancelBtn) cancelBtn.onclick = () => {
    if (!batchIsRunning) return;
    batchCancelRequested = true;
    cancelBtn.disabled = true;
    cancelBtn.textContent = 'กำลังยกเลิก...';
    if (batchActiveRecorder && batchActiveRecorder.state === 'recording') {
      try { batchActiveRecorder.stop(); } catch (_) {}
    }
  };

  const downloadAllBtn = $('#btn-batch-download-all');
  if (downloadAllBtn) downloadAllBtn.onclick = () => downloadAllBatchClips();

  window.batchSelectedIndices = batchSelectedIndices;
  window.loadBatchClipLibrary = loadBatchClipLibrary;
  window.selectAllBatchClipItems = selectAllBatchClipItems;
  window.chooseBatchOutputDirectory = chooseBatchOutputDirectory;
  window.startBatchClipCreation = startBatchClipCreation;
}

/* ========================================================
   MENU 5: DROP CLIP & AI REMIX FACTORY ENGINE
   ======================================================== */
let dropclipFootageList = []; // [{ id, file, url, name, duration, width, height, isSelected }]
let dropclipActiveClipIndex = 0;
let dropclipVideoFile = null;
let dropclipVideoUrl = null;
let dropclipVideoDuration = 0;
let dropclipVideoWidth = 1080;
let dropclipVideoHeight = 1920;
let dropclipIsRunning = false;
let dropclipSelectedResolution = { aspect: '9:16', width: 1080, height: 1920, label: '9:16 Vertical (TikTok / Reels)' };
let dropclipCompletedClips = [];

// 18 TEMPLATES (10 FRAMELESS NO-BOX STYLES + 8 BOXED BANNER STYLES)
const DROPCLIP_NOFRAME_TEMPLATES = [
  // ========================================================
  // 10 FRAMELESS HEADERS (NO BOX / NO BORDER / FLOATING TEXT)
  // ========================================================
  {
    id: 'frameless-impact-yellow',
    category: 'frameless',
    name: 'อิมแพ็ค เหลือง ขอบดำ 3D',
    subtitle: 'ไร้กรอบ · อักษรเหลืองนีออน ขอบดำ 3D หนาพิเศษ ลอยบนคลิป',
    badge: '🔥 ตัวท็อปขายดี',
    header: 'สินค้าระดับพรีเมียมของแท้ 100%',
    sub1: 'เริ่มต้นความอร่อยทันใจ สดใหม่ทุกวัน',
    sub2: 'ร้อนไวใน 30 วิ ปลอดภัยได้มาตรฐานสากล',
    subColor: '#fde047',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#000000',
    miniBadgeColor: '#fde047',
    miniTitleColor: '#fde047',
    miniTitleStroke: '2.5px #000'
  },
  {
    id: 'frameless-pure-white',
    category: 'frameless',
    name: 'ไวท์ ซีนีม่า ขาวคมชัด',
    subtitle: 'ไร้กรอบ · อักษรขาวล้วน เงาลึก Drop Shadow คมกริบ สไตล์โฆษณา',
    badge: '✨ ของแท้ 100%',
    header: 'ไอเทมที่ต้องมีติดบ้าน ใช้จริงทุกวัน',
    sub1: 'ดีไซน์เรียบหรู คมชัดทุกมุมมอง',
    sub2: 'สัมผัสประสบการณ์ที่ดีกว่าเดิม',
    subColor: '#ffffff',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: 'rgba(0,0,0,0.7)',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#ffffff',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-fire-gradient',
    category: 'frameless',
    name: 'ไฟลุก ไล่เฉดส้มทอง',
    subtitle: 'ไร้กรอบ · อักษรสีไฟ แดง-ส้ม-ทอง ขอบดำคมกริบ',
    badge: '🚨 ลดด่วน 50%',
    header: 'โปรเดือดไฟลุก วันนี้วันเดียวเท่านั้น!',
    sub1: 'จัดหนักลดราคาสูงสุด คุ้มค่าที่สุดแห่งปี',
    sub2: 'ส่งฟรีทั่วประเทศ มีเก็บเงินปลายทาง!',
    subColor: '#fef08a',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#dc2626',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#f97316',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-neon-cyan',
    category: 'frameless',
    name: 'ไซเบอร์ บลู นีออนเรืองแสง',
    subtitle: 'ไร้กรอบ · อักษรฟ้านีออน เรืองแสงสีฟ้าสว่างวาบ ไฮเทค',
    badge: '⚡ HOT DEAL',
    header: 'นวัตกรรมล้ำสมัย ชีวิตง่ายขึ้นทันตา',
    sub1: 'ประสิทธิภาพเหนือชั้นในทุกมิติ',
    sub2: 'ฟังก์ชันครบ จบในเครื่องเดียว',
    subColor: '#67e8f9',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#06b6d4',
    miniBadgeColor: '#080f1a',
    miniTitleColor: '#67e8f9',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-tiktok-duo',
    category: 'frameless',
    name: 'ติ๊กต๊อก ทูโทน ขาว-เหลือง',
    subtitle: 'ไร้กรอบ · สไตล์คลิปไวรัล ท่อนแรกขาว ท่อนสองเหลือง ขอบดำหนา',
    badge: '💥 ว้าวมาก!',
    header: 'ตกใจมากไม่คิดว่าจะดีขนาดนี้ คุ้มเกินราคา!',
    sub1: 'ลองใช้ครั้งแรกร้องว้าว ถูกใจทั้งบ้าน',
    sub2: 'ราคาหลักร้อยแต่คุณภาพหลักพัน สั่งด่วน!',
    subColor: '#fde047',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#fde047',
    miniBadgeColor: '#000000',
    miniTitleColor: '#fef08a',
    miniTitleStroke: '2.5px #000'
  },
  {
    id: 'frameless-flame-line',
    category: 'frameless',
    name: 'มินิมอล ขีดเส้นไฟนีออน',
    subtitle: 'ไร้กรอบ · อักษรขาวมินิมอล มีขีดเส้นไฟเรืองแสงด้านล่าง',
    badge: '🔥 ตัวท็อป',
    header: 'แก้ปัญหาตรงจุด สะดวกประหยัดเวลา',
    sub1: 'ตอบโจทย์การใช้งานจริงในชีวิตประจำวัน',
    sub2: 'ใครได้ลองใช้เป็นต้องบอกต่อแน่นอน',
    subColor: '#fb923c',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#f97316',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#ffffff',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-hot-pink',
    category: 'frameless',
    name: 'ชมพูมาเจนต้า ป้ายยาตัวแม่',
    subtitle: 'ไร้กรอบ · อักษรชมพูนีออน ขอบดำเข้ม สไตล์บิวตี้/แฟชั่น',
    badge: '💜 ตัวแม่ป้ายยา',
    header: 'ไอเทมไวรัลที่ทุกคนพูดถึง ฮิตติดเทรนด์',
    sub1: 'สวยปังสะกดทุกสายตา ใช้แล้วชอบมาก',
    sub2: 'การันตีรีวิวจากผู้ใช้จริงยอดขายอันดับ 1',
    subColor: '#f472b6',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#ec4899',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#f472b6',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-lime-flash',
    category: 'frameless',
    name: 'เขียวนีออน สปอร์ต/ไอที',
    subtitle: 'ไร้กรอบ · อักษรเขียวเลมอนสะท้อนแสง ขอบดำหนาปึ้ก',
    badge: '⚡ SPEED MAX',
    header: 'แรงเร็วทันใจ ตอบสนองไวทุกคำสั่ง',
    sub1: 'อัปเกรดความเร็วให้ชีวิตคุณก้าวนำใคร',
    sub2: 'ทดสอบแล้วคุ้มค่าที่สุดในคลาสนี้',
    subColor: '#a3e635',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#84cc16',
    miniBadgeColor: '#000000',
    miniTitleColor: '#a3e635',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-luxury-gold',
    category: 'frameless',
    name: 'โกลด์ฟอยล์ ทองคำเปลวหรู',
    subtitle: 'ไร้กรอบ · อักษรทองคำประกายเงา ดรอปแชโดว์ลึก พรีเมียม',
    badge: '👑 LUXURY EDITION',
    header: 'สัมผัสความหรูหรา มาตรฐานระดับโลก',
    sub1: 'คัดสรรวัสดุชั้นยอดเพื่อความสมบูรณ์แบบ',
    sub2: 'สะท้อนรสนิยมที่เหนือกว่าในทุกมุมมอง',
    subColor: '#fef08a',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#f59e0b',
    miniBadgeColor: '#000000',
    miniTitleColor: '#fbbf24',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-breaking-red',
    category: 'frameless',
    name: 'ข่าวด่วน อักษรแดง-เหลืองไฟ',
    subtitle: 'ไร้กรอบ · อักษรแดงเพลิงสลับเหลือง ขอบดำหนา สไตล์เกาะติดสถานการณ์',
    badge: '🔴 BREAKING NEWS',
    header: 'ประกาศด่วน! ล็อตใหม่ล่าสุดจำนวนจำกัด',
    sub1: 'อย่ารอช้า สินค้าล็อตนี้หมดแล้วหมดเลย',
    sub2: 'กดสั่งด่วนตอนนี้เพื่อรับสิทธิ์พิเศษทันที',
    subColor: '#fde047',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#dc2626',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#fde047',
    miniTitleStroke: '2.5px #991b1b'
  },

  // ========================================================
  // 8 BOXED BANNER HEADERS (ORIGINAL WITH CARD CONTAINER)
  // ========================================================
  {
    id: 'bold-gold-banner',
    category: 'boxed',
    name: 'ป้ายทองขอบหนา 2 ชั้น',
    subtitle: 'มีกรอบ · เส้นขอบทองคู่หรูหรา + ป้ายดาวแดง (Double Gold)',
    badge: '★ โปรแรงสุดคุ้ม ★',
    header: 'สินค้าระดับพรีเมียมของแท้ 100%',
    sub1: 'เริ่มต้นความอร่อยทันใจ สดใหม่ทุกวัน',
    sub2: 'ร้อนไวใน 30 วิ ปลอดภัยได้มาตรฐานสากล',
    subColor: '#fef08a',
    miniHeaderBg: 'rgba(15, 23, 42, 0.95)',
    miniHeaderBorder: '2px double #f59e0b',
    miniBadgeBg: '#ef4444',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#fef08a'
  },
  {
    id: 'neon-cyber-glow',
    category: 'boxed',
    name: 'นีออนไซเบอร์โกลว์',
    subtitle: 'มีกรอบ · เส้นขอบฟ้านีออนสะท้อนแสง + ป้ายไฮเทค (Cyan Glow)',
    badge: '⚡ HOT DEAL',
    header: 'นวัตกรรมล้ำสมัย ชีวิตง่ายขึ้นทันตา',
    sub1: 'สัมผัสประสิทธิภาพใหม่ที่เหนือกว่าเดิม',
    sub2: 'ฟังก์ชันครบ จบในเครื่องเดียว คุ้มค่าที่สุด',
    subColor: '#67e8f9',
    miniHeaderBg: 'rgba(8, 15, 26, 0.95)',
    miniHeaderBorder: '1.5px solid #06b6d4',
    miniBadgeBg: '#06b6d4',
    miniBadgeColor: '#080f1a',
    miniTitleColor: '#ffffff'
  },
  {
    id: 'comic-pop-black',
    category: 'boxed',
    name: 'การ์ตูนป๊อป ขอบดำหนา 3D',
    subtitle: 'มีกรอบ · พื้นเหลืองสดใส + เส้นดำหนา 3D เงาทึบ (Comic 3D)',
    badge: '💥 ว้าวมาก!',
    header: 'ตกใจมากไม่คิดว่าจะดีขนาดนี้ คุ้มเกินราคา!',
    sub1: 'ลองใช้ครั้งแรกร้องว้าว ถูกใจทั้งบ้าน',
    sub2: 'ราคาหลักร้อยแต่คุณภาพหลักพัน สั่งด่วน!',
    subColor: '#fde047',
    miniHeaderBg: '#fde047',
    miniHeaderBorder: '2px solid #000000',
    miniBadgeBg: '#000000',
    miniBadgeColor: '#fde047',
    miniTitleColor: '#000000'
  },
  {
    id: 'minimal-accent-underline',
    category: 'boxed',
    name: 'มินิมอล เส้นใต้ขีดไฟนีออน',
    subtitle: 'มีกรอบ · เรียบหรูโทนดาร์ก + ขีดเส้นใต้ไฟเรืองแสง (Flame Underline)',
    badge: '🔥 ป้ายยาแรง',
    header: 'ไอเทมที่ต้องมีติดบ้าน ใช้จริงทุกวัน',
    sub1: 'แก้ปัญหาเดิมๆ ได้ตรงจุดอย่างเห็นผล',
    sub2: 'สะดวก ประหยัดเวลา ใครได้ลองก็ติดใจ',
    subColor: '#fb923c',
    miniHeaderBg: 'rgba(18, 18, 24, 0.95)',
    miniHeaderBorder: 'none; border-bottom: 3px solid #f97316',
    miniBadgeBg: '#f97316',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#ffffff'
  },
  {
    id: 'glass-frost-luxury',
    category: 'boxed',
    name: 'กระจกฝ้าขอบขาวเมทัลลิก',
    subtitle: 'มีกรอบ · กลาสมอร์ฟิซึมโปร่งแสง + เส้นเงินประกาย (Frosted Glass)',
    badge: '✨ LUXURY QUALITY',
    header: 'สัมผัสความพรีเมียม สวยหรูลงตัวทุกมุม',
    sub1: 'ดีไซน์มินิมอลระดับพรีเมียม แข็งแรงทนทาน',
    sub2: 'ยกระดับการใช้งานสู่มาตรฐานที่ดีที่สุด',
    subColor: '#fef08a',
    miniHeaderBg: 'rgba(255, 255, 255, 0.22)',
    miniHeaderBorder: '1.5px solid rgba(255, 255, 255, 0.75)',
    miniBadgeBg: 'rgba(255, 255, 255, 0.35)',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#ffffff'
  },
  {
    id: 'gradient-fire-badge',
    category: 'boxed',
    name: 'เกรเดียนต์ไฟร้อนแรง',
    subtitle: 'มีกรอบ · ไล่เฉดไฟแดงส้ม + เส้นขอบเหลืองนีออน (Fire Gradient)',
    badge: '🚨 ลดด่วน 50%',
    header: 'โปรเดือดไฟลุก วันนี้วันเดียวเท่านั้น!',
    sub1: 'จัดหนักลดราคาสูงสุด คุ้มค่าที่สุดแห่งปี',
    sub2: 'ส่งฟรีทั่วประเทศ มีเก็บเงินปลายทาง!',
    subColor: '#fef08a',
    miniHeaderBg: 'linear-gradient(135deg, #dc2626, #ea580c)',
    miniHeaderBorder: '1.5px solid #fde047',
    miniBadgeBg: '#ffffff',
    miniBadgeColor: '#dc2626',
    miniTitleColor: '#ffffff'
  },
  {
    id: 'duo-capsule-tag',
    category: 'boxed',
    name: 'แคปซูลคู่ ขอบม่วง-ชมพู',
    subtitle: 'มีกรอบ · ทรงมนแคปซูล + เส้นนีออนม่วงมาเจนต้า (Duo Capsule)',
    badge: '💜 ตัวท็อปยอดฮิต',
    header: 'ไอเทมไวรัลที่ทุกคนพูดถึง ฮิตติดเทรนด์',
    sub1: 'ใช้งานง่ายสุดๆ แม้เป็นมือใหม่ก็ทำได้',
    sub2: 'การันตียอดขายและรีวิวจากผู้ใช้จริง',
    subColor: '#f472b6',
    miniHeaderBg: 'rgba(255, 12, 45, 0.95)',
    miniHeaderBorder: '1.5px solid #a855f7',
    miniBadgeBg: 'linear-gradient(90deg, #ec4899, #a855f7)',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#ffffff'
  },
  {
    id: 'breaking-broadcast-line',
    category: 'boxed',
    name: 'ข่าวด่วน เส้นคู่บนล่าง',
    subtitle: 'มีกรอบ · ป้ายข่าวแดงเข้ม + ขีดเส้นคู่เหลืองเตือนภัย (Breaking News)',
    badge: '🔴 BREAKING NEWS',
    header: 'ประกาศด่วน! เปิดตัวสินค้าล็อตใหม่ล่าสุด',
    sub1: 'สต็อกมีจำนวนจำกัด ช้าหมดอดแน่นอน',
    sub2: 'กดสั่งด่วนตอนนี้เพื่อรับสิทธิ์ก่อนใคร',
    subColor: '#fde047',
    miniHeaderBg: '#991b1b',
    miniHeaderBorder: 'none; border-top: 2px solid #fbbf24; border-bottom: 2px solid #fbbf24',
    miniBadgeBg: '#fbbf24',
    miniBadgeColor: '#7f1d1d',
    miniTitleColor: '#ffffff'
  }
];

let dropclipSelectedTemplateIds = new Set(DROPCLIP_NOFRAME_TEMPLATES.map(t => t.id));
let dropclipRandomFromAll = true;
let dropclipActivePreviewTemplateId = 'frameless-impact-yellow';

const DROPCLIP_VOICES = [
  { id: 'Puck', label: '✨ Puck (Google AI • ชาย • สดใส มีพลัง)', checked: true },
  { id: 'Aoede', label: '✨ Aoede (Google AI • หญิง • สดใส มีเสน่ห์)', checked: true },
  { id: 'Kore', label: '✨ Kore (Google AI • หญิง • นุ่มนวล ชัดเจน)', checked: true },
  { id: 'Fenrir', label: '⚡ Fenrir (Google AI • ชาย • หนักแน่น ทรงพลัง)', checked: true },
  { id: 'Charon', label: '☕ Charon (Google AI • ชาย • ทุ้มลึก สุขุม)', checked: true },
  { id: 'th-TH-NiwatNeural', label: '🎙️ คุณนิวัฒน์ (ชาย • Edge TTS) (ฟรี)', checked: true },
  { id: 'th-TH-PremwadeeNeural', label: '🎙️ คุณเปรมวดี (หญิง • Edge TTS) (ฟรี)', checked: true },
  { id: 'Google-Thai', label: '🔊 Google Thai (หญิง • เสียงพื้นฐาน) (ฟรี)', checked: false },
  { id: 'en-US-AndrewMultilingualNeural', label: '🎬 Andrew (ชาย • Edge Multilingual) (ฟรี)', checked: false },
  { id: 'en-US-BrianMultilingualNeural', label: '🎬 Brian (ชาย • Edge Multilingual) (ฟรี)', checked: false },
  { id: 'en-AU-WilliamMultilingualNeural', label: '🎬 William (ชาย • Edge Multilingual) (ฟรี)', checked: false },
  { id: 'en-US-AvaMultilingualNeural', label: '🎬 Ava (หญิง • Edge Multilingual) (ฟรี)', checked: false },
  { id: 'en-US-EmmaMultilingualNeural', label: '🎬 Emma (หญิง • Edge Multilingual) (ฟรี)', checked: false },
  { id: 'fr-FR-VivienneMultilingualNeural', label: '🎬 Vivienne (หญิง • Edge Multilingual) (ฟรี)', checked: false }
];

let currentDropClipLayout = '3';

function initDropClipLayoutSystem() {
  // Enforce Layout 3 (Top Studio + Bottom Template Shelf) as permanent clean layout
  localStorage.setItem('dropclip_layout_pref', '3');
  setDropClipLayout('3');

  // Switcher buttons
  $$('.dropclip-layout-btn').forEach(btn => {
    btn.onclick = () => {
      const mode = btn.dataset.layout;
      if (mode) setDropClipLayout(mode);
    };
  });

  // Layout 2 Step Tabs
  $$('.dropclip-step-tab').forEach(tab => {
    tab.onclick = () => {
      const step = tab.dataset.stepTab;
      $$('.dropclip-step-tab').forEach(t => t.classList.toggle('active', t === tab));
      const p1 = $('#dropclip-l2-tab1');
      const p2 = $('#dropclip-l2-tab2');
      const p3 = $('#dropclip-l2-tab3');
      if (p1) p1.style.display = (step === '1') ? 'flex' : 'none';
      if (p2) p2.style.display = (step === '2') ? 'flex' : 'none';
      if (p3) p3.style.display = (step === '3') ? 'flex' : 'none';
    };
  });

  // Demo sample video button
  const demoBtn = $('#btn-dropclip-demo');
  if (demoBtn) {
    demoBtn.onclick = async () => {
      try {
        demoBtn.textContent = '⏳ กำลังโหลดคลิป Demo...';
        const resp = await fetch('/demo_sample.mp4');
        const blob = await resp.blob();
        const file = new File([blob], 'demo_sample.mp4', { type: 'video/mp4' });
        handleDropClipVideo(file);
        demoBtn.textContent = '🎬 ทดลองด้วยคลิป Demo';
      } catch (err) {
        console.warn('Demo load error:', err);
        demoBtn.textContent = '🎬 ทดลองด้วยคลิป Demo';
        toast('ไม่สามารถโหลดคลิป Demo ได้');
      }
    };
  }
}

function setDropClipLayout(layoutNum) {
  currentDropClipLayout = String(layoutNum);
  localStorage.setItem('dropclip_layout_pref', currentDropClipLayout);

  const workspace = $('#dropclip-workspace');
  if (workspace) workspace.dataset.currentLayout = currentDropClipLayout;

  // Update switcher buttons
  $$('.dropclip-layout-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.layout === currentDropClipLayout);
  });

  // Toggle layout mode containers
  for (let i = 1; i <= 4; i++) {
    const el = $(`#dropclip-layout-mode-${i}`);
    if (el) el.style.display = (String(i) === currentDropClipLayout) ? '' : 'none';
  }

  // Cards elements
  const cardVideo = $('#dropclip-card-video');
  const cardConfig = $('#dropclip-card-config');
  const cardKeywords = $('#dropclip-card-keywords');
  const cardVoices = $('#dropclip-card-voices');
  const cardGenerate = $('#dropclip-card-generate');
  const cardTemplates = $('#dropclip-card-templates');
  const cardDashboard = $('#dropclip-card-dashboard');

  if (!cardVideo || !cardConfig) return;

  const player = $('#dropclip-video-player');
  const wasPlaying = (player && !player.paused);

  if (currentDropClipLayout === '1') {
    // Layout 1: Studio Center Stage (3 Columns)
    // Left: Config, Keywords, Voices
    const l1Left = $('#dropclip-l1-left');
    if (l1Left) {
      l1Left.appendChild(cardConfig);
      l1Left.appendChild(cardKeywords);
      l1Left.appendChild(cardVoices);
    }
    // Center: Video, Generate
    const l1Center = $('#dropclip-l1-center');
    if (l1Center) {
      l1Center.appendChild(cardVideo);
      l1Center.appendChild(cardGenerate);
    }
    // Right: Templates, Dashboard
    const l1Right = $('#dropclip-l1-right');
    if (l1Right) {
      l1Right.appendChild(cardTemplates);
      l1Right.appendChild(cardDashboard);
    }
  } else if (currentDropClipLayout === '2') {
    // Layout 2: Step-by-Step Tabs (2 Columns)
    // Left Stage: Video, Generate
    const l2Stage = $('#dropclip-l2-stage');
    if (l2Stage) {
      l2Stage.appendChild(cardVideo);
      l2Stage.appendChild(cardGenerate);
    }
    // Tab 1: Templates
    const l2Tab1 = $('#dropclip-l2-tab1');
    if (l2Tab1) l2Tab1.appendChild(cardTemplates);
    // Tab 2: Config, Keywords
    const l2Tab2 = $('#dropclip-l2-tab2');
    if (l2Tab2) {
      l2Tab2.appendChild(cardConfig);
      l2Tab2.appendChild(cardKeywords);
    }
    // Tab 3: Voices, Dashboard
    const l2Tab3 = $('#dropclip-l2-tab3');
    if (l2Tab3) {
      l2Tab3.appendChild(cardVoices);
      l2Tab3.appendChild(cardDashboard);
    }
  } else if (currentDropClipLayout === '3') {
    // Layout 3: Top Left: Studio / Top Right: Config, Keywords, Templates, Voices, Generate
    const l3TopLeft = $('#dropclip-l3-top-left');
    if (l3TopLeft) l3TopLeft.appendChild(cardVideo);
    const l3TopRight = $('#dropclip-l3-top-right');
    if (l3TopRight) {
      l3TopRight.appendChild(cardConfig);
      l3TopRight.appendChild(cardKeywords);
      l3TopRight.appendChild(cardTemplates);
      l3TopRight.appendChild(cardVoices);
      l3TopRight.appendChild(cardGenerate);
    }
    // Shelf slot is hidden since templates moved into right column workflow
    const l3Shelf = $('#dropclip-l3-shelf');
    if (l3Shelf) l3Shelf.style.display = 'none';
    const l3Bottom = $('#dropclip-l3-bottom');
    if (l3Bottom) l3Bottom.appendChild(cardDashboard);
  } else if (currentDropClipLayout === '4') {
    // Layout 4: Compact Dock & Wide Hero
    // Left Dock: Config, Keywords, Voices, Templates, Generate
    const l4Dock = $('#dropclip-l4-dock');
    if (l4Dock) {
      l4Dock.appendChild(cardConfig);
      l4Dock.appendChild(cardKeywords);
      l4Dock.appendChild(cardVoices);
      l4Dock.appendChild(cardTemplates);
      l4Dock.appendChild(cardGenerate);
    }
    // Right Stage: Video, Dashboard
    const l4Stage = $('#dropclip-l4-stage');
    if (l4Stage) {
      l4Stage.appendChild(cardVideo);
      l4Stage.appendChild(cardDashboard);
    }
  }

  if (wasPlaying && player) {
    player.play().catch(() => {});
  }
}

// Helper: format duration in seconds
function formatDropClipSec(sec) {
  if (isNaN(sec) || sec <= 0) return '0.0s';
  return Number(sec).toFixed(1) + 's';
}

// Add multiple files into footage tray
async function addDropClipFiles(files) {
  if (!files || !files.length) return;
  const validFiles = Array.from(files).filter(f => f.type.startsWith('video/') || /\.(mp4|webm|mov|m4v|mkv)$/i.test(f.name));
  if (!validFiles.length) {
    toast('กรุณาเลือกไฟล์วิดีโอ (MP4, MOV, WebM)');
    return;
  }

  const addedItems = [];
  for (const file of validFiles) {
    const url = URL.createObjectURL(file);
    const meta = await new Promise((resolve) => {
      const v = document.createElement('video');
      v.preload = 'metadata';
      v.muted = true;
      v.defaultMuted = true;
      v.volume = 0;
      v.src = url;
      v.onloadedmetadata = () => {
        resolve({
          duration: v.duration || 30,
          width: v.videoWidth || 1080,
          height: v.videoHeight || 1920
        });
      };
      v.onerror = () => {
        resolve({ duration: 30, width: 1080, height: 1920 });
      };
    });

    const item = {
      id: 'clip_' + Date.now() + '_' + Math.random().toString(36).substr(2, 6),
      file: file,
      url: url,
      name: file.name,
      duration: meta.duration,
      width: meta.width,
      height: meta.height,
      isSelected: true
    };
    dropclipFootageList.push(item);
    addedItems.push(item);
  }

  dropclipActiveClipIndex = dropclipFootageList.length - 1;
  applyActiveDropClipFootage();
  renderDropClipFootageStrip();
  toast(`เพิ่มคลิปวิดีโอเรียบร้อยแล้ว (+${addedItems.length} คลิป)`);
}

// Apply selected active clip to Live Preview player
function applyActiveDropClipFootage() {
  if (!dropclipFootageList.length) {
    clearDropClipVideo(true);
    return;
  }
  if (dropclipActiveClipIndex < 0 || dropclipActiveClipIndex >= dropclipFootageList.length) {
    dropclipActiveClipIndex = 0;
  }
  const item = dropclipFootageList[dropclipActiveClipIndex];
  if (!item) return;

  dropclipVideoFile = item.file;
  dropclipVideoUrl = item.url;
  dropclipVideoDuration = item.duration;
  dropclipVideoWidth = item.width;
  dropclipVideoHeight = item.height;

  const player = $('#dropclip-video-player');
  const previewWrap = $('#dropclip-preview-wrap');
  const nameEl = $('#dropclip-file-name');
  const durEl = $('#dropclip-file-dur');
  const resEl = $('#dropclip-file-res');
  const timeEl = $('#dropclip-canvas-time');
  const scrub = $('#dropclip-canvas-scrub');

  if (nameEl) {
    nameEl.textContent = (item.name === 'demo_sample.mp4') ? 'วิดีโอตัวอย่าง (demo_sample.mp4)' : item.name;
  }
  if (durEl) durEl.textContent = `ความยาว: ${formatDropClipSec(item.duration)}`;
  if (resEl) resEl.textContent = `ความชัด: ${item.width}×${item.height}`;
  if (scrub) {
    scrub.max = item.duration;
    scrub.value = 0;
  }
  if (timeEl) timeEl.textContent = `0.0s / ${formatDropClipSec(item.duration)}`;

  if (player) {
    player.src = item.url;
    player.loop = false; // We handle loop and sequential advance via JS onended
    player.muted = true;
    player.defaultMuted = true;
    player.volume = 0;
    player.ontimeupdate = () => {
      if (scrub && !scrub.matches(':active')) {
        scrub.value = player.currentTime;
      }
      if (timeEl) {
        timeEl.textContent = `${formatDropClipSec(player.currentTime)} / ${formatDropClipSec(player.duration || item.duration || 0)}`;
      }
      const fill = $('#dropclip-canvas-progress-fill');
      if (fill && (player.duration || item.duration)) {
        fill.style.width = `${(player.currentTime / (player.duration || item.duration)) * 100}%`;
      }
    };
    player.onended = () => {
      advanceNextPreviewFootage();
    };
    player.play().catch(() => {});
    const playBtn = $('#dropclip-canvas-play');
    if (playBtn) {
      playBtn.textContent = 'Pause';
      playBtn.classList.add('canvas-play');
    }
  }

  if (previewWrap) previewWrap.classList.remove('hidden');
  const vCard = $('#dropclip-card-video');
  if (vCard) vCard.classList.add('has-preview');
  setDropClipPreviewTemplate(dropclipActivePreviewTemplateId);

  const statusBadge = $('#dropclip-dashboard-status');
  if (statusBadge) {
    statusBadge.textContent = 'พร้อมวิเคราะห์';
    statusBadge.className = 'batch-summary-badge';
  }
}

// Advance to next selected clip or loop with transition flash
function advanceNextPreviewFootage() {
  const selectedIndices = dropclipFootageList
    .map((item, idx) => (item.isSelected ? idx : -1))
    .filter(idx => idx !== -1);

  if (!selectedIndices.length) {
    if (dropclipFootageList.length > 0) {
      dropclipActiveClipIndex = (dropclipActiveClipIndex + 1) % dropclipFootageList.length;
    }
  } else {
    const curPos = selectedIndices.indexOf(dropclipActiveClipIndex);
    if (curPos === -1 || curPos === selectedIndices.length - 1) {
      dropclipActiveClipIndex = selectedIndices[0];
    } else {
      dropclipActiveClipIndex = selectedIndices[curPos + 1];
    }
  }

  // Crossfade flash effect on preview screen
  const screenEl = $('#dropclip-preview-screen');
  if (screenEl) {
    screenEl.classList.remove('transition-crossfade');
    void screenEl.offsetWidth;
    screenEl.classList.add('transition-crossfade');
    setTimeout(() => {
      screenEl.classList.remove('transition-crossfade');
    }, 450);
  }

  applyActiveDropClipFootage();
  renderDropClipFootageStrip();
}

// Render horizontal single-row strip of footage tiles
function renderDropClipFootageStrip() {
  const stripItems = $('#dropclip-strip-items');
  const countBadge = $('#dropclip-footage-count-badge');
  const clearAllBtn = $('#btn-dropclip-clear-all-clips');

  const total = dropclipFootageList.length;
  const selectedCount = dropclipFootageList.filter(f => f.isSelected).length;

  if (countBadge) {
    if (total === 0) {
      countBadge.textContent = '0/0 คลิป · ยังไม่มีคลิป';
      countBadge.className = 'badge-tag tag-amber';
    } else {
      countBadge.textContent = `${selectedCount}/${total} คลิป · พร้อมตัด`;
      countBadge.className = (selectedCount > 0) ? 'badge-tag tag-emerald' : 'badge-tag tag-amber';
    }
  }

  if (clearAllBtn) {
    clearAllBtn.style.display = total > 0 ? 'inline-flex' : 'none';
  }

  if (!stripItems) return;
  stripItems.innerHTML = '';

  dropclipFootageList.forEach((item, idx) => {
    const tile = document.createElement('div');
    tile.className = 'dropclip-footage-item' +
      (idx === dropclipActiveClipIndex ? ' active' : '') +
      (!item.isSelected ? ' excluded' : '');
    tile.title = `${item.name} (${formatDropClipSec(item.duration)})`;

    tile.innerHTML = `
      <div class="dropclip-item-badge">#${idx + 1}</div>
      <div class="dropclip-item-dur">${formatDropClipSec(item.duration)}</div>
      <input type="checkbox" class="dropclip-item-check dropclip-footage-check" ${item.isSelected ? 'checked' : ''} title="เลือก/ไม่เลือกคลิปนี้ในการตัดต่อ">
      <button type="button" class="dropclip-item-delete dropclip-footage-del" title="ลบคลิปนี้ออกจากคลัง">✕</button>
      <video class="footage-thumb-video" src="${item.url}" muted preload="metadata" playsinline oncanplay="this.muted=true;this.volume=0;"></video>
    `;

    const thumbVid = tile.querySelector('.footage-thumb-video');
    if (thumbVid) {
      thumbVid.muted = true;
      thumbVid.defaultMuted = true;
      thumbVid.volume = 0;
      thumbVid.onloadedmetadata = () => {
        try { thumbVid.currentTime = Math.min(1.0, (thumbVid.duration || 10) * 0.1); } catch (_) {}
      };
    }

    tile.onclick = (e) => {
      if (e.target.closest('.dropclip-footage-check') || e.target.closest('.dropclip-footage-del')) return;
      dropclipActiveClipIndex = idx;
      applyActiveDropClipFootage();
      renderDropClipFootageStrip();
    };

    const chk = tile.querySelector('.dropclip-footage-check');
    if (chk) {
      chk.onclick = (e) => {
        e.stopPropagation();
        item.isSelected = chk.checked;
        tile.classList.toggle('excluded', !item.isSelected);
        const selCount = dropclipFootageList.filter(f => f.isSelected).length;
        if (countBadge) countBadge.textContent = `${selCount}/${dropclipFootageList.length} คลิป · พร้อมตัด`;
      };
    }

    const delBtn = tile.querySelector('.dropclip-footage-del');
    if (delBtn) {
      delBtn.onclick = (e) => {
        e.stopPropagation();
        try { URL.revokeObjectURL(item.url); } catch (_) {}
        dropclipFootageList.splice(idx, 1);
        if (dropclipActiveClipIndex >= dropclipFootageList.length) {
          dropclipActiveClipIndex = Math.max(0, dropclipFootageList.length - 1);
        }
        applyActiveDropClipFootage();
        renderDropClipFootageStrip();
      };
    }

    stripItems.appendChild(tile);
  });
}

// Full bleed canvas cover draw helper
function drawFullBleedVideo(ctx, videoEl, outWidth, outHeight, opacity = 1.0, scaleMult = 1.0, offsetX = 0, offsetY = 0) {
  if (!videoEl || videoEl.readyState < 2) return;
  const vw = videoEl.videoWidth || outWidth;
  const vh = videoEl.videoHeight || outHeight;
  const baseScale = Math.max(outWidth / vw, outHeight / vh);
  const totalScale = baseScale * scaleMult;
  const dw = vw * totalScale;
  const dh = vh * totalScale;
  const dx = (outWidth - dw) / 2 + offsetX;
  const dy = (outHeight - dh) / 2 + offsetY;

  const prevAlpha = ctx.globalAlpha;
  ctx.globalAlpha = Math.max(0, Math.min(1, opacity));
  ctx.drawImage(videoEl, dx, dy, dw, dh);
  ctx.globalAlpha = prevAlpha;
}

// Build multi-footage timeline slices for final video variation
function buildFootageTimelineSlices(loadedFootages, targetDuration, vIdx) {
  const pool = (loadedFootages && loadedFootages.length > 0) ? loadedFootages : [];
  if (!pool.length) return [];

  // Rotate starting footage per variation so each variation starts uniquely
  const poolOrder = [];
  const startOffset = (vIdx * 2) % pool.length;
  for (let k = 0; k < pool.length; k++) {
    poolOrder.push(pool[(startOffset + k) % pool.length]);
  }

  const slices = [];
  let timelineCursor = 0;
  let poolIdx = 0;
  const dropclipTransMode = $('#dropclip-transition-mode')?.value || 'random-dynamic';
  const transitionTypes = ['whip-slide', 'cross-zoom', 'circle-iris', 'diagonal-wipe', 'card-flip-3d', 'flash-pop', 'shutter-slices', 'glitch-cut', 'crossfade', 'slide'];

  while (timelineCursor < targetDuration) {
    const curFootage = poolOrder[poolIdx % poolOrder.length];
    const footDur = Math.max(2.5, curFootage.item.duration || 5.0);

    const remainingTime = targetDuration - timelineCursor;
    let sliceLen = Math.min(footDur, 3.8 + (poolIdx % 3) * 0.6);
    if (sliceLen > remainingTime && remainingTime > 1.2) {
      sliceLen = remainingTime;
    } else if (remainingTime <= 1.2) {
      sliceLen = remainingTime + 0.4;
    }

    const maxStart = Math.max(0, footDur - sliceLen);
    const clipStart = maxStart > 0 ? ((poolIdx * 2.5) % maxStart) : 0;
    const transType = (dropclipTransMode === 'random-dynamic')
      ? transitionTypes[Math.floor(Math.random() * transitionTypes.length)]
      : (dropclipTransMode || transitionTypes[(vIdx + poolIdx) % transitionTypes.length]);
    const transDur = Math.min(0.5, sliceLen * 0.28);

    slices.push({
      footage: curFootage,
      clipStartTime: clipStart,
      clipDuration: sliceLen,
      timelineStart: timelineCursor,
      timelineEnd: timelineCursor + sliceLen,
      transType: transType,
      transDur: transDur
    });

    timelineCursor += sliceLen;
    poolIdx++;
  }

  return slices;
}

// Render video frame on canvas with dynamic transition window & seamless looping
function renderTimelineFootageFrame(ctx, slices, elapsed, outWidth, outHeight) {
  if (!slices || !slices.length) {
    ctx.fillStyle = '#0f172a';
    ctx.fillRect(0, 0, outWidth, outHeight);
    return;
  }

  let sliceIdx = slices.findIndex(s => elapsed >= s.timelineStart && elapsed < s.timelineEnd);
  if (sliceIdx === -1) {
    sliceIdx = elapsed < slices[0].timelineStart ? 0 : slices.length - 1;
  }
  const curSlice = slices[sliceIdx];
  const curEl = curSlice.footage?.el;

  if (curEl) {
    curEl.muted = true;
    curEl.defaultMuted = true;
    curEl.volume = 0;
    const desiredTime = curSlice.clipStartTime + (elapsed - curSlice.timelineStart);
    if (Math.abs(curEl.currentTime - desiredTime) > 0.35) {
      curEl.currentTime = Math.max(0, desiredTime);
    }
    if (curEl.paused) curEl.play().catch(() => {});
  }

  const nextSlice = slices[sliceIdx + 1];
  const transDur = curSlice.transDur || 0.5;
  const transStart = curSlice.timelineEnd - transDur;

  if (nextSlice && nextSlice.footage?.el && elapsed >= transStart) {
    const t = Math.max(0, Math.min(1, (elapsed - transStart) / transDur));
    const nextEl = nextSlice.footage.el;
    nextEl.muted = true;
    nextEl.defaultMuted = true;
    nextEl.volume = 0;
    const nextDesiredTime = nextSlice.clipStartTime + (elapsed - nextSlice.timelineStart);
    if (Math.abs(nextEl.currentTime - nextDesiredTime) > 0.35) {
      nextEl.currentTime = Math.max(0, nextDesiredTime);
    }
    if (nextEl.paused) nextEl.play().catch(() => {});

    const type = curSlice.transType || 'crossfade';

    if (type === 'zoom') {
      drawFullBleedVideo(ctx, curEl, outWidth, outHeight, 1.0 - t * 0.8, 1.0 + t * 0.12);
      drawFullBleedVideo(ctx, nextEl, outWidth, outHeight, t, 1.15 - t * 0.15);
    } else if (type === 'slide') {
      drawFullBleedVideo(ctx, curEl, outWidth, outHeight, 1.0, 1.0, -t * outWidth, 0);
      drawFullBleedVideo(ctx, nextEl, outWidth, outHeight, 1.0, 1.0, (1.0 - t) * outWidth, 0);
    } else if (type === 'fade-white') {
      const flash = t < 0.5 ? t * 2 : (1 - t) * 2;
      if (t < 0.5) {
        drawFullBleedVideo(ctx, curEl, outWidth, outHeight, 1.0);
      } else {
        drawFullBleedVideo(ctx, nextEl, outWidth, outHeight, 1.0);
      }
      ctx.fillStyle = `rgba(255, 255, 255, ${flash * 0.75})`;
      ctx.fillRect(0, 0, outWidth, outHeight);
    } else {
      drawFullBleedVideo(ctx, curEl, outWidth, outHeight, 1.0);
      drawFullBleedVideo(ctx, nextEl, outWidth, outHeight, t);
    }
  } else {
    if (curEl && curEl.readyState >= 2) {
      drawFullBleedVideo(ctx, curEl, outWidth, outHeight, 1.0);
    } else {
      ctx.fillStyle = '#0f172a';
      ctx.fillRect(0, 0, outWidth, outHeight);
    }
  }
}

async function loadDropClipDefaultVideo(forceAdd = false) {
  if (!forceAdd && dropclipFootageList.length > 0) return;
  try {
    const resp = await fetch('/demo_sample.mp4');
    if (!resp.ok) return;
    const blob = await resp.blob();
    const file = new File([blob], 'demo_sample.mp4', { type: 'video/mp4' });
    await addDropClipFiles([file]);
  } catch (err) {
    console.warn('Auto-load demo error:', err);
  }
}

function initDropClipStudio() {
  const initPlayer = document.getElementById('dropclip-video-player');
  if (initPlayer) {
    initPlayer.muted = true;
    initPlayer.defaultMuted = true;
    initPlayer.volume = 0;
  }
  initDropClipLayoutSystem();
  renderDropClipResolutionGrid();
  renderDropClipVoiceChoices();
  renderDropClipTemplateGrid();
  bindDropClipEvents();
  renderDropClipFootageStrip();
  setDropClipPreviewTemplate(dropclipActivePreviewTemplateId);
  window.setDropClipLayout = setDropClipLayout;

  // Default footage list starts clean and empty on refresh (no auto-load demo clip)
  if (dropclipFootageList.length === 0) {
    clearDropClipVideo(true);
  }
}

function renderDropClipResolutionGrid() {
  // Bind compact aspect pills above preview (matching sample image)
  const pills = $$('.dropclip-aspect-pill');
  pills.forEach(pill => {
    pill.onclick = () => {
      pills.forEach(p => p.classList.remove('active'));
      pill.classList.add('active');

      const aspect = pill.dataset.aspect || '9:16';
      const width = Number(pill.dataset.width) || 1080;
      const height = Number(pill.dataset.height) || 1920;
      const label = pill.textContent.trim();

      dropclipSelectedResolution = { aspect, width, height, label };

      const screen = $('#dropclip-preview-screen');
      if (screen) {
        screen.style.aspectRatio = aspect.replace(':', '/');
      }

      const sizeText = $('#dropclip-aspect-size-text');
      if (sizeText) {
        sizeText.textContent = `ขนาด: ${width} × ${height} px`;
      }

      const metaBadge = $('#dropclip-live-meta');
      if (metaBadge) {
        metaBadge.textContent = `${label} • ${width}x${height} • 30fps`;
      }
    };
  });

  // Also bind legacy cards if present
  const cards = $$('.dropclip-res-card');
  cards.forEach(card => {
    card.onclick = () => {
      cards.forEach(c => {
        c.classList.remove('selected');
        const badge = c.querySelector('.res-badge');
        if (badge) badge.textContent = 'Select';
      });
      card.classList.add('selected');
      const badge = card.querySelector('.res-badge');
      if (badge) badge.textContent = 'Selected';

      const aspect = card.dataset.aspect || '9:16';
      const width = Number(card.dataset.width) || 1080;
      const height = Number(card.dataset.height) || 1920;
      const label = card.querySelector('b')?.textContent?.trim() || '9:16';

      dropclipSelectedResolution = { aspect, width, height, label };

      // Sync pills
      pills.forEach(p => p.classList.toggle('active', p.dataset.aspect === aspect));
      const sizeText = $('#dropclip-aspect-size-text');
      if (sizeText) sizeText.textContent = `ขนาด: ${width} × ${height} px`;

      const screen = $('#dropclip-preview-screen');
      if (screen) screen.style.aspectRatio = aspect.replace(':', '/');
      const metaBadge = $('#dropclip-live-meta');
      if (metaBadge) metaBadge.textContent = `${label} • ${width}x${height} • 30fps`;
    };
  });
}

function renderDropClipVoiceChoices() {
  const container = $('#dropclip-voice-choices');
  if (!container) return;
  container.innerHTML = DROPCLIP_VOICES.map(v => `
    <label class="batch-voice-item">
      <input type="checkbox" class="dropclip-voice-check" value="${escapeHtml(v.id)}" ${v.checked ? 'checked' : ''}>
      <span>${escapeHtml(v.label)}</span>
    </label>
  `).join('');
}

let dropclipActiveFilter = 'all';

function renderDropClipTemplateGrid(filter = dropclipActiveFilter) {
  dropclipActiveFilter = filter;
  const container = $('#dropclip-template-grid');
  if (!container) return;

  // Update filter pills active state
  $$('.dropclip-filter-pill').forEach(pill => {
    pill.classList.toggle('active', pill.dataset.filter === dropclipActiveFilter);
  });

  // Update Select All button text to match current tab count
  const selectAllBtn = $('#btn-dropclip-tpl-select-all');
  if (selectAllBtn) {
    if (dropclipActiveFilter === 'frameless') {
      selectAllBtn.textContent = 'เลือกทั้งหมด (10)';
    } else if (dropclipActiveFilter === 'boxed') {
      selectAllBtn.textContent = 'เลือกทั้งหมด (8)';
    } else {
      selectAllBtn.textContent = 'เลือกทั้งหมด (18)';
    }
  }

  const templatesToShow = DROPCLIP_NOFRAME_TEMPLATES.filter(t => {
    if (dropclipActiveFilter === 'frameless') return t.category === 'frameless';
    if (dropclipActiveFilter === 'boxed') return t.category === 'boxed';
    return true;
  });

  container.innerHTML = templatesToShow.map(t => {
    const isChecked = dropclipSelectedTemplateIds.has(t.id);
    const isActive = t.id === dropclipActivePreviewTemplateId;
    const isFrameless = (t.category === 'frameless');
    return `
      <div class="dropclip-tpl-card ${isActive ? 'active-preview' : ''} ${isFrameless ? 'is-frameless-card' : ''}" data-tpl-id="${escapeHtml(t.id)}">
        <div class="dropclip-tpl-top-row">
          <div class="dropclip-tpl-info">
            <input type="checkbox" class="dropclip-tpl-check" data-tpl-id="${escapeHtml(t.id)}" ${isChecked ? 'checked' : ''}>
            <span class="dropclip-tpl-name" title="${escapeHtml(t.name)}">${escapeHtml(t.name)}</span>
          </div>
          <div style="display:flex; gap:4px; align-items:center;">
            <span class="dropclip-tpl-tag ${isFrameless ? 'frameless-tag' : 'boxed-tag'}">${isFrameless ? '✨ ไร้กรอบ' : '🎨 มีกรอบ'}</span>
            <span class="dropclip-tpl-active-badge">แสดงอยู่</span>
          </div>
        </div>

        <!-- MINI VISUAL PREVIEW OF HEADER LINE & SUBTITLES -->
        <div class="dropclip-tpl-card-mini ${isFrameless ? 'mini-frameless' : ''}">
          <div class="dropclip-tpl-mini-header" style="background:${t.miniHeaderBg}; border:${t.miniHeaderBorder};">
            <span class="dropclip-tpl-mini-badge" style="background:${t.miniBadgeBg}; color:${t.miniBadgeColor};">${escapeHtml(t.badge)}</span>
            <div class="dropclip-tpl-mini-title" style="color:${t.miniTitleColor}; ${t.miniTitleStroke ? `-webkit-text-stroke:${t.miniTitleStroke};` : ''}">${escapeHtml(t.header)}</div>
          </div>
          <div class="dropclip-tpl-mini-subs">
            <div class="dropclip-tpl-mini-sub" style="color:#ffffff;">${escapeHtml(t.sub1)}</div>
            <div class="dropclip-tpl-mini-sub" style="color:${t.subColor};">${escapeHtml(t.sub2)}</div>
          </div>
        </div>

        <button type="button" class="dropclip-tpl-btn-preview" data-tpl-id="${escapeHtml(t.id)}">
          👁️ ดูตัวอย่างขึ้นจอ
        </button>
      </div>
    `;
  }).join('');

  // Bind click events on cards and preview buttons
  $$('.dropclip-tpl-card').forEach(card => {
    const tplId = card.dataset.tplId;
    card.onclick = (e) => {
      if (e.target.closest('.dropclip-tpl-check')) return;
      setDropClipPreviewTemplate(tplId);
    };
  });

  $$('.dropclip-tpl-btn-preview').forEach(btn => {
    const tplId = btn.dataset.tplId;
    btn.onclick = (e) => {
      e.stopPropagation();
      setDropClipPreviewTemplate(tplId);
    };
  });

  // Bind checkbox changes
  $$('.dropclip-tpl-check').forEach(chk => {
    chk.onchange = (e) => {
      e.stopPropagation();
      const id = chk.dataset.tplId;
      if (chk.checked) {
        dropclipSelectedTemplateIds.add(id);
      } else {
        dropclipSelectedTemplateIds.delete(id);
      }
      updateDropClipTemplateCountBadge();
    };
  });

  updateDropClipTemplateCountBadge();
}

function updateDropClipTemplateCountBadge() {
  const badge = $('#dropclip-tpl-count-badge');
  if (badge) {
    const framelessSelected = Array.from(dropclipSelectedTemplateIds).filter(id => {
      const t = DROPCLIP_NOFRAME_TEMPLATES.find(x => x.id === id);
      return t && t.category === 'frameless';
    }).length;
    const boxedSelected = Array.from(dropclipSelectedTemplateIds).filter(id => {
      const t = DROPCLIP_NOFRAME_TEMPLATES.find(x => x.id === id);
      return t && t.category === 'boxed';
    }).length;

    if (dropclipActiveFilter === 'frameless') {
      badge.textContent = `เลือกแล้ว ${framelessSelected} / 10 สไตล์ไร้กรอบ (ทั้งหมดเลือก ${dropclipSelectedTemplateIds.size}/18)`;
    } else if (dropclipActiveFilter === 'boxed') {
      badge.textContent = `เลือกแล้ว ${boxedSelected} / 8 สไตล์มีกรอบ (ทั้งหมดเลือก ${dropclipSelectedTemplateIds.size}/18)`;
    } else {
      badge.textContent = `เลือกแล้ว ${dropclipSelectedTemplateIds.size} / 18 สไตล์`;
    }
  }
}

function setDropClipPreviewTemplate(tplId) {
  const tpl = DROPCLIP_NOFRAME_TEMPLATES.find(t => t.id === tplId);
  if (!tpl) return;

  dropclipActivePreviewTemplateId = tplId;

  // 1. Update preview card active states
  $$('.dropclip-tpl-card').forEach(c => {
    c.classList.toggle('active-preview', c.dataset.tplId === tplId);
  });

  // 2. Update live video player overlays
  const headerEl = $('#dropclip-preview-header');
  const badgeEl = $('#dropclip-header-badge');
  const titleEl = $('#dropclip-header-title');
  const sub1El = $('#dropclip-sub-line1');
  const sub2El = $('#dropclip-sub-line2');
  const metaTplBadge = $('#dropclip-current-tpl-badge');

  if (headerEl) {
    headerEl.setAttribute('data-header-style', tpl.id);
  }
  if (badgeEl) badgeEl.textContent = tpl.badge;
  if (titleEl) titleEl.textContent = tpl.header;
  if (sub1El) sub1El.textContent = tpl.sub1;
  if (sub2El) {
    sub2El.textContent = tpl.sub2;
    sub2El.style.color = tpl.subColor;
  }
  if (metaTplBadge) {
    metaTplBadge.textContent = `เทมเพลต: ${tpl.name}`;
  }
}

function bindDropClipEvents() {
  const fileInput = $('#dropclip-file-input');
  const uploadMainBtn = $('#btn-dropclip-upload-main');
  const trayBrowseBtn = $('#btn-dropclip-tray-browse');
  const stripAddBtn = $('#btn-dropclip-strip-add');
  const demoBtnMain = $('#btn-dropclip-demo');
  const demoBtnTray = $('#btn-dropclip-tray-demo');
  const clearAllClipsBtn = $('#btn-dropclip-clear-all-clips');
  const clearBtn = $('#btn-dropclip-clear-video');
  const cardVideo = $('#dropclip-card-video');
  const previewWrap = $('#dropclip-preview-wrap');
  const footageTray = $('#dropclip-footage-tray');

  // Trigger file selection (multiple support)
  const triggerFileInput = (e) => {
    if (e) e.stopPropagation();
    if (fileInput) fileInput.click();
  };
  if (uploadMainBtn) uploadMainBtn.onclick = triggerFileInput;
  if (trayBrowseBtn) trayBrowseBtn.onclick = triggerFileInput;
  if (stripAddBtn) stripAddBtn.onclick = triggerFileInput;

  if (fileInput) {
    fileInput.onchange = (e) => {
      if (e.target.files && e.target.files.length) {
        addDropClipFiles(e.target.files);
        fileInput.value = '';
      }
    };
  }

  // Demo clip buttons
  const handleDemoClick = (e) => {
    if (e) e.stopPropagation();
    loadDropClipDefaultVideo(true);
  };
  if (demoBtnMain) demoBtnMain.onclick = handleDemoClick;
  if (demoBtnTray) demoBtnTray.onclick = handleDemoClick;

  // Clear buttons
  if (clearAllClipsBtn) {
    clearAllClipsBtn.onclick = (e) => {
      e.stopPropagation();
      clearDropClipVideo(false);
    };
  }
  if (clearBtn) {
    clearBtn.onclick = (e) => {
      e.stopPropagation();
      clearDropClipVideo(false);
    };
  }

  // Drag and Drop handling on entire card or preview
  [cardVideo, previewWrap, footageTray].forEach(targetEl => {
    if (!targetEl) return;
    targetEl.ondragover = (e) => {
      e.preventDefault();
      targetEl.classList.add('dragover');
    };
    targetEl.ondragleave = () => {
      targetEl.classList.remove('dragover');
    };
    targetEl.ondrop = (e) => {
      e.preventDefault();
      targetEl.classList.remove('dragover');
      if (e.dataTransfer.files && e.dataTransfer.files.length) {
        addDropClipFiles(e.dataTransfer.files);
      }
    };
  });

// Random checkbox removed as requested

  // Template filter pills
  $$('.dropclip-filter-pill').forEach(pill => {
    pill.onclick = () => {
      const f = pill.dataset.filter;
      if (f) renderDropClipTemplateGrid(f);
    };
  });

  const selectAllBtn = $('#btn-dropclip-tpl-select-all');
  if (selectAllBtn) {
    selectAllBtn.onclick = () => {
      if (dropclipActiveFilter === 'frameless') {
        // Select ONLY the 10 frameless templates (remove any boxed)
        DROPCLIP_NOFRAME_TEMPLATES.forEach(t => {
          if (t.category === 'frameless') {
            dropclipSelectedTemplateIds.add(t.id);
          } else {
            dropclipSelectedTemplateIds.delete(t.id);
          }
        });
      } else if (dropclipActiveFilter === 'boxed') {
        // Select ONLY the 8 boxed templates (remove any frameless)
        DROPCLIP_NOFRAME_TEMPLATES.forEach(t => {
          if (t.category === 'boxed') {
            dropclipSelectedTemplateIds.add(t.id);
          } else {
            dropclipSelectedTemplateIds.delete(t.id);
          }
        });
      } else {
        // Select ALL 18 templates
        DROPCLIP_NOFRAME_TEMPLATES.forEach(t => dropclipSelectedTemplateIds.add(t.id));
      }

      $$('.dropclip-tpl-check').forEach(chk => {
        chk.checked = dropclipSelectedTemplateIds.has(chk.dataset.tplId);
      });
      updateDropClipTemplateCountBadge();
    };
  }

  const clearAllBtn = $('#btn-dropclip-tpl-clear-all');
  if (clearAllBtn) {
    clearAllBtn.onclick = () => {
      if (dropclipActiveFilter === 'frameless') {
        // Clear frameless templates only
        DROPCLIP_NOFRAME_TEMPLATES.forEach(t => {
          if (t.category === 'frameless') dropclipSelectedTemplateIds.delete(t.id);
        });
      } else if (dropclipActiveFilter === 'boxed') {
        // Clear boxed templates only
        DROPCLIP_NOFRAME_TEMPLATES.forEach(t => {
          if (t.category === 'boxed') dropclipSelectedTemplateIds.delete(t.id);
        });
      } else {
        dropclipSelectedTemplateIds.clear();
      }

      // Keep at least current active preview template if nothing left
      if (dropclipSelectedTemplateIds.size === 0) {
        dropclipSelectedTemplateIds.add(dropclipActivePreviewTemplateId);
      }

      $$('.dropclip-tpl-check').forEach(chk => {
        chk.checked = dropclipSelectedTemplateIds.has(chk.dataset.tplId);
      });
      updateDropClipTemplateCountBadge();
    };
  }

  // Quick prompt pills
  $$('.dropclip-pill-btn').forEach(btn => {
    btn.onclick = () => {
      const tag = btn.dataset.tag;
      const kwInput = $('#dropclip-keywords');
      if (kwInput && tag) {
        const cur = kwInput.value.trim();
        kwInput.value = cur ? `${cur}, ${tag}` : tag;
        kwInput.focus();
      }
    };
  });

  const genBtn = $('#btn-dropclip-generate');
  if (genBtn) genBtn.onclick = () => startDropClipCreation();

  const downloadAllBtn = $('#btn-dropclip-download-all');
  if (downloadAllBtn) downloadAllBtn.onclick = () => downloadAllDropClips();

  // Studio Live Canvas Controls (Play/Pause, Restart, Scrubber)
  const canvasPlayBtn = $('#dropclip-canvas-play');
  const canvasRestartBtn = $('#dropclip-canvas-restart');
  const canvasScrubber = $('#dropclip-canvas-scrub');
  const player = $('#dropclip-video-player');

  if (canvasPlayBtn && player) {
    canvasPlayBtn.onclick = (e) => {
      e.stopPropagation();
      if (player.paused) {
        player.play().catch(() => {});
        canvasPlayBtn.textContent = 'Pause';
        canvasPlayBtn.classList.add('canvas-play');
      } else {
        player.pause();
        canvasPlayBtn.textContent = 'Play';
        canvasPlayBtn.classList.remove('canvas-play');
      }
    };
  }

  if (canvasRestartBtn && player) {
    canvasRestartBtn.onclick = (e) => {
      e.stopPropagation();
      player.currentTime = 0;
      player.play().catch(() => {});
      if (canvasPlayBtn) {
        canvasPlayBtn.textContent = 'Pause';
        canvasPlayBtn.classList.add('canvas-play');
      }
    };
  }

  if (canvasScrubber && player) {
    canvasScrubber.oninput = (e) => {
      e.stopPropagation();
      player.currentTime = parseFloat(canvasScrubber.value);
    };
  }

  window.handleDropClipVideo = handleDropClipVideo;
  window.startDropClipCreation = startDropClipCreation;
}

function handleDropClipVideo(file) {
  if (!file) return;
  addDropClipFiles([file]);
}

function clearDropClipVideo(skipArrayReset = false) {
  if (!skipArrayReset) {
    dropclipFootageList.forEach(item => {
      try { URL.revokeObjectURL(item.url); } catch (_) {}
    });
    dropclipFootageList = [];
    dropclipActiveClipIndex = 0;
  }
  dropclipVideoFile = null;
  dropclipVideoUrl = null;
  dropclipVideoDuration = 0;

  const player = $('#dropclip-video-player');
  if (player) {
    player.pause();
    player.src = '';
    player.muted = true;
    player.defaultMuted = true;
    player.volume = 0;
  }

  const previewWrap = $('#dropclip-preview-wrap');
  if (previewWrap) previewWrap.classList.add('hidden');

  const zoneEmpty = $('#dropclip-zone-empty');
  if (zoneEmpty) zoneEmpty.classList.remove('hidden');

  const vCard = $('#dropclip-card-video');
  if (vCard) vCard.classList.remove('has-preview');

  const clearBtn = $('#btn-dropclip-clear-video');
  if (clearBtn) clearBtn.classList.add('hidden');

  const nameEl = $('#dropclip-file-name');
  if (nameEl) nameEl.textContent = 'ยังไม่ได้เลือกคลิป';
  const durEl = $('#dropclip-file-dur');
  if (durEl) durEl.textContent = 'ความยาว: 0.0s';
  const resEl = $('#dropclip-file-res');
  if (resEl) resEl.textContent = 'ความชัด: 1080×1920';
  const timeEl = $('#dropclip-canvas-time');
  if (timeEl) timeEl.textContent = '0.0s / 0.0s';
  const scrub = $('#dropclip-canvas-scrub');
  if (scrub) scrub.value = 0;

  const fileInput = $('#dropclip-file-input');
  if (fileInput) fileInput.value = '';

  const statusBadge = $('#dropclip-dashboard-status');
  if (statusBadge) {
    statusBadge.textContent = 'รอเลือกคลิปฟุตเทจ';
    statusBadge.className = 'batch-summary-badge';
  }

  renderDropClipFootageStrip();
}

function setDropClipStage(stepNum, progressPct, text) {
  const progressBar = $('#dropclip-progress-bar-fill');
  if (progressBar) progressBar.style.width = `${progressPct}%`;

  const progressText = $('#dropclip-progress-text');
  if (progressText) progressText.textContent = text;

  $$('.dropclip-stage-chips .stage-chip').forEach(chip => {
    const s = Number(chip.dataset.step);
    chip.classList.toggle('active', s === stepNum);
    chip.classList.toggle('done', s < stepNum);
  });
}

// THAI CANVAS WORD WRAPPING (Intl.Segmenter aware)
function wrapThaiCanvasText(ctx, text, maxWidth, maxLines = 3) {
  if (!text) return [''];
  const clean = String(text).replace(/[\r\n]+/g, ' ').trim();
  if (!clean) return [''];
  if (ctx.measureText(clean).width <= maxWidth) return [clean];

  if (typeof Intl !== 'undefined' && Intl.Segmenter) {
    try {
      const segmenter = new Intl.Segmenter('th', { granularity: 'word' });
      const words = [...segmenter.segment(clean)].map(s => s.segment);
      const lines = [];
      let curLine = '';
      for (const w of words) {
        const testLine = curLine ? (curLine + w) : w;
        if (ctx.measureText(testLine).width > maxWidth && curLine.trim().length > 0) {
          lines.push(curLine.trim());
          curLine = w;
        } else {
          curLine = testLine;
        }
      }
      if (curLine.trim()) lines.push(curLine.trim());
      return lines.slice(0, maxLines);
    } catch (_) {}
  }

  // Fallback: split by whitespace
  const words = clean.split(/\s+/);
  const lines = [];
  let curLine = '';
  for (const w of words) {
    const testLine = curLine ? (curLine + ' ' + w) : w;
    if (ctx.measureText(testLine).width > maxWidth && curLine.trim().length > 0) {
      lines.push(curLine.trim());
      curLine = w;
    } else {
      curLine = testLine;
    }
  }
  if (curLine.trim()) lines.push(curLine.trim());
  return lines.length ? lines.slice(0, maxLines) : [clean];
}

function drawCanvasBadge(ctx, text, cx, y, bg, color, outHeight, font) {
  ctx.save();
  const isVertical = outHeight >= 1200;
  const bFontSize = isVertical ? Math.max(22, Math.round(outHeight * 0.021)) : Math.max(16, Math.round(outHeight * 0.026));
  ctx.font = `800 ${bFontSize}px "${font}", sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const metrics = ctx.measureText(text);
  const bw = Math.round(metrics.width + bFontSize * 1.4);
  const bh = Math.round(bFontSize * 1.8);

  ctx.fillStyle = bg;
  ctx.beginPath();
  ctx.roundRect(cx - bw / 2, y, bw, bh, Math.round(bh / 2));
  ctx.fill();

  ctx.fillStyle = color;
  ctx.fillText(text, cx, y + bh / 2 + 1);
  ctx.restore();
  return { width: bw, height: bh };
}

// CANVAS DRAWING: 18 HIGH-IMPACT TIKTOK/REELS HEADER STYLES (10 FRAMELESS + 8 BOXED)
function drawDropClipCanvasHeader(ctx, templateId, headerText, badgeText, outWidth, outHeight, font) {
  if (!headerText) return;
  const isVertical = (outHeight / outWidth) >= 1.2;

  // Prominent headline sizing for TikTok / Reels mobile readability
  let titleFontSize = isVertical ? Math.round(outHeight * 0.048) : Math.round(outHeight * 0.062);
  const maxTitleWidth = Math.round(outWidth * 0.84);

  // Measure and wrap Thai text nicely across 1-3 lines
  ctx.font = `900 ${titleFontSize}px "${font}", sans-serif`;
  let lines = wrapThaiCanvasText(ctx, headerText, maxTitleWidth, 3);

  // If any line still overflows max width, shrink font size smoothly
  for (let attempt = 0; attempt < 5; attempt++) {
    const widest = Math.max(...lines.map(l => ctx.measureText(l).width));
    if (widest > maxTitleWidth && titleFontSize > Math.round(outHeight * 0.034)) {
      titleFontSize = Math.round(titleFontSize * (maxTitleWidth / widest) * 0.96);
      ctx.font = `900 ${titleFontSize}px "${font}", sans-serif`;
      lines = wrapThaiCanvasText(ctx, headerText, maxTitleWidth, 3);
    } else {
      break;
    }
  }

  const lineH = Math.round(titleFontSize * 1.24);
  const strokeW = Math.max(2, Math.round(titleFontSize * 0.045));

  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  if (templateId && templateId.startsWith('frameless-')) {
    // ==========================================
    // 10 FRAMELESS HEADERS (NO BACKGROUND BOX)
    // ==========================================
    let badgeH = 0;
    const badgeY = Math.round(outHeight * 0.048);

    if (badgeText) {
      let bBg = '#ef4444', bFg = '#ffffff';
      if (templateId === 'frameless-impact-yellow') { bBg = '#000000'; bFg = '#fde047'; }
      else if (templateId === 'frameless-pure-white') { bBg = 'rgba(0,0,0,0.75)'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-fire-gradient') { bBg = '#dc2626'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-neon-cyan') { bBg = '#06b6d4'; bFg = '#080f1a'; }
      else if (templateId === 'frameless-tiktok-duo') { bBg = '#fde047'; bFg = '#000000'; }
      else if (templateId === 'frameless-flame-line') { bBg = '#f97316'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-hot-pink') { bBg = '#ec4899'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-lime-flash') { bBg = '#84cc16'; bFg = '#000000'; }
      else if (templateId === 'frameless-luxury-gold') { bBg = '#f59e0b'; bFg = '#000000'; }
      else if (templateId === 'frameless-breaking-red') { bBg = '#dc2626'; bFg = '#ffffff'; }

      const bInfo = drawCanvasBadge(ctx, badgeText, outWidth / 2, badgeY, bBg, bFg, outHeight, font);
      badgeH = bInfo.height;
    }

    const titleStartY = badgeText ? (badgeY + badgeH + Math.round(outHeight * 0.022)) : Math.round(outHeight * 0.062);

    ctx.font = `900 ${titleFontSize}px "${font}", sans-serif`;
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;
    ctx.lineWidth = strokeW;

    lines.forEach((line, idx) => {
      const lineY = titleStartY + (idx * lineH) + (titleFontSize * 0.45);

      // Stroke
      ctx.strokeStyle = (templateId === 'frameless-breaking-red') ? '#991b1b' : '#000000';
      ctx.shadowColor = 'rgba(0, 0, 0, 0.9)';
      ctx.shadowBlur = 12;
      ctx.strokeText(line, outWidth / 2, lineY);
      ctx.shadowBlur = 0;

      // Fill & Effects
      if (templateId === 'frameless-impact-yellow') {
        ctx.fillStyle = '#fde047';
      } else if (templateId === 'frameless-pure-white') {
        ctx.fillStyle = '#ffffff';
      } else if (templateId === 'frameless-neon-cyan') {
        ctx.fillStyle = '#67e8f9';
        ctx.shadowColor = '#06b6d4';
        ctx.shadowBlur = 18;
      } else if (templateId === 'frameless-fire-gradient') {
        const fg = ctx.createLinearGradient(0, lineY - lineH * 0.4, 0, lineY + lineH * 0.4);
        fg.addColorStop(0, '#fef08a');
        fg.addColorStop(0.4, '#ea580c');
        fg.addColorStop(1, '#dc2626');
        ctx.fillStyle = fg;
      } else if (templateId === 'frameless-tiktok-duo') {
        ctx.fillStyle = (idx === 0 && lines.length > 1) ? '#ffffff' : '#fde047';
      } else if (templateId === 'frameless-flame-line') {
        ctx.fillStyle = '#ffffff';
      } else if (templateId === 'frameless-hot-pink') {
        ctx.fillStyle = '#f472b6';
        ctx.shadowColor = '#ec4899';
        ctx.shadowBlur = 16;
      } else if (templateId === 'frameless-lime-flash') {
        ctx.fillStyle = '#a3e635';
        ctx.shadowColor = '#84cc16';
        ctx.shadowBlur = 14;
      } else if (templateId === 'frameless-luxury-gold') {
        const gg = ctx.createLinearGradient(0, lineY - lineH * 0.4, 0, lineY + lineH * 0.4);
        gg.addColorStop(0, '#ffffff');
        gg.addColorStop(0.35, '#fef08a');
        gg.addColorStop(1, '#d97706');
        ctx.fillStyle = gg;
      } else if (templateId === 'frameless-breaking-red') {
        ctx.fillStyle = '#fde047';
      } else {
        ctx.fillStyle = '#ffffff';
      }

      ctx.fillText(line, outWidth / 2, lineY);
      ctx.shadowBlur = 0;

      // Underline for frameless-flame-line beneath the last line
      if (templateId === 'frameless-flame-line' && idx === lines.length - 1) {
        const textMetrics = ctx.measureText(line);
        const barW = Math.min(outWidth * 0.82, textMetrics.width + 24);
        const barH = Math.max(5, Math.round(outHeight * 0.004));
        const barY = lineY + Math.round(titleFontSize * 0.55);
        ctx.fillStyle = '#f97316';
        ctx.fillRect((outWidth - barW) / 2, barY, barW, barH);
      }
    });

  } else {
    // ==========================================
    // 8 BOXED BANNER HEADERS (ADAPTIVE CONTAINER)
    // ==========================================
    const headerBoxW = Math.round(outWidth * 0.90);
    const headerBoxX = (outWidth - headerBoxW) / 2;
    const headerBoxY = Math.round(outHeight * 0.040);
    const radius = templateId === 'duo-capsule-tag' ? 32 : (templateId === 'minimal-accent-underline' ? 10 : 16);

    const isBoxedVertical = isVertical;
    const bFontSize = isBoxedVertical ? Math.max(20, Math.round(outHeight * 0.019)) : Math.max(15, Math.round(outHeight * 0.024));
    const badgeH = badgeText ? Math.round(bFontSize * 1.8) : 0;
    const innerPadTop = Math.round(outHeight * 0.016);
    const innerPadBtm = Math.round(outHeight * 0.020);
    const gapBetweenBadgeAndTitle = badgeText ? Math.round(outHeight * 0.012) : 0;
    const contentH = badgeH + gapBetweenBadgeAndTitle + (lines.length * lineH);
    const headerBoxH = Math.max(Math.round(outHeight * 0.105), contentH + innerPadTop + innerPadBtm);

    // 1. Draw Box Background & Accent Borders
    if (templateId === 'bold-gold-banner') {
      ctx.fillStyle = 'rgba(15, 23, 42, 0.94)';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      // Outer thick gold line
      ctx.lineWidth = 5;
      ctx.strokeStyle = '#f59e0b';
      ctx.stroke();

      // Inner subtle gold line
      ctx.beginPath();
      ctx.roundRect(headerBoxX + 4, headerBoxY + 4, headerBoxW - 8, headerBoxH - 8, radius - 4);
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = '#fbbf24';
      ctx.stroke();

    } else if (templateId === 'neon-cyber-glow') {
      ctx.fillStyle = 'rgba(8, 15, 26, 0.94)';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.shadowColor = '#06b6d4';
      ctx.shadowBlur = 22;
      ctx.lineWidth = 4;
      ctx.strokeStyle = '#06b6d4';
      ctx.stroke();
      ctx.shadowBlur = 0;

    } else if (templateId === 'comic-pop-black') {
      ctx.fillStyle = '#000000';
      ctx.beginPath();
      ctx.roundRect(headerBoxX + 6, headerBoxY + 6, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.fillStyle = '#fde047';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.lineWidth = 5;
      ctx.strokeStyle = '#000000';
      ctx.stroke();

    } else if (templateId === 'minimal-accent-underline') {
      ctx.fillStyle = 'rgba(18, 18, 24, 0.94)';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      const gradLine = ctx.createLinearGradient(headerBoxX, 0, headerBoxX + headerBoxW, 0);
      gradLine.addColorStop(0, '#f97316');
      gradLine.addColorStop(0.5, '#ef4444');
      gradLine.addColorStop(1, '#ec4899');
      ctx.fillStyle = gradLine;
      ctx.fillRect(headerBoxX, headerBoxY + headerBoxH - 6, headerBoxW, 6);

    } else if (templateId === 'glass-frost-luxury') {
      ctx.fillStyle = 'rgba(255, 255, 255, 0.22)';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.lineWidth = 2.5;
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.85)';
      ctx.stroke();

    } else if (templateId === 'gradient-fire-badge') {
      const fireGrad = ctx.createLinearGradient(headerBoxX, headerBoxY, headerBoxX + headerBoxW, headerBoxY + headerBoxH);
      fireGrad.addColorStop(0, '#dc2626');
      fireGrad.addColorStop(0.5, '#ea580c');
      fireGrad.addColorStop(1, '#f59e0b');
      ctx.fillStyle = fireGrad;
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.lineWidth = 4;
      ctx.strokeStyle = '#fde047';
      ctx.stroke();

    } else if (templateId === 'duo-capsule-tag') {
      ctx.fillStyle = 'rgba(25, 12, 45, 0.94)';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.shadowColor = '#a855f7';
      ctx.shadowBlur = 18;
      ctx.lineWidth = 4;
      ctx.strokeStyle = '#a855f7';
      ctx.stroke();
      ctx.shadowBlur = 0;

    } else {
      // breaking-broadcast-line (default)
      ctx.fillStyle = '#991b1b';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, 8);
      ctx.fill();

      ctx.fillStyle = '#fbbf24';
      ctx.fillRect(headerBoxX, headerBoxY, headerBoxW, 5);
      ctx.fillRect(headerBoxX, headerBoxY + headerBoxH - 5, headerBoxW, 5);
    }

    // 2. Draw Badge inside Box
    const badgeBoxY = headerBoxY + innerPadTop;
    if (badgeText) {
      if (templateId === 'bold-gold-banner') {
        drawCanvasBadge(ctx, `★ ${badgeText} ★`, outWidth / 2, badgeBoxY, '#ef4444', '#ffffff', outHeight, font);
      } else if (templateId === 'neon-cyber-glow') {
        drawCanvasBadge(ctx, badgeText, outWidth / 2, badgeBoxY, '#06b6d4', '#080f1a', outHeight, font);
      } else if (templateId === 'comic-pop-black') {
        drawCanvasBadge(ctx, `💥 ${badgeText}`, outWidth / 2, badgeBoxY, '#000000', '#fde047', outHeight, font);
      } else if (templateId === 'minimal-accent-underline') {
        drawCanvasBadge(ctx, `🔥 ${badgeText}`, outWidth / 2, badgeBoxY, '#f97316', '#ffffff', outHeight, font);
      } else if (templateId === 'glass-frost-luxury') {
        drawCanvasBadge(ctx, `✨ ${badgeText}`, outWidth / 2, badgeBoxY, 'rgba(255,255,255,0.35)', '#ffffff', outHeight, font);
      } else if (templateId === 'gradient-fire-badge') {
        drawCanvasBadge(ctx, `🚨 ${badgeText}`, outWidth / 2, badgeBoxY, '#ffffff', '#dc2626', outHeight, font);
      } else if (templateId === 'duo-capsule-tag') {
        drawCanvasBadge(ctx, `💜 ${badgeText}`, outWidth / 2, badgeBoxY, '#ec4899', '#ffffff', outHeight, font);
      } else {
        drawCanvasBadge(ctx, `🔴 ${badgeText}`, outWidth / 2, badgeBoxY, '#fbbf24', '#7f1d1d', outHeight, font);
      }
    }

    // 3. Draw Title Lines inside Box
    const boxTitleStartY = badgeText ? (badgeBoxY + badgeH + gapBetweenBadgeAndTitle) : (headerBoxY + innerPadTop + 6);

    ctx.font = `900 ${titleFontSize}px "${font}", sans-serif`;
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;

    lines.forEach((line, idx) => {
      const lineY = boxTitleStartY + (idx * lineH) + (titleFontSize * 0.45);

      if (templateId === 'bold-gold-banner') {
        ctx.fillStyle = '#fef08a';
        ctx.shadowColor = 'rgba(0,0,0,0.85)';
        ctx.shadowBlur = 6;
      } else if (templateId === 'neon-cyber-glow') {
        ctx.fillStyle = '#ffffff';
        ctx.shadowColor = '#06b6d4';
        ctx.shadowBlur = 12;
      } else if (templateId === 'comic-pop-black') {
        ctx.fillStyle = '#000000';
        ctx.shadowBlur = 0;
      } else if (templateId === 'minimal-accent-underline' || templateId === 'glass-frost-luxury' || templateId === 'gradient-fire-badge' || templateId === 'duo-capsule-tag' || templateId === 'breaking-broadcast-line') {
        ctx.fillStyle = '#ffffff';
        ctx.shadowColor = 'rgba(0,0,0,0.85)';
        ctx.shadowBlur = 6;
      } else {
        ctx.fillStyle = '#ffffff';
      }

      ctx.fillText(line, outWidth / 2, lineY);
      ctx.shadowBlur = 0;
    });
  }

  ctx.restore();
}

// SUBTITLE TIMINGS & RENDERING (MATCHING MENU 3 "ตัดต่อแบบเดี่ยว")
function prepareDropClipSceneTimings(scenes, totalDuration) {
  if (!Array.isArray(scenes) || !scenes.length) return [];
  const dur = (totalDuration && totalDuration > 0) ? totalDuration : (scenes.length * 4.0);

  const lengths = scenes.map(s => {
    let txt = (s.full_narration || s.narration || (s.line_top + ' ' + s.line_bottom) || '').trim();
    if (!txt) txt = 'ซับไตเติลพากย์ AI';
    s.narration = txt;
    s.full_narration = txt;
    if (!s.line_top || !s.line_bottom) {
      const sp = splitSubtitleIntoTwoLines(txt);
      s.line_top = s.line_top || sp.top || '';
      s.line_bottom = s.line_bottom || sp.bottom || '';
    }
    return Math.max(10, txt.length);
  });

  const totalChars = lengths.reduce((a, b) => a + b, 0);
  let curStart = 0;
  for (let i = 0; i < scenes.length; i++) {
    const isLast = (i === scenes.length - 1);
    const weight = lengths[i] / totalChars;
    const sceneDur = isLast ? Math.max(0.8, dur - curStart) : (weight * dur);
    scenes[i].start = curStart;
    scenes[i].end = isLast ? dur : (curStart + sceneDur);
    curStart = scenes[i].end;
  }
  return scenes;
}

function buildDropClipSubtitleScenes(fullText, totalDuration) {
  if (!fullText) fullText = 'สินค้าคุณภาพพรีเมียม โปรแรงลดพิเศษวันนี้ จัดส่งฟรีทั่วประเทศ';
  const clean = String(fullText).replace(/[\r]+/g, '').trim();
  let rawChunks = clean.split(/[\n\.\!\?]+/g).map(s => s.trim()).filter(Boolean);

  let refinedChunks = [];
  for (const chunk of rawChunks) {
    if (chunk.includes(' ')) {
      const spaceParts = chunk.split(/\s+/).filter(Boolean);
      let cur = '';
      for (const p of spaceParts) {
        if ((cur + ' ' + p).trim().length > 32 && cur.length >= 10) {
          refinedChunks.push(cur.trim());
          cur = p;
        } else {
          cur = cur ? (cur + ' ' + p) : p;
        }
      }
      if (cur.trim()) refinedChunks.push(cur.trim());
    } else if (chunk.length > 32) {
      if (typeof Intl !== 'undefined' && Intl.Segmenter) {
        try {
          const seg = new Intl.Segmenter('th', { granularity: 'word' });
          const words = [...seg.segment(chunk)].map(s => s.segment);
          let cur = '';
          for (const w of words) {
            if ((cur + w).length > 26 && cur.length >= 12) {
              refinedChunks.push(cur.trim());
              cur = w;
            } else {
              cur += w;
            }
          }
          if (cur.trim()) refinedChunks.push(cur.trim());
        } catch (_) {
          refinedChunks.push(chunk);
        }
      } else {
        refinedChunks.push(chunk);
      }
    } else {
      refinedChunks.push(chunk);
    }
  }
  if (!refinedChunks.length) refinedChunks = [clean];

  const scenes = refinedChunks.map(chunk => {
    const sp = splitSubtitleIntoTwoLines(chunk);
    return {
      narration: chunk,
      full_narration: chunk,
      line_top: sp.top,
      line_bottom: sp.bottom
    };
  });

  return prepareDropClipSceneTimings(scenes, totalDuration);
}

function drawDropClipCanvasSubtitles(ctx, curScene, templateObj, outWidth, outHeight, font) {
  if (!curScene) return;
  let subTopRaw = (curScene.line_top || '').replace(/[\r\n]+/g, ' ').trim();
  let subBottomRaw = (curScene.line_bottom || '').replace(/[\r\n]+/g, ' ').trim();

  if (!subTopRaw && !subBottomRaw) {
    const rawNarr = (curScene.narration || curScene.full_narration || '').trim();
    if (rawNarr) {
      const sp = splitSubtitleIntoTwoLines(rawNarr);
      subTopRaw = sp.top || '';
      subBottomRaw = sp.bottom || '';
    }
  }

  if (!subTopRaw && !subBottomRaw) return;

  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  const isVertical = (outHeight / outWidth) >= 1.2;
  let topFontSize = isVertical ? Math.round(outHeight * 0.027) : Math.round(outHeight * 0.040);
  let bottomFontSize = isVertical ? Math.round(outHeight * 0.034) : Math.round(outHeight * 0.048);
  const maxAllowW = Math.round(outWidth * 0.88);

  // Measure and dynamically shrink if too wide
  if (subTopRaw) {
    ctx.font = `bold ${topFontSize}px "${font}", sans-serif`;
    let topW = ctx.measureText(subTopRaw).width;
    if (topW > maxAllowW) {
      topFontSize = Math.max(Math.round(outHeight * 0.016), Math.round(topFontSize * (maxAllowW / topW)));
    }
  }

  if (subBottomRaw) {
    ctx.font = `900 ${bottomFontSize}px "${font}", sans-serif`;
    let botW = ctx.measureText(subBottomRaw).width;
    if (botW > maxAllowW) {
      bottomFontSize = Math.max(Math.round(outHeight * 0.018), Math.round(bottomFontSize * (maxAllowW / botW)));
    }
  }

  const lineGap = Math.round(Math.max(topFontSize, bottomFontSize) * 1.35);
  // Lock subtitle bottom edge to 11.5% from bottom (matching preview dropclip-overlay-subtitles bottom: 11.5% exactly)
  const bottomEdgeY = Math.round(outHeight * 0.885);
  const bottomY = subBottomRaw ? Math.round(bottomEdgeY - (bottomFontSize * 0.5)) : bottomEdgeY;
  const topY = subTopRaw ? (subBottomRaw ? Math.round(bottomY - lineGap) : bottomY) : bottomY;

  // Draw Line Top (White, bold, modern drop shadow)
  if (subTopRaw) {
    ctx.save();
    ctx.font = `bold ${topFontSize}px "${font}", sans-serif`;
    ctx.shadowColor = 'rgba(0, 0, 0, 0.95)';
    ctx.shadowBlur = Math.round(topFontSize * 0.22);
    ctx.shadowOffsetY = Math.round(topFontSize * 0.08);
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;
    ctx.lineWidth = Math.max(1.5, Math.round(topFontSize * 0.04));
    ctx.strokeStyle = 'rgba(0, 0, 0, 0.85)';
    ctx.strokeText(subTopRaw, outWidth / 2, topY);
    ctx.fillStyle = '#ffffff';
    ctx.fillText(subTopRaw, outWidth / 2, topY);
    ctx.restore();
  }

  // Draw Line Bottom (Accent / Yellow, 900 weight, modern drop shadow)
  if (subBottomRaw) {
    ctx.save();
    ctx.font = `900 ${bottomFontSize}px "${font}", sans-serif`;
    ctx.shadowColor = 'rgba(0, 0, 0, 0.95)';
    ctx.shadowBlur = Math.round(bottomFontSize * 0.25);
    ctx.shadowOffsetY = Math.round(bottomFontSize * 0.09);
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;
    ctx.lineWidth = Math.max(1.8, Math.round(bottomFontSize * 0.045));
    ctx.strokeStyle = 'rgba(0, 0, 0, 0.85)';
    ctx.strokeText(subBottomRaw, outWidth / 2, bottomY);
    ctx.fillStyle = templateObj?.subColor || '#fde047';
    ctx.fillText(subBottomRaw, outWidth / 2, bottomY);
    ctx.restore();
  }

  ctx.restore();
}

async function startDropClipCreation() {
  if (dropclipIsRunning) return;

  const activePool = dropclipFootageList.filter(f => f.isSelected !== false);
  if (!activePool.length) {
    toast('กรุณาเลือกหรือเพิ่มคลิปวิดีโอในคลังฟุตเทจอย่างน้อย 1 คลิปครับ');
    return;
  }

  const keywords = $('#dropclip-keywords')?.value?.trim();
  if (!keywords) {
    toast('กรุณาระบุคีย์เวิร์ดหรือจุดขายที่ต้องการให้ AI พูด');
    $('#dropclip-keywords')?.focus();
    return;
  }

  const clipCount = Number($('#dropclip-count')?.value) || 6;
  const durVal = Number($('#dropclip-duration-val')?.value) || 20;
  const durUnit = Number($('#dropclip-duration-unit')?.value) || 1;
  const targetDuration = durVal * durUnit;

  const checkedVoices = Array.from($$('.dropclip-voice-check:checked')).map(el => el.value);
  if (!checkedVoices.length) {
    toast('เลือกเสียงพากย์อย่างน้อย 1 เสียง');
    return;
  }

  // Determine allowed templates: ONLY use templates that are currently selected in dropclipSelectedTemplateIds
  let chosenTemplates = [];
  if (dropclipSelectedTemplateIds.size > 0) {
    chosenTemplates = Array.from(dropclipSelectedTemplateIds);
  } else if (dropclipActiveFilter === 'frameless') {
    chosenTemplates = DROPCLIP_NOFRAME_TEMPLATES.filter(t => t.category === 'frameless').map(t => t.id);
  } else if (dropclipActiveFilter === 'boxed') {
    chosenTemplates = DROPCLIP_NOFRAME_TEMPLATES.filter(t => t.category === 'boxed').map(t => t.id);
  } else {
    chosenTemplates = DROPCLIP_NOFRAME_TEMPLATES.map(t => t.id);
  }

  const voiceTone = $('#dropclip-voice-tone')?.value || 'fast_crisp';
  const voiceSpeed = $('#dropclip-voice-speed')?.value || '1.15x';
  const font = $('#dropclip-font')?.value || 'Kanit';

  dropclipIsRunning = true;
  dropclipCompletedClips = [];

  const genBtn = $('#btn-dropclip-generate');
  if (genBtn) {
    genBtn.disabled = true;
    genBtn.innerHTML = '⏳ กำลังวิเคราะห์และตัดคลิป AI...';
  }

  const statusBadge = $('#dropclip-dashboard-status');
  if (statusBadge) {
    statusBadge.textContent = `กำลังสร้าง ${clipCount} รูปแบบ`;
    statusBadge.className = 'batch-summary-badge';
  }

  const progressBox = $('#dropclip-progress-box');
  if (progressBox) progressBox.classList.remove('hidden');

  const emptyCard = $('#dropclip-results-empty');
  if (emptyCard) emptyCard.classList.add('hidden');

  const resultsGrid = $('#dropclip-results-grid');
  if (resultsGrid) {
    resultsGrid.innerHTML = '';
    resultsGrid.classList.remove('hidden');
  }

  try {
    // 1. CALL REMIX PLAN API
    setDropClipStage(1, 10, `กำลังวิเคราะห์วิดีโอและวางแผนคลิป ${clipCount} รูปแบบ (Headers, สคริปต์, มุมเล่า)...`);

    const planRes = await fetch('/api/dropclip/remix-plan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        clip_count: clipCount,
        target_duration: targetDuration,
        video_duration: dropclipVideoDuration || 30,
        keywords,
        tone: voiceTone,
        voices: checkedVoices,
        templates: chosenTemplates
      })
    });

    if (!planRes.ok) {
      const err = await planRes.json().catch(() => ({}));
      throw new Error(err.error || `Remix plan failed (${planRes.status})`);
    }

    const planData = await planRes.json();
    const variations = planData.variations || [];
    if (!variations.length) throw new Error('ไม่พบข้อมูลรูปแบบคลิปจากระบบ AI');

        // Preload all selected video elements for timeline slicing & transitions
    const footagesToLoad = (activePool.length === 1)
      ? [activePool[0], activePool[0]] // duplicate single clip so looping crossfade has 2 independent video elements
      : activePool;

    const loadedFootages = await Promise.all(footagesToLoad.map(async (item) => {
      const el = document.createElement('video');
      el.crossOrigin = 'anonymous';
      el.muted = true;
      el.defaultMuted = true;
      el.volume = 0;
      el.playsInline = true;
      el.src = item.url;
      await new Promise((resolve) => {
        el.onloadeddata = resolve;
        el.onerror = resolve;
        el.load();
      });
      return { item, el };
    }));

    // Multi-voice quota exhaustion tracker
    const exhaustedVoices = new Set();

    // 2. PROCESS EACH VARIATION
    for (let i = 0; i < variations.length; i++) {
      const v = variations[i];
      const stepPct = Math.round(15 + (i / variations.length) * 80);

      // Stage 2: Voice & Subtitles with multi-voice quota fallback
      let availableVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
      if (!availableVoices.length) {
        // All selected voices have run out of quota!
        const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\n\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียงภาษาไทยอื่น)`;
        alert(alertMsg);
        toast(`⚠️ เสียงพากย์ทั้งหมดหมดโควตาแล้ว`);
        throw new Error('QUOTA_ALL_EXHAUSTED');
      }

      // Determine starting candidate voice from available selected voices
      let targetVoice = v.voice_name;
      if (!targetVoice || exhaustedVoices.has(targetVoice) || !availableVoices.includes(targetVoice)) {
        targetVoice = availableVoices[i % availableVoices.length];
      }

      let ttsData = null;
      let synthesizeSuccess = false;

      while (!synthesizeSuccess) {
        availableVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
        if (!availableVoices.length) {
          const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\n\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียงภาษาไทยอื่น)`;
          alert(alertMsg);
          toast(`⚠️ เสียงพากย์ทั้งหมดหมดโควตาแล้ว`);
          throw new Error('QUOTA_ALL_EXHAUSTED');
        }

        if (exhaustedVoices.has(targetVoice) || !availableVoices.includes(targetVoice)) {
          targetVoice = availableVoices[0];
        }

        setDropClipStage(2, stepPct, `[${v.version_name}] กำลังสังเคราะห์เสียงพากย์ (${targetVoice}) และซับไตเติล...`);

        try {
          const ttsRes = await fetch('/api/video/generate-voice-subtitles', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              text: v.script_text,
              topic: v.header_top,
              duration: targetDuration,
              voice_name: targetVoice,
              tone_style: voiceTone,
              speed_rate: voiceSpeed,
              narration_mode: 'continuous',
              language: 'th',
              strict_voice: true
            })
          });

          if (!ttsRes.ok) {
            const errJson = await ttsRes.json().catch(() => ({}));
            console.warn(`[DropClip] Voice '${targetVoice}' error (${ttsRes.status}):`, errJson);
            exhaustedVoices.add(targetVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(`⚠️ เสียง ${targetVoice} ใช้งานไม่ได้ สลับไปใช้เสียง ${nextVoices[0]} แทน...`);
              targetVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) ไม่สามารถใช้งานได้\n\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียง Microsoft Edge)`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }

          ttsData = await ttsRes.json();
          if (ttsData.quota_exhausted || ttsData.both_models_failed) {
            exhaustedVoices.add(targetVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(`⚠️ เสียง ${targetVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง ${nextVoices[0]} ที่เลือกไว้แทน...`);
              targetVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\n\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }

          synthesizeSuccess = true;
          v.voice_name = targetVoice; // Update variation with actual successful voice
        } catch (callErr) {
          if (callErr.message === 'QUOTA_ALL_EXHAUSTED') {
            throw callErr;
          }
          const isQuota = callErr.message && (callErr.message.includes('QUOTA') || callErr.message.includes('429') || callErr.message.includes('ไม่ตอบสนอง') || callErr.message.toLowerCase().includes('quota') || callErr.message.includes('ResourceExhausted'));
          if (isQuota) {
            exhaustedVoices.add(targetVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(`⚠️ เสียง ${targetVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง ${nextVoices[0]} ที่เลือกไว้แทน...`);
              targetVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\n\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }
          throw callErr;
        }
      }
      const actualDur = Number(ttsData.audio_duration) || targetDuration;
      let scenes = ttsData.scenes || [];
      if (!Array.isArray(scenes) || scenes.length === 0) {
        scenes = buildDropClipSubtitleScenes(v.script_text || v.script_snippet, actualDur);
      } else {
        prepareDropClipSceneTimings(scenes, actualDur);
      }

      // Stage 3 & 4: Assemble on Canvas
      setDropClipStage(3, stepPct + 5, `[${v.version_name}] ประกอบ Header "${v.header_top}" และตัดท่อนวิดีโอ (เริ่มที่ ${v.video_start_time}s)...`);

      // Decode audio
      const audioRes = await fetch(`data:${ttsData.mime_type};base64,${ttsData.audio_base64}`);
      const audioArrayBuf = await audioRes.arrayBuffer();
      const tempActx = new (window.AudioContext || window.webkitAudioContext)();
      const audioBuffer = await tempActx.decodeAudioData(audioArrayBuf);
      tempActx.close();

      // Stage 5: Render Canvas to MP4
      setDropClipStage(4, stepPct + 10, `[${v.version_name}] กำลังบันทึกและแปลงเป็น MP4...`);

      const outWidth = dropclipSelectedResolution.width || 1080;
      const outHeight = dropclipSelectedResolution.height || 1920;
      const fps = 30;

      const offCanvas = document.createElement('canvas');
      offCanvas.width = outWidth;
      offCanvas.height = outHeight;
      const ctx = offCanvas.getContext('2d', { alpha: false });

      const canvasStream = offCanvas.captureStream(fps);
      let combinedStream = canvasStream;
      let audioCtx = null;
      let audioSource = null;

      if (audioBuffer) {
        try {
          audioCtx = new (window.AudioContext || window.webkitAudioContext)({
            sampleRate: audioBuffer.sampleRate || 48000
          });
          const dest = audioCtx.createMediaStreamDestination();
          audioSource = audioCtx.createBufferSource();
          audioSource.buffer = audioBuffer;
          audioSource.connect(dest);
          combinedStream = new MediaStream([
            ...canvasStream.getVideoTracks(),
            ...dest.stream.getAudioTracks()
          ]);
        } catch (e) {
          console.warn('Audio stream mix notice:', e);
        }
      }

      let chosenMime = 'video/webm';
      const mimeCandidates = ['video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm'];
      for (const m of mimeCandidates) {
        if (typeof MediaRecorder !== 'undefined' && MediaRecorder.isTypeSupported(m)) {
          chosenMime = m;
          break;
        }
      }

      const recorder = new MediaRecorder(combinedStream, {
        mimeType: chosenMime,
        videoBitsPerSecond: 6_000_000
      });

      const chunks = [];
      recorder.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) chunks.push(e.data);
      };

      const recordPromise = new Promise((resolve, reject) => {
        recorder.onstop = () => {
          const blob = new Blob(chunks, { type: chosenMime });
          resolve(blob);
        };
        recorder.onerror = reject;
      });

            // Build multi-footage timeline slices for this variation
      const slices = buildFootageTimelineSlices(loadedFootages, actualDur, i);

      // Start initial slice video
      if (slices.length > 0 && slices[0].footage && slices[0].footage.el) {
        slices[0].footage.el.currentTime = slices[0].clipStartTime;
        slices[0].footage.el.play().catch(() => {});
      }

      recorder.start(100);
      if (audioSource) audioSource.start(0);

      const startTime = performance.now();
      const currentTemplateId = v.template_style || chosenTemplates[i % chosenTemplates.length] || 'bold-gold-banner';
      const templateObj = DROPCLIP_NOFRAME_TEMPLATES.find(t => t.id === currentTemplateId) || DROPCLIP_NOFRAME_TEMPLATES[0];

      // Render loop
      await new Promise((resolve) => {
        function drawFrame(now) {
          const elapsed = (now - startTime) / 1000;
          if (elapsed >= actualDur) {
            resolve();
            return;
          }

          // 1. DYNAMIC FOOTAGE RENDERING WITH TRANSITIONS & LOOPING
          renderTimelineFootageFrame(ctx, slices, elapsed, outWidth, outHeight);

          // Subtle top vignette to ensure Header pops over light footage
          const topGrad = ctx.createLinearGradient(0, 0, 0, Math.round(outHeight * 0.25));
          topGrad.addColorStop(0, 'rgba(0, 0, 0, 0.65)');
          topGrad.addColorStop(1, 'rgba(0, 0, 0, 0)');
          ctx.fillStyle = topGrad;
          ctx.fillRect(0, 0, outWidth, Math.round(outHeight * 0.25));

          // Subtle bottom vignette to ensure Subtitles pop over light footage
          const btmGrad = ctx.createLinearGradient(0, Math.round(outHeight * 0.68), 0, outHeight);
          btmGrad.addColorStop(0, 'rgba(0, 0, 0, 0)');
          btmGrad.addColorStop(1, 'rgba(0, 0, 0, 0.75)');
          ctx.fillStyle = btmGrad;
          ctx.fillRect(0, Math.round(outHeight * 0.68), outWidth, Math.round(outHeight * 0.32));

          // 2. HEADER TOP BOX (UNIQUE LINE / BORDER FOR EACH TEMPLATE)
          drawDropClipCanvasHeader(ctx, currentTemplateId, v.header_top, v.badge_text, outWidth, outHeight, font);

          // 3. SUBTITLES (2 LINES CENTERED AT BOTTOM WITH CONTRAST STROKE - MENU 3 STYLE)
          const curScene = scenes.find(s => elapsed >= s.start && elapsed < s.end) || scenes[scenes.length - 1];
          if (curScene) {
            drawDropClipCanvasSubtitles(ctx, curScene, templateObj, outWidth, outHeight, font);
          }

          requestAnimationFrame(drawFrame);
        }
        requestAnimationFrame(drawFrame);
      });

      loadedFootages.forEach(f => {
        try { f.el.pause(); } catch (_) {}
      });
      recorder.stop();
      if (audioCtx) {
        try { audioCtx.close(); } catch (_) {}
      }

      const webmBlob = await recordPromise;

      setDropClipStage(4, stepPct + 12, `[${v.version_name}] กำลังแปลงไฟล์เป็น MP4 แท้ (H.264 / AAC 192k)...`);

      // Convert WebM to genuine MP4 via FFmpeg backend
      const reader = new FileReader();
      const dataUrl = await new Promise((res) => {
        reader.onloadend = () => res(reader.result);
        reader.readAsDataURL(webmBlob);
      });

      let finalMp4Url = null;
      let finalMp4Blob = null;
      try {
        const convRes = await fetch('/api/video/convert-mp4', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ video_data_url: dataUrl })
        });
        if (convRes.ok) {
          finalMp4Blob = await convRes.blob();
          finalMp4Url = URL.createObjectURL(finalMp4Blob);
        } else {
          const err = await convRes.json().catch(() => ({}));
          console.warn('MP4 conversion returned error:', err);
        }
      } catch (convErr) {
        console.warn('MP4 conversion fetch error:', convErr);
      }

      // If backend conversion failed, use webm blob URL directly
      if (!finalMp4Url) {
        finalMp4Blob = webmBlob;
        finalMp4Url = URL.createObjectURL(webmBlob);
      }

      const clipResult = {
        versionIndex: v.version_index,
        versionName: v.version_name,
        headerTop: v.header_top,
        badgeText: v.badge_text,
        voiceName: v.voice_name,
        templateStyle: currentTemplateId,
        templateName: templateObj.name,
        hookAngle: v.hook_angle,
        scriptSnippet: v.script_text,
        duration: actualDur,
        downloadUrl: finalMp4Url,
        blob: finalMp4Blob,
        filename: `DropClip_V${v.version_index}_${v.header_top.replace(/[^a-zA-Z0-9ก-๙]/g, '_').slice(0, 20)}.mp4`
      };

      dropclipCompletedClips.push(clipResult);
      renderDropClipCard(clipResult);
    }

    setDropClipStage(5, 100, `✨ สร้างคลิปครบทั้ง ${variations.length} รูปแบบเสร็จสมบูรณ์!`);

    if (statusBadge) {
      statusBadge.textContent = `เสร็จสมบูรณ์ (${dropclipCompletedClips.length} รูปแบบ)`;
      statusBadge.className = 'batch-summary-badge';
    }

    const downloadAllBtn = $('#btn-dropclip-download-all');
    if (downloadAllBtn) downloadAllBtn.classList.remove('hidden');

    toast(`สร้างคลิปเสร็จสมบูรณ์ครบทั้ง ${dropclipCompletedClips.length} รูปแบบแล้ว!`);

  } catch (err) {
    console.error('Drop clip error:', err);
    if (err.message === 'QUOTA_ALL_EXHAUSTED') {
      toast('⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกหมดโควตาแล้ว');
      if (statusBadge) {
        statusBadge.textContent = 'เสียงพากย์หมดโควตา';
        statusBadge.className = 'batch-summary-badge';
      }
    } else {
      toast(`เกิดข้อผิดพลาด: ${err.message}`);
      if (statusBadge) {
        statusBadge.textContent = 'เกิดข้อผิดพลาด';
        statusBadge.className = 'batch-summary-badge';
      }
    }
  } finally {
    dropclipIsRunning = false;
    if (genBtn) {
      genBtn.disabled = false;
      genBtn.innerHTML = '🚀 เริ่มวิเคราะห์และตัดคลิป AI (6 รูปแบบ)';
    }
  }
}

function renderDropClipCard(clip) {
  const grid = $('#dropclip-results-grid');
  if (!grid) return;

  const tpl = DROPCLIP_NOFRAME_TEMPLATES.find(t => t.id === clip.templateStyle) || DROPCLIP_NOFRAME_TEMPLATES[0];

  const card = document.createElement('div');
  card.className = 'dropclip-result-card';
  card.innerHTML = `
    <div class="dropclip-result-top">
      <span class="dropclip-ver-badge">${escapeHtml(clip.versionName)}</span>
      <span class="meta-badge" style="background:#e0e7ff; color:#3730a3; font-weight:700;">${escapeHtml(clip.templateName || tpl.name)}</span>
      <span class="dropclip-voice-badge">${escapeHtml(clip.voiceName)} • ${clip.duration.toFixed(1)}s</span>
    </div>
    <div class="dropclip-header-box" data-header-style="${escapeHtml(clip.templateStyle || 'bold-gold-banner')}">
      ${escapeHtml(clip.headerTop)}
    </div>
    <video class="dropclip-card-video" src="${clip.downloadUrl}" controls playsinline preload="metadata"></video>
    <div class="dropclip-script-snippet" title="${escapeHtml(clip.scriptSnippet)}">
      <b>${escapeHtml(clip.hookAngle)}:</b> ${escapeHtml(clip.scriptSnippet)}
    </div>
    <a href="${clip.downloadUrl}" download="${clip.filename}" class="dropclip-card-download">
      📥 ดาวน์โหลด ${escapeHtml(clip.versionName)} (.mp4)
    </a>
  `;
  grid.appendChild(card);
}

function downloadAllDropClips() {
  if (!dropclipCompletedClips.length) {
    toast('ไม่มีคลิปที่จะดาวน์โหลด');
    return;
  }
  dropclipCompletedClips.forEach((clip, idx) => {
    setTimeout(() => {
      const a = document.createElement('a');
      a.href = clip.downloadUrl;
      a.download = clip.filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    }, idx * 600);
  });
}
