import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 172415
idx = text.find('Subtitle', pos)
print("Inside drawFrameToCanvas around Subtitle:")
print(text[idx-100:idx+2000])
