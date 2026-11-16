import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 340366
print("Around 340366 in app.js:")
print(text[pos-100:pos+2000])
