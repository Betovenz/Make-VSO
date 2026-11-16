with open('server.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'def do_(?:GET|POST)\(self\):[\s\S]*?(?=\n    def |\Z)', text)
for m in matches:
    print('Handler found. First 500 chars:')
    print(m[:500])
    print('---')
