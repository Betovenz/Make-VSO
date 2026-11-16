with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'function initBatchStudio', text)]
for idx in matches:
    print('Match at:', idx)
    print(text[idx:idx+1500])
