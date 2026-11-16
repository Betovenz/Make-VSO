with open('web/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()
tid = ''
for l in lines[616:1150]:
    if '"id":' in l:
        tid = l.split('"id":')[1].split('"')[1]
    if '"background":' in l:
        bg = l.split('"background":')[1].strip().rstrip(',')
        print(f'{tid}: {bg}')
