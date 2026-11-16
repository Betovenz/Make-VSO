with open('web/app.js', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update go(view) pageName map and handler
if "batch: 'สร้างทีละหลายคลิป'," in code:
    code = code.replace(
        "batch: 'สร้างทีละหลายคลิป',",
        "batch: 'สร้างทีละหลายคลิป',\n      dropclip: '5. โยนคลิป (Drop Video)',"
    )
    print('Updated pageName map in go()!')
else:
    print('Warning: batch pageName entry not found')

if "if (view === 'batch') initBatchStudio();" in code:
    code = code.replace(
        "if (view === 'batch') initBatchStudio();",
        "if (view === 'batch') initBatchStudio();\n  if (view === 'dropclip') initDropClipStudio();"
    )
    print('Added initDropClipStudio call in go()!')
else:
    print('Warning: batch initBatchStudio entry not found')

# 2. Append Drop Clip studio implementation
dropclip_engine = '''
/* ========================================================
   MENU 5: DROP CLIP & AI REMIX FACTORY ENGINE
   ======================================================== */
let dropclipVideoFile = null;
let dropclipVideoUrl = null;
let dropclipVideoDuration = 0;
let dropclipVideoWidth = 1080;
let dropclipVideoHeight = 1920;
let dropclipIsRunning = false;
let dropclipSelectedResolution = { aspect: '9:16', width: 1080, height: 1920, label: '9:16 Vertical (TikTok / Reels)' };
let dropclipCompletedClips = [];

const DROPCLIP_VOICES = [
  { id: 'Puck', label: 'Puck (ชาย: กระฉับกระเฉง มีพลัง ครีเอเตอร์ • Google AI)', checked: true },
  { id: 'Charon', label: 'Charon (ชาย: นุ่ม ทุ้ม สุภาพ เป็นทางการ • Google AI)', checked: true },
  { id: 'Aoede', label: 'Aoede (หญิง: อบอุ่น เป็นมิตร ลื่นไหล • Google AI)', checked: true },
  { id: 'Kore', label: 'Kore (หญิง: ชัดเจน สดใส มั่นใจ • Google AI)', checked: true },
  { id: 'Fenrir', label: 'Fenrir (ชาย: ดุดัน มีพลัง คมเข้ม • Google AI)', checked: true },
  { id: 'th-TH-PremwadeeNeural', label: 'เปรมวดี (หญิง: พากย์ขายของ ลื่นไหล • Edge/Google)', checked: true },
  { id: 'th-TH-NiwatNeural', label: 'นิวัฒน์ (ชาย: ผู้เชี่ยวชาญ น่าเชื่อถือ • Edge/Google)', checked: true }
];

function initDropClipStudio() {
  renderDropClipResolutionGrid();
  renderDropClipVoiceChoices();
  bindDropClipEvents();
}

function renderDropClipResolutionGrid() {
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

      dropclipSelectedResolution = {
        aspect: card.dataset.aspect || '9:16',
        width: Number(card.dataset.width) || 1080,
        height: Number(card.dataset.height) || 1920,
        label: card.querySelector('b')?.textContent?.trim() || '9:16'
      };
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

function bindDropClipEvents() {
  const dropzone = $('#dropclip-dropzone');
  const fileInput = $('#dropclip-file-input');
  const browseBtn = $('#btn-dropclip-browse');
  const clearBtn = $('#btn-dropclip-clear-video');

  if (browseBtn && fileInput) {
    browseBtn.onclick = (e) => { e.stopPropagation(); fileInput.click(); };
  }

  if (dropzone && fileInput) {
    dropzone.onclick = (e) => {
      if (e.target.closest('#dropclip-video-player') || e.target.closest('#btn-dropclip-clear-video')) return;
      fileInput.click();
    };

    dropzone.ondragover = (e) => {
      e.preventDefault();
      dropzone.classList.add('dragover');
    };

    dropzone.ondragleave = () => {
      dropzone.classList.remove('dragover');
    };

    dropzone.ondrop = (e) => {
      e.preventDefault();
      dropzone.classList.remove('dragover');
      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        handleDropClipVideo(e.dataTransfer.files[0]);
      }
    };

    fileInput.onchange = (e) => {
      if (e.target.files && e.target.files[0]) {
        handleDropClipVideo(e.target.files[0]);
      }
    };
  }

  if (clearBtn) {
    clearBtn.onclick = (e) => {
      e.stopPropagation();
      clearDropClipVideo();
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

  window.handleDropClipVideo = handleDropClipVideo;
  window.startDropClipCreation = startDropClipCreation;
}

function handleDropClipVideo(file) {
  if (!file || !file.type.startsWith('video/')) {
    toast('กรุณาเลือกไฟล์วิดีโอ (MP4, MOV, WebM)');
    return;
  }
  if (dropclipVideoUrl) {
    try { URL.revokeObjectURL(dropclipVideoUrl); } catch (_) {}
  }

  dropclipVideoFile = file;
  dropclipVideoUrl = URL.createObjectURL(file);

  const player = $('#dropclip-video-player');
  const previewWrap = $('#dropclip-preview-wrap');
  const zoneEmpty = $('#dropclip-zone-empty');
  const clearBtn = $('#btn-dropclip-clear-video');
  const nameEl = $('#dropclip-file-name');
  const durEl = $('#dropclip-file-dur');
  const resEl = $('#dropclip-file-res');

  if (player) {
    player.src = dropclipVideoUrl;
    player.onloadedmetadata = () => {
      dropclipVideoDuration = player.duration || 30;
      dropclipVideoWidth = player.videoWidth || 1080;
      dropclipVideoHeight = player.videoHeight || 1920;

      if (nameEl) nameEl.textContent = file.name;
      if (durEl) durEl.textContent = `ความยาว: ${dropclipVideoDuration.toFixed(1)}s`;
      if (resEl) resEl.textContent = `ความชัด: ${dropclipVideoWidth}×${dropclipVideoHeight}`;
    };
  }

  if (zoneEmpty) zoneEmpty.classList.add('hidden');
  if (previewWrap) previewWrap.classList.remove('hidden');
  if (clearBtn) clearBtn.classList.remove('hidden');

  const statusBadge = $('#dropclip-dashboard-status');
  if (statusBadge) {
    statusBadge.textContent = 'พร้อมวิเคราะห์';
    statusBadge.className = 'batch-summary-badge';
  }
}

function clearDropClipVideo() {
  if (dropclipVideoUrl) {
    try { URL.revokeObjectURL(dropclipVideoUrl); } catch (_) {}
  }
  dropclipVideoFile = null;
  dropclipVideoUrl = null;
  dropclipVideoDuration = 0;

  const player = $('#dropclip-video-player');
  if (player) { player.pause(); player.src = ''; }

  const previewWrap = $('#dropclip-preview-wrap');
  if (previewWrap) previewWrap.classList.add('hidden');

  const zoneEmpty = $('#dropclip-zone-empty');
  if (zoneEmpty) zoneEmpty.classList.remove('hidden');

  const clearBtn = $('#btn-dropclip-clear-video');
  if (clearBtn) clearBtn.classList.add('hidden');

  const fileInput = $('#dropclip-file-input');
  if (fileInput) fileInput.value = '';

  const statusBadge = $('#dropclip-dashboard-status');
  if (statusBadge) {
    statusBadge.textContent = 'รอโยนคลิป';
    statusBadge.className = 'batch-summary-badge';
  }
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

async function startDropClipCreation() {
  if (dropclipIsRunning) return;

  if (!dropclipVideoFile || !dropclipVideoUrl) {
    toast('กรุณาโยนคลิปวิดีโอ (หรือเลือกไฟล์วิดีโอ) ก่อนครับ');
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
        voices: checkedVoices
      })
    });

    if (!planRes.ok) {
      const err = await planRes.json().catch(() => ({}));
      throw new Error(err.error || `Remix plan failed (${planRes.status})`);
    }

    const planData = await planRes.json();
    const variations = planData.variations || [];
    if (!variations.length) throw new Error('ไม่พบข้อมูลรูปแบบคลิปจากระบบ AI');

    // Preload source video element for frame-seeking
    const videoSourceEl = document.createElement('video');
    videoSourceEl.crossOrigin = 'anonymous';
    videoSourceEl.muted = true;
    videoSourceEl.playsInline = true;
    videoSourceEl.src = dropclipVideoUrl;
    await new Promise((resolve) => {
      videoSourceEl.onloadeddata = resolve;
      videoSourceEl.onerror = resolve;
      videoSourceEl.load();
    });

    // 2. PROCESS EACH VARIATION
    for (let i = 0; i < variations.length; i++) {
      const v = variations[i];
      const stepPct = Math.round(15 + (i / variations.length) * 80);

      // Stage 2: Voice & Subtitles
      setDropClipStage(2, stepPct, `[${v.version_name}] กำลังสังเคราะห์เสียงพากย์ (${v.voice_name}) และซับไตเติล...`);

      const ttsRes = await fetch('/api/video/generate-voice-subtitles', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text: v.script_text,
          topic: v.header_top,
          duration: targetDuration,
          voice_name: v.voice_name,
          tone_style: voiceTone,
          speed_rate: voiceSpeed,
          narration_mode: 'continuous',
          language: 'th'
        })
      });

      if (!ttsRes.ok) {
        const tErr = await ttsRes.json().catch(() => ({}));
        throw new Error(tErr.error || `Voice synthesis failed for ${v.version_name}`);
      }

      const ttsData = await ttsRes.json();
      const actualDur = Number(ttsData.audio_duration) || targetDuration;
      const scenes = ttsData.scenes || [];

      // Stage 3 & 4: Slicing video & Assemble on Canvas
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

      // Prepare video playback position
      videoSourceEl.currentTime = v.video_start_time || 0;
      videoSourceEl.play().catch(() => {});

      recorder.start(100);
      if (audioSource) audioSource.start(0);

      const startTime = performance.now();
      const totalMs = actualDur * 1000;

      // Render loop
      await new Promise((resolve) => {
        function drawFrame(now) {
          const elapsed = (now - startTime) / 1000;
          if (elapsed >= actualDur) {
            resolve();
            return;
          }

          // 1. Background Fill (Card Theme)
          ctx.fillStyle = '#0f172a';
          ctx.fillRect(0, 0, outWidth, outHeight);

          // 2. Video Frame (Centered Card Layout)
          const cardMargin = Math.round(outWidth * 0.04);
          const cardTop = Math.round(outHeight * 0.18);
          const cardW = outWidth - cardMargin * 2;
          const cardH = Math.round(outHeight * 0.58);

          // Background card shadow
          ctx.fillStyle = '#1e293b';
          ctx.beginPath();
          ctx.roundRect(cardMargin, cardTop, cardW, cardH, 24);
          ctx.fill();

          // Draw video into card
          ctx.save();
          ctx.beginPath();
          ctx.roundRect(cardMargin + 6, cardTop + 6, cardW - 12, cardH - 12, 20);
          ctx.clip();

          // Maintain video aspect ratio within card
          if (videoSourceEl.readyState >= 2) {
            const vw = videoSourceEl.videoWidth || outWidth;
            const vh = videoSourceEl.videoHeight || outHeight;
            const scale = Math.max((cardW - 12) / vw, (cardH - 12) / vh);
            const dw = vw * scale;
            const dh = vh * scale;
            const dx = (cardMargin + 6) + ((cardW - 12) - dw) / 2;
            const dy = (cardTop + 6) + ((cardH - 12) - dh) / 2;
            ctx.drawImage(videoSourceEl, dx, dy, dw, dh);
          }
          ctx.restore();

          // 3. Header Top Box (Stylized like Allgood Ad Factory)
          const headerBoxY = Math.round(outHeight * 0.05);
          const headerBoxH = Math.round(outHeight * 0.09);
          const headerBoxW = Math.round(outWidth * 0.90);
          const headerBoxX = (outWidth - headerBoxW) / 2;

          ctx.save();
          // Header box shadow & background
          ctx.fillStyle = '#ffffff';
          ctx.beginPath();
          ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, 16);
          ctx.fill();
          ctx.lineWidth = 4;
          ctx.strokeStyle = '#f59e0b';
          ctx.stroke();

          // Badge (e.g. V1 · ลด 50%)
          ctx.fillStyle = '#ef4444';
          ctx.font = `bold ${Math.round(outHeight * 0.020)}px Kanit, sans-serif`;
          ctx.textAlign = 'center';
          ctx.textBaseline = 'top';
          ctx.fillText(`★ ${v.badge_text || 'โปรเด็ด'} ★`, outWidth / 2, headerBoxY + 8);

          // Main Header Text
          ctx.fillStyle = '#0f172a';
          ctx.font = `900 ${Math.round(outHeight * 0.032)}px Kanit, sans-serif`;
          ctx.textBaseline = 'middle';
          ctx.fillText(v.header_top, outWidth / 2, headerBoxY + headerBoxH * 0.62);
          ctx.restore();

          // 4. Subtitles (2-lines centered at bottom)
          const curScene = scenes.find(s => elapsed >= s.start && elapsed < s.end) || scenes[scenes.length - 1];
          if (curScene && curScene.narration) {
            ctx.save();
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.font = `800 ${Math.round(outHeight * 0.034)}px Kanit, sans-serif`;

            // Split into max 2 lines
            const lines = formatSubtitleThai(curScene.narration, 26, 2);
            const lineH = Math.round(outHeight * 0.046);
            const subCenterY = Math.round(outHeight * 0.85);
            const startY = subCenterY - ((lines.length - 1) * lineH) / 2;

            lines.forEach((line, lIdx) => {
              const y = startY + lIdx * lineH;
              // Strong black outline
              ctx.lineWidth = 8;
              ctx.strokeStyle = '#000000';
              ctx.strokeText(line, outWidth / 2, y);
              // Vibrant yellow/white fill
              ctx.fillStyle = lIdx === 0 ? '#ffffff' : '#fbbf24';
              ctx.fillText(line, outWidth / 2, y);
            });
            ctx.restore();
          }

          requestAnimationFrame(drawFrame);
        }

        requestAnimationFrame(drawFrame);
      });

      videoSourceEl.pause();
      recorder.stop();
      if (audioCtx) {
        try { audioCtx.close(); } catch (_) {}
      }

      const webmBlob = await recordPromise;

      // Convert to MP4
      const reader = new FileReader();
      const dataUrl = await new Promise((res) => {
        reader.onloadend = () => res(reader.result);
        reader.readAsDataURL(webmBlob);
      });

      let finalMp4Url = dataUrl;
      try {
        const convRes = await fetch('/api/video/convert-mp4', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ video_data_url: dataUrl })
        });
        if (convRes.ok) {
          const convData = await convRes.json();
          if (convData.mp4_data_url) {
            finalMp4Url = convData.mp4_data_url;
          }
        }
      } catch (convErr) {
        console.warn('MP4 conversion fallback:', convErr);
      }

      const clipResult = {
        versionIndex: v.version_index,
        versionName: v.version_name,
        headerTop: v.header_top,
        badgeText: v.badge_text,
        voiceName: v.voice_name,
        hookAngle: v.hook_angle,
        scriptSnippet: v.script_text,
        duration: actualDur,
        downloadUrl: finalMp4Url,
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
    toast(`เกิดข้อผิดพลาด: ${err.message}`);
    if (statusBadge) {
      statusBadge.textContent = 'เกิดข้อผิดพลาด';
      statusBadge.className = 'batch-summary-badge';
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

  const card = document.createElement('div');
  card.className = 'dropclip-result-card';
  card.innerHTML = `
    <div class="dropclip-result-top">
      <span class="dropclip-ver-badge">${escapeHtml(clip.versionName)}</span>
      <span class="dropclip-voice-badge">${escapeHtml(clip.voiceName)} · ${clip.duration.toFixed(1)}s</span>
    </div>
    <div class="dropclip-header-box">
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
    toast('ยังไม่มีคลิปที่สร้างเสร็จ');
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
  toast(`กำลังเริ่มดาวน์โหลด ${dropclipCompletedClips.length} คลิป...`);
}
'''

code += dropclip_engine

with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(code)
print('Successfully appended Drop Clip engine to web/app.js!')
