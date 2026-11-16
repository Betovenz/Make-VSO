with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Add batchCustomMediaList declaration
target_decl = "let batchSelectedResolution = { aspect: '9:16', width: 1080, height: 1920, label: '9:16 Vertical (TikTok / Reels)' };"
replacement_decl = """let batchSelectedResolution = { aspect: '9:16', width: 1080, height: 1920, label: '9:16 Vertical (TikTok / Reels)' };
let batchCustomMediaList = [];"""

if target_decl in text and 'let batchCustomMediaList' not in text:
    text = text.replace(target_decl, replacement_decl, 1)
    print('Added batchCustomMediaList declaration!')

# 2. Add handlers and bind events
target_bind = """function bindBatchEvents() {
  const loadBtn = $('#btn-batch-load-library');"""

replacement_bind = """function handleBatchCustomMediaUpload(e) {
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
          ? `<video src="${m.url}" muted playsinline></video>`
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

  const loadBtn = $('#btn-batch-load-library');"""

if target_bind in text:
    text = text.replace(target_bind, replacement_bind, 1)
    print('Added custom media handlers and bound events!')
else:
    print('Warning: target_bind not found!')

# 3. Update STAGE 2: MEDIA in startBatchClipCreation
old_stage2 = """      // STAGE 2: MEDIA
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
        mediaList = BATCH_FALLBACK_IMAGES.map((src, fIdx) => ({
          id: `fallback-${fIdx}`,
          src,
          url: src,
          type: 'image'
        }));
      }"""

new_stage2 = """      // STAGE 2: MEDIA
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
          mediaList = BATCH_FALLBACK_IMAGES.map((src, fIdx) => ({
            id: `fallback-${fIdx}`,
            src,
            url: src,
            type: 'image'
          }));
        }
      }"""

if old_stage2 in text:
    text = text.replace(old_stage2, new_stage2, 1)
    print('Updated STAGE 2: MEDIA with custom footage support!')
else:
    print('Warning: old_stage2 not found!')

with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(text)
print('Successfully saved web/app.js!')
