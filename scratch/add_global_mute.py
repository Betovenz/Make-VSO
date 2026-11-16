with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

target = "loadTemplate().then(() => {\n"
repl = """loadTemplate().then(() => {
  // Ensure all videos across all views are strictly muted by default
  document.querySelectorAll('video').forEach(v => {
    v.muted = true;
    v.defaultMuted = true;
    v.volume = 0;
  });
"""

if target in text:
    text = text.replace(target, repl, 1)
    with open('web/app.js', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Added global video mute on startup successfully!")
else:
    print("Target not found")
