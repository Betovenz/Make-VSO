import os, sys
sys.stdout.reconfigure(encoding='utf-8')

scripts = [
    'scratch/patch_backdrop_css.py',
    'scratch/patch_css_batch.py',
    'scratch/append_css.py',
    'scratch/append_dropclip_css.py',
    'scratch/append_styles.py',
    'scratch/refine_layout3_css.py',
    'scratch/append_footage_css.js',
    'scratch/align_tile_css.js'
]

for s in scripts:
    if os.path.exists(s):
        print(f"=== {s} ===")
        with open(s, 'r', encoding='utf-8') as f:
            content = f.read()
            print(content[:400])
            print("...")
            print(f"Total length: {len(content)}")
