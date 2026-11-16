import os

css_path = r'web/styles.css'
with open(css_path, 'r', encoding='utf-8') as f:
    css = f.read()

addition = '''

/* ==========================================================================
   MENU 5: DROPCLIP 4-LAYOUT SWITCHER SYSTEM
   ========================================================================== */
.dropclip-layout-switcher {
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
  border: 1px solid #334155;
  border-radius: 14px;
  padding: 16px 18px;
  margin: 14px 0 18px 0;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.dropclip-switcher-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.dropclip-switcher-badge {
  font-size: 11px;
  font-weight: 800;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #ffffff;
  padding: 3px 10px;
  border-radius: 6px;
  letter-spacing: 0.5px;
}

.dropclip-switcher-title {
  font-size: 13.5px;
  font-weight: 700;
  color: #f8fafc;
}

.dropclip-switcher-hint {
  font-size: 11px;
  color: #94a3b8;
  margin-left: auto;
}

.dropclip-switcher-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
}

@media (max-width: 1024px) {
  .dropclip-switcher-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

.dropclip-layout-btn {
  background: rgba(255, 255, 255, 0.05);
  border: 1.5px solid rgba(255, 255, 255, 0.12);
  border-radius: 10px;
  padding: 10px 12px;
  cursor: pointer;
  text-align: left;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
  gap: 4px;
  position: relative;
}

.dropclip-layout-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(59, 130, 246, 0.6);
  transform: translateY(-2px);
}

.dropclip-layout-btn.active {
  background: #ffffff;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.35), 0 8px 20px rgba(0, 0, 0, 0.2);
}

.layout-btn-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
}

.layout-badge {
  font-size: 10px;
  font-weight: 800;
  color: #94a3b8;
  letter-spacing: 0.3px;
}
.dropclip-layout-btn.active .layout-badge {
  color: #2563eb;
}

.layout-pill {
  font-size: 9px;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.15);
  color: #cbd5e1;
}
.layout-pill.recommend {
  background: #fef08a;
  color: #854d0e;
}
.dropclip-layout-btn.active .layout-pill {
  background: #dbeafe;
  color: #1e40af;
}
.dropclip-layout-btn.active .layout-pill.recommend {
  background: #fef08a;
  color: #854d0e;
}

.layout-btn-title {
  font-size: 13px;
  font-weight: 800;
  color: #ffffff;
  line-height: 1.25;
}
.dropclip-layout-btn.active .layout-btn-title {
  color: #0f172a;
}

.layout-btn-desc {
  font-size: 10px;
  color: #94a3b8;
  line-height: 1.35;
}
.dropclip-layout-btn.active .layout-btn-desc {
  color: #475569;
}

/* ==========================================================================
   WORKSPACE & SLOTS
   ========================================================================== */
.dropclip-workspace {
  margin-top: 10px;
}

.dropclip-col-slot {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.dropclip-col-slot > .batch-section-card,
.dropclip-col-slot > .batch-dashboard-sticky-card {
  margin: 0;
}

/* --------------------------------------------------------------------------
   LAYOUT 1: STUDIO CENTER STAGE (3 COLUMNS)
   -------------------------------------------------------------------------- */
.dropclip-l1-grid {
  display: grid;
  grid-template-columns: 310px 1.25fr 1.05fr;
  gap: 16px;
  align-items: start;
}

@media (max-width: 1200px) {
  .dropclip-l1-grid {
    grid-template-columns: 280px 1.15fr 1fr;
    gap: 12px;
  }
}
@media (max-width: 992px) {
  .dropclip-l1-grid {
    grid-template-columns: 1fr;
  }
}

.dropclip-l1-col-center {
  position: sticky;
  top: 14px;
}

/* --------------------------------------------------------------------------
   LAYOUT 2: STEP-BY-STEP TABS (2 COLUMNS)
   -------------------------------------------------------------------------- */
.dropclip-l2-grid {
  display: grid;
  grid-template-columns: 1.05fr 1.25fr;
  gap: 20px;
  align-items: start;
}

@media (max-width: 992px) {
  .dropclip-l2-grid {
    grid-template-columns: 1fr;
  }
}

.dropclip-l2-col-left {
  position: sticky;
  top: 14px;
}

.dropclip-l2-col-right {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.dropclip-l2-tab-nav {
  display: flex;
  gap: 8px;
  background: #f1f5f9;
  padding: 6px;
  border-radius: 12px;
  border: 1px solid #cbd5e1;
}

.dropclip-step-tab {
  flex: 1;
  background: transparent;
  border: none;
  padding: 9px 12px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
  transition: all 0.2s ease;
}

.dropclip-step-tab:hover {
  background: rgba(255, 255, 255, 0.7);
}

.dropclip-step-tab.active {
  background: #ffffff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.dropclip-step-tab .step-num {
  font-size: 9.5px;
  font-weight: 800;
  color: #64748b;
  text-transform: uppercase;
}
.dropclip-step-tab.active .step-num {
  color: #2563eb;
}

.dropclip-step-tab .step-label {
  font-size: 12px;
  font-weight: 700;
  color: #334155;
  white-space: nowrap;
}
.dropclip-step-tab.active .step-label {
  color: #0f172a;
}

.dropclip-tab-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* --------------------------------------------------------------------------
   LAYOUT 3: TOP STUDIO + BOTTOM TEMPLATE SHELF
   -------------------------------------------------------------------------- */
.dropclip-l3-flow {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.dropclip-l3-top-row {
  display: grid;
  grid-template-columns: 1.15fr 1fr;
  gap: 18px;
  align-items: start;
}

@media (max-width: 992px) {
  .dropclip-l3-top-row {
    grid-template-columns: 1fr;
  }
}

.dropclip-l3-shelf-wrap {
  width: 100%;
}

.dropclip-l3-dashboard-wrap {
  width: 100%;
}

/* --------------------------------------------------------------------------
   LAYOUT 4: COMPACT DOCK & WIDE HERO
   -------------------------------------------------------------------------- */
.dropclip-l4-grid {
  display: grid;
  grid-template-columns: 370px 1fr;
  gap: 20px;
  align-items: start;
}

@media (max-width: 992px) {
  .dropclip-l4-grid {
    grid-template-columns: 1fr;
  }
}

.dropclip-l4-dock-col {
  position: sticky;
  top: 14px;
  max-height: calc(100vh - 40px);
  overflow-y: auto;
  padding-right: 4px;
  scrollbar-width: thin;
}

.dropclip-l4-stage-col {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* --------------------------------------------------------------------------
   DYNAMIC TEMPLATE GRID STYLING
   -------------------------------------------------------------------------- */
.dropclip-workspace[data-current-layout="1"] .dropclip-template-grid,
.dropclip-workspace[data-current-layout="2"] .dropclip-template-grid,
.dropclip-workspace[data-current-layout="4"] .dropclip-template-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  max-height: 480px !important;
}

.dropclip-workspace[data-current-layout="3"] .dropclip-template-grid {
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
}
'''

with open(css_path, 'a', encoding='utf-8') as f:
    f.write(addition)

print("web/styles.css updated successfully!")
