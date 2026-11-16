with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'"id":\s*"([^"]+)",\s*"name":\s*"([^"]+)"', text)
for m in matches[:25]:
    print(m)
