import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 172415
print("drawFrameToCanvas definition:")
print(text[pos:pos+2000])
