import sys
import re

sys.stdout.reconfigure(encoding='utf-8')

# 1. Patch web/styles.css
print("Patching web/styles.css...")
with open('web/styles.css', 'r', encoding='utf-8') as f:
    css = f.read()

# Replace .live-canvas-headline
css = re.sub(
    r'\.live-canvas-headline\s*\{[^}]*\}',
    '''.live-canvas-headline {
  position: absolute;
  left: 4%;
  right: 4%;
  top: 32px;
  display: flex;
  justify-content: center;
  align-items: center;
  text-align: center;
  z-index: 7;
  pointer-events: none;
  max-height: 46px;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}''',
    css,
    count=1
)

# Replace .headline-pill-badge
css = re.sub(
    r'\.headline-pill-badge\s*\{[^}]*\}',
    '''.headline-pill-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 8px;
  font-size: 13.5px;
  font-weight: 900;
  line-height: 1.25;
  color: #ffffff;
  background: rgba(15, 23, 42, 0.88);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border: 1.5px solid rgba(255, 255, 255, 0.22);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.55), 0 1px 3px rgba(0, 0, 0, 0.4);
  letter-spacing: 0.2px;
  max-width: 90%;
  word-break: break-word;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.85);
}''',
    css,
    count=1
)

# Replace podcast disc & waves in styles.css
css = re.sub(
    r'\.live-podcast-disc\s*\{[^}]*\}',
    '''.live-podcast-disc {
  position: absolute;
  left: 50%;
  top: 47%;
  width: 140px;
  height: 140px;
  transform: translate(-50%, -50%);
  border-radius: 50%;
  border: 3.5px solid #38bdf8;
  box-shadow: 0 0 25px rgba(56, 189, 248, 0.45);
  overflow: hidden;
  z-index: 4;
}''',
    css,
    count=1
)

css = re.sub(
    r'\.live-podcast-waves\s*\{[^}]*\}',
    '''.live-podcast-waves {
  position: absolute;
  left: 50%;
  top: 47%;
  width: 175px;
  height: 175px;
  transform: translate(-50%, -50%);
  border-radius: 50%;
  border: 1.5px dashed rgba(56, 189, 248, 0.4);
  animation: rotateDisc 10s linear infinite;
  z-index: 3;
  pointer-events: none;
}''',
    css,
    count=1
)

with open('web/styles.css', 'w', encoding='utf-8') as f:
    f.write(css)
print("Updated web/styles.css successfully.")


# 2. Patch web/app.js
print("Patching web/app.js...")
with open('web/app.js', 'r', encoding='utf-8') as f:
    app_js = f.read()

# Replace top: 20.5% with top: 24% and height: 48% across templates
app_js = app_js.replace(
    'top:22%;box-shadow:0 0 25px ${accent}66;',
    'box-shadow:0 0 25px ${accent}66;'
)
app_js = app_js.replace(
    'top:22%;',
    ''
)
app_js = app_js.replace(
    'left:6%;top:20.5%;width:88%;height:46%;border:2px solid #ef4444;',
    'left:6%;top:23.5%;width:88%;height:46%;border:2px solid #ef4444;'
)
app_js = app_js.replace(
    'left:6%;top:20.5%;width:88%;height:46%;border:2.5px solid ${accent};',
    'left:6%;top:24%;width:88%;height:48%;border:2.5px solid ${accent};'
)
app_js = app_js.replace(
    'left:6%;top:20.5%;width:88%;height:46%;border:1.5px solid #22d3ee;',
    'left:6%;top:24%;width:88%;height:48%;border:1.5px solid #22d3ee;'
)
app_js = app_js.replace(
    'top:20.5%;left:24px;right:10px;width:auto;height:46%;background:#eee6d5;',
    'top:24%;left:24px;right:10px;width:auto;height:48%;background:#eee6d5;'
)
app_js = app_js.replace(
    'left:6%;top:20.5%;width:88%;height:46%;border:1.5px solid ${accent};border-radius:8px;',
    'left:6%;top:24%;width:88%;height:48%;border:1.5px solid ${accent};border-radius:8px;'
)
app_js = app_js.replace(
    'left:6%;top:20.5%;width:88%;height:46%;border:2.5px solid #fff;',
    'left:6%;top:24%;width:88%;height:48%;border:2.5px solid #fff;'
)
app_js = app_js.replace(
    'left:6%;top:20.5%;width:88%;height:46%;border-radius:10px;background:#18181b;',
    'left:6%;top:24%;width:88%;height:48%;border-radius:10px;background:#18181b;'
)
app_js = app_js.replace(
    'left:6%;top:20%;width:88%;height:45%;border-radius:8px;',
    'left:6%;top:23.5%;width:88%;height:46%;border-radius:8px;'
)
app_js = app_js.replace(
    'top:66.5%;left:6%;right:6%;height:18px;',
    'top:70.5%;left:6%;right:6%;height:18px;'
)
app_js = app_js.replace(
    'left:10%;top:20.5%;width:80%;height:46%;border-radius:999px 999px 12px 12px;',
    'left:10%;top:24%;width:80%;height:48%;border-radius:999px 999px 12px 12px;'
)
app_js = app_js.replace(
    'left:6%;top:20.5%;width:88%;height:46%;border:2px solid ${accent};border-radius:10px;',
    'left:6%;top:24%;width:88%;height:48%;border:2px solid ${accent};border-radius:10px;'
)
app_js = app_js.replace(
    'left:6%;top:20.5%;width:88%;height:46%;border:3px solid #000;border-radius:8px;box-shadow:6px 6px 0 #000;',
    'left:6%;top:24%;width:88%;height:48%;border:3px solid #000;border-radius:8px;box-shadow:6px 6px 0 #000;'
)
app_js = app_js.replace(
    'left:6%;top:20.5%;width:88%;height:46%;border-radius:10px;overflow:hidden;box-shadow:0 10px 25px rgba(0,0,0,0.5);border:1.5px solid ${accent};',
    'left:6%;top:24%;width:88%;height:48%;border-radius:10px;overflow:hidden;box-shadow:0 10px 25px rgba(0,0,0,0.5);border:1.5px solid ${accent};'
)

# Ensure subtitle validation for mid-word cuts
sub_fix_target = "    rawTop = rawTop.replace(/[\\r\\n]+/g, ' ').trim();\n    rawBottom = rawBottom.replace(/[\\r\\n]+/g, ' ').trim();"
sub_fix_repl = """    rawTop = rawTop.replace(/[\\r\\n]+/g, ' ').trim();
    rawBottom = rawBottom.replace(/[\\r\\n]+/g, ' ').trim();

    // Guard against mid-word break (e.g. 'สู่ห้' / 'วงอวกาศ')
    if (rawTop.endsWith('ห้') && rawBottom.startsWith('วง')) {
      rawTop = rawTop.slice(0, -1);
      rawBottom = 'ห้' + rawBottom;
    }"""

if sub_fix_target in app_js:
    app_js = app_js.replace(sub_fix_target, sub_fix_repl, 1)

with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(app_js)
print("Updated web/app.js successfully.")


# 3. Patch server.py split_keywords
print("Patching server.py...")
with open('server.py', 'r', encoding='utf-8') as f:
    srv = f.read()

old_keywords = """    split_keywords = [
        'เต็มไปด้วย', 'ราวกับ', 'ดั่ง', 'เหมือน', 'ตลอดกาล', 'จนถึง', 'ของเรา', 'ของพวกเรา',
        'เพื่อความ', 'เพื่อ', 'และ', 'หรือ', 'แต่', 'ถ้า', 'เมื่อ', 'เพราะ', 'ที่', 'จะ',
        'โดย', 'เกิด', 'เป็น', 'มี', 'ไม่', 'ได้', 'ให้', 'ใน', 'กับ', 'จาก', 'ซึ่ง', 'จน', 'ว่า', ' '
    ]"""

new_keywords = """    split_keywords = [
        'เต็มไปด้วย', 'ราวกับ', 'ดั่ง', 'เหมือน', 'ตลอดกาล', 'จนถึง', 'ของเรา', 'ของพวกเรา',
        'เพื่อความ', 'เพื่อ', 'และ', 'หรือ', 'แต่', 'ถ้า', 'เมื่อ', 'เพราะ', 'ที่', 'จะ',
        'โดย', 'เกิด', 'เป็น', 'มี', 'ไม่', 'ได้', 'ให้', 'ใน', 'กับ', 'จาก', 'ซึ่ง', 'จน', 'ว่า',
        'สู่', 'แห่ง', 'ต่อ', 'ยัง', 'ตาม', 'รอบ', 'ผ่าน', 'ข้าม', 'ของ', 'ด้วย', 'บน', 'ใต้', ' '
    ]"""

if old_keywords in srv:
    srv = srv.replace(old_keywords, new_keywords, 1)
    with open('server.py', 'w', encoding='utf-8') as f:
        f.write(srv)
    print("Updated server.py successfully.")
else:
    print("server.py target keywords not matched directly, checking normalized...")
    srv_norm = srv.replace('\r\n', '\n')
    old_norm = old_keywords.replace('\r\n', '\n')
    if old_norm in srv_norm:
        srv_norm = srv_norm.replace(old_norm, new_keywords.replace('\r\n', '\n'), 1)
        with open('server.py', 'w', encoding='utf-8', newline='\r\n') as f:
            f.write(srv_norm)
        print("Updated server.py with normalized newlines.")
    else:
        print("Could not find keywords in server.py")
