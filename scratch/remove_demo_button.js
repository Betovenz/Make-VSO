const fs = require('fs');

let html = fs.readFileSync('web/index.html', 'utf8');

// 1. Remove #btn-dropclip-demo from top header
const demoBtnTopRegex = /\s*<button type="button" class="outline-button btn-sm" id="btn-dropclip-demo"[\s\S]*?<\/button>/;
if (!demoBtnTopRegex.test(html)) {
  console.error('Could not find #btn-dropclip-demo in web/index.html');
  process.exit(1);
}
html = html.replace(demoBtnTopRegex, '');

// 2. Remove #btn-dropclip-tray-demo from footage tray header
const demoBtnTrayRegex = /\s*<button type="button" class="btn-xs-pill outline" id="btn-dropclip-tray-demo"[\s\S]*?<\/button>/;
if (demoBtnTrayRegex.test(html)) {
  html = html.replace(demoBtnTrayRegex, '');
}

fs.writeFileSync('web/index.html', html, 'utf8');
console.log('Successfully removed demo buttons from web/index.html!');
