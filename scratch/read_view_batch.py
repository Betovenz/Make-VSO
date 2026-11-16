import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

s = text.find('id="view-batch"')
e = text.find('id="view-dropclip"')
print("view-batch content snippet:")
print(text[s:s+1500])
