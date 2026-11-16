import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 172415
# print entire drawFrameToCanvas function
end = text.find('\nlet isRenderingVideo = false;', pos)
if end == -1:
    end = pos + 8000
print("Length of drawFrameToCanvas:", end - pos)
print(text[pos:pos+4000])
