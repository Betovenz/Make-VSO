with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('id="view-batch"')
print("In view-batch:")
import re
print(re.findall(r'class="([^"]*batch-section-card[^"]*)"', text[idx:idx+2000]))
