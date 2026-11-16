with open('web/styles.css', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('.batch-studio-layout,.dropclip-l3-top-row')
print("Surrounding text around that rule:")
print(text[max(0, idx-200):idx+300])
