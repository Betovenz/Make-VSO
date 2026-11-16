import sys
import re

sys.stdout.reconfigure(encoding='utf-8')

with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

start = text.find('dropclip-studio-layout')
end = text.find('id="view-settings"')
sub = text[start:end]

cards = re.findall(r'(<div class="batch-section-card[^"]*"[^>]*>|<div class="batch-dashboard-sticky-card">)', sub)
for c in cards:
    print(c)
