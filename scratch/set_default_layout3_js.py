with open('web/app.js', 'r', encoding='utf-8') as f:
    js = f.read()

old_code = '''let currentDropClipLayout = '1';

function initDropClipLayoutSystem() {
  const saved = localStorage.getItem('dropclip_layout_pref') || '1';
  setDropClipLayout(saved);'''

new_code = '''let currentDropClipLayout = '3';

function initDropClipLayoutSystem() {
  let saved = localStorage.getItem('dropclip_layout_pref');
  if (!saved || saved === '1') {
    saved = '3';
    localStorage.setItem('dropclip_layout_pref', '3');
  }
  setDropClipLayout(saved);'''

assert old_code in js, "old_code not found"
js = js.replace(old_code, new_code)

with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(js)

print("web/app.js updated for Layout 3 default!")
