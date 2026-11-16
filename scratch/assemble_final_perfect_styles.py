import os, sys, re

sys.stdout.reconfigure(encoding='utf-8')

brain = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\scratch'

# 1. Base CSS (Line 942)
with open('scratch/css_nov6_line942.css', 'r', encoding='utf-8') as f:
    base_css = f.read().strip()

# 2. Workspace rule
workspace_rule = """
.workspace { height:55px; display:flex; align-items:center; gap:10px; padding:0 11px; border:1px solid var(--line); border-radius:9px; background:#fff; font-size:12px; font-weight:600; }
.workspace small, .profile small { display:block; color:#989890; font-size:10px; font-weight:400; margin-top:3px; }
.workspace-dot { width:8px; height:8px; background:#94b57d; border-radius:50%; margin-right:1px; }
"""

# 3. Intermediate styles from Nov 6 & 7
with open('scratch/complete_restored_styles.css', 'r', encoding='utf-8') as f:
    cr_text = f.read()
s = cr_text.find('.pixabay-panel')
e = cr_text.find('.batch-studio-layout')
if s != -1 and e != -1:
    intermediate_css = cr_text[s:e].strip()
else:
    intermediate_css = ""

# 4. Backdrop guard
with open('scratch/patch_backdrop_css.py', 'r', encoding='utf-8') as f:
    bd_py = f.read()
m = re.search(r'guard_rule\s*=\s*"""(.*?)"""', bd_py, re.DOTALL)
backdrop_guard_css = m.group(1).strip() if m else ""

# 5. Chroma key / Green screen removal
chroma_css = """
@keyframes canvas-glitch{0%{transform:translateX(-6px);filter:hue-rotate(100deg) saturate(2)}35%{transform:translateX(5px);filter:hue-rotate(220deg) contrast(1.4)}70%{transform:translateX(-2px);filter:saturate(1.4)}100%{transform:none;filter:none}}
/* Chroma Key / Green Screen Removal Styles */
.chroma-global-bar{display:flex;align-items:center;justify-content:space-between;margin:9px 0 11px;padding:8px 11px;background:linear-gradient(105deg,#f0fdf4,#f7fee7);border:1px solid #86efac;border-radius:9px;font-size:10px;color:#166534}
.chroma-global-bar label{display:flex;align-items:center;gap:7px;cursor:pointer;font-weight:600}
.chroma-toggle-select{border:1px solid #86efac;border-radius:5px;background:#f0fdf4;color:#15803d;font-size:8px;font-weight:700;padding:3px 7px;cursor:pointer;transition:all .15s ease;white-space:nowrap}
.chroma-toggle-select:hover{background:#dcfce7;border-color:#4ade80}
.chroma-toggle-select.off{background:#f8fafc;border-color:#cbd5e1;color:#64748b}
.chroma-badge-pill{position:absolute;top:14px;left:14px;background:rgba(15,23,42,0.88);color:#4ade80;border:1.5px solid #22c55e;padding:3px 9px;border-radius:14px;font-size:8.5px;font-weight:800;letter-spacing:.04em;z-index:7;display:flex;align-items:center;gap:5px;box-shadow:0 4px 12px rgba(0,0,0,0.5);pointer-events:none}
.chroma-badge-pill i{width:6px;height:6px;border-radius:50%;background:#22c55e;box-shadow:0 0 7px #22c55e;animation:pulseDot 1s infinite alternate}
.live-canvas-media.chroma-canvas{background:transparent!important}
"""

# 6. Brain: Studio AI Voice & Narration Panel
with open(os.path.join(brain, 'append_styles.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r"css_to_append\s*=\s*'''(.*?)'''", text, re.DOTALL)
studio_voice_css = m.group(1).strip() if m else ""

# 7. Brain: AIPost 18 Template & Transition styles
with open(os.path.join(brain, 'append_aipost_css.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r'new_css\s*=\s*"""(.*?)"""', text, re.DOTALL)
aipost_css = m.group(1).strip() if m else ""

# 8. Brain: Aspect Ratio Pills
with open(os.path.join(brain, 'patch_styles_aspect.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r'aspect_css\s*=\s*"""(.*?)"""', text, re.DOTALL)
aspect_pills_css = m.group(1).strip() if m else ""

# 9. Brain: Two-Line Subtitles
with open(os.path.join(brain, 'add_sub_css.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r'new_css\s*=\s*"""(.*?)"""', text, re.DOTALL)
subtitles_css = m.group(1).strip() if m else ""

# 10. Brain: Pill buttons & dividers
with open(os.path.join(brain, 'add_pill_btn_css.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r'new_styles\s*=\s*"""(.*?)"""', text, re.DOTALL)
pill_btn_css = m.group(1).strip() if m else ""

with open(os.path.join(brain, 'add_divider_css.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r"css_addition\s*=\s*'''(.*?)'''", text, re.DOTALL)
divider_css = m.group(1).strip() if m else ""

# 11. Brain: Library Batch Selection Actions
with open(os.path.join(brain, 'patch_styles_library_selection.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r'new_styles\s*=\s*"""(.*?)"""', text, re.DOTALL)
library_selection_css = m.group(1).strip() if m else ""

# 12. Menu 4 & Menu 5 layouts from ChatGPT Line 1465 (replacing literal \n)
with open('scratch/chatgpt_1465.css', 'r', encoding='utf-8') as f:
    chatgpt_1465 = f.read().replace(r'\n', '\n').strip()

# 13. Menu 5 4-Layout Switcher addition from root scratch/append_styles.py
with open('scratch/append_styles.py', 'r', encoding='utf-8') as f:
    sw_py = f.read()
s = sw_py.find("addition = '''") + len("addition = '''")
e = sw_py.find("'''", s)
switcher_css = sw_py[s:e].strip() if s != -1 and e != -1 else ""

# 14. Menu 5 Footage Tray from scratch/append_footage_css.js
with open('scratch/append_footage_css.js', 'r', encoding='utf-8') as f:
    ft_js = f.read()
s = ft_js.find('const cssToAppend = `') + len('const cssToAppend = `')
e = ft_js.find('`;', s)
footage_tray_css = ft_js[s:e].strip() if s != -1 and e != -1 else ""

# 15. Menu 5 Layout 3 Refinement from scratch/refine_layout3_css.py
with open('scratch/refine_layout3_css.py', 'r', encoding='utf-8') as f:
    r3_py = f.read()
s = r3_py.find("target = '''") + len("target = '''")
e = r3_py.find("'''", s)
refine_l3_css = r3_py[s:e].strip() if s != -1 and e != -1 else ""

# 16. Dynamic cards from ChatGPT Line 1485 (replacing literal \n)
with open('scratch/chatgpt_1485.css', 'r', encoding='utf-8') as f:
    chatgpt_1485 = f.read().replace(r'\n', '\n').strip()

# 17. Extra controls (warnings, cancel buttons)
extra_controls_css = """
/* Preview readiness warning & Cancel buttons */
.preview-readiness-warning {
  position: absolute;
  inset: 8px;
  z-index: 20;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 9px;
  background: rgba(3, 8, 22, 0.78);
  backdrop-filter: blur(5px);
  padding: 18px;
}
.preview-readiness-warning.hidden {
  display: none !important;
}
.preview-readiness-card {
  width: min(100%, 360px);
  border: 1px solid #f4c66b;
  border-radius: 14px;
  padding: 20px 18px;
  background: linear-gradient(145deg, #fffdf7, #fff4dc);
  color: #303446;
  text-align: center;
  box-shadow: 0 16px 40px rgba(0,0,0,0.38);
}
.preview-readiness-icon {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  margin: 0 auto 10px;
  border-radius: 50%;
  background: #fff0c4;
  color: #c27b0b;
  font-weight: 800;
}
.preview-readiness-card > b {
  font-size: 15px;
}
.preview-readiness-card > p {
  margin: 7px 0 10px;
  font-size: 11px;
  line-height: 1.6;
  color: #646273;
}
.preview-readiness-card > small {
  display: block;
  border-radius: 8px;
  padding: 7px;
  background: #fff;
  color: #857e72;
  font-size: 9px;
}
.render-progress-actions {
  display: flex;
  align-items: center;
  gap: 9px;
}
.render-cancel-button {
  border: 1px solid #fecaca;
  border-radius: 7px;
  background: #fff1f2;
  color: #b42318;
  padding: 6px 10px;
  font-size: 10px;
  font-weight: 700;
  cursor: pointer;
}
.render-cancel-button:hover {
  background: #ffe4e6;
}
.render-cancel-button:disabled {
  opacity: 0.6;
  cursor: wait;
}
.batch-dashboard-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.live-canvas-stage-wrap {
  position: relative;
}

/* Finetuning helpers */
.dropclip-l1-col-left, .dropclip-l1-col-center, .dropclip-l1-col-right {
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-width: 0;
}
.btn-tts-icon, .voice-test-icon { font-size: 14px; line-height: 1; }
.btn-tts-text, .voice-test-label { font-size: 11px; font-weight: 700; }
.duration-input-wrapper { display: flex; align-items: center; gap: 8px; }
.duration-col { display: flex; flex-direction: column; gap: 6px; }
.compact-transition-studio { margin-top: 10px; }
.voice-studio-section { margin-top: 12px; }
"""

sections = [
    ("BASE LAYOUT & FOUNDATIONS", base_css),
    ("WORKSPACE ENHANCEMENTS", workspace_rule),
    ("INTERMEDIATE TEMPLATE ADDITIONS", intermediate_css),
    ("BACKDROP GUARDS", backdrop_guard_css),
    ("CHROMA KEY / GREEN SCREEN REMOVAL", chroma_css),
    ("STUDIO AI VOICE & NARRATION PANEL", studio_voice_css),
    ("AIPOST 18 TEMPLATES & SCENE TRANSITIONS", aipost_css),
    ("ASPECT RATIO PILLS", aspect_pills_css),
    ("TWO-LINE SUBTITLES (TIKTOK/REELS)", subtitles_css),
    ("PILL BUTTONS & DIVIDERS", pill_btn_css + "\n\n" + divider_css),
    ("SCRIPT LIBRARY SELECTION & BATCH ACTIONS", library_selection_css),
    ("BATCH & DROPCLIP STUDIO LAYOUTS", chatgpt_1465),
    ("DROPCLIP 4-LAYOUT SWITCHER SYSTEM", switcher_css),
    ("DROPCLIP FOOTAGE TRAY", footage_tray_css),
    ("DROPCLIP LAYOUT 3 REFINEMENTS", refine_l3_css),
    ("BATCH & DROPCLIP DYNAMIC CARDS", chatgpt_1485),
    ("PREVIEW READINESS & CANCEL CONTROLS", extra_controls_css)
]

final_parts = []
for title, content in sections:
    if content.strip():
        final_parts.append(f"/* ==========================================================================\n   {title}\n   ========================================================================== */\n{content.strip()}\n")

complete_css = "\n".join(final_parts)

with open('web/styles.css', 'w', encoding='utf-8') as f:
    f.write(complete_css)

print("Successfully generated complete web/styles.css without escaped newlines!")
print(f"Total size: {len(complete_css)} characters")
print(f"Total lines: {complete_css.count(chr(10)) + 1}")
