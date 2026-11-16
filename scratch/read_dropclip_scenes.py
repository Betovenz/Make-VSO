import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 340366 - 7000
print("DropClip scenes setup:")
print(text[pos:pos+3000])
