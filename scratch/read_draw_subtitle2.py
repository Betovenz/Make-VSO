import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 172415
idx = text.find('activeSubtitle', pos + 500)
print("Inside drawFrameToCanvas around activeSubtitle drawing:")
print(text[idx-50:idx+2500])
