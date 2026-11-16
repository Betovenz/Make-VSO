with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
idx = text.find('id="dropclip-dropzone"')
if idx != -1:
    print(text[idx-100:idx+1500])
