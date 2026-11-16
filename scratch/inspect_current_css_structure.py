import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/styles.css', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()
print(f"Total lines: {len(lines)}")
for i, l in enumerate(lines):
    if l.startswith('/*') or l.startswith('.'):
        print(f"Line {i+1} ({len(l)} chars): {l[:80]}")
