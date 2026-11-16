with open(r'C:\Users\Betovenz\Documents\Test\AIPostFB\web\video-studio.js', 'r', encoding='utf-8') as f:
    js_text = f.read()

import re
matches = []
for m in re.finditer(r'(step-5|step5|batch|multi|data-video-step="5"|batch-export|batch-render)', js_text, re.IGNORECASE):
    matches.append(m.start())

print(f'Total matches in video-studio.js: {len(matches)}')

# Let's find function names related to batch
funcs = re.findall(r'function\s+([a-zA-Z0-9_]*batch[a-zA-Z0-9_]*)', js_text, re.IGNORECASE)
print('Batch functions:', funcs)

funcs2 = re.findall(r'function\s+([a-zA-Z0-9_]*multi[a-zA-Z0-9_]*)', js_text, re.IGNORECASE)
print('Multi functions:', funcs2)

# Save relevant sections to scratch/aipost_step5_js.txt
lines = js_text.splitlines(keepends=True)
relevant_lines = []
for i, l in enumerate(lines):
    if any(k in l.lower() for k in ['batch', 'video-batch', 'step-5', 'step5', 'สร้างทีละหลายคลิป']):
        start = max(0, i - 10)
        end = min(len(lines), i + 80)
        relevant_lines.append((start, end))

# Merge overlapping ranges
merged = []
for s, e in sorted(relevant_lines):
    if merged and s <= merged[-1][1]:
        merged[-1] = (merged[-1][0], max(merged[-1][1], e))
    else:
        merged.append((s, e))

with open('scratch/aipost_step5_js.txt', 'w', encoding='utf-8') as out:
    for s, e in merged:
        out.write(f"\n/* --- Lines {s+1} to {e} --- */\n")
        out.writelines(lines[s:e])

print(f'Wrote merged relevant lines to scratch/aipost_step5_js.txt')
