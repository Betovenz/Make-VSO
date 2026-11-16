with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r'let batchSelectedIndices[\s\S]*?function initBatchStudio', text)
if m:
    print('Found declarations:')
    print(m.group(0))
