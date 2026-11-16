import sys
import re

sys.stdout.reconfigure(encoding='utf-8')
with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

# Find templates inside refTemplateStyles
start = text.find('const refTemplateStyles = [')
end = text.find('];\n\nconst transitionPresets', start)
block = text[start:end]

matches = re.findall(r'"id":\s*"([^"]+)",\s*"name":\s*"([^"]+)"', block)
for idx, (tid, name) in enumerate(matches):
    print(f"{idx+1}. ID: {tid:26} | Name: {name}")
