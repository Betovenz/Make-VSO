import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

target = """  const activeNarration = (state.script?.scenes?.[sceneIdx]?.full_narration ||
    state.script?.scenes?.[sceneIdx]?.narration ||
    activeSubtitle || 'ซับไตเติลเนื้อหาบรรยาย');
  const splitSub = splitSubtitleIntoTwoLines(activeNarration);
  const subTopRaw = splitSub.top || splitSub.line_top || 'ซับไตเติล AI ชั้นบน';
  const subBottomRaw = splitSub.bottom || splitSub.line_bottom || 'ไฮไลต์คีย์เวิร์ด ชั้นล่าง';

  const topFontSize = Math.round(height * 0.021);
  const bottomFontSize = Math.round(height * 0.026);

  ctx.font = `bold ${topFontSize}px "${font}", sans-serif`;
  const topW = ctx.measureText(subTopRaw).width;
  ctx.font = `900 ${bottomFontSize}px "${font}", sans-serif`;
  const botW = ctx.measureText(subBottomRaw).width;

  const maxW = Math.max(topW, botW);
  const padX = Math.round(width * 0.045);
  const boxW = Math.min(width * 0.92, maxW + padX * 2);
  const boxH = Math.round(height * 0.076);
  const boxY = Math.round(height * 0.81);

  const isSlideZoom = style.id === 'slide-zoom';

  if (!isSlideZoom) {
    ctx.fillStyle = 'rgba(15, 23, 42, 0.90)';
    ctx.beginPath();
    ctx.roundRect(width / 2 - boxW / 2, boxY, boxW, boxH, 12);
    ctx.fill();
    ctx.strokeStyle = style.accentColor || '#fde047';
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }

  // Draw Line Top (ชั้นบน)
  ctx.font = `bold ${topFontSize}px "${font}", sans-serif`;
  if (isSlideZoom) {
    ctx.strokeStyle = '#000000';
    ctx.lineWidth = Math.max(3, Math.round(height * 0.005));
    ctx.strokeText(subTopRaw, width / 2, boxY + boxH * 0.32);
    ctx.fillStyle = '#ffffff';
    ctx.fillText(subTopRaw, width / 2, boxY + boxH * 0.32);
  } else {
    ctx.fillStyle = '#e2e8f0';
    ctx.fillText(subTopRaw, width / 2, boxY + boxH * 0.32);
  }

  // Draw Line Bottom (ชั้นล่าง - เน้นสี)
  ctx.font = `900 ${bottomFontSize}px "${font}", sans-serif`;
  if (isSlideZoom) {
    ctx.strokeStyle = '#000000';
    ctx.lineWidth = Math.max(4, Math.round(height * 0.006));
    ctx.strokeText(subBottomRaw, width / 2, boxY + boxH * 0.72);
    ctx.fillStyle = '#fde047';
    ctx.fillText(subBottomRaw, width / 2, boxY + boxH * 0.72);
  } else {
    ctx.fillStyle = style.accentColor || '#fde047';
    ctx.fillText(subBottomRaw, width / 2, boxY + boxH * 0.72);
  }"""

replacement = """  const curScene = state.script?.scenes?.[sceneIdx];
  const activeNarration = (curScene?.full_narration ||
    curScene?.narration ||
    activeSubtitle || 'ซับไตเติลเนื้อหาบรรยาย');
  let subTopRaw = (curScene?.line_top || '').replace(/[\\r\\n]+/g, ' ').trim();
  let subBottomRaw = (curScene?.line_bottom || '').replace(/[\\r\\n]+/g, ' ').trim();
  if (!subTopRaw || !subBottomRaw) {
    const splitSub = splitSubtitleIntoTwoLines(activeNarration);
    subTopRaw = subTopRaw || splitSub.top || 'ซับไตเติล AI ชั้นบน';
    subBottomRaw = subBottomRaw || splitSub.bottom || 'ไฮไลต์คีย์เวิร์ด ชั้นล่าง';
  }

  let topFontSize = Math.round(height * 0.022);
  let bottomFontSize = Math.round(height * 0.027);
  const maxAllowW = width * 0.88;

  ctx.font = `bold ${topFontSize}px "${font}", sans-serif`;
  let topW = ctx.measureText(subTopRaw).width;
  if (topW > maxAllowW) {
    topFontSize = Math.max(Math.round(height * 0.015), Math.round(topFontSize * (maxAllowW / topW)));
    ctx.font = `bold ${topFontSize}px "${font}", sans-serif`;
  }

  ctx.font = `900 ${bottomFontSize}px "${font}", sans-serif`;
  let botW = ctx.measureText(subBottomRaw).width;
  if (botW > maxAllowW) {
    bottomFontSize = Math.max(Math.round(height * 0.017), Math.round(bottomFontSize * (maxAllowW / botW)));
    ctx.font = `900 ${bottomFontSize}px "${font}", sans-serif`;
  }

  const boxY = Math.round(height * 0.82);
  const lineGap = Math.round(height * 0.035);

  // Frameless Stroke Subtitles (ไม่มีกรอบสี่เหลี่ยมทึบ เน้น Stroke คมชัดระดับโปรตามที่ผู้ใช้ต้องการ)
  // Draw Line Top (ชั้นบน)
  ctx.font = `bold ${topFontSize}px "${font}", sans-serif`;
  ctx.strokeStyle = '#000000';
  ctx.lineWidth = Math.max(3, Math.round(height * 0.0045));
  ctx.strokeText(subTopRaw, width / 2, boxY);
  ctx.fillStyle = '#ffffff';
  ctx.fillText(subTopRaw, width / 2, boxY);

  // Draw Line Bottom (ชั้นล่าง - เน้นสี & Stroke)
  ctx.font = `900 ${bottomFontSize}px "${font}", sans-serif`;
  ctx.strokeStyle = '#000000';
  ctx.lineWidth = Math.max(4, Math.round(height * 0.0055));
  ctx.strokeText(subBottomRaw, width / 2, boxY + lineGap);
  ctx.fillStyle = style.accentColor || '#fde047';
  ctx.fillText(subBottomRaw, width / 2, boxY + lineGap);"""

norm_text = text.replace('\r\n', '\n')
norm_target = target.replace('\r\n', '\n')
norm_replacement = replacement.replace('\r\n', '\n')

if norm_target in norm_text:
    norm_text = norm_text.replace(norm_target, norm_replacement, 1)
    with open('web/app.js', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(norm_text)
    print('Successfully updated canvas export subtitles in web/app.js!')
else:
    print('Canvas subtitle target not found!')
