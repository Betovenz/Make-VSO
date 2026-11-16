const fs = require('fs');

const cssToAppend = `
/* ==========================================================================
   MENU 5 FOOTAGE TRAY (COMPACT HORIZONTAL SCROLL STRIP UNDER PREVIEW)
   ========================================================================== */
.dropclip-footage-tray {
  margin-top: 10px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 8px 10px 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.dropclip-footage-tray-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}

.dropclip-footage-title-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
}

.dropclip-footage-title {
  font-size: 11.5px;
  font-weight: 800;
  color: #1e293b;
  letter-spacing: 0.3px;
  text-transform: uppercase;
}

.dropclip-footage-actions {
  display: flex;
  align-items: center;
  gap: 6px;
}

.btn-xs-pill {
  border-radius: 6px;
  font-size: 11px;
  font-weight: 700;
  padding: 3px 8px;
  cursor: pointer;
  transition: all 0.15s ease;
  border: 1px solid transparent;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.btn-xs-pill.primary {
  background: #2563eb;
  color: #ffffff;
  border-color: #1d4ed8;
}
.btn-xs-pill.primary:hover {
  background: #1d4ed8;
}
.btn-xs-pill.outline {
  background: #ffffff;
  color: #334155;
  border-color: #cbd5e1;
}
.btn-xs-pill.outline:hover {
  background: #f1f5f9;
  border-color: #94a3b8;
}
.btn-xs-pill.danger {
  background: #fef2f2;
  color: #dc2626;
  border-color: #fca5a5;
}
.btn-xs-pill.danger:hover {
  background: #fee2e2;
}

/* Horizontal single-row strip */
.dropclip-footage-strip {
  display: flex;
  align-items: center;
  gap: 8px;
  overflow-x: auto;
  overflow-y: hidden;
  white-space: nowrap;
  padding: 4px 2px 6px;
  scrollbar-width: thin;
  scrollbar-color: #cbd5e1 #f1f5f9;
  min-height: 80px;
}
.dropclip-footage-strip::-webkit-scrollbar {
  height: 5px;
}
.dropclip-footage-strip::-webkit-scrollbar-track {
  background: #f1f5f9;
  border-radius: 4px;
}
.dropclip-footage-strip::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 4px;
}
.dropclip-footage-strip::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

/* Add Tile in strip */
.dropclip-add-tile {
  width: 72px;
  height: 72px;
  min-width: 72px;
  border: 2px dashed #93c5fd;
  border-radius: 8px;
  background: #eff6ff;
  color: #2563eb;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  cursor: pointer;
  transition: all 0.2s ease;
  flex-shrink: 0;
}
.dropclip-add-tile:hover {
  border-color: #2563eb;
  background: #dbeafe;
  transform: translateY(-1px);
}
.dropclip-add-tile .add-icon {
  font-size: 20px;
  font-weight: 900;
  line-height: 1;
}
.dropclip-add-tile .add-text {
  font-size: 10px;
  font-weight: 700;
}

.dropclip-strip-items {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

/* Individual Footage Clip Item */
.dropclip-footage-item {
  position: relative;
  width: 72px;
  height: 72px;
  min-width: 72px;
  border-radius: 8px;
  overflow: hidden;
  border: 2px solid #cbd5e1;
  background: #0f172a;
  cursor: pointer;
  transition: all 0.2s ease;
  flex-shrink: 0;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}
.dropclip-footage-item:hover {
  border-color: #3b82f6;
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(37, 99, 235, 0.2);
}
.dropclip-footage-item.active {
  border-color: #2563eb;
  box-shadow: 0 0 0 2.5px rgba(37, 99, 235, 0.35);
}
.dropclip-footage-item.excluded {
  opacity: 0.45;
  filter: grayscale(80%);
}

.dropclip-footage-item video,
.dropclip-footage-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.dropclip-item-badge {
  position: absolute;
  top: 3px;
  left: 3px;
  background: rgba(15, 23, 42, 0.85);
  color: #ffffff;
  font-size: 8.5px;
  font-weight: 800;
  padding: 1px 4px;
  border-radius: 4px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  line-height: 1.1;
  pointer-events: none;
}

.dropclip-item-dur {
  position: absolute;
  bottom: 3px;
  right: 3px;
  background: rgba(0, 0, 0, 0.82);
  color: #fde047;
  font-size: 8px;
  font-weight: 800;
  padding: 1px 3px;
  border-radius: 3px;
  line-height: 1.1;
  pointer-events: none;
}

.dropclip-item-check {
  position: absolute;
  bottom: 3px;
  left: 3px;
  width: 15px;
  height: 15px;
  accent-color: #2563eb;
  cursor: pointer;
  z-index: 2;
}

.dropclip-item-delete {
  position: absolute;
  top: 2px;
  right: 2px;
  width: 16px;
  height: 16px;
  background: rgba(220, 38, 38, 0.9);
  color: #ffffff;
  border: none;
  border-radius: 50%;
  font-size: 10px;
  line-height: 16px;
  text-align: center;
  cursor: pointer;
  opacity: 0;
  transition: opacity 0.15s ease;
  z-index: 3;
}
.dropclip-footage-item:hover .dropclip-item-delete {
  opacity: 1;
}

.dropclip-footage-hint {
  font-size: 10.5px;
  color: #64748b;
  line-height: 1.35;
  margin-top: 2px;
}

/* Crossfade transition indicator in live preview */
.dropclip-preview-screen.transition-crossfade {
  animation: dropclipCrossfadeFlash 0.35s ease-out;
}
@keyframes dropclipCrossfadeFlash {
  0% { filter: brightness(1.25) contrast(1.05); }
  100% { filter: brightness(1) contrast(1); }
}
`;

fs.appendFileSync('web/styles.css', cssToAppend, 'utf8');
console.log('Appended footage tray CSS to web/styles.css');
