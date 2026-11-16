import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 243523
print("drawDropClipCanvasSubtitles definition:")
print(text[pos-100:pos+2500])
