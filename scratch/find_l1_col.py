import os, glob

for p in glob.glob('scratch/*.*'):
    try:
        c = open(p, encoding='utf-8', errors='ignore').read()
        if 'dropclip-l1-col-left' in c:
            print(f"Found dropclip-l1-col-left in {p}")
            idx = c.find('dropclip-l1-col-left')
            print(c[max(0, idx-40):idx+300])
    except:
        pass
