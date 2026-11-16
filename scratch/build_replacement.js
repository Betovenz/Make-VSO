const fs = require('fs');

let code = fs.readFileSync('web/app.js', 'utf8');

// 1. Update getMasterClipDuration
const oldGetDurationRegex = /function getMasterClipDuration\(\)\s*\{[\s\S]*?return Math\.max\(15,\s*scenesCount\s*\*\s*pacing\);\s*\}/;

const newGetDuration = `function getMasterClipDuration() {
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

  // Audio duration matches or extends selected duration
  if (currentTtsAudio && !isNaN(currentTtsAudio.duration) && currentTtsAudio.duration > 0.5) {
    if (!selectedSec || currentTtsAudio.duration >= selectedSec - 3) {
      return currentTtsAudio.duration;
    }
  }
  if (state.template?.audioDuration && !isNaN(state.template.audioDuration) && state.template.audioDuration > 0.5) {
    if (!selectedSec || state.template.audioDuration >= selectedSec - 3) {
      return Number(state.template.audioDuration);
    }
  }
  if (state.script?.audio_duration && !isNaN(state.script.audio_duration) && state.script.audio_duration > 0.5) {
    if (!selectedSec || state.script.audio_duration >= selectedSec - 3) {
      return Number(state.script.audio_duration);
    }
  }

  if (selectedSec && selectedSec > 0) return selectedSec;
  if (state.template?.storyDuration && !isNaN(state.template.storyDuration) && state.template.storyDuration > 0) {
    return Number(state.template.storyDuration);
  }

  const pacing = state.template?.pacingMode === 'custom' ? (Number(state.template?.pacingSeconds) || 4.5) : 4.5;
  const scenesCount = state.script?.scenes?.length || 4;
  return Math.max(15, scenesCount * pacing);
}`;

if (!oldGetDurationRegex.test(code)) {
  console.error('Could not find getMasterClipDuration match!');
  process.exit(1);
}
code = code.replace(oldGetDurationRegex, newGetDuration);
console.log('1. getMasterClipDuration replaced successfully');

// 2. Update applyStoryDuration
const oldApplyDurationRegex = /function applyStoryDuration\(seconds\)\s*\{[\s\S]*?paintLiveClock\(\);\s*\}/;

const newApplyDuration = `function applyStoryDuration(seconds) {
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
}`;

if (!oldApplyDurationRegex.test(code)) {
  console.error('Could not find applyStoryDuration match!');
  process.exit(1);
}
code = code.replace(oldApplyDurationRegex, newApplyDuration);
console.log('2. applyStoryDuration replaced successfully');

// 3. Update drawFrameToCanvas and renderAndExportMp4
const oldRenderBlockRegex = /function drawFrameToCanvas\(ctx, opts\)\s*\{[\s\S]*?async function renderAndExportMp4\(\)\s*\{[\s\S]*?btnTop\.innerHTML = '🎬 เรนเดอร์วิดีโอ MP4 <span>↓<\/span>';\s*\}\s*\}\s*\}/;

const newRenderBlock = `function drawFrameToCanvas(ctx, opts) {
  const {
    width, height, curTime, totalDuration, pacing,
    sceneIdx, sceneCount, style, font,
    activeCaption, activeSubtitle, mediaEl, mediaImg, isChroma, useFrame,
    scenesList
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

  // 1. Draw Background
  if (!isCardFrame) {
    // Full-Bleed Background
    if (hasMedia) {
      const mediaRatio = mediaW / mediaH;
      let dw = width, dh = height;
      if (mediaRatio > canvasRatio) {
        dw = height * mediaRatio;
      } else {
        dh = width / mediaRatio;
      }
      const zoomProgress = (curTime % pacing) / pacing;
      const scale = 1.0 + (zoomProgress * 0.035);
      ctx.save();
      ctx.translate(width / 2, height / 2);
      ctx.scale(scale, scale);
      ctx.drawImage(media, -dw / 2, -dh / 2, dw, dh);
      ctx.restore();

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
      const grad = ctx.createLinearGradient(0, 0, width, height);
      grad.addColorStop(0, accentColor + '33');
      grad.addColorStop(0.5, '#090d16');
      grad.addColorStop(1, secondaryColor + '44');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, width, height);
    }
  } else {
    // Studio Card-Frame Background
    const grad = ctx.createLinearGradient(0, 0, width, height);
    grad.addColorStop(0, accentColor + '22');
    grad.addColorStop(0.45, '#090d16');
    grad.addColorStop(1, secondaryColor + '44');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, width, height);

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

    // Draw media inside card with object-fit: cover
    if (hasMedia) {
      ctx.save();
      ctx.beginPath();
      ctx.roundRect(cardX, cardY, cardW, cardH, cardR);
      ctx.clip();

      const cardRatio = cardW / cardH;
      const mediaRatio = mediaW / mediaH;
      let dw = cardW, dh = cardH;
      if (mediaRatio > cardRatio) {
        dw = cardH * mediaRatio;
      } else {
        dh = cardW / mediaRatio;
      }
      const zoomProgress = (curTime % pacing) / pacing;
      const scale = 1.0 + (zoomProgress * 0.025);
      const cx = cardX + cardW / 2;
      const cy = cardY + cardH / 2;
      ctx.translate(cx, cy);
      ctx.scale(scale, scale);
      ctx.drawImage(media, -dw / 2, -dh / 2, dw, dh);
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

  // 3. Row 2: Headline Pill Badge (Top Position: y ~ 7.5% from top)
  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const cleanHeadline = (activeCaption || 'สรุปประเด็นสำคัญ')
    .replace(/\\{#[0-9a-fA-F]{3,6}:([^}]+)\\}/g, '$1')
    .replace(/[\\r\\n]+/g, ' ')
    .trim();

  let headFontSize = Math.round(height * 0.028);
  ctx.font = '900 ' + headFontSize + 'px "' + fontFamily + '", sans-serif';
  let headW = ctx.measureText(cleanHeadline).width;
  const maxHeadW = width * 0.84;
  if (headW > maxHeadW) {
    headFontSize = Math.max(Math.round(height * 0.018), Math.round(headFontSize * (maxHeadW / headW)));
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

  // 4. Row 4: Two-Line Subtitles (Bottom Position: y ~ 80% from top)
  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  const curScene = (scenesList && scenesList[sceneIdx]) || state.script?.scenes?.[sceneIdx];
  const activeNarration = (curScene?.full_narration ||
    curScene?.narration ||
    activeSubtitle || 'ซับไตเติลเนื้อหาบรรยาย');
  let subTop = (curScene?.line_top || '').replace(/[\\r\\n]+/g, ' ').trim();
  let subBottom = (curScene?.line_bottom || '').replace(/[\\r\\n]+/g, ' ').trim();
  if (!subTop || !subBottom) {
    const splitSub = splitSubtitleIntoTwoLines(activeNarration);
    subTop = subTop || splitSub.top || '';
    subBottom = subBottom || splitSub.bottom || '';
  }
  subTop = subTop.replace(/\\{#[0-9a-fA-F]{3,6}:([^}]+)\\}/g, '$1').trim();
  subBottom = subBottom.replace(/\\{#[0-9a-fA-F]{3,6}:([^}]+)\\}/g, '$1').trim();

  let topFontSize = Math.round(height * 0.024);
  let botFontSize = Math.round(height * 0.030);
  const maxSubW = width * 0.88;

  // Measure and auto-fit top line
  ctx.font = 'bold ' + topFontSize + 'px "' + fontFamily + '", sans-serif';
  let topW = ctx.measureText(subTop).width;
  if (topW > maxSubW) {
    topFontSize = Math.max(Math.round(height * 0.016), Math.round(topFontSize * (maxSubW / topW)));
    ctx.font = 'bold ' + topFontSize + 'px "' + fontFamily + '", sans-serif';
  }

  // Measure and auto-fit bottom line
  ctx.font = '900 ' + botFontSize + 'px "' + fontFamily + '", sans-serif';
  let botW = ctx.measureText(subBottom).width;
  if (botW > maxSubW) {
    botFontSize = Math.max(Math.round(height * 0.018), Math.round(botFontSize * (maxSubW / botW)));
    ctx.font = '900 ' + botFontSize + 'px "' + fontFamily + '", sans-serif';
  }

  const subCenterY = Math.round(height * 0.80);
  const lineGap = Math.round(height * 0.038);
  const topY = subCenterY - lineGap / 2;
  const botY = subCenterY + lineGap / 2;

  // Line 1 (Top): Crisp White with Black Stroke
  ctx.font = 'bold ' + topFontSize + 'px "' + fontFamily + '", sans-serif';
  ctx.strokeStyle = '#000000';
  ctx.lineWidth = Math.max(3, Math.round(height * 0.0055));
  ctx.lineJoin = 'round';
  ctx.strokeText(subTop, width / 2, topY);
  ctx.fillStyle = '#ffffff';
  ctx.fillText(subTop, width / 2, topY);

  // Line 2 (Bottom): Highlight Accent Yellow with Bold Black Stroke
  ctx.font = '900 ' + botFontSize + 'px "' + fontFamily + '", sans-serif';
  ctx.strokeStyle = '#000000';
  ctx.lineWidth = Math.max(4, Math.round(height * 0.0068));
  ctx.lineJoin = 'round';
  ctx.strokeText(subBottom, width / 2, botY);
  ctx.fillStyle = accentColor;
  ctx.fillText(subBottom, width / 2, botY);

  ctx.restore();
}

let isRenderingVideo = false;

async function renderAndExportMp4() {
  if (isRenderingVideo) return;
  const btn = $('#btn-render-mp4');
  const btnTop = $('#btn-quick-render-top');
  const progressBox = $('#render-progress-box');
  const statusText = $('#render-status-text');
  const percentText = $('#render-percent-text');
  const fillBar = $('#render-progress-fill');

  isRenderingVideo = true;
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
    const fps = 30;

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
        const lines = (d.body || '').split(/\\n\\n+/).filter(l => l.trim().length > 3);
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
      const src = m.src || m.previewUrl || m.url;
      if (src && !loadedMedia.has(src)) {
        const isVideo = m.type === 'video' || (m.videos && !m.type) || /\\.(mp4|webm|mov|mkv)(\\?.*)?$/i.test(src);
        if (isVideo) {
          try {
            const vid = document.createElement('video');
            vid.crossOrigin = 'anonymous';
            vid.src = getSafeMediaUrl(src);
            vid.muted = true;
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
    if (audioDuration && audioDuration > targetDuration) {
      targetDuration = Math.ceil(audioDuration + 0.5);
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

    function renderAtTime(t) {
      const sIdx = (scenesList.length > 0)
        ? getSceneIndexAtTime(t, scenesList, targetDuration)
        : Math.floor(t / pacing) % sceneCount;

      const activeCaption = state.script?.short_headline || state.template?.short_headline || extractCleanShortHeadline(captions[sIdx % captions.length] || '');
      const activeSubtitle = subtitles[sIdx % subtitles.length] || '';
      const activeMedia = mediaList.length ? mediaList[sIdx % mediaList.length] : null;
      const mediaEl = activeMedia ? loadedMedia.get(activeMedia.src || activeMedia.previewUrl || activeMedia.url) : null;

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
        activeCaption, activeSubtitle, mediaEl,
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

    updateProgress(84, 'กำลังแปลงไฟล์ด้วย FFmpeg (H.264 / AAC 192k)...');
    const convertRes = await fetch('/api/video/convert-mp4', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ video_data_url: dataUrl })
    });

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
    toast('เรนเดอร์วิดีโอ MP4 (' + quality + ') ความยาว ' + targetDuration + 's สำเร็จเรียบร้อย!');

  } catch (err) {
    console.error('Export video error:', err);
    updateProgress(0, 'เกิดข้อผิดพลาดในการเรนเดอร์: ' + (err.message || err));
    toast('เรนเดอร์วิดีโอล้มเหลว: ' + (err.message || err));
  } finally {
    isRenderingVideo = false;
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = '🎬 เรนเดอร์ & ดาวน์โหลด MP4';
    }
    if (btnTop) {
      btnTop.disabled = false;
      btnTop.innerHTML = '🎬 เรนเดอร์วิดีโอ MP4 <span>↓</span>';
    }
  }
}`;

if (!oldRenderBlockRegex.test(code)) {
  console.error('Could not find drawFrameToCanvas / renderAndExportMp4 match!');
  process.exit(1);
}
code = code.replace(oldRenderBlockRegex, newRenderBlock);
console.log('3. drawFrameToCanvas & renderAndExportMp4 replaced successfully');

fs.writeFileSync('web/app.js', code, 'utf8');
console.log('All changes written to web/app.js');
