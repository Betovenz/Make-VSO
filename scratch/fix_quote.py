with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('const initPlayer = #dropclip-video-player;', "const initPlayer = document.getElementById('dropclip-video-player');")
with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(text)
print("Fixed successfully!")
