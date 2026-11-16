import re

css_path = r'web/styles.css'
with open(css_path, 'r', encoding='utf-8') as f:
    css = f.read()

# Replace dropclip-canvas-wrap height
css = css.replace(
    'height: min(54vh, 500px);',
    'height: min(48vh, 450px);'
)

# Replace dropclip-tpl-name to wrap nicely
target_name = '''.dropclip-tpl-name {
  font-size: 11px;
  font-weight: 800;
  color: #0f172a;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  line-height: 1.2;
}'''

replacement_name = '''.dropclip-tpl-name {
  font-size: 11px;
  font-weight: 800;
  color: #0f172a;
  white-space: normal;
  line-height: 1.25;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 26px;
}'''

css = css.replace(target_name, replacement_name)

with open(css_path, 'w', encoding='utf-8') as f:
    f.write(css)

print("styles.css fine-tuned!")
