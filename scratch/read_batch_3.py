with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r'<section class="view[^"]*" id="view-batch">([\s\S]*?)</section>', text)
if m:
    lines = m.group(1).splitlines()
    for i, l in enumerate(lines[120:220]):
        print(f'{i+121}: {l}')
