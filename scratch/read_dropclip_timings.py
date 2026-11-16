import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 319402
print("prepareDropClipSceneTimings definition:")
print(text[pos:pos+1500])
