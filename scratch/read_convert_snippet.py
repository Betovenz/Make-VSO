with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
idx = text.find('// Convert to MP4')
if idx != -1:
    print(text[idx-50:idx+800])
