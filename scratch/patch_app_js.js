const fs = require('fs');
const path = require('path');

const appJsPath = path.join(__dirname, '..', 'web', 'app.js');
let content = fs.readFileSync(appJsPath, 'utf8');

// Section 1: Header replacement code
const newHeaderAndSubtitleCode = `// THAI CANVAS WORD WRAPPING (Intl.Segmenter aware)
function wrapThaiCanvasText(ctx, text, maxWidth, maxLines = 3) {
  if (!text) return [''];
  const clean = String(text).replace(/[\\r\\n]+/g, ' ').trim();
  if (!clean) return [''];
  if (ctx.measureText(clean).width <= maxWidth) return [clean];

  if (typeof Intl !== 'undefined' && Intl.Segmenter) {
    try {
      const segmenter = new Intl.Segmenter('th', { granularity: 'word' });
      const words = [...segmenter.segment(clean)].map(s => s.segment);
      const lines = [];
      let curLine = '';
      for (const w of words) {
        const testLine = curLine ? (curLine + w) : w;
        if (ctx.measureText(testLine).width > maxWidth && curLine.trim().length > 0) {
          lines.push(curLine.trim());
          curLine = w;
        } else {
          curLine = testLine;
        }
      }
      if (curLine.trim()) lines.push(curLine.trim());
      return lines.slice(0, maxLines);
    } catch (_) {}
  }

  // Fallback: split by whitespace
  const words = clean.split(/\\s+/);
  const lines = [];
  let curLine = '';
  for (const w of words) {
    const testLine = curLine ? (curLine + ' ' + w) : w;
    if (ctx.measureText(testLine).width > maxWidth && curLine.trim().length > 0) {
      lines.push(curLine.trim());
      curLine = w;
    } else {
      curLine = testLine;
    }
  }
  if (curLine.trim()) lines.push(curLine.trim());
  return lines.length ? lines.slice(0, maxLines) : [clean];
}

function drawCanvasBadge(ctx, text, cx, y, bg, color, outHeight, font) {
  ctx.save();
  const isVertical = outHeight >= 1200;
  const bFontSize = isVertical ? Math.max(22, Math.round(outHeight * 0.021)) : Math.max(16, Math.round(outHeight * 0.026));
  ctx.font = \`800 \${bFontSize}px "\${font}", sans-serif\`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const metrics = ctx.measureText(text);
  const bw = Math.round(metrics.width + bFontSize * 1.4);
  const bh = Math.round(bFontSize * 1.8);

  ctx.fillStyle = bg;
  ctx.beginPath();
  ctx.roundRect(cx - bw / 2, y, bw, bh, Math.round(bh / 2));
  ctx.fill();

  ctx.fillStyle = color;
  ctx.fillText(text, cx, y + bh / 2 + 1);
  ctx.restore();
  return { width: bw, height: bh };
}

// CANVAS DRAWING: 18 HIGH-IMPACT TIKTOK/REELS HEADER STYLES (10 FRAMELESS + 8 BOXED)
function drawDropClipCanvasHeader(ctx, templateId, headerText, badgeText, outWidth, outHeight, font) {
  if (!headerText) return;
  const isVertical = (outHeight / outWidth) >= 1.2;

  // Prominent headline sizing for TikTok / Reels mobile readability
  let titleFontSize = isVertical ? Math.round(outHeight * 0.048) : Math.round(outHeight * 0.062);
  const maxTitleWidth = Math.round(outWidth * 0.84);

  // Measure and wrap Thai text nicely across 1-3 lines
  ctx.font = \`900 \${titleFontSize}px "\${font}", sans-serif\`;
  let lines = wrapThaiCanvasText(ctx, headerText, maxTitleWidth, 3);

  // If any line still overflows max width, shrink font size smoothly
  for (let attempt = 0; attempt < 5; attempt++) {
    const widest = Math.max(...lines.map(l => ctx.measureText(l).width));
    if (widest > maxTitleWidth && titleFontSize > Math.round(outHeight * 0.034)) {
      titleFontSize = Math.round(titleFontSize * (maxTitleWidth / widest) * 0.96);
      ctx.font = \`900 \${titleFontSize}px "\${font}", sans-serif\`;
      lines = wrapThaiCanvasText(ctx, headerText, maxTitleWidth, 3);
    } else {
      break;
    }
  }

  const lineH = Math.round(titleFontSize * 1.24);
  const strokeW = Math.max(7, Math.round(titleFontSize * 0.16));

  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  if (templateId && templateId.startsWith('frameless-')) {
    // ==========================================
    // 10 FRAMELESS HEADERS (NO BACKGROUND BOX)
    // ==========================================
    let badgeH = 0;
    const badgeY = Math.round(outHeight * 0.048);

    if (badgeText) {
      let bBg = '#ef4444', bFg = '#ffffff';
      if (templateId === 'frameless-impact-yellow') { bBg = '#000000'; bFg = '#fde047'; }
      else if (templateId === 'frameless-pure-white') { bBg = 'rgba(0,0,0,0.75)'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-fire-gradient') { bBg = '#dc2626'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-neon-cyan') { bBg = '#06b6d4'; bFg = '#080f1a'; }
      else if (templateId === 'frameless-tiktok-duo') { bBg = '#fde047'; bFg = '#000000'; }
      else if (templateId === 'frameless-flame-line') { bBg = '#f97316'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-hot-pink') { bBg = '#ec4899'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-lime-flash') { bBg = '#84cc16'; bFg = '#000000'; }
      else if (templateId === 'frameless-luxury-gold') { bBg = '#f59e0b'; bFg = '#000000'; }
      else if (templateId === 'frameless-breaking-red') { bBg = '#dc2626'; bFg = '#ffffff'; }

      const bInfo = drawCanvasBadge(ctx, badgeText, outWidth / 2, badgeY, bBg, bFg, outHeight, font);
      badgeH = bInfo.height;
    }

    const titleStartY = badgeText ? (badgeY + badgeH + Math.round(outHeight * 0.022)) : Math.round(outHeight * 0.062);

    ctx.font = \`900 \${titleFontSize}px "\${font}", sans-serif\`;
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;
    ctx.lineWidth = strokeW;

    lines.forEach((line, idx) => {
      const lineY = titleStartY + (idx * lineH) + (titleFontSize * 0.45);

      // Stroke
      ctx.strokeStyle = (templateId === 'frameless-breaking-red') ? '#991b1b' : '#000000';
      ctx.shadowColor = 'rgba(0, 0, 0, 0.9)';
      ctx.shadowBlur = 12;
      ctx.strokeText(line, outWidth / 2, lineY);
      ctx.shadowBlur = 0;

      // Fill & Effects
      if (templateId === 'frameless-impact-yellow') {
        ctx.fillStyle = '#fde047';
      } else if (templateId === 'frameless-pure-white') {
        ctx.fillStyle = '#ffffff';
      } else if (templateId === 'frameless-neon-cyan') {
        ctx.fillStyle = '#67e8f9';
        ctx.shadowColor = '#06b6d4';
        ctx.shadowBlur = 18;
      } else if (templateId === 'frameless-fire-gradient') {
        const fg = ctx.createLinearGradient(0, lineY - lineH * 0.4, 0, lineY + lineH * 0.4);
        fg.addColorStop(0, '#fef08a');
        fg.addColorStop(0.4, '#ea580c');
        fg.addColorStop(1, '#dc2626');
        ctx.fillStyle = fg;
      } else if (templateId === 'frameless-tiktok-duo') {
        ctx.fillStyle = (idx === 0 && lines.length > 1) ? '#ffffff' : '#fde047';
      } else if (templateId === 'frameless-flame-line') {
        ctx.fillStyle = '#ffffff';
      } else if (templateId === 'frameless-hot-pink') {
        ctx.fillStyle = '#f472b6';
        ctx.shadowColor = '#ec4899';
        ctx.shadowBlur = 16;
      } else if (templateId === 'frameless-lime-flash') {
        ctx.fillStyle = '#a3e635';
        ctx.shadowColor = '#84cc16';
        ctx.shadowBlur = 14;
      } else if (templateId === 'frameless-luxury-gold') {
        const gg = ctx.createLinearGradient(0, lineY - lineH * 0.4, 0, lineY + lineH * 0.4);
        gg.addColorStop(0, '#ffffff');
        gg.addColorStop(0.35, '#fef08a');
        gg.addColorStop(1, '#d97706');
        ctx.fillStyle = gg;
      } else if (templateId === 'frameless-breaking-red') {
        ctx.fillStyle = '#fde047';
      } else {
        ctx.fillStyle = '#ffffff';
      }

      ctx.fillText(line, outWidth / 2, lineY);
      ctx.shadowBlur = 0;

      // Underline for frameless-flame-line beneath the last line
      if (templateId === 'frameless-flame-line' && idx === lines.length - 1) {
        const textMetrics = ctx.measureText(line);
        const barW = Math.min(outWidth * 0.82, textMetrics.width + 24);
        const barH = Math.max(5, Math.round(outHeight * 0.004));
        const barY = lineY + Math.round(titleFontSize * 0.55);
        ctx.fillStyle = '#f97316';
        ctx.fillRect((outWidth - barW) / 2, barY, barW, barH);
      }
    });

  } else {
    // ==========================================
    // 8 BOXED BANNER HEADERS (ADAPTIVE CONTAINER)
    // ==========================================
    const headerBoxW = Math.round(outWidth * 0.90);
    const headerBoxX = (outWidth - headerBoxW) / 2;
    const headerBoxY = Math.round(outHeight * 0.040);
    const radius = templateId === 'duo-capsule-tag' ? 32 : (templateId === 'minimal-accent-underline' ? 10 : 16);

    const isBoxedVertical = isVertical;
    const bFontSize = isBoxedVertical ? Math.max(20, Math.round(outHeight * 0.019)) : Math.max(15, Math.round(outHeight * 0.024));
    const badgeH = badgeText ? Math.round(bFontSize * 1.8) : 0;
    const innerPadTop = Math.round(outHeight * 0.016);
    const innerPadBtm = Math.round(outHeight * 0.020);
    const gapBetweenBadgeAndTitle = badgeText ? Math.round(outHeight * 0.012) : 0;
    const contentH = badgeH + gapBetweenBadgeAndTitle + (lines.length * lineH);
    const headerBoxH = Math.max(Math.round(outHeight * 0.105), contentH + innerPadTop + innerPadBtm);

    // 1. Draw Box Background & Accent Borders
    if (templateId === 'bold-gold-banner') {
      ctx.fillStyle = 'rgba(15, 23, 42, 0.94)';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      // Outer thick gold line
      ctx.lineWidth = 5;
      ctx.strokeStyle = '#f59e0b';
      ctx.stroke();

      // Inner subtle gold line
      ctx.beginPath();
      ctx.roundRect(headerBoxX + 4, headerBoxY + 4, headerBoxW - 8, headerBoxH - 8, radius - 4);
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = '#fbbf24';
      ctx.stroke();

    } else if (templateId === 'neon-cyber-glow') {
      ctx.fillStyle = 'rgba(8, 15, 26, 0.94)';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.shadowColor = '#06b6d4';
      ctx.shadowBlur = 22;
      ctx.lineWidth = 4;
      ctx.strokeStyle = '#06b6d4';
      ctx.stroke();
      ctx.shadowBlur = 0;

    } else if (templateId === 'comic-pop-black') {
      ctx.fillStyle = '#000000';
      ctx.beginPath();
      ctx.roundRect(headerBoxX + 6, headerBoxY + 6, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.fillStyle = '#fde047';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.lineWidth = 5;
      ctx.strokeStyle = '#000000';
      ctx.stroke();

    } else if (templateId === 'minimal-accent-underline') {
      ctx.fillStyle = 'rgba(18, 18, 24, 0.94)';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      const gradLine = ctx.createLinearGradient(headerBoxX, 0, headerBoxX + headerBoxW, 0);
      gradLine.addColorStop(0, '#f97316');
      gradLine.addColorStop(0.5, '#ef4444');
      gradLine.addColorStop(1, '#ec4899');
      ctx.fillStyle = gradLine;
      ctx.fillRect(headerBoxX, headerBoxY + headerBoxH - 6, headerBoxW, 6);

    } else if (templateId === 'glass-frost-luxury') {
      ctx.fillStyle = 'rgba(255, 255, 255, 0.22)';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.lineWidth = 2.5;
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.85)';
      ctx.stroke();

    } else if (templateId === 'gradient-fire-badge') {
      const fireGrad = ctx.createLinearGradient(headerBoxX, headerBoxY, headerBoxX + headerBoxW, headerBoxY + headerBoxH);
      fireGrad.addColorStop(0, '#dc2626');
      fireGrad.addColorStop(0.5, '#ea580c');
      fireGrad.addColorStop(1, '#f59e0b');
      ctx.fillStyle = fireGrad;
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.lineWidth = 4;
      ctx.strokeStyle = '#fde047';
      ctx.stroke();

    } else if (templateId === 'duo-capsule-tag') {
      ctx.fillStyle = 'rgba(25, 12, 45, 0.94)';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, radius);
      ctx.fill();

      ctx.shadowColor = '#a855f7';
      ctx.shadowBlur = 18;
      ctx.lineWidth = 4;
      ctx.strokeStyle = '#a855f7';
      ctx.stroke();
      ctx.shadowBlur = 0;

    } else {
      // breaking-broadcast-line (default)
      ctx.fillStyle = '#991b1b';
      ctx.beginPath();
      ctx.roundRect(headerBoxX, headerBoxY, headerBoxW, headerBoxH, 8);
      ctx.fill();

      ctx.fillStyle = '#fbbf24';
      ctx.fillRect(headerBoxX, headerBoxY, headerBoxW, 5);
      ctx.fillRect(headerBoxX, headerBoxY + headerBoxH - 5, headerBoxW, 5);
    }

    // 2. Draw Badge inside Box
    const badgeBoxY = headerBoxY + innerPadTop;
    if (badgeText) {
      if (templateId === 'bold-gold-banner') {
        drawCanvasBadge(ctx, \`★ \${badgeText} ★\`, outWidth / 2, badgeBoxY, '#ef4444', '#ffffff', outHeight, font);
      } else if (templateId === 'neon-cyber-glow') {
        drawCanvasBadge(ctx, badgeText, outWidth / 2, badgeBoxY, '#06b6d4', '#080f1a', outHeight, font);
      } else if (templateId === 'comic-pop-black') {
        drawCanvasBadge(ctx, \`💥 \${badgeText}\`, outWidth / 2, badgeBoxY, '#000000', '#fde047', outHeight, font);
      } else if (templateId === 'minimal-accent-underline') {
        drawCanvasBadge(ctx, \`🔥 \${badgeText}\`, outWidth / 2, badgeBoxY, '#f97316', '#ffffff', outHeight, font);
      } else if (templateId === 'glass-frost-luxury') {
        drawCanvasBadge(ctx, \`✨ \${badgeText}\`, outWidth / 2, badgeBoxY, 'rgba(255,255,255,0.35)', '#ffffff', outHeight, font);
      } else if (templateId === 'gradient-fire-badge') {
        drawCanvasBadge(ctx, \`🚨 \${badgeText}\`, outWidth / 2, badgeBoxY, '#ffffff', '#dc2626', outHeight, font);
      } else if (templateId === 'duo-capsule-tag') {
        drawCanvasBadge(ctx, \`💜 \${badgeText}\`, outWidth / 2, badgeBoxY, '#ec4899', '#ffffff', outHeight, font);
      } else {
        drawCanvasBadge(ctx, \`🔴 \${badgeText}\`, outWidth / 2, badgeBoxY, '#fbbf24', '#7f1d1d', outHeight, font);
      }
    }

    // 3. Draw Title Lines inside Box
    const boxTitleStartY = badgeText ? (badgeBoxY + badgeH + gapBetweenBadgeAndTitle) : (headerBoxY + innerPadTop + 6);

    ctx.font = \`900 \${titleFontSize}px "\${font}", sans-serif\`;
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;

    lines.forEach((line, idx) => {
      const lineY = boxTitleStartY + (idx * lineH) + (titleFontSize * 0.45);

      if (templateId === 'bold-gold-banner') {
        ctx.fillStyle = '#fef08a';
        ctx.shadowColor = 'rgba(0,0,0,0.85)';
        ctx.shadowBlur = 6;
      } else if (templateId === 'neon-cyber-glow') {
        ctx.fillStyle = '#ffffff';
        ctx.shadowColor = '#06b6d4';
        ctx.shadowBlur = 12;
      } else if (templateId === 'comic-pop-black') {
        ctx.fillStyle = '#000000';
        ctx.shadowBlur = 0;
      } else if (templateId === 'minimal-accent-underline' || templateId === 'glass-frost-luxury' || templateId === 'gradient-fire-badge' || templateId === 'duo-capsule-tag' || templateId === 'breaking-broadcast-line') {
        ctx.fillStyle = '#ffffff';
        ctx.shadowColor = 'rgba(0,0,0,0.85)';
        ctx.shadowBlur = 6;
      } else {
        ctx.fillStyle = '#ffffff';
      }

      ctx.fillText(line, outWidth / 2, lineY);
      ctx.shadowBlur = 0;
    });
  }

  ctx.restore();
}

// SUBTITLE TIMINGS & RENDERING (MATCHING MENU 3 "ตัดต่อแบบเดี่ยว")
function prepareDropClipSceneTimings(scenes, totalDuration) {
  if (!Array.isArray(scenes) || !scenes.length) return [];
  const dur = (totalDuration && totalDuration > 0) ? totalDuration : (scenes.length * 4.0);

  const lengths = scenes.map(s => {
    let txt = (s.full_narration || s.narration || (s.line_top + ' ' + s.line_bottom) || '').trim();
    if (!txt) txt = 'ซับไตเติลพากย์ AI';
    s.narration = txt;
    s.full_narration = txt;
    if (!s.line_top || !s.line_bottom) {
      const sp = splitSubtitleIntoTwoLines(txt);
      s.line_top = s.line_top || sp.top || '';
      s.line_bottom = s.line_bottom || sp.bottom || '';
    }
    return Math.max(10, txt.length);
  });

  const totalChars = lengths.reduce((a, b) => a + b, 0);
  let curStart = 0;
  for (let i = 0; i < scenes.length; i++) {
    const isLast = (i === scenes.length - 1);
    const weight = lengths[i] / totalChars;
    const sceneDur = isLast ? Math.max(0.8, dur - curStart) : (weight * dur);
    scenes[i].start = curStart;
    scenes[i].end = isLast ? dur : (curStart + sceneDur);
    curStart = scenes[i].end;
  }
  return scenes;
}

function buildDropClipSubtitleScenes(fullText, totalDuration) {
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
}

function drawDropClipCanvasSubtitles(ctx, curScene, templateObj, outWidth, outHeight, font) {
  if (!curScene) return;
  let subTopRaw = (curScene.line_top || '').replace(/[\\r\\n]+/g, ' ').trim();
  let subBottomRaw = (curScene.line_bottom || '').replace(/[\\r\\n]+/g, ' ').trim();

  if (!subTopRaw && !subBottomRaw) {
    const rawNarr = (curScene.narration || curScene.full_narration || '').trim();
    if (rawNarr) {
      const sp = splitSubtitleIntoTwoLines(rawNarr);
      subTopRaw = sp.top || '';
      subBottomRaw = sp.bottom || '';
    }
  }

  if (!subTopRaw && !subBottomRaw) return;

  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  const isVertical = (outHeight / outWidth) >= 1.2;
  let topFontSize = isVertical ? Math.round(outHeight * 0.027) : Math.round(outHeight * 0.040);
  let bottomFontSize = isVertical ? Math.round(outHeight * 0.034) : Math.round(outHeight * 0.048);
  const maxAllowW = Math.round(outWidth * 0.88);

  // Measure and dynamically shrink if too wide
  if (subTopRaw) {
    ctx.font = \`bold \${topFontSize}px "\${font}", sans-serif\`;
    let topW = ctx.measureText(subTopRaw).width;
    if (topW > maxAllowW) {
      topFontSize = Math.max(Math.round(outHeight * 0.016), Math.round(topFontSize * (maxAllowW / topW)));
    }
  }

  if (subBottomRaw) {
    ctx.font = \`900 \${bottomFontSize}px "\${font}", sans-serif\`;
    let botW = ctx.measureText(subBottomRaw).width;
    if (botW > maxAllowW) {
      bottomFontSize = Math.max(Math.round(outHeight * 0.018), Math.round(bottomFontSize * (maxAllowW / botW)));
    }
  }

  const lineGap = Math.round(Math.max(topFontSize, bottomFontSize) * 1.35);
  const centerY = Math.round(outHeight * 0.81);
  const topY = subBottomRaw ? (centerY - lineGap / 2) : centerY;
  const bottomY = subTopRaw ? (centerY + lineGap / 2) : centerY;

  // Draw Line Top (White, bold, black stroke)
  if (subTopRaw) {
    ctx.font = \`bold \${topFontSize}px "\${font}", sans-serif\`;
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;
    ctx.lineWidth = Math.max(5, Math.round(topFontSize * 0.16));
    ctx.strokeStyle = '#000000';
    ctx.strokeText(subTopRaw, outWidth / 2, topY);

    ctx.fillStyle = '#ffffff';
    ctx.fillText(subTopRaw, outWidth / 2, topY);
  }

  // Draw Line Bottom (Accent / Yellow, 900 weight, black stroke)
  if (subBottomRaw) {
    ctx.font = \`900 \${bottomFontSize}px "\${font}", sans-serif\`;
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;
    ctx.lineWidth = Math.max(6, Math.round(bottomFontSize * 0.18));
    ctx.strokeStyle = '#000000';
    ctx.strokeText(subBottomRaw, outWidth / 2, bottomY);

    ctx.fillStyle = templateObj?.subColor || '#fbbf24';
    ctx.fillText(subBottomRaw, outWidth / 2, bottomY);
  }

  ctx.restore();
}
`;

// Locate starting marker and ending marker for Header/Badge functions
const headerStartMarker = '// CANVAS DRAWING: 8 DISTINCT NO-FRAME HEADER STYLES WITH ACCENT LINES';
const headerEndMarker = 'async function startDropClipCreation()';

const startIdx = content.indexOf(headerStartMarker);
const endIdx = content.indexOf(headerEndMarker);

if (startIdx === -1 || endIdx === -1) {
  console.error('Markers not found! startIdx:', startIdx, 'endIdx:', endIdx);
  process.exit(1);
}

// Replace header block
content = content.slice(0, startIdx) + newHeaderAndSubtitleCode + '\n' + content.slice(endIdx);

// Section 2: Update startDropClipCreation scene preparation
const oldTtsScenesBlock = `      const ttsData = await ttsRes.json();
      const actualDur = Number(ttsData.audio_duration) || targetDuration;
      const scenes = ttsData.scenes || [];`;

const newTtsScenesBlock = `      const ttsData = await ttsRes.json();
      const actualDur = Number(ttsData.audio_duration) || targetDuration;
      let scenes = ttsData.scenes || [];
      if (!Array.isArray(scenes) || scenes.length === 0) {
        scenes = buildDropClipSubtitleScenes(v.script_text || v.script_snippet, actualDur);
      } else {
        prepareDropClipSceneTimings(scenes, actualDur);
      }`;

if (!content.includes(oldTtsScenesBlock)) {
  // Try CRLF normalized check
  const oldTtsScenesBlockCRLF = oldTtsScenesBlock.replace(/\n/g, '\r\n');
  if (content.includes(oldTtsScenesBlockCRLF)) {
    content = content.replace(oldTtsScenesBlockCRLF, newTtsScenesBlock.replace(/\n/g, '\r\n'));
    console.log('Replaced tts scenes block (CRLF)');
  } else {
    console.error('Could not find oldTtsScenesBlock!');
    process.exit(1);
  }
} else {
  content = content.replace(oldTtsScenesBlock, newTtsScenesBlock);
  console.log('Replaced tts scenes block (LF)');
}

// Section 3: Update drawFrame subtitle rendering
const oldDrawSubtitlesBlock = `          // 3. SUBTITLES (2 LINES CENTERED AT BOTTOM WITH CONTRAST STROKE)
          const curScene = scenes.find(s => elapsed >= s.start && elapsed < s.end) || scenes[scenes.length - 1];
          if (curScene && curScene.narration) {
            ctx.save();
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.font = \`800 \${Math.round(outHeight * 0.034)}px \${font}, sans-serif\`;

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

              // Vibrant fill
              ctx.fillStyle = lIdx === 0 ? '#ffffff' : (templateObj.subColor || '#fbbf24');
              ctx.fillText(line, outWidth / 2, y);
            });
            ctx.restore();
          }`;

const newDrawSubtitlesBlock = `          // 3. SUBTITLES (2 LINES CENTERED AT BOTTOM WITH CONTRAST STROKE - MENU 3 STYLE)
          const curScene = scenes.find(s => elapsed >= s.start && elapsed < s.end) || scenes[scenes.length - 1];
          if (curScene) {
            drawDropClipCanvasSubtitles(ctx, curScene, templateObj, outWidth, outHeight, font);
          }`;

if (!content.includes(oldDrawSubtitlesBlock)) {
  const oldDrawSubtitlesBlockCRLF = oldDrawSubtitlesBlock.replace(/\n/g, '\r\n');
  if (content.includes(oldDrawSubtitlesBlockCRLF)) {
    content = content.replace(oldDrawSubtitlesBlockCRLF, newDrawSubtitlesBlock.replace(/\n/g, '\r\n'));
    console.log('Replaced drawSubtitles block (CRLF)');
  } else {
    console.error('Could not find oldDrawSubtitlesBlock!');
    process.exit(1);
  }
} else {
  content = content.replace(oldDrawSubtitlesBlock, newDrawSubtitlesBlock);
  console.log('Replaced drawSubtitles block (LF)');
}

fs.writeFileSync(appJsPath, content, 'utf8');
console.log('Successfully updated web/app.js!');
