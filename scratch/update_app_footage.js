const fs = require('fs');

let js = fs.readFileSync('web/app.js', 'utf8').replace(/\r\n/g, '\n');

// 1. UPDATE DECLARATIONS
const oldDecl = `let dropclipVideoFile = null;
let dropclipVideoUrl = null;
let dropclipVideoDuration = 0;
let dropclipVideoWidth = 1080;
let dropclipVideoHeight = 1920;
let dropclipIsRunning = false;
let dropclipSelectedResolution = { aspect: '9:16', width: 1080, height: 1920, label: '9:16 Vertical (TikTok / Reels)' };
let dropclipCompletedClips = [];`;

const newDecl = `let dropclipFootageList = []; // [{ id, file, url, name, duration, width, height, isSelected }]
let dropclipActiveClipIndex = 0;
let dropclipVideoFile = null;
let dropclipVideoUrl = null;
let dropclipVideoDuration = 0;
let dropclipVideoWidth = 1080;
let dropclipVideoHeight = 1920;
let dropclipIsRunning = false;
let dropclipSelectedResolution = { aspect: '9:16', width: 1080, height: 1920, label: '9:16 Vertical (TikTok / Reels)' };
let dropclipCompletedClips = [];`;

if (!js.includes(oldDecl)) {
  console.error('Could not find oldDecl');
  process.exit(1);
}
js = js.replace(oldDecl, newDecl);

// 2. REPLACE loadDropClipDefaultVideo AND initDropClipStudio
const oldInitTarget = `async function loadDropClipDefaultVideo() {
  if (dropclipVideoUrl || dropclipVideoFile) return;
  try {
    const resp = await fetch('/demo_sample.mp4');
    if (!resp.ok) return;
    const blob = await resp.blob();
    const file = new File([blob], 'demo_sample.mp4', { type: 'video/mp4' });
    handleDropClipVideo(file);
  } catch (err) {
    console.warn('Auto-load demo error:', err);
  }
}

function initDropClipStudio() {
  initDropClipLayoutSystem();
  renderDropClipResolutionGrid();
  renderDropClipVoiceChoices();
  renderDropClipTemplateGrid();
  bindDropClipEvents();
  setDropClipPreviewTemplate(dropclipActivePreviewTemplateId);
  window.setDropClipLayout = setDropClipLayout;

  // Auto-load Live Studio preview clip immediately on page load (Menu 3 style)
  if (!dropclipVideoUrl && !dropclipVideoFile) {
    loadDropClipDefaultVideo();
  }
}`;

const newInitTarget = `// Helper: format duration in seconds
function formatDropClipSec(sec) {
  if (isNaN(sec) || sec <= 0) return '0.0s';
  return Number(sec).toFixed(1) + 's';
}

// Add multiple files into footage tray
async function addDropClipFiles(files) {
  if (!files || !files.length) return;
  const validFiles = Array.from(files).filter(f => f.type.startsWith('video/') || /\\.(mp4|webm|mov|m4v|mkv)$/i.test(f.name));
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
  toast(\`เพิ่มคลิปวิดีโอเรียบร้อยแล้ว (+\${addedItems.length} คลิป)\`);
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
  if (durEl) durEl.textContent = \`ความยาว: \${formatDropClipSec(item.duration)}\`;
  if (resEl) resEl.textContent = \`ความชัด: \${item.width}×\${item.height}\`;
  if (scrub) {
    scrub.max = item.duration;
    scrub.value = 0;
  }
  if (timeEl) timeEl.textContent = \`0.0s / \${formatDropClipSec(item.duration)}\`;

  if (player) {
    player.src = item.url;
    player.loop = false; // We handle loop and sequential advance via JS onended
    player.muted = true;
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
    countBadge.textContent = \`\${selectedCount}/\${total} คลิป · พร้อมตัด\`;
    countBadge.className = (selectedCount > 0) ? 'badge-tag tag-emerald' : 'badge-tag tag-amber';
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
    tile.title = \`\${item.name} (\${formatDropClipSec(item.duration)})\`;

    tile.innerHTML = \`
      <div class="footage-order-badge">#\${idx + 1}</div>
      <div class="footage-dur-badge">\${formatDropClipSec(item.duration)}</div>
      <input type="checkbox" class="dropclip-footage-check" \${item.isSelected ? 'checked' : ''} title="เลือก/ไม่เลือกคลิปนี้ในการตัดต่อ">
      <button type="button" class="dropclip-footage-del" title="ลบคลิปนี้ออกจากคลัง">✕</button>
      <video class="footage-thumb-video" src="\${item.url}" muted preload="metadata" playsinline></video>
      <div class="footage-name-bar">\${item.name}</div>
    \`;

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
        if (countBadge) countBadge.textContent = \`\${selCount}/\${dropclipFootageList.length} คลิป · พร้อมตัด\`;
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
  const transitionTypes = ['crossfade', 'zoom', 'slide', 'fade-white'];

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
    const transType = transitionTypes[(vIdx + poolIdx) % transitionTypes.length];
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
      ctx.fillStyle = \`rgba(255, 255, 255, \${flash * 0.75})\`;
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
  initDropClipLayoutSystem();
  renderDropClipResolutionGrid();
  renderDropClipVoiceChoices();
  renderDropClipTemplateGrid();
  bindDropClipEvents();
  renderDropClipFootageStrip();
  setDropClipPreviewTemplate(dropclipActivePreviewTemplateId);
  window.setDropClipLayout = setDropClipLayout;

  // Auto-load Live Studio preview clip immediately on page load
  if (dropclipFootageList.length === 0) {
    loadDropClipDefaultVideo();
  }
}`;

if (!js.includes(oldInitTarget)) {
  console.error('Could not find oldInitTarget');
  process.exit(1);
}
js = js.replace(oldInitTarget, newInitTarget);

// 3. REPLACE bindDropClipEvents, handleDropClipVideo, clearDropClipVideo
const oldEventsTarget = `function bindDropClipEvents() {
  const dropzone = $('#dropclip-dropzone');
  const fileInput = $('#dropclip-file-input');
  const browseBtn = $('#btn-dropclip-browse');
  const uploadMainBtn = $('#btn-dropclip-upload-main');
  const clearBtn = $('#btn-dropclip-clear-video');
  const cardVideo = $('#dropclip-card-video');

  if (uploadMainBtn && fileInput) {
    uploadMainBtn.onclick = (e) => {
      e.stopPropagation();
      fileInput.click();
    };
  }

  if (cardVideo && fileInput) {
    cardVideo.ondragover = (e) => {
      e.preventDefault();
      cardVideo.classList.add('dragover');
    };
    cardVideo.ondragleave = () => {
      cardVideo.classList.remove('dragover');
    };
    cardVideo.ondrop = (e) => {
      e.preventDefault();
      cardVideo.classList.remove('dragover');
      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        handleDropClipVideo(e.dataTransfer.files[0]);
      }
    };
  }

  if (browseBtn && fileInput) {
    browseBtn.onclick = (e) => { e.stopPropagation(); fileInput.click(); };
  }

  if (dropzone && fileInput) {
    dropzone.onclick = (e) => {
      if (e.target.closest('#dropclip-video-player') || e.target.closest('#btn-dropclip-clear-video') || e.target.closest('.dropclip-tpl-card')) return;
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
  }`;

const newEventsTarget = `function bindDropClipEvents() {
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
  });`;

if (!js.includes(oldEventsTarget)) {
  console.error('Could not find oldEventsTarget');
  process.exit(1);
}
js = js.replace(oldEventsTarget, newEventsTarget);

// 4. REPLACE handleDropClipVideo AND clearDropClipVideo
const oldHandleTarget = `function handleDropClipVideo(file) {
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
    player.loop = true;
    player.muted = true;
    player.onloadedmetadata = () => {
      dropclipVideoDuration = player.duration || 30;
      dropclipVideoWidth = player.videoWidth || 1080;
      dropclipVideoHeight = player.videoHeight || 1920;

      if (nameEl) {
        nameEl.textContent = (file.name === 'demo_sample.mp4') ? 'วิดีโอตัวอย่าง (demo_sample.mp4)' : file.name;
      }
      if (durEl) durEl.textContent = \`ความยาว: \${dropclipVideoDuration.toFixed(1)}s\`;
      if (resEl) resEl.textContent = \`ความชัด: \${dropclipVideoWidth}×\${dropclipVideoHeight}\`;

      const scrub = $('#dropclip-canvas-scrub');
      if (scrub) {
        scrub.max = dropclipVideoDuration;
        scrub.value = 0;
      }
      const timeEl = $('#dropclip-canvas-time');
      if (timeEl) timeEl.textContent = \`0.0s / \${dropclipVideoDuration.toFixed(1)}s\`;

      player.play().catch(() => {});
      const playBtn = $('#dropclip-canvas-play');
      if (playBtn) {
        playBtn.textContent = 'Pause';
        playBtn.classList.add('canvas-play');
      }
    };

    player.ontimeupdate = () => {
      const cur = player.currentTime || 0;
      const dur = player.duration || dropclipVideoDuration || 30;
      const timeEl = $('#dropclip-canvas-time');
      if (timeEl) timeEl.textContent = \`\${cur.toFixed(1)}s / \${dur.toFixed(1)}s\`;
      const scrub = $('#dropclip-canvas-scrub');
      if (scrub && !scrub.matches(':active')) {
        scrub.value = cur;
      }
      const prog = $('#dropclip-canvas-progress-fill');
      if (prog) {
        prog.style.width = dur > 0 ? \`\${(cur / dur) * 100}%\` : '0%';
      }
    };
  }

  if (zoneEmpty) zoneEmpty.classList.add('hidden');
  if (previewWrap) previewWrap.classList.remove('hidden');
  if (clearBtn) clearBtn.classList.remove('hidden');
  if (dropzone) dropzone.classList.add('has-preview');
  const vCard = $('#dropclip-card-video');
  if (vCard) vCard.classList.add('has-preview');

  setDropClipPreviewTemplate(dropclipActivePreviewTemplateId);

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
}`;

const newHandleTarget = `function handleDropClipVideo(file) {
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
  }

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
}`;

if (!js.includes(oldHandleTarget)) {
  console.error('Could not find oldHandleTarget');
  process.exit(1);
}
js = js.replace(oldHandleTarget, newHandleTarget);

// 5. UPDATE startDropClipCreation
// Check footage validation
const oldValidation = `  if (!dropclipVideoFile || !dropclipVideoUrl) {
    toast('กรุณาโยนคลิปวิดีโอ (หรือเลือกไฟล์วิดีโอ) ก่อนครับ');
    return;
  }`;

const newValidation = `  const activePool = dropclipFootageList.filter(f => f.isSelected !== false);
  if (!activePool.length) {
    toast('กรุณาเลือกหรือเพิ่มคลิปวิดีโอในคลังฟุตเทจอย่างน้อย 1 คลิปครับ');
    return;
  }`;

if (!js.includes(oldValidation)) {
  console.error('Could not find oldValidation');
  process.exit(1);
}
js = js.replace(oldValidation, newValidation);

// Update preloading and render loop in startDropClipCreation
const oldPreloadTarget = `    // Preload source video element for frame-seeking
    const videoSourceEl = document.createElement('video');
    videoSourceEl.crossOrigin = 'anonymous';
    videoSourceEl.muted = true;
    videoSourceEl.playsInline = true;
    videoSourceEl.src = dropclipVideoUrl;
    await new Promise((resolve) => {
      videoSourceEl.onloadeddata = resolve;
      videoSourceEl.onerror = resolve;
      videoSourceEl.load();
    });`;

const newPreloadTarget = `    // Preload all selected video elements for timeline slicing & transitions
    const footagesToLoad = (activePool.length === 1)
      ? [activePool[0], activePool[0]] // duplicate single clip so looping crossfade has 2 independent video elements
      : activePool;

    const loadedFootages = await Promise.all(footagesToLoad.map(async (item) => {
      const el = document.createElement('video');
      el.crossOrigin = 'anonymous';
      el.muted = true;
      el.playsInline = true;
      el.src = item.url;
      await new Promise((resolve) => {
        el.onloadeddata = resolve;
        el.onerror = resolve;
        el.load();
      });
      return { item, el };
    }));`;

if (!js.includes(oldPreloadTarget)) {
  console.error('Could not find oldPreloadTarget');
  process.exit(1);
}
js = js.replace(oldPreloadTarget, newPreloadTarget);

// Update render loop start and drawFrame
const oldLoopTarget = `      // Prepare video playback position
      videoSourceEl.currentTime = v.video_start_time || 0;
      videoSourceEl.play().catch(() => {});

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

          // 1. FULL-BLEED VIDEO (NO CARD FRAME - USER FOOTAGE DOMINATES SCREEN)
          if (videoSourceEl.readyState >= 2) {
            const vw = videoSourceEl.videoWidth || outWidth;
            const vh = videoSourceEl.videoHeight || outHeight;
            const scale = Math.max(outWidth / vw, outHeight / vh);
            const dw = vw * scale;
            const dh = vh * scale;
            const dx = (outWidth - dw) / 2;
            const dy = (outHeight - dh) / 2;
            ctx.drawImage(videoSourceEl, dx, dy, dw, dh);
          } else {
            ctx.fillStyle = '#0f172a';
            ctx.fillRect(0, 0, outWidth, outHeight);
          }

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

      videoSourceEl.pause();`;

const newLoopTarget = `      // Build multi-footage timeline slices for this variation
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
      });`;

if (!js.includes(oldLoopTarget)) {
  console.error('Could not find oldLoopTarget');
  process.exit(1);
}
js = js.replace(oldLoopTarget, newLoopTarget);

fs.writeFileSync('web/app.js', js, 'utf8');
console.log('Successfully updated web/app.js with multi-footage support!');
