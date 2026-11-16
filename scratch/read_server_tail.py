with open('server.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print('Total lines in server.py:', len(lines))
for i, l in enumerate(lines[-35:]):
    print(f'{len(lines)-35+i}: {l.rstrip()}')
