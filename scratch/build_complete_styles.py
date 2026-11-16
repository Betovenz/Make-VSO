import os

# 1. Base CSS
with open('scratch/css_base_nov6.css', 'r', encoding='utf-8') as f:
    base_css = f.read().strip()

# 2. Intermediate styles (from rollout 06 / 07 / current lines 3-48)
with open('web/styles.css', 'r', encoding='utf-8') as f:
    current_css = f.read()

# Lines 3 to 48 in current_css has the intermediate styles that were kept:
# (.pixabay-panel through .preview-readiness-warning)
idx_start = current_css.find('.pixabay-panel')
idx_end = current_css.find('/* Restored studio layouts for Batch and Drop Clip */')
if idx_start != -1 and idx_end != -1:
    intermediate_css = current_css[idx_start:idx_end].strip()
else:
    intermediate_css = ""

# 3. Batch Studio CSS (from scratch/patch_css_batch.py and append_css.py)
with open('scratch/patch_css_batch.py', 'r', encoding='utf-8') as f:
    batch_py = f.read()
b_start = batch_py.find('batch_css = """') + len('batch_css = """')
b_end = batch_py.find('"""', b_start)
batch_css = batch_py[b_start:b_end].strip()

with open('scratch/append_css.py', 'r', encoding='utf-8') as f:
    app_py = f.read()
a_start = app_py.find("extra_css = '''") + len("extra_css = '''")
a_end = app_py.find("'''", a_start)
batch_custom_css = app_py[a_start:a_end].strip()

# 4. Drop Clip Studio CSS (from scratch/append_dropclip_css.py and append_styles.py)
with open('scratch/append_dropclip_css.py', 'r', encoding='utf-8') as f:
    dc_py = f.read()
dc_start = dc_py.find("dropclip_css = '''") + len("dropclip_css = '''")
dc_end = dc_py.find("'''", dc_start)
dropclip_css = dc_py[dc_start:dc_end].strip()

with open('scratch/append_styles.py', 'r', encoding='utf-8') as f:
    sw_py = f.read()
sw_start = sw_py.find("addition = '''") + len("addition = '''")
sw_end = sw_py.find("'''", sw_start)
switcher_css = sw_py[sw_start:sw_end].strip()

# 5. Footage Tray CSS (from scratch/append_footage_css.js)
with open('scratch/append_footage_css.js', 'r', encoding='utf-8') as f:
    ft_js = f.read()
ft_start = ft_js.find("const cssToAppend = `") + len("const cssToAppend = `")
ft_end = ft_js.find("`;", ft_start)
footage_tray_css = ft_js[ft_start:ft_end].strip()

# 6. Backdrop Guard CSS (from scratch/patch_backdrop_css.py)
with open('scratch/patch_backdrop_css.py', 'r', encoding='utf-8') as f:
    bd_py = f.read()
bd_start = bd_py.find('guard_rule = """') + len('guard_rule = """')
bd_end = bd_py.find('"""', bd_start)
backdrop_guard_css = bd_py[bd_start:bd_end].strip()

# 7. Cancel buttons and warning dialogs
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

complete_css = f"""{base_css}

/* ==========================================================================
   INTERMEDIATE & TEMPLATE ADDITIONS
   ========================================================================== */
{intermediate_css}

{backdrop_guard_css}

{batch_css}

{batch_custom_css}

{dropclip_css}

{switcher_css}

{footage_tray_css}

{extra_controls_css}
"""

with open('scratch/complete_restored_styles.css', 'w', encoding='utf-8') as f:
    f.write(complete_css)

print("Assembled scratch/complete_restored_styles.css:")
print(f"Total length: {len(complete_css)} characters")
print(f"Total lines: {complete_css.count(chr(10)) + 1} lines")
