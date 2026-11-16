import sys
sys.stdout.reconfigure(encoding='utf-8')

for fname in ['web/index.html', 'web/app.js']:
    with open(fname, 'r', encoding='utf-8') as f:
        text = f.read()
    idx = text.find('chroma-global-bar')
    if idx != -1:
        print(f"In {fname}:")
        print(text[max(0, idx-50):idx+250])
