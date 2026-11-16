with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('// Prepare video playback position')
if idx != -1:
    print(text[idx-50:idx+1500])
