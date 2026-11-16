import os, glob, sys
sys.stdout.reconfigure(encoding='utf-8')

brain = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\scratch'

candidates = [
    'append_styles.py',
    'append_aipost_css.py',
    'add_pill_btn_css.py',
    'add_divider_css.py',
    'patch_styles_aspect.py',
    'patch_styles_3x3_and_aspect.py',
    'add_sub_css.py',
    'patch_fonts_and_sub_css.py',
    'patch_pill_css.py',
    'patch_polaroid_css.py'
]

for c in candidates:
    p = os.path.join(brain, c)
    if os.path.exists(p):
        print(f"=== {c} ({os.path.getsize(p)} bytes) ===")
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            # print first 10 lines
            for l in lines[:8]:
                print('  ', l.rstrip())
