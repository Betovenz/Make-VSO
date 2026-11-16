import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 172415 + 3900
end = text.find('\nlet isRenderingVideo = false;', pos)
if end == -1:
    end = pos + 7000
print(text[pos:end])
