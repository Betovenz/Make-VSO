with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect match 1 (single template export)
print(text[182000:183500])
