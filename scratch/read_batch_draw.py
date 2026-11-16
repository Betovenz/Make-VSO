import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(31450, min(31525, len(lines))):
    print(f"{i+1}: {lines[i].rstrip()}")
