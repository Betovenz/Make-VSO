with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('function go(')
print(text[idx:idx+400])
