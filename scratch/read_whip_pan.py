import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

for pos in [44569, 47781, 49410]:
    print(f"=== Around {pos} ===")
    print(text[pos-50:pos+300])
