const fs = require('fs');

let code = fs.readFileSync('web/app.js', 'utf8');

const targetFunc = `function buildDropClipSubtitleScenes(fullText, totalDuration) {
  if (!fullText) fullText = 'สินค้าคุณภาพพรีเมียม โปรแรงลดพิเศษวันนี้ จัดส่งฟรีทั่วประเทศ';
  const clean = String(fullText).replace(/[\\r]+/g, '').trim();
  let rawChunks = clean.split(/[\\n\\.\\!\\?]+/g).map(s => s.trim()).filter(Boolean);

  let refinedChunks = [];
  for (const chunk of rawChunks) {
    if (chunk.length <= 34) {
      refinedChunks.push(chunk);
    } else {
      if (typeof Intl !== 'undefined' && Intl.Segmenter) {
        try {
          const seg = new Intl.Segmenter('th', { granularity: 'word' });
          const words = [...seg.segment(chunk)].map(s => s.segment);
          let cur = '';
          for (const w of words) {
            if ((cur + w).length > 28 && cur.length >= 12) {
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
}`;

const replacementFunc = `function buildDropClipSubtitleScenes(fullText, totalDuration) {
  if (!fullText) fullText = 'สินค้าคุณภาพพรีเมียม โปรแรงลดพิเศษวันนี้ จัดส่งฟรีทั่วประเทศ';
  const clean = String(fullText).replace(/[\\r]+/g, '').trim();
  let rawChunks = clean.split(/[\\n\\.\\!\\?]+/g).map(s => s.trim()).filter(Boolean);

  let refinedChunks = [];
  for (const chunk of rawChunks) {
    if (chunk.includes(' ')) {
      const spaceParts = chunk.split(/\\s+/).filter(Boolean);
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
}`;

if (code.includes(targetFunc)) {
  code = code.replace(targetFunc, replacementFunc);
  console.log('Replaced LF');
} else if (code.includes(targetFunc.replace(/\n/g, '\r\n'))) {
  code = code.replace(targetFunc.replace(/\n/g, '\r\n'), replacementFunc.replace(/\n/g, '\r\n'));
  console.log('Replaced CRLF');
} else {
  console.error('Target function not found!');
  process.exit(1);
}

fs.writeFileSync('web/app.js', code, 'utf8');
console.log('Successfully updated buildDropClipSubtitleScenes in web/app.js');
