with open('scratch/append_footage_css.js', 'r', encoding='utf-8') as f:
    text = f.read()

print("append_footage_css length:", len(text))
s = text.find('const cssToAppend = `') + len('const cssToAppend = `')
e = text.find('`;', s)
print(text[s:s+400])
