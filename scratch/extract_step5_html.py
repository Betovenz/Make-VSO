with open(r'C:\Users\Betovenz\Documents\Test\AIPostFB\web\index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start = -1
end = -1
for i, l in enumerate(lines):
    if 'data-video-step="5"' in l:
        start = i
    elif start != -1 and ('data-video-step="6"' in l or ('data-video-step=' in l and i > start)):
        end = i
        break

if start != -1:
    if end == -1: end = start + 300
    with open('scratch/aipost_step5_html.txt', 'w', encoding='utf-8') as out:
        out.writelines(lines[start:end])
    print(f'Wrote lines {start+1} to {end} to scratch/aipost_step5_html.txt')
else:
    print('Not found')
