with open('server.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
idx = text.find('def video_script(')
if idx != -1:
    print(text[idx+1000:idx+2500])
