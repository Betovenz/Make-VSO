const fs = require('fs');

let js = fs.readFileSync('web/app.js', 'utf8').replace(/\r\n/g, '\n');

const oldTileHtml = `    tile.innerHTML = \\\`
      <div class="footage-order-badge">#\\\${idx + 1}</div>
      <div class="footage-dur-badge">\\\${formatDropClipSec(item.duration)}</div>
      <input type="checkbox" class="dropclip-footage-check" \\\${item.isSelected ? 'checked' : ''} title="เลือก/ไม่เลือกคลิปนี้ในการตัดต่อ">
      <button type="button" class="dropclip-footage-del" title="ลบคลิปนี้ออกจากคลัง">✕</button>
      <video class="footage-thumb-video" src="\\\${item.url}" muted preload="metadata" playsinline></video>
      <div class="footage-name-bar">\\\${item.name}</div>
    \\\`;`;

const newTileHtml = `    tile.innerHTML = \\\`
      <div class="dropclip-item-badge">#\\\${idx + 1}</div>
      <div class="dropclip-item-dur">\\\${formatDropClipSec(item.duration)}</div>
      <input type="checkbox" class="dropclip-item-check dropclip-footage-check" \\\${item.isSelected ? 'checked' : ''} title="เลือก/ไม่เลือกคลิปนี้ในการตัดต่อ">
      <button type="button" class="dropclip-item-delete dropclip-footage-del" title="ลบคลิปนี้ออกจากคลัง">✕</button>
      <video class="footage-thumb-video" src="\\\${item.url}" muted preload="metadata" playsinline></video>
    \\\`;

    const thumbVid = tile.querySelector('.footage-thumb-video');
    if (thumbVid) {
      thumbVid.onloadedmetadata = () => {
        try { thumbVid.currentTime = Math.min(1.0, (thumbVid.duration || 10) * 0.1); } catch (_) {}
      };
    }`;

// Let's replace directly
const target = `    tile.innerHTML = \`
      <div class="footage-order-badge">#\${idx + 1}</div>
      <div class="footage-dur-badge">\${formatDropClipSec(item.duration)}</div>
      <input type="checkbox" class="dropclip-footage-check" \${item.isSelected ? 'checked' : ''} title="เลือก/ไม่เลือกคลิปนี้ในการตัดต่อ">
      <button type="button" class="dropclip-footage-del" title="ลบคลิปนี้ออกจากคลัง">✕</button>
      <video class="footage-thumb-video" src="\${item.url}" muted preload="metadata" playsinline></video>
      <div class="footage-name-bar">\${item.name}</div>
    \`;`;

const replacement = `    tile.innerHTML = \`
      <div class="dropclip-item-badge">#\${idx + 1}</div>
      <div class="dropclip-item-dur">\${formatDropClipSec(item.duration)}</div>
      <input type="checkbox" class="dropclip-item-check dropclip-footage-check" \${item.isSelected ? 'checked' : ''} title="เลือก/ไม่เลือกคลิปนี้ในการตัดต่อ">
      <button type="button" class="dropclip-item-delete dropclip-footage-del" title="ลบคลิปนี้ออกจากคลัง">✕</button>
      <video class="footage-thumb-video" src="\${item.url}" muted preload="metadata" playsinline></video>
    \`;

    const thumbVid = tile.querySelector('.footage-thumb-video');
    if (thumbVid) {
      thumbVid.onloadedmetadata = () => {
        try { thumbVid.currentTime = Math.min(1.0, (thumbVid.duration || 10) * 0.1); } catch (_) {}
      };
    }`;

if (!js.includes(target)) {
  console.error('Could not find target in web/app.js');
  process.exit(1);
}

js = js.replace(target, replacement);
fs.writeFileSync('web/app.js', js, 'utf8');
console.log('Successfully aligned tile classes and added thumbnail seek!');
