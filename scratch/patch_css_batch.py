batch_css = """
/* ==========================================================================
   4. BATCH VIDEO STUDIO (สร้างทีละหลายคลิป)
   ========================================================================== */
.batch-studio-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(340px, 0.95fr);
  gap: 22px;
  align-items: start;
  margin-top: 14px;
}

@media (max-width: 1024px) {
  .batch-studio-layout {
    grid-template-columns: 1fr;
  }
}

.batch-left-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.batch-section-card {
  background: #ffffff;
  border: 1px solid var(--line, #e2e8f0);
  border-radius: 14px;
  padding: 18px 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.batch-section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
  flex-wrap: wrap;
}

.batch-section-title {
  font-size: 15px;
  font-weight: 700;
  color: #0f172a;
  margin: 3px 0 0;
}

.batch-header-actions {
  display: flex;
  gap: 8px;
}

.btn-sm {
  padding: 6px 11px !important;
  font-size: 11px !important;
  border-radius: 8px !important;
}

.batch-library-scroll-box {
  max-height: 250px;
  overflow-y: auto;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 10px;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.batch-empty-hint {
  font-size: 12px;
  color: #64748b;
  text-align: center;
  padding: 18px 0;
  margin: 0;
}

.batch-library-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 10px 12px;
  cursor: pointer;
  transition: all 0.15s ease;
}

.batch-library-item:hover {
  border-color: #93c5fd;
  background: #f0fdf4;
}

.batch-library-item.selected {
  border-color: #3b82f6;
  background: #eff6ff;
}

.batch-library-item input[type="checkbox"] {
  margin-top: 3px;
  cursor: pointer;
  accent-color: #2563eb;
  width: 15px;
  height: 15px;
}

.batch-item-content {
  flex: 1;
  min-width: 0;
}

.batch-item-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.batch-item-title {
  font-size: 12.5px;
  font-weight: 700;
  color: #0f172a;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.batch-item-snippet {
  font-size: 11px;
  color: #64748b;
  margin: 3px 0 0;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-height: 1.4;
}

.batch-selection-counter {
  margin-top: 8px;
  font-size: 11.5px;
  font-weight: 600;
  color: #3b82f6;
  text-align: right;
}

/* Resolution Cards Grid */
.batch-res-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

@media (max-width: 640px) {
  .batch-res-grid {
    grid-template-columns: 1fr;
  }
}

.batch-res-card {
  border: 1.5px solid #e2e8f0;
  border-radius: 10px;
  padding: 12px 14px;
  background: #ffffff;
  cursor: pointer;
  transition: all 0.18s ease;
  user-select: none;
}

.batch-res-card:hover {
  border-color: #93c5fd;
  background: #f8fafc;
}

.batch-res-card.selected {
  border-color: #2563eb;
  background: #eff6ff;
  box-shadow: 0 0 0 1px #2563eb;
}

.res-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}

.res-card-top b {
  font-size: 12px;
  font-weight: 700;
  color: #0f172a;
}

.res-badge {
  font-size: 10px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 6px;
  background: #f1f5f9;
  color: #64748b;
}

.batch-res-card.selected .res-badge {
  background: #2563eb;
  color: #ffffff;
}

.batch-res-card small {
  display: block;
  font-size: 10.5px;
  color: #64748b;
  margin-top: 4px;
}

/* Controls Grid */
.batch-controls-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

@media (max-width: 768px) {
  .batch-controls-grid {
    grid-template-columns: 1fr;
  }
}

.batch-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 11px;
  font-weight: 600;
  color: #475569;
}

.batch-col-span-2 {
  grid-column: span 2;
}

.batch-select, .batch-input {
  width: 100%;
  height: 38px;
  padding: 0 10px;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  background: #ffffff;
  font-size: 12px;
  color: #0f172a;
  outline: none;
  transition: border-color 0.15s ease;
}

.batch-select:focus, .batch-input:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.12);
}

.batch-duration-row {
  display: flex;
  gap: 6px;
}

.batch-unit-select {
  width: 90px;
  flex-shrink: 0;
}

.batch-checkboxes-row {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-top: 6px;
  font-size: 12px;
  font-weight: 500;
  color: #1e293b;
}

.batch-checkboxes-row label {
  display: flex;
  align-items: center;
  gap: 5px;
  cursor: pointer;
}

.batch-checkboxes-row input {
  accent-color: #2563eb;
}

/* Voice Choices Grid */
.batch-voice-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  max-height: 220px;
  overflow-y: auto;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 10px;
  background: #f8fafc;
}

@media (max-width: 640px) {
  .batch-voice-grid {
    grid-template-columns: 1fr;
  }
}

.batch-voice-item {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 8px 10px;
  font-size: 11.5px;
  color: #1e293b;
  cursor: pointer;
  user-select: none;
  transition: all 0.15s ease;
}

.batch-voice-item:hover {
  border-color: #93c5fd;
  background: #f0fdf4;
}

.batch-voice-item input {
  accent-color: #2563eb;
}

/* Destination & Action Button */
.batch-destination-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
  flex-wrap: wrap;
}

.batch-folder-label {
  font-size: 11.5px;
  color: #64748b;
  word-break: break-all;
}

.btn-batch-create-all {
  width: 100%;
  padding: 13px 20px !important;
  font-size: 14px !important;
  font-weight: 700 !important;
  border-radius: 10px !important;
  background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
  box-shadow: 0 4px 14px rgba(37, 99, 235, 0.3) !important;
}

.btn-batch-create-all:disabled {
  opacity: 0.65;
  cursor: not-allowed;
  box-shadow: none !important;
}

/* RIGHT COLUMN: DASHBOARD */
.batch-dashboard-sticky-card {
  position: sticky;
  top: 14px;
  background: #ffffff;
  border: 1px solid var(--line, #e2e8f0);
  border-radius: 14px;
  padding: 18px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.05);
}

.batch-dashboard-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 14px;
}

.batch-dashboard-title {
  font-size: 15px;
  font-weight: 700;
  color: #0f172a;
  margin: 0;
}

.batch-dashboard-subtitle {
  font-size: 11px;
  color: #64748b;
  margin: 3px 0 0;
}

.batch-summary-badge {
  font-size: 11px;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 12px;
  background: #eff6ff;
  color: #1d4ed8;
  white-space: nowrap;
}

.batch-dashboard-scroll-rows {
  max-height: calc(75vh - 90px);
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.batch-dashboard-empty {
  border: 1.5px dashed #cbd5e1;
  border-radius: 10px;
  padding: 30px 16px;
  text-align: center;
  font-size: 12.5px;
  color: #94a3b8;
}

.batch-card-item {
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 12px 14px;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  gap: 8px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03);
}

.batch-card-item.active {
  border-color: #3b82f6;
  box-shadow: 0 0 0 1px #3b82f6, 0 4px 12px rgba(59, 130, 246, 0.15);
}

.batch-card-item.done {
  border-color: #86efac;
  background: #f0fdf4;
}

.batch-card-item.failed {
  border-color: #fca5a5;
  background: #fef2f2;
}

.batch-item-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.batch-item-topic {
  font-size: 13px;
  font-weight: 700;
  color: #0f172a;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.batch-item-status-pill {
  font-size: 10px;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: 10px;
  white-space: nowrap;
}

.batch-item-status-pill.pending {
  background: #f1f5f9;
  color: #64748b;
}

.batch-item-status-pill.active {
  background: #2563eb;
  color: #ffffff;
  animation: pulseDot 1s infinite alternate;
}

.batch-item-status-pill.done {
  background: #dcfce7;
  color: #166534;
}

.batch-item-status-pill.failed {
  background: #fee2e2;
  color: #991b1b;
}

.batch-item-detail {
  font-size: 10.5px;
  color: #64748b;
}

.batch-stage-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 2px;
}

.batch-stage-chip {
  font-size: 9.5px;
  font-weight: 600;
  padding: 3px 7px;
  border-radius: 5px;
  background: #f1f5f9;
  color: #64748b;
}

.batch-stage-chip.done {
  background: #dcfce7;
  color: #15803d;
}

.batch-stage-chip.current {
  background: #2563eb;
  color: #ffffff;
  animation: pulseDot 1s infinite alternate;
}

.batch-download-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  margin-top: 6px;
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

.batch-download-link:hover {
  background: #dbeafe;
  border-color: #93c5fd;
}

.btn-batch-download-all {
  margin-top: 12px;
  width: 100%;
  font-size: 12px !important;
  padding: 10px !important;
}
"""

with open('web/styles.css', 'r', encoding='utf-8') as f:
    css = f.read()

if 'BATCH VIDEO STUDIO' not in css:
    css += '\n' + batch_css
    with open('web/styles.css', 'w', encoding='utf-8') as f:
        f.write(css)
    print('Successfully added batch CSS to web/styles.css!')
else:
    print('Batch CSS already exists in web/styles.css')
