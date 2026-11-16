import os, re

with open('web/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

for i, line in enumerate(html.splitlines()):
    if 'type="file"' in line or '<video' in line:
        print(f"{i+1}: {line.strip()}")
