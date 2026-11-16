with open('web/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines[1860:2070], start=1861):
    if 'layout ===' in l or 'useFrame ?' in l or 'live-podcast' in l or 'live-polaroid' in l or 'position:absolute' in l:
        print(f"Line {i}: {l.strip()}")
