with open(r'C:\Users\Betovenz\Documents\Test\AIPostFB\web\index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'สร้างทีละหลายคลิป' in l or 'batch' in l.lower() and 'video' in l.lower():
        print(f'index.html Line {i+1}:')
        for j in range(max(0, i-5), min(len(lines), i+60)):
            print(f'{j+1}: {repr(lines[j].strip())}')
        break
