with open('server.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [line for line in text.splitlines() if 'index.html' in line or 'send_from_directory' in line or 'do_GET' in line or 'SimpleHTTP' in line]
for m in matches:
    print(m)
