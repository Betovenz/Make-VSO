batch_js = r'''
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
  { id: 'Puck', label: 'Puck (ชาย: กระฉับกระเฉง มีพลัง ครีเอเตอร์ • Google AI)', checked: true },
  { id: 'Charon', label: 'Charon (ชาย: นุ่ม ทุ้ม สุภาพ เป็นทางการ • Google AI)', checked: true },
  { id: 'Aoede', label: 'Aoede (หญิง: ฉะฉาน เป็นมิตร สดใส • Google AI)', checked: true },
  { id: 'Kore', label: 'Kore (หญิง: นุ่มนวล ชวนฟัง ผ่อนคลาย • Google AI)', checked: true },
  { id: 'Fenrir', label: 'Fenrir (ชาย: ดุดัน มีพลัง เล่าเรื่องตื่นเต้น • Google AI)', checked: false },
  { id: 'Google-Thai', label: 'Google Thai Voice (Google TTS • ไร้โควตา 100%)', checked: true },
  { id: 'th-TH-NiwatNeural', label: 'นิวัฒน์ - th-TH-NiwatNeural (Microsoft Edge)', checked: false },
  { id: 'th-TH-PremwadeeNeural', label: 'เปรมวดี - th-TH-PremwadeeNeural (Microsoft Edge)', checked: false }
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
let batchSelectedResolution = { aspect: '9:16', width: 1080, height: 1920, label: '9:16 Vertical (TikTok / Reels)' };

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
    const res = await fetch('/api/scripts');
    if (!res.ok) throw new Error('Cannot load scripts');
    const scripts = await res.json();
    batchLibraryItems = Array.isArray(scripts) ? scripts : [];

    if (!batchLibraryItems.length) {
      listEl.innerHTML = '<p class="batch-empty-hint">ยังไม่มีสคริปต์ในคลัง กรุณาไปที่เมนู "สร้างคอนเทนต์สคริป" เพื่อสร้างและบันทึกสคริปต์ก่อน</p>';
      updateBatchSelectedCounter();
      return;
    }

    // Auto-select first 2-3 items by default if none selected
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
  if (checked) {
    batchSelectedIndices.clear();
    const maxItems = Math.min(8, batchLibraryItems.length);
    for (let i = 0; i < maxItems; i++) batchSelectedIndices.add(i);
    if (batchLibraryItems.length > 8) {
      toast('ระบบเลือกให้ 8 รายการแรก (สูงสุด 8 คลิปต่อชุด)');
    }
  } else {
    batchSelectedIndices.clear();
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
    resolution: batchSelectedResolution
  };

  // 1. Shuffling for GUARANTEED UNIQUE TEMPLATES & TRANSITIONS!
  const shuffle = (list) => list.map(v => ({ v, sort: Math.random() })).sort((a,b) => a.sort - b.sort).map(e => e.v);
  const stylesBag = shuffle(refTemplateStyles.slice()).slice(0, selectedItems.length);
  const allTrans = ['cross-zoom', 'whip-slide', 'circle-iris', 'diagonal-wipe', 'card-flip-3d', 'flash-pop', 'shutter-slices', 'glitch-cut'];
  const transBag = shuffle(allTrans.slice()).slice(0, selectedItems.length);
  const voiceBag = shuffle(options.voices.slice());
  const voiceCycle = selectedItems.map((_, i) => voiceBag[i % voiceBag.length]);

  // 2. Initialize Dashboard
  batchDashboardItems = selectedItems.map((it, idx) => ({
    index: idx,
    topic: it.title || it.topic || `คลิป ${idx + 1}`,
    content: it.body || it.content || it.title || '',
    style: stylesBag[idx],
    transition: transBag[idx],
    voice: voiceCycle[idx],
    status: 'pending',
    stage: '',
    stageLabel: '',
    detail: `เทมเพลต: ${stylesBag[idx].name} · ทรานซิชัน: ${transBag[idx]} · เสียง: ${voiceCycle[idx]}`,
    downloadUrl: null,
    filename: '',
    error: null
  }));

  batchIsRunning = true;
  renderBatchDashboard();

  const startBtn = $('#btn-start-batch-creation');
  if (startBtn) {
    startBtn.disabled = true;
    startBtn.innerHTML = '⏳ กำลังสร้างชุดวิดีโอ...';
  }

  const completedClips = [];

  try {
    for (let i = 0; i < selectedItems.length; i++) {
      const item = batchDashboardItems[i];
      const curStyle = item.style;
      const curTrans = item.transition;
      const curVoice = item.voice;

      // STAGE 1: TEMPLATE
      setBatchItemStage(i, 'template', `เทมเพลต: ${curStyle.name} · ทรานซิชัน: ${curTrans} · เสียง: ${curVoice}`);
      await new Promise(r => setTimeout(r, 200));

      // STAGE 2: MEDIA
      setBatchItemStage(i, 'media', `กำลังค้นหารูปและวิดีโอสต็อกประกอบเนื้อหา (${options.imageCount} ภาพ)...`);
      let mediaList = [];
      try {
        const mRes = await fetch('/api/video/stock-media', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            topic: item.topic,
            keywords: [item.topic],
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
        // Fallback curated high quality visuals
        mediaList = BATCH_FALLBACK_IMAGES.map((src, fIdx) => ({
          id: `fallback-${fIdx}`,
          src,
          url: src,
          type: 'image'
        }));
      }

      // STAGE 3 & 4: SCRIPT & VOICE
      setBatchItemStage(i, 'script', `กำลังเรียบเรียงบทพากย์วิดีโอ (${options.duration} วินาที)...`);
      await new Promise(r => setTimeout(r, 150));

      setBatchItemStage(i, 'voice', `กำลังสร้างเสียงพากย์ (${curVoice}) และซับไตเติล 2 ชั้น...`);
      const ttsRes = await fetch('/api/video/generate-voice-subtitles', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text: item.content || item.topic,
          topic: item.topic,
          duration: options.duration,
          voice_name: curVoice,
          tone_style: options.voiceTone,
          emotion: options.emotion,
          speed_rate: options.voiceSpeed,
          narration_mode: options.narrationMode,
          language: options.language
        })
      });

      if (!ttsRes.ok) {
        const tErr = await ttsRes.json().catch(() => ({}));
        throw new Error(tErr.error || `Voice synthesis failed (${ttsRes.status})`);
      }

      const ttsData = await ttsRes.json();
      const actualDur = Number(ttsData.audio_duration) || options.duration;
      const scenes = ttsData.scenes || [];
      const shortHeadline = ttsData.short_headline || item.topic;

      // STAGE 5: ASSEMBLE
      setBatchItemStage(i, 'assemble', `โหลดมีเดียและประกอบ ${scenes.length || 4} ฉาก (ความยาวเสียง ${actualDur.toFixed(1)}s)...`);

      // Preload images
      const loadedImages = new Map();
      for (const m of mediaList) {
        const url = m.url || m.src;
        if (url && !loadedImages.has(url)) {
          try {
            const img = await new Promise((resolve, reject) => {
              const el = new Image();
              el.crossOrigin = 'anonymous';
              el.onload = () => resolve(el);
              el.onerror = () => resolve(null);
              el.src = url;
            });
            if (img) loadedImages.set(url, img);
          } catch (_) {}
        }
      }

      // Decode audio
      const audioRes = await fetch(`data:${ttsData.mime_type};base64,${ttsData.audio_base64}`);
      const audioArrayBuf = await audioRes.arrayBuffer();
      const tempActx = new (window.AudioContext || window.webkitAudioContext)();
      const audioBuffer = await tempActx.decodeAudioData(audioArrayBuf);
      tempActx.close();

      // STAGE 6: EXPORT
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
      if (audioSource) audioSource.start(0);

      const totalDuration = actualDur > 2 ? (actualDur + 0.4) : options.duration;
      const totalFrames = Math.max(30, Math.ceil(totalDuration * fps));
      const pacing = 4.5;
      const sceneCount = Math.max(scenes.length, 4);

      for (let frame = 0; frame <= totalFrames; frame++) {
        const curTime = frame / fps;
        const sIdx = scenes.length ? getSceneIndexAtTime(curTime, scenes, totalDuration) : (Math.floor(curTime / pacing) % sceneCount);
        const activeMedia = mediaList.length ? mediaList[sIdx % mediaList.length] : null;
        const mediaImg = activeMedia ? loadedImages.get(activeMedia.url || activeMedia.src) : null;

        drawFrameToCanvas(ctx, {
          width, height, curTime, totalDuration, pacing,
          sceneIdx: sIdx, sceneCount, style: curStyle, font: options.font,
          activeCaption: shortHeadline,
          activeSubtitle: '',
          mediaImg,
          isChroma: false,
          useFrame: true
        });

        if (frame % 10 === 0) {
          await new Promise(r => setTimeout(r, 0));
        }
      }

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

      setBatchItemStage(i, 'done', `${curStyle.name} · ${curTrans} · ${curVoice} | ${finishDetail}`);
      completedClips.push(item);
    }

    toast(`สร้างชุดวิดีโอเสร็จสมบูรณ์ทั้ง ${completedClips.length} คลิปแล้ว!`);
  } catch (err) {
    console.error('Batch creation error:', err);
    toast(`เกิดข้อผิดพลาดในการสร้างวิดีโอชุด: ${err.message}`);
    const activeIdx = batchDashboardItems.findIndex(x => x.status === 'active');
    if (activeIdx >= 0) {
      batchDashboardItems[activeIdx].status = 'failed';
      batchDashboardItems[activeIdx].error = err.message;
      renderBatchDashboard();
    }
  } finally {
    batchIsRunning = false;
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

function bindBatchEvents() {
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

  const downloadAllBtn = $('#btn-batch-download-all');
  if (downloadAllBtn) downloadAllBtn.onclick = () => downloadAllBatchClips();
}
'''

with open('web/app.js', 'r', encoding='utf-8') as f:
    app_text = f.read()

# 1. Update go(view) mapping
target_go_map = """    pageNameEl.textContent = ({
      create: 'สร้างคอนเทนต์สคริป',
      library: 'สคริปที่บันทึกไว้',
      templates: 'ตัดต่อแบบเดี่ยว',
      settings: 'Settings · API'
    })[view] || view;"""

replacement_go_map = """    pageNameEl.textContent = ({
      create: 'สร้างคอนเทนต์สคริป',
      library: 'สคริปที่บันทึกไว้',
      templates: 'ตัดต่อแบบเดี่ยว',
      batch: 'สร้างทีละหลายคลิป',
      settings: 'Settings · API'
    })[view] || view;"""

target_view_switch = "if (view === 'library') renderLibrary();"
replacement_view_switch = "if (view === 'library') renderLibrary();\n  if (view === 'batch') initBatchStudio();"

# Normalizing line breaks
norm_app = app_text.replace('\r\n', '\n')
norm_target_map = target_go_map.replace('\r\n', '\n')
norm_replacement_map = replacement_go_map.replace('\r\n', '\n')

if norm_target_map in norm_app:
    norm_app = norm_app.replace(norm_target_map, norm_replacement_map, 1)
    print('Updated pageNameEl mapping in go()')
else:
    print('Could not find target_go_map in app.js')

if target_view_switch in norm_app:
    norm_app = norm_app.replace(target_view_switch, replacement_view_switch, 1)
    print('Updated view switch in go()')
else:
    print('Could not find target_view_switch in app.js')

if 'BATCH VIDEO STUDIO ENGINE' not in norm_app:
    norm_app += '\n' + batch_js
    print('Appended batch_js to app.js')

with open('web/app.js', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(norm_app.replace('\n', '\r\n'))

print('Successfully patched web/app.js!')
