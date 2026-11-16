import os, sys, re

sys.stdout.reconfigure(encoding='utf-8')

brain = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\scratch'

# 1. Base CSS (Line 942)
with open('scratch/css_nov6_line942.css', 'r', encoding='utf-8') as f:
    base_css = f.read().strip()

# Add .workspace rule if missing
workspace_rule = """
.workspace { height:55px; display:flex; align-items:center; gap:10px; padding:0 11px; border:1px solid var(--line); border-radius:9px; background:#fff; font-size:12px; font-weight:600; }
.workspace small, .profile small { display:block; color:#989890; font-size:10px; font-weight:400; margin-top:3px; }
.workspace-dot { width:8px; height:8px; background:#94b57d; border-radius:50%; margin-right:1px; }
"""

# 2. Intermediate styles from Nov 6 & 7 (pixabay, templates, presentation banner, etc.)
with open('web/styles.css', 'r', encoding='utf-8') as f:
    current_css = f.read()

idx_start = current_css.find('.pixabay-panel')
idx_end = current_css.find('/* Restored studio layouts for Batch and Drop Clip */')
if idx_start != -1 and idx_end != -1:
    intermediate_css = current_css[idx_start:idx_end].strip()
else:
    intermediate_css = ""

# 3. Brain: Studio AI Voice & Narration Panel
with open(os.path.join(brain, 'append_styles.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r"css_to_append\s*=\s*'''(.*?)'''", text, re.DOTALL)
studio_voice_css = m.group(1).strip() if m else ""

# 4. Brain: AIPost 18 Template & Transition styles
with open(os.path.join(brain, 'append_aipost_css.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r'new_css\s*=\s*"""(.*?)"""', text, re.DOTALL)
aipost_css = m.group(1).strip() if m else ""

# 5. Brain: Aspect Ratio Pills
with open(os.path.join(brain, 'patch_styles_aspect.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r'aspect_css\s*=\s*"""(.*?)"""', text, re.DOTALL)
aspect_pills_css = m.group(1).strip() if m else ""

# 6. Brain: Two-Line Subtitles
with open(os.path.join(brain, 'add_sub_css.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r'new_css\s*=\s*"""(.*?)"""', text, re.DOTALL)
subtitles_css = m.group(1).strip() if m else ""

# 7. Brain: Pill buttons & dividers
with open(os.path.join(brain, 'add_pill_btn_css.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r'new_styles\s*=\s*"""(.*?)"""', text, re.DOTALL)
pill_btn_css = m.group(1).strip() if m else ""

with open(os.path.join(brain, 'add_divider_css.py'), 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()
m = re.search(r"css_addition\s*=\s*'''(.*?)'''", text, re.DOTALL)
divider_css = m.group(1).strip() if m else ""

# 8. Backdrop guard
with open('scratch/patch_backdrop_css.py', 'r', encoding='utf-8') as f:
    bd_py = f.read()
m = re.search(r'guard_rule\s*=\s*"""(.*?)"""', bd_py, re.DOTALL)
backdrop_guard_css = m.group(1).strip() if m else ""

# 9. Menu 4: Batch Studio CSS
with open('scratch/patch_css_batch.py', 'r', encoding='utf-8') as f:
    batch_py = f.read()
m = re.search(r'batch_css\s*=\s*"""(.*?)"""', batch_py, re.DOTALL)
batch_css = m.group(1).strip() if m else ""

with open('scratch/append_css.py', 'r', encoding='utf-8') as f:
    app_py = f.read()
m = re.search(r"extra_css\s*=\s*'''(.*?)'''", app_py, re.DOTALL)
batch_custom_css = m.group(1).strip() if m else ""

# 10. Menu 5: Drop Clip Studio CSS
with open('scratch/append_dropclip_css.py', 'r', encoding='utf-8') as f:
    dc_py = f.read()
m = re.search(r"dropclip_css\s*=\s*'''(.*?)'''", dc_py, re.DOTALL)
dropclip_css = m.group(1).strip() if m else ""

with open('scratch/append_styles.py', 'r', encoding='utf-8') as f:
    sw_py = f.read()
m = re.search(r"addition\s*=\s*'''(.*?)'''", sw_py, re.DOTALL)
switcher_css = sw_py[sw_start:sw_end].strip() if 'sw_start' in locals() else ""
if not switcher_css:
    m = re.search(r"addition\s*=\s*'''(.*?)'''", sw_py, re.DOTALL)
    switcher_css = m.group(1).strip() if m else ""

with open('scratch/append_footage_css.js', 'r', encoding='utf-8') as f:
    ft_js = f.read()
m = re.search(r'const cssToAppend = `(.*?)`;', ft_js, re.DOTALL)
footage_tray_css = m.group(1).strip() if m else ""

# Dynamic cards from lines 89-94 of current styles
idx_dyn = current_css.find('/* Batch and Drop Clip dynamic cards */')
if idx_dyn != -1:
    dyn_cards_css = current_css[idx_dyn:].strip()
else:
    dyn_cards_css = ""

# Extra controls (cancel buttons, warnings)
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
"""

sections = [
    ("BASE LAYOUT & COMPONENTS", base_css),
    ("WORKSPACE ENHANCEMENT", workspace_rule),
    ("INTERMEDIATE & TEMPLATE ADDITIONS", intermediate_css),
    ("BACKDROP GUARDS", backdrop_guard_css),
    ("STUDIO AI VOICE & NARRATION PANEL", studio_voice_css),
    ("AIPOST 18 TEMPLATE & TRANSITIONS", aipost_css),
    ("ASPECT RATIO PILLS", aspect_pills_css),
    ("TWO-LINE SUBTITLES", subtitles_css),
    ("PILL BUTTONS & DIVIDERS", pill_btn_css + "\n\n" + divider_css),
    ("MENU 4: BATCH STUDIO", batch_css + "\n\n" + batch_custom_css),
    ("MENU 5: DROP CLIP STUDIO", dropclip_css + "\n\n" + switcher_css + "\n\n" + footage_tray_css),
    ("DYNAMIC CARDS", dyn_cards_css),
    ("CANCEL CONTROLS & WARNINGS", extra_controls_css)
]

final_parts = []
for title, content in sections:
    if content.strip():
        final_parts.append(f"/* ==========================================================================\n   {title}\n   ========================================================================== */\n{content.strip()}\n")

complete_css = "\n".join(final_parts)

with open('web/styles.css', 'w', encoding='utf-8') as f:
    f.write(complete_css)

print(f"Successfully assembled web/styles.css!")
print(f"Total length: {len(complete_css)} characters")
print(f"Total lines: {complete_css.count(chr(10)) + 1}")
