with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r'function bindBatchEvents\(\)\s*\{[\s\S]*?\n\}', text)
if m:
    print('Found bindBatchEvents:')
    print(m.group(0))
else:
    print('bindBatchEvents not found!')
