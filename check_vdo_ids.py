from pathlib import Path
import re

js = Path('web/video-studio.js').read_text(encoding='utf-8')
ids = set(re.findall(r"getElementById\(['\"]([a-zA-Z0-9_\-]+)['\"]\)", js))
ids.update(re.findall(r"querySelector\(['\"]#([a-zA-Z0-9_\-]+)['\"]\)", js))

print("Total unique IDs in video-studio.js:", len(ids))
for i in sorted(ids):
    print(i)
