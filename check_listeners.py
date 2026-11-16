from pathlib import Path
import re

js = Path('web/video-studio.js').read_text(encoding='utf-8')
for m in re.finditer(r'addEventListener\([\'\"](?:load|DOMContentLoaded)[\'\"]', js):
    print("Found listener at:", m.start())
    print(js[m.start():m.start()+400].encode('ascii', 'backslashreplace').decode('ascii'))
