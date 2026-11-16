with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
idx = text.find('id="view-batch"')
if idx != -1:
    end_sec = text.find('</section>', idx)
    print('view-batch ends at:', end_sec)
    print(text[end_sec-100:end_sec+150])
