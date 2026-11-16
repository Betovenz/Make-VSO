with open('web/styles.css', 'r', encoding='utf-8') as f:
    css = f.read()

fix_css = """
.dropclip-tpl-card-mini.mini-frameless .dropclip-tpl-mini-title {
  paint-order: stroke fill !important;
  -webkit-text-stroke: 1px #000 !important;
  font-weight: 900 !important;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.9) !important;
  line-height: 1.3 !important;
}
.dropclip-tpl-card-mini.mini-frameless .dropclip-tpl-mini-badge {
  box-shadow: 0 1px 4px rgba(0,0,0,0.6) !important;
}
"""

css += fix_css
with open('web/styles.css', 'w', encoding='utf-8') as f:
    f.write(css)

print("web/styles.css mini preview legibility updated!")
