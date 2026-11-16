with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

target_load = """async function loadBatchClipLibrary() {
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
}"""

replacement_load = """async function loadBatchClipLibrary() {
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
}"""

norm_text = text.replace('\r\n', '\n')
norm_target = target_load.replace('\r\n', '\n')
norm_replacement = replacement_load.replace('\r\n', '\n')

if norm_target in norm_text:
    norm_text = norm_text.replace(norm_target, norm_replacement, 1)
    print('Updated loadBatchClipLibrary')
else:
    print('Target loadBatchClipLibrary not found')

# Also add window exports at end of bindBatchEvents
bind_target = """function bindBatchEvents() {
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
}"""

bind_replacement = """function bindBatchEvents() {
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

  window.batchSelectedIndices = batchSelectedIndices;
  window.loadBatchClipLibrary = loadBatchClipLibrary;
  window.selectAllBatchClipItems = selectAllBatchClipItems;
  window.chooseBatchOutputDirectory = chooseBatchOutputDirectory;
  window.startBatchClipCreation = startBatchClipCreation;
}"""

norm_bind_target = bind_target.replace('\r\n', '\n')
norm_bind_replacement = bind_replacement.replace('\r\n', '\n')

if norm_bind_target in norm_text:
    norm_text = norm_text.replace(norm_bind_target, norm_bind_replacement, 1)
    print('Updated bindBatchEvents and window exports')
else:
    print('Target bindBatchEvents not found')

with open('web/app.js', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(norm_text.replace('\n', '\r\n'))

print('Finished patching web/app.js')
