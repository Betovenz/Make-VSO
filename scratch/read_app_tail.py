with open('web/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print('Total lines in app.js:', len(lines))
for i, l in enumerate(lines[-25:]):
    print(f'{len(lines)-25+i}: {l.rstrip()}')
