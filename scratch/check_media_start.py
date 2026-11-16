with open('web/styles.css', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('.batch-studio-layout{grid-template-columns:minmax(0,1fr) 320px}')
print(text[max(0, idx-200):idx+150])
