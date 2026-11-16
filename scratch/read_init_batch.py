with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
idx = text.find('initBatchStudio')
if idx != -1:
    print('Found initBatchStudio. Snippet:')
    print(text[idx:idx+1500])
else:
    print('initBatchStudio not found!')
