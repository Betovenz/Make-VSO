from pathlib import Path
import re

js = Path('web/video-studio.js').read_text(encoding='utf-8')

# Search for localStorage keys
storage_keys = set(re.findall(r"localStorage\.(?:getItem|setItem|removeItem)\(['\"]([^'\"]+)['\"]\)", js))
print("LocalStorage keys in video-studio.js:")
for k in sorted(storage_keys):
    print(" ", k)
