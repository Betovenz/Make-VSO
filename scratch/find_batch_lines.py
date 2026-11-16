import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.splitlines()

# Search for batch render / export / canvas
for idx, line in enumerate(lines):
    if 'startBatchClipCreation' in line or 'renderBatchVideo' in line or 'batchRender' in line or 'generateBatchClip' in line:
        print(f"Line {idx+1}: {line[:120]}")
