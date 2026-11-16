with open('scratch/chatgpt_1465.css', 'r', encoding='utf-8') as f:
    text1 = f.read()

with open('scratch/chatgpt_1485.css', 'r', encoding='utf-8') as f:
    text2 = f.read()

import re
print("chatgpt_1465 selectors:", len(set(re.findall(r'(\.[a-zA-Z0-9_-]+)\s*\{', text1))))
print("chatgpt_1485 selectors:", len(set(re.findall(r'(\.[a-zA-Z0-9_-]+)\s*\{', text2))))

for term in ['dropclip-aspect-bar', 'dropclip-aspect-pill', 'dropclip-live-panel', 'dropclip-l3-top-stage', 'batch-studio-layout', 'batch-res-card']:
    print(term, 'in 1465:', term in text1, 'in 1485:', term in text2)
