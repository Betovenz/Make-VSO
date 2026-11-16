with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

target1 = "  const player = $('#dropclip-video-player');\n  if (player) {\n    player.pause();\n    player.src = '';\n  }"
repl1 = "  const player = $('#dropclip-video-player');\n  if (player) {\n    player.pause();\n    player.src = '';\n    player.muted = true;\n    player.defaultMuted = true;\n    player.volume = 0;\n  }"

if target1 in text:
    text = text.replace(target1, repl1, 1)
    with open('web/app.js', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Updated clearDropClipVideo successfully!")
else:
    print("Not found")
