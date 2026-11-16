with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'/api/video/convert-mp4', text)]
for idx in matches:
    print('Match at:', idx)
    print(text[idx-100:idx+400])
    print('---')
