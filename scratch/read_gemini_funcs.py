with open('server.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'def gemini[^\(]*\([^\)]*\):[\s\S]*?(?=\n    def |\Z)', text)
for m in matches:
    print(m[:400])
    print('---')
