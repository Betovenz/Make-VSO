import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('scratch/append_styles.py', 'r', encoding='utf-8') as f:
    text = f.read()

print('Length of root scratch/append_styles.py:', len(text))
for sel in ['dropclip-l1-col-left', 'dropclip-l2-col-left', 'dropclip-l4-dock-col', 'layout-badge', 'layout-pill', 'dropclip-col-slot']:
    print(sel, 'in root scratch/append_styles.py?', sel in text)
