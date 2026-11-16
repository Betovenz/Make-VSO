with open('scratch/chatgpt_1465.css', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('n.batch-')
if idx != -1:
    print("Found n.batch- at:", idx)
    print(text[max(0, idx-50):idx+150])
else:
    print("n.batch- not found, check lines:")
    for l in text.splitlines()[:15]:
        print(repr(l[:60]))
