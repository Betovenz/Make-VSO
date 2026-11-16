with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('id="dropclip-dropzone"')
if idx != -1:
    print(text[idx-50:idx+1200])
