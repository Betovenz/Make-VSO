import sys
sys.stdout.reconfigure(encoding='utf-8')
brain = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\scratch'

with open(brain + '/patch_styles_3x3_and_aspect.py', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

import re
selectors = re.findall(r'(\.[a-zA-Z0-9_-]+)\s*\{', text)
print('Selectors in brain/patch_styles_3x3_and_aspect.py:')
print(', '.join(sorted(set(selectors))))
