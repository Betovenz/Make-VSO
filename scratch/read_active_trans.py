import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 57068
print("activeTransition definition:")
print(text[pos:pos+1000])
