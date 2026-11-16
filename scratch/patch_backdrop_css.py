with open('web/styles.css', 'r', encoding='utf-8') as f:
    css = f.read()

guard_rule = """
/* Card / Frame templates: NEVER display backdrop media or allow giant images to intrude behind cards */
.live-canvas-screen:not([data-style="slide-zoom"]):not([data-style="cinematic-letterbox"]) #live-canvas-backdrop,
.live-canvas-screen[data-use-frame="true"]:not([data-style="slide-zoom"]):not([data-style="cinematic-letterbox"]) #live-canvas-backdrop {
  display: none !important;
  opacity: 0 !important;
  visibility: hidden !important;
  pointer-events: none !important;
}
"""

if '.live-canvas-backdrop{position:absolute;' in css:
    css = css.replace('.live-canvas-backdrop{position:absolute;', guard_rule + '\n.live-canvas-backdrop{position:absolute;', 1)
    with open('web/styles.css', 'w', encoding='utf-8') as f:
        f.write(css)
    print('Successfully patched web/styles.css!')
else:
    print('Could not find .live-canvas-backdrop{position:absolute; in styles.css')
