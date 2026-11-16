with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
idx = text.find('async function startDropClipCreation')
if idx != -1:
    print(text[idx+7500:idx+11500])
