with open('web/styles.css', 'r', encoding='utf-8') as f:
    css = f.read()

target = '''.dropclip-workspace[data-current-layout="3"] .dropclip-template-grid {
  grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
  max-height: 420px !important;
}

.dropclip-workspace[data-current-layout="3"] .dropclip-tpl-card {
  padding: 10px !important;
}
.dropclip-workspace[data-current-layout="3"] .dropclip-tpl-name {
  font-size: 12px !important;
}
.dropclip-workspace[data-current-layout="3"] .dropclip-tpl-mini-title {
  font-size: 11px !important;
}
.dropclip-workspace[data-current-layout="3"] .dropclip-tpl-mini-sub {
  font-size: 10px !important;
}'''

replacement = '''.dropclip-workspace[data-current-layout="3"] .dropclip-template-grid {
  grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
  max-height: none !important;
  overflow-y: visible !important;
  gap: 12px !important;
}

.dropclip-workspace[data-current-layout="3"] .dropclip-tpl-card {
  padding: 12px 10px !important;
  border-radius: 12px !important;
}
.dropclip-workspace[data-current-layout="3"] .dropclip-tpl-name {
  font-size: 12.5px !important;
  line-height: 1.3 !important;
  white-space: normal !important;
  min-height: 32px !important;
  display: -webkit-box !important;
  -webkit-line-clamp: 2 !important;
  -webkit-box-orient: vertical !important;
  overflow: hidden !important;
}
.dropclip-workspace[data-current-layout="3"] .dropclip-tpl-mini-title {
  font-size: 10.5px !important;
  white-space: normal !important;
  line-height: 1.25 !important;
  display: -webkit-box !important;
  -webkit-line-clamp: 2 !important;
  -webkit-box-orient: vertical !important;
  overflow: hidden !important;
}
.dropclip-workspace[data-current-layout="3"] .dropclip-tpl-mini-sub {
  font-size: 9.5px !important;
  white-space: normal !important;
  line-height: 1.25 !important;
  display: -webkit-box !important;
  -webkit-line-clamp: 1 !important;
  -webkit-box-orient: vertical !important;
  overflow: hidden !important;
}

.dropclip-workspace[data-current-layout="3"] .dropclip-l3-top-stage {
  position: sticky;
  top: 14px;
}'''

assert target in css, "target not found in styles.css"
css = css.replace(target, replacement)

with open('web/styles.css', 'w', encoding='utf-8') as f:
    f.write(css)

print("web/styles.css updated for Layout 3 shelf refinement!")
