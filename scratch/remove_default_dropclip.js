const fs = require('fs');

let code = fs.readFileSync('web/app.js', 'utf8');

// 1. In initDropClipStudio: remove auto-loading demo clip on refresh
const oldInit = `  // Auto-load Live Studio preview clip immediately on page load
  if (dropclipFootageList.length === 0) {
    loadDropClipDefaultVideo();
  }`;

const newInit = `  // Default footage list starts clean and empty on refresh (no auto-load demo clip)
  if (dropclipFootageList.length === 0) {
    clearDropClipVideo(true);
  }`;

if (!code.includes(oldInit)) {
  console.error('Could not find oldInit');
  process.exit(1);
}
code = code.replace(oldInit, newInit);

// 2. In renderDropClipFootageStrip: update countBadge when total === 0
const oldCountBadge = `  if (countBadge) {
    countBadge.textContent = \`\${selectedCount}/\${total} คลิป · พร้อมตัด\`;
    countBadge.className = (selectedCount > 0) ? 'badge-tag tag-emerald' : 'badge-tag tag-amber';
  }`;

const newCountBadge = `  if (countBadge) {
    if (total === 0) {
      countBadge.textContent = '0/0 คลิป · ยังไม่มีคลิป';
      countBadge.className = 'badge-tag tag-amber';
    } else {
      countBadge.textContent = \`\${selectedCount}/\${total} คลิป · พร้อมตัด\`;
      countBadge.className = (selectedCount > 0) ? 'badge-tag tag-emerald' : 'badge-tag tag-amber';
    }
  }`;

if (!code.includes(oldCountBadge)) {
  console.error('Could not find oldCountBadge');
  process.exit(1);
}
code = code.replace(oldCountBadge, newCountBadge);

// 3. Clean up duplicate clearDropClipVideo functions
const oldClearFns = `function clearDropClipVideo(skipArrayReset = false) {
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

const newClearFns = `function clearDropClipVideo(skipArrayReset = false) {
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
}`;

let normCode = code.replace(/\r\n/g, '\n');
if (!normCode.includes(oldClearFns)) {
  console.error('Could not find oldClearFns');
  process.exit(1);
}
normCode = normCode.replace(oldClearFns, newClearFns);

fs.writeFileSync('web/app.js', normCode, 'utf8');
console.log('Successfully updated web/app.js: default demo clip removed on refresh!');
