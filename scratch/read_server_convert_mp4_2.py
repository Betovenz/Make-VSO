with open('server.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
idx = text.find('def video_convert_mp4(')
if idx != -1:
    print(text[idx+1500:idx+3000])
