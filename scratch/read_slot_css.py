with open('scratch/append_styles.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('dropclip-col-slot')
print(text[max(0, idx-50):idx+500])
