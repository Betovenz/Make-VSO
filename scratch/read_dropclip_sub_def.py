import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 322393
print("drawDropClipCanvasSubtitles definition:")
print(text[pos:pos+2500])
