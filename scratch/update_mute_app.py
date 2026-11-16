import re, sys
sys.stdout.reconfigure(encoding='utf-8')

print("=== UPDATING WEB/APP.JS FOR COMPREHENSIVE AUDIO MUTING & VOICE FALLBACK ===")
with open('web/app.js', 'r', encoding='utf-8') as f:
    code = f.read()

# Helper for LF / CRLF replace
def smart_replace(src, old, new, label=""):
    if old in src:
        print(f"✓ Replaced (LF): {label}")
        return src.replace(old, new)
    elif old.replace('\n', '\r\n') in src:
        print(f"✓ Replaced (CRLF): {label}")
        return src.replace(old.replace('\n', '\r\n'), new.replace('\n', '\r\n'))
    else:
        print(f"✗ NOT FOUND: {label}")
        return src

# 1. line 10982 video element
old_10982 = """  video.loop = true;
  video.muted = true;
  video.playsInline = true;"""
new_10982 = """  video.loop = true;
  video.muted = true;
  video.defaultMuted = true;
  video.volume = 0;
  video.playsInline = true;"""
code = smart_replace(code, old_10982, new_10982, "line 10982 canvas video")

# 2. preloadMediaElements video
old_preload = """            const vid = document.createElement('video');
            vid.crossOrigin = 'anonymous';
            vid.src = getSafeMediaUrl(src);
            vid.muted = true;
            vid.playsInline = true;"""
new_preload = """            const vid = document.createElement('video');
            vid.crossOrigin = 'anonymous';
            vid.src = getSafeMediaUrl(src);
            vid.muted = true;
            vid.defaultMuted = true;
            vid.volume = 0;
            vid.playsInline = true;"""
code = smart_replace(code, old_preload, new_preload, "preloadMediaElements video")

# 3. Menu 4 batch thumbnails
old_batch_thumb = """        ${m.type === 'video'
          ? `<video src="${m.url}" muted playsinline></video>`
          : `<img src="${m.url}" alt="${escapeHtml(m.name)}">`
        }"""
new_batch_thumb = """        ${m.type === 'video'
          ? `<video src="${m.url}" muted playsinline preload="metadata" oncanplay="this.muted=true;this.volume=0;"></video>`
          : `<img src="${m.url}" alt="${escapeHtml(m.name)}">`
        }"""
code = smart_replace(code, old_batch_thumb, new_batch_thumb, "Menu 4 batch thumbnails")

# 4. Menu 4 Stage 5 preloading (images & videos)
old_batch_preload = """      // Preload images
      const loadedImages = new Map();
      for (const m of mediaList) {
        const url = m.url || m.src;
        if (url && !loadedImages.has(url)) {
          try {
            const img = await new Promise((resolve) => {
              const el = new Image();
              el.crossOrigin = 'anonymous';
              el.onload = () => resolve(el);
              el.onerror = () => resolve(null);
              el.src = url;
            });
            if (img) loadedImages.set(url, img);
          } catch (_) {}
        }
      }"""
new_batch_preload = """      // Preload images & videos (strictly muted)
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
      }"""
code = smart_replace(code, old_batch_preload, new_batch_preload, "Menu 4 Stage 5 preloading")

# 5. Menu 4 draw frame video sync
old_draw_sync = """        const mediaImg = activeMedia ? loadedImages.get(activeMedia.url || activeMedia.src) : null;

        drawFrameToCanvas(ctx, {"""
new_draw_sync = """        const mediaImg = activeMedia ? loadedImages.get(activeMedia.url || activeMedia.src) : null;
        if (mediaImg && mediaImg.tagName === 'VIDEO') {
          mediaImg.muted = true;
          mediaImg.defaultMuted = true;
          mediaImg.volume = 0;
          const targetTime = curTime % Math.max(1, mediaImg.duration || 10);
          if (Math.abs(mediaImg.currentTime - targetTime) > 0.3) {
            try { mediaImg.currentTime = targetTime; } catch (_) {}
          }
        }

        drawFrameToCanvas(ctx, {"""
code = smart_replace(code, old_draw_sync, new_draw_sync, "Menu 4 draw frame video sync")

# 6. Menu 4 voice synthesis fallback for ANY failure
old_batch_tts_catch = """          if (!ttsRes.ok) {
            const errJson = await ttsRes.json().catch(() => ({}));
            const isQuota = (ttsRes.status === 429) || errJson.quota_exhausted || errJson.both_models_failed ||
                            (errJson.error && (errJson.error.includes('QUOTA') || errJson.error.includes('429') || errJson.error.includes('ไม่ตอบสนอง') || errJson.error.toLowerCase().includes('quota') || errJson.error.includes('ResourceExhausted')));
            if (isQuota) {
              console.warn(`[Batch] Voice '${activeVoice}' not responding or quota exhausted, marking as exhausted.`);
              exhaustedVoices.add(activeVoice);
              const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
              if (nextVoices.length > 0) {
                toast(`⚠️ เสียง ${activeVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง ${nextVoices[0]} ที่เลือกไว้แทน...`);
                activeVoice = nextVoices[0];
                continue;
              } else {
                const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียง Microsoft Edge)`;
                alert(alertMsg);
                throw new Error('QUOTA_ALL_EXHAUSTED');
              }
            }
            throw new Error(errJson.error || `Voice synthesis failed (${ttsRes.status})`);
          }"""

new_batch_tts_catch = """          if (!ttsRes.ok) {
            const errJson = await ttsRes.json().catch(() => ({}));
            console.warn(`[Batch] Voice '${activeVoice}' error (${ttsRes.status}):`, errJson);
            exhaustedVoices.add(activeVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(`⚠️ เสียง ${activeVoice} ใช้งานไม่ได้ สลับไปใช้เสียง ${nextVoices[0]} แทน...`);
              activeVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) ไม่สามารถใช้งานได้\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียง Microsoft Edge)`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }"""
code = smart_replace(code, old_batch_tts_catch, new_batch_tts_catch, "Menu 4 batch tts error fallback")

# 7. Menu 5 addDropClipFiles metadata probe
old_drop_meta = """    const meta = await new Promise((resolve) => {
      const v = document.createElement('video');
      v.preload = 'metadata';
      v.src = url;"""
new_drop_meta = """    const meta = await new Promise((resolve) => {
      const v = document.createElement('video');
      v.preload = 'metadata';
      v.muted = true;
      v.defaultMuted = true;
      v.volume = 0;
      v.src = url;"""
code = smart_replace(code, old_drop_meta, new_drop_meta, "Menu 5 addDropClipFiles metadata probe")

# 8. Menu 5 applyActiveDropClipFootage
old_drop_player = """  if (player) {
    player.src = item.url;
    player.loop = false; // We handle loop and sequential advance via JS onended
    player.muted = true;"""
new_drop_player = """  if (player) {
    player.src = item.url;
    player.loop = false; // We handle loop and sequential advance via JS onended
    player.muted = true;
    player.defaultMuted = true;
    player.volume = 0;"""
code = smart_replace(code, old_drop_player, new_drop_player, "Menu 5 applyActiveDropClipFootage player")

# 9. Menu 5 footage strip thumbnails
old_strip_thumb = """      <button type="button" class="dropclip-item-delete dropclip-footage-del" title="ลบคลิปนี้ออกจากคลัง">✕</button>
      <video class="footage-thumb-video" src="${item.url}" muted preload="metadata" playsinline></video>"""
new_strip_thumb = """      <button type="button" class="dropclip-item-delete dropclip-footage-del" title="ลบคลิปนี้ออกจากคลัง">✕</button>
      <video class="footage-thumb-video" src="${item.url}" muted preload="metadata" playsinline oncanplay="this.muted=true;this.volume=0;"></video>"""
code = smart_replace(code, old_strip_thumb, new_strip_thumb, "Menu 5 strip thumb html")

old_strip_vid = """    const thumbVid = tile.querySelector('.footage-thumb-video');
    if (thumbVid) {
      thumbVid.onloadedmetadata = () => {"""
new_strip_vid = """    const thumbVid = tile.querySelector('.footage-thumb-video');
    if (thumbVid) {
      thumbVid.muted = true;
      thumbVid.defaultMuted = true;
      thumbVid.volume = 0;
      thumbVid.onloadedmetadata = () => {"""
code = smart_replace(code, old_strip_vid, new_strip_vid, "Menu 5 strip thumb JS")

# 10. Menu 5 renderTimelineFootageFrame
old_timeline_play = """  if (curEl) {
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
    if (nextEl.paused) nextEl.play().catch(() => {});"""

new_timeline_play = """  if (curEl) {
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
    if (nextEl.paused) nextEl.play().catch(() => {});"""
code = smart_replace(code, old_timeline_play, new_timeline_play, "Menu 5 renderTimelineFootageFrame play")

# 11. Menu 5 startDropClipCreation preload
old_drop_start = """    const loadedFootages = await Promise.all(footagesToLoad.map(async (item) => {
      const el = document.createElement('video');
      el.crossOrigin = 'anonymous';
      el.muted = true;
      el.playsInline = true;
      el.src = item.url;"""
new_drop_start = """    const loadedFootages = await Promise.all(footagesToLoad.map(async (item) => {
      const el = document.createElement('video');
      el.crossOrigin = 'anonymous';
      el.muted = true;
      el.defaultMuted = true;
      el.volume = 0;
      el.playsInline = true;
      el.src = item.url;"""
code = smart_replace(code, old_drop_start, new_drop_start, "Menu 5 startDropClipCreation preload")

# 12. Menu 5 voice failure fallback for ANY failure
old_drop_tts_catch = """          if (!ttsRes.ok) {
            const errJson = await ttsRes.json().catch(() => ({}));
            const isQuota = (ttsRes.status === 429) || errJson.quota_exhausted || errJson.both_models_failed ||
                            (errJson.error && (errJson.error.includes('QUOTA') || errJson.error.includes('429') || errJson.error.includes('ไม่ตอบสนอง') || errJson.error.toLowerCase().includes('quota') || errJson.error.includes('ResourceExhausted')));
            if (isQuota) {
              console.warn(`[DropClip] Voice '${targetVoice}' not responding or quota exhausted, marking as exhausted.`);
              exhaustedVoices.add(targetVoice);
              const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
              if (nextVoices.length > 0) {
                toast(`⚠️ เสียง ${targetVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง ${nextVoices[0]} ที่เลือกไว้แทน...`);
                targetVoice = nextVoices[0];
                continue;
              } else {
                const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียง Microsoft Edge)`;
                alert(alertMsg);
                throw new Error('QUOTA_ALL_EXHAUSTED');
              }
            }
            throw new Error(errJson.error || `Voice synthesis failed (${ttsRes.status})`);
          }"""

new_drop_tts_catch = """          if (!ttsRes.ok) {
            const errJson = await ttsRes.json().catch(() => ({}));
            console.warn(`[DropClip] Voice '${targetVoice}' error (${ttsRes.status}):`, errJson);
            exhaustedVoices.add(targetVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(`⚠️ เสียง ${targetVoice} ใช้งานไม่ได้ สลับไปใช้เสียง ${nextVoices[0]} แทน...`);
              targetVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = `⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (${checkedVoices.join(', ')}) ไม่สามารถใช้งานได้\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียง Microsoft Edge)`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }"""
code = smart_replace(code, old_drop_tts_catch, new_drop_tts_catch, "Menu 5 dropclip tts error fallback")

with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(code)

print("Finished updating web/app.js")
