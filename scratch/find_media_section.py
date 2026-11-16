with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r'(<section class="view[^"]*" id="view-batch">[\s\S]*?)(<div class="batch-controls-grid">[\s\S]*?)(</div>\s*</div>\s*<!-- 4\. เลือกเสียง)', text)
if m:
    print('Match found! Length of part 2:', len(m.group(2)))
    lines = m.group(2).splitlines()
    for i, l in enumerate(lines[-25:]):
        print(f'{i}: {l}')
