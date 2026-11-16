with open('server.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('def dropclip_remix_plan(')
if idx != -1:
    print(text[idx:idx+800])
