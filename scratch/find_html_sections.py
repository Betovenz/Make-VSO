with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
idx = text.find('</section>\n  <section class="view hidden" id="view-templates">')
if idx == -1:
    idx = text.find('id="view-templates"')
print('view-templates index:', idx)

# Check sidebar navs
idx_nav = text.find('data-view="batch"')
print('data-view="batch" index:', idx_nav)
print(text[idx_nav-50:idx_nav+120])
