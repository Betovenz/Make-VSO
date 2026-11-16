import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

views = re.findall(r'<section [^>]*id="([^"]+)"', text)
print('Section IDs in index.html:')
for v in views:
    print(' -', v)
