with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r'<section class="view[^"]*" id="view-batch">([\s\S]*?)</section>', text)
if m:
    print('Found view-batch. Length:', len(m.group(1)))
    lines = m.group(1).splitlines()
    for i, l in enumerate(lines[:45]):
        print(f'{i+1}: {l}')
else:
    print('view-batch not found!')
