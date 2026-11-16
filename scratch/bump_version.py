with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
text = re.sub(r'styles\.css\?v=[^"]+', 'styles.css?v=20261108g', text)
text = re.sub(r'app\.js\?v=[^"]+', 'app.js?v=20261108g', text)

with open('web/index.html', 'w', encoding='utf-8') as f:
    f.write(text)
print('Bumped version to 20261108g!')
