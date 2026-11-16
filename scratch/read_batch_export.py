with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect match 2 (batch export)
print(text[216000:219500])
