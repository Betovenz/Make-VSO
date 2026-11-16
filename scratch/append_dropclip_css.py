with open('web/styles.css', 'r', encoding='utf-8') as f:
    css = f.read()

dropclip_css = '''
/* ========================================================
   MENU 5: DROP CLIP & AI REMIX FACTORY
   ======================================================== */
.dropclip-studio-layout {
  display: grid;
  grid-template-columns: 1.22fr 1fr;
  gap: 20px;
  align-items: start;
  margin-top: 14px;
}

@media (max-width: 1024px) {
  .dropclip-studio-layout {
    grid-template-columns: 1fr;
  }
}

.dropclip-left-panel,
.dropclip-right-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.dropclip-dropzone {
  background: #f8fafc;
  border: 2px dashed #93c5fd;
  border-radius: 12px;
  padding: 22px 18px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s ease;
  min-height: 140px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.dropclip-dropzone:hover,
.dropclip-dropzone.dragover {
  border-color: #2563eb;
  background: #eff6ff;
  box-shadow: 0 4px 14px rgba(37, 99, 235, 0.08);
}

.dropclip-icon {
  font-size: 38px;
  margin-bottom: 6px;
}

.dropclip-text-main {
  font-size: 13px;
  font-weight: 700;
  color: #1e293b;
}

.dropclip-text-sub {
  font-size: 11px;
  color: #64748b;
  margin: 4px 0 12px;
}

.dropclip-preview-wrap {
  width: 100%;
  border-radius: 10px;
  overflow: hidden;
  background: #0f172a;
  padding: 8px;
}

.dropclip-preview-wrap video {
  width: 100%;
  max-height: 260px;
  object-fit: contain;
  display: block;
  border-radius: 6px;
  background: #000;
}

.dropclip-video-meta {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 8px;
  justify-content: center;
}

.meta-badge {
  font-size: 10.5px;
  background: #334155;
  color: #f1f5f9;
  padding: 3px 8px;
  border-radius: 5px;
}

.dropclip-keywords-wrap {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.dropclip-pills-row {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  align-items: center;
  margin-top: 4px;
}

.dropclip-pill-btn {
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  border-radius: 20px;
  font-size: 10.5px;
  font-weight: 600;
  color: #334155;
  padding: 3px 10px;
  cursor: pointer;
  transition: all 0.15s ease;
}

.dropclip-pill-btn:hover {
  background: #e2e8f0;
  border-color: #94a3b8;
  color: #0f172a;
}

.btn-dropclip-generate {
  width: 100%;
  padding: 13px 16px;
  font-size: 14px !important;
  font-weight: 800 !important;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
  color: #ffffff !important;
  border: none !important;
  border-radius: 9px !important;
  cursor: pointer;
  box-shadow: 0 4px 14px rgba(16, 185, 129, 0.3) !important;
  transition: all 0.2s ease;
}

.btn-dropclip-generate:hover {
  background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
  transform: translateY(-1px);
  box-shadow: 0 6px 18px rgba(16, 185, 129, 0.4) !important;
}

.btn-dropclip-generate:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none !important;
  box-shadow: none !important;
}

.dropclip-progress-box {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 14px;
  margin-bottom: 14px;
}

.dropclip-progress-bar-wrap {
  height: 8px;
  background: #e2e8f0;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 8px;
}

.dropclip-progress-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #10b981, #2563eb);
  border-radius: 4px;
  transition: width 0.3s ease;
}

.dropclip-progress-text {
  font-size: 11.5px;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 8px;
}

.dropclip-stage-chips {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

.dropclip-stage-chips .stage-chip {
  font-size: 9.5px;
  font-weight: 600;
  padding: 3px 7px;
  border-radius: 5px;
  background: #e2e8f0;
  color: #64748b;
  border: 1px solid transparent;
}

.dropclip-stage-chips .stage-chip.active {
  background: #dbeafe;
  color: #1d4ed8;
  border-color: #93c5fd;
  animation: pulse-border 1.5s infinite;
}

.dropclip-stage-chips .stage-chip.done {
  background: #d1fae5;
  color: #065f46;
  border-color: #a7f3d0;
}

.dropclip-empty-card {
  padding: 36px 20px;
  text-align: center;
  background: #f8fafc;
  border: 1px dashed #cbd5e1;
  border-radius: 12px;
}

.dropclip-empty-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.dropclip-empty-card b {
  display: block;
  font-size: 13px;
  color: #334155;
  margin-bottom: 4px;
}

.dropclip-empty-card p {
  font-size: 11px;
  color: #64748b;
  line-height: 1.5;
  max-width: 320px;
  margin: 0 auto;
}

.dropclip-results-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
  gap: 14px;
  max-height: 700px;
  overflow-y: auto;
  padding-right: 4px;
}

.dropclip-result-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
  display: flex;
  flex-direction: column;
  gap: 8px;
  transition: all 0.2s ease;
}

.dropclip-result-card:hover {
  border-color: #93c5fd;
  box-shadow: 0 4px 14px rgba(37,99,235,0.1);
}

.dropclip-result-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dropclip-ver-badge {
  font-size: 10.5px;
  font-weight: 800;
  background: #eff6ff;
  color: #1d4ed8;
  padding: 2px 8px;
  border-radius: 6px;
  border: 1px solid #bfdbfe;
}

.dropclip-voice-badge {
  font-size: 10px;
  font-weight: 600;
  color: #475569;
  background: #f1f5f9;
  padding: 2px 6px;
  border-radius: 4px;
}

.dropclip-header-box {
  background: #0f172a;
  color: #fbbf24;
  font-weight: 800;
  font-size: 11.5px;
  padding: 6px 10px;
  border-radius: 6px;
  text-align: center;
  line-height: 1.3;
}

.dropclip-card-video {
  width: 100%;
  border-radius: 8px;
  background: #000;
  aspect-ratio: 9 / 16;
  object-fit: contain;
  max-height: 240px;
  display: block;
}

.dropclip-script-snippet {
  font-size: 10.5px;
  color: #64748b;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.dropclip-card-download {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  margin-top: 4px;
  font-size: 11px;
  font-weight: 700;
  color: #1d4ed8;
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  border-radius: 6px;
  padding: 6px 10px;
  text-decoration: none;
  transition: all 0.15s ease;
}

.dropclip-card-download:hover {
  background: #dbeafe;
  border-color: #93c5fd;
}
'''

if '.dropclip-studio-layout' not in css:
    css += dropclip_css
    with open('web/styles.css', 'w', encoding='utf-8') as f:
        f.write(css)
    print('Appended Drop Clip styles to web/styles.css!')
else:
    print('Drop Clip styles already in web/styles.css')
