with open('web/styles.css', 'r', encoding='utf-8') as f:
    css = f.read()

extra_css = '''
/* Batch Custom Media Upload & Previews */
.batch-custom-media-box {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  padding: 10px 12px;
  background: #f8fafc;
  border: 1px dashed #cbd5e1;
  border-radius: 8px;
  margin-top: 4px;
}

.batch-media-count-label {
  font-size: 11px;
  color: #64748b;
  font-weight: 500;
}

.batch-custom-media-previews {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  padding: 8px 2px;
  margin-top: 6px;
}

.batch-media-thumb {
  position: relative;
  width: 64px;
  height: 64px;
  border-radius: 6px;
  overflow: hidden;
  border: 1px solid #e2e8f0;
  background: #0f172a;
  flex-shrink: 0;
}

.batch-media-thumb img,
.batch-media-thumb video {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.batch-media-thumb .thumb-badge {
  position: absolute;
  bottom: 2px;
  right: 2px;
  font-size: 8px;
  font-weight: 700;
  padding: 1px 4px;
  border-radius: 3px;
  background: rgba(0, 0, 0, 0.7);
  color: #fff;
}
'''

if '.batch-custom-media-box' not in css:
    css += extra_css
    with open('web/styles.css', 'w', encoding='utf-8') as f:
        f.write(css)
    print('Appended custom media styles to web/styles.css!')
else:
    print('Styles already present.')
