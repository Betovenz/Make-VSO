import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 225680
print("Around 225680:")
print(text[pos-100:pos+500])
