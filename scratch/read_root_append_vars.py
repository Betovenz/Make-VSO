with open('scratch/append_styles.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for l in lines[:20]:
    print(l.rstrip())
