with open('server.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
idx = text.find("route == '/api/video/convert-mp4':")
if idx != -1:
    print(text[idx-100:idx+300])
