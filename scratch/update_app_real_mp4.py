with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

target = """      const webmBlob = await recordPromise;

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
      };"""

replacement = """      const webmBlob = await recordPromise;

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
        hookAngle: v.hook_angle,
        scriptSnippet: v.script_text,
        duration: actualDur,
        downloadUrl: finalMp4Url,
        blob: finalMp4Blob,
        filename: `DropClip_V${v.version_index}_${v.header_top.replace(/[^a-zA-Z0-9ก-๙]/g, '_').slice(0, 20)}.mp4`
      };"""

if target in text:
    text = text.replace(target, replacement, 1)
    with open('web/app.js', 'w', encoding='utf-8') as f:
        f.write(text)
    print('Successfully updated web/app.js to use real MP4 blobs!')
else:
    print('Warning: target snippet not found in app.js!')
