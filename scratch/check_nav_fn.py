with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'function (go|setTab|switchView|navigate|setView)\b[^{]*', text)
print("Navigation functions:", matches)

matches2 = re.findall(r'data-view', text)
print("data-view occurrences in app.js:", len(matches2))
