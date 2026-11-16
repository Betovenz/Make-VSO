with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'// Convert to MP4', text)]
for idx in matches:
    print('Match at:', idx)
    print(text[idx-50:idx+600])
    print('---')
