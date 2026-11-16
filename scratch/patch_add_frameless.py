import re

# 1. Update server.py
with open('server.py', 'r', encoding='utf-8') as f:
    server_code = f.read()

old_server_tpl = """        templates_pool = d.get('templates') or [
            'bold-gold-banner', 'neon-cyber-glow', 'comic-pop-black',
            'minimal-accent-underline', 'glass-frost-luxury',
            'gradient-fire-badge', 'duo-capsule-tag', 'breaking-broadcast-line'
        ]"""

new_server_tpl = """        templates_pool = d.get('templates') or [
            'frameless-impact-yellow', 'frameless-pure-white', 'frameless-fire-gradient',
            'frameless-neon-cyan', 'frameless-tiktok-duo', 'frameless-flame-line',
            'frameless-hot-pink', 'frameless-lime-flash', 'frameless-luxury-gold', 'frameless-breaking-red',
            'bold-gold-banner', 'neon-cyber-glow', 'comic-pop-black',
            'minimal-accent-underline', 'glass-frost-luxury',
            'gradient-fire-badge', 'duo-capsule-tag', 'breaking-broadcast-line'
        ]"""

if old_server_tpl in server_code:
    server_code = server_code.replace(old_server_tpl, new_server_tpl)
    with open('server.py', 'w', encoding='utf-8') as f:
        f.write(server_code)
    print("server.py updated!")
else:
    print("Warning: old_server_tpl not found in server.py")

# 2. Update web/index.html
with open('web/index.html', 'r', encoding='utf-8') as f:
    html_code = f.read()

old_tpl_header = """            <span class="section-kicker">TEMPLATE STYLES (8 รูปแบบ)</span>
            <h3 class="batch-section-title" style="font-size:13.5px;">เลือก Template สไตล์ Header & ซับไตเติล</h3>
          </div>
          <div class="dropclip-tpl-actions">
            <label class="dropclip-checkbox-label" title="สุ่มเลือกจากทุกสไตล์อัตโนมัติ" style="font-size:11px; padding:3px 7px;">"""

new_tpl_header = """            <span class="section-kicker">TEMPLATE STYLES (18 รูปแบบ)</span>
            <h3 class="batch-section-title" style="font-size:13.5px;">เลือก Template สไตล์ Header & ซับไตเติล (มีทั้งแบบไร้กรอบและมีกรอบ)</h3>
          </div>
          <div class="dropclip-tpl-actions">
            <div class="dropclip-tpl-filter-pills" id="dropclip-tpl-filters">
              <button type="button" class="dropclip-filter-pill active" data-filter="all">ทั้งหมด (18)</button>
              <button type="button" class="dropclip-filter-pill" data-filter="frameless">✨ ไร้กรอบ (10)</button>
              <button type="button" class="dropclip-filter-pill" data-filter="boxed">🎨 มีกรอบ (8)</button>
            </div>
            <label class="dropclip-checkbox-label" title="สุ่มเลือกจากทุกสไตล์อัตโนมัติ" style="font-size:11px; padding:3px 7px;">"""

old_tpl_footer = """          <span id="dropclip-tpl-count-badge" class="badge-count" style="font-size:10px; padding:2px 6px;">เลือกแล้ว 8 / 8 สไตล์</span>
          <span class="text-xs text-slate-500" id="dropclip-tpl-hint-text" style="font-size:10px;">เลือกสไตล์ที่ต้องการใช้ หรือติ๊กสุ่มจากทั้งหมด</span>"""

new_tpl_footer = """          <span id="dropclip-tpl-count-badge" class="badge-count" style="font-size:10px; padding:2px 6px;">เลือกแล้ว 18 / 18 สไตล์</span>
          <span class="text-xs text-slate-500" id="dropclip-tpl-hint-text" style="font-size:10px;">เลือกสไตล์ที่ต้องการใช้ หรือกดแท็บ "✨ ไร้กรอบ" เพื่อดูเฉพาะแบบไม่มีกรอบ</span>"""

if old_tpl_header in html_code:
    html_code = html_code.replace(old_tpl_header, new_tpl_header)
    html_code = html_code.replace(old_tpl_footer, new_tpl_footer)
    with open('web/index.html', 'w', encoding='utf-8') as f:
        f.write(html_code)
    print("web/index.html updated with filter tabs!")
else:
    print("Warning: old_tpl_header not found in web/index.html")

# 3. Update web/styles.css
with open('web/styles.css', 'r', encoding='utf-8') as f:
    css_code = f.read()

styles_addition = """

/* ==========================================================================
   FRAMELESS TEMPLATES & FILTER PILLS
   ========================================================================== */
.dropclip-tpl-filter-pills {
  display: flex;
  gap: 4px;
  background: #f1f5f9;
  padding: 2px;
  border-radius: 8px;
  border: 1px solid #cbd5e1;
}

.dropclip-filter-pill {
  font-size: 10.5px;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: 6px;
  border: none;
  background: transparent;
  color: #475569;
  cursor: pointer;
  transition: all 0.15s ease;
  white-space: nowrap;
}

.dropclip-filter-pill:hover {
  color: #0f172a;
  background: rgba(255, 255, 255, 0.6);
}

.dropclip-filter-pill.active {
  background: #2563eb;
  color: #ffffff;
  box-shadow: 0 1px 4px rgba(37, 99, 235, 0.3);
}

.dropclip-tpl-tag {
  font-size: 8.5px;
  font-weight: 800;
  padding: 1px 5px;
  border-radius: 4px;
  white-space: nowrap;
}
.dropclip-tpl-tag.frameless-tag {
  background: #ecfdf5;
  color: #059669;
  border: 1px solid #a7f3d0;
}
.dropclip-tpl-tag.boxed-tag {
  background: #f1f5f9;
  color: #475569;
  border: 1px solid #cbd5e1;
}

.dropclip-tpl-card.is-frameless-card {
  border-color: #d1fae5;
}
.dropclip-tpl-card.is-frameless-card:hover {
  border-color: #10b981;
}

/* ==========================================================================
   FRAMELESS OVERLAY HEADER STYLES (NO BOX, NO BORDER, FLOATING TEXT)
   ========================================================================== */
.dropclip-overlay-header[data-header-style^="frameless-"] {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 4px 6px !important;
  top: 26px !important;
}

.dropclip-overlay-header[data-header-style^="frameless-"] .dropclip-header-badge {
  display: inline-block;
  font-size: 10px;
  font-weight: 800;
  padding: 2px 10px;
  border-radius: 20px;
  margin-bottom: 5px;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.8);
}

.dropclip-overlay-header[data-header-style^="frameless-"] .dropclip-header-title {
  font-size: 19px;
  font-weight: 900;
  line-height: 1.25;
  text-align: center;
  font-family: 'Kanit', sans-serif;
  letter-spacing: 0.2px;
}

/* 1. frameless-impact-yellow: Yellow 3D Black Stroke */
.dropclip-overlay-header[data-header-style="frameless-impact-yellow"] .dropclip-header-badge {
  background: #000000;
  color: #fde047;
  border: 1.5px solid #fde047;
}
.dropclip-overlay-header[data-header-style="frameless-impact-yellow"] .dropclip-header-title {
  color: #fde047;
  -webkit-text-stroke: 4.5px #000000;
  paint-order: stroke fill;
  text-shadow: 3px 3px 0px #000000, 0 4px 14px rgba(0,0,0,0.95);
}

/* 2. frameless-pure-white: Pure White Cinema Drop Shadow */
.dropclip-overlay-header[data-header-style="frameless-pure-white"] .dropclip-header-badge {
  background: rgba(0,0,0,0.75);
  color: #ffffff;
  border: 1px solid rgba(255,255,255,0.4);
}
.dropclip-overlay-header[data-header-style="frameless-pure-white"] .dropclip-header-title {
  color: #ffffff;
  -webkit-text-stroke: 3.5px #000000;
  paint-order: stroke fill;
  text-shadow: 0 4px 18px rgba(0,0,0,0.95), 0 2px 4px rgba(0,0,0,0.9);
}

/* 3. frameless-fire-gradient: Fire Heat Gradient */
.dropclip-overlay-header[data-header-style="frameless-fire-gradient"] .dropclip-header-badge {
  background: #dc2626;
  color: #ffffff;
  border: 1px solid #fde047;
}
.dropclip-overlay-header[data-header-style="frameless-fire-gradient"] .dropclip-header-title {
  background: linear-gradient(180deg, #fef08a 0%, #f97316 55%, #dc2626 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  filter: drop-shadow(0 2px 0 #000) drop-shadow(2px 0 0 #000) drop-shadow(-2px 0 0 #000) drop-shadow(0 -2px 0 #000) drop-shadow(0 4px 14px rgba(220,38,38,0.8));
}

/* 4. frameless-neon-cyan: Cyber Blue Neon Glow */
.dropclip-overlay-header[data-header-style="frameless-neon-cyan"] .dropclip-header-badge {
  background: #06b6d4;
  color: #080f1a;
  font-weight: 900;
}
.dropclip-overlay-header[data-header-style="frameless-neon-cyan"] .dropclip-header-title {
  color: #67e8f9;
  -webkit-text-stroke: 3.5px #000000;
  paint-order: stroke fill;
  text-shadow: 0 0 16px #06b6d4, 0 0 32px #0891b2, 0 3px 10px rgba(0,0,0,0.9);
}

/* 5. frameless-tiktok-duo: TikTok Duo Pop */
.dropclip-overlay-header[data-header-style="frameless-tiktok-duo"] .dropclip-header-badge {
  background: #fde047;
  color: #000000;
  font-weight: 900;
}
.dropclip-overlay-header[data-header-style="frameless-tiktok-duo"] .dropclip-header-title {
  color: #fef08a;
  -webkit-text-stroke: 4px #000000;
  paint-order: stroke fill;
  text-shadow: 3px 3px 0 #000, 0 4px 14px rgba(0,0,0,0.9);
}

/* 6. frameless-flame-line: Minimal Flame Underline */
.dropclip-overlay-header[data-header-style="frameless-flame-line"] .dropclip-header-badge {
  background: linear-gradient(90deg, #f97316, #ef4444);
  color: #ffffff;
}
.dropclip-overlay-header[data-header-style="frameless-flame-line"] .dropclip-header-title {
  color: #ffffff;
  -webkit-text-stroke: 3.5px #000000;
  paint-order: stroke fill;
  text-shadow: 0 3px 10px rgba(0,0,0,0.9);
  border-bottom: 4px solid #f97316;
  display: inline-block;
  padding-bottom: 3px;
}

/* 7. frameless-hot-pink: Hot Pink Viral */
.dropclip-overlay-header[data-header-style="frameless-hot-pink"] .dropclip-header-badge {
  background: #ec4899;
  color: #ffffff;
  font-weight: 900;
}
.dropclip-overlay-header[data-header-style="frameless-hot-pink"] .dropclip-header-title {
  color: #f472b6;
  -webkit-text-stroke: 4px #000000;
  paint-order: stroke fill;
  text-shadow: 0 0 16px rgba(236,72,153,0.7), 2px 2px 0 #000;
}

/* 8. frameless-lime-flash: Lime Flash Electric */
.dropclip-overlay-header[data-header-style="frameless-lime-flash"] .dropclip-header-badge {
  background: #84cc16;
  color: #000000;
  font-weight: 900;
}
.dropclip-overlay-header[data-header-style="frameless-lime-flash"] .dropclip-header-title {
  color: #a3e635;
  -webkit-text-stroke: 4.5px #000000;
  paint-order: stroke fill;
  text-shadow: 3px 3px 0 #000000, 0 0 18px rgba(163,230,53,0.5);
}

/* 9. frameless-luxury-gold: Luxury Gold Foil */
.dropclip-overlay-header[data-header-style="frameless-luxury-gold"] .dropclip-header-badge {
  background: #f59e0b;
  color: #000000;
  font-weight: 900;
}
.dropclip-overlay-header[data-header-style="frameless-luxury-gold"] .dropclip-header-title {
  background: linear-gradient(180deg, #ffffff 0%, #fef08a 40%, #d97706 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  filter: drop-shadow(0 2px 0 #000) drop-shadow(2px 0 0 #000) drop-shadow(-2px 0 0 #000) drop-shadow(0 -2px 0 #000) drop-shadow(0 6px 14px rgba(0,0,0,0.9));
}

/* 10. frameless-breaking-red: Breaking Red Headline */
.dropclip-overlay-header[data-header-style="frameless-breaking-red"] .dropclip-header-badge {
  background: #dc2626;
  color: #ffffff;
  font-weight: 900;
  border: 1px solid #fde047;
}
.dropclip-overlay-header[data-header-style="frameless-breaking-red"] .dropclip-header-title {
  color: #fde047;
  -webkit-text-stroke: 4.5px #991b1b;
  paint-order: stroke fill;
  text-shadow: 0 4px 14px rgba(0,0,0,0.95);
}

/* MINI VISUAL CARD FOR FRAMELESS IN GRID */
.dropclip-tpl-card-mini.mini-frameless {
  background: rgba(15, 23, 42, 0.75);
  border: 1px dashed rgba(255, 255, 255, 0.15);
}
.dropclip-tpl-card-mini.mini-frameless .dropclip-tpl-mini-header {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}
"""

with open('web/styles.css', 'a', encoding='utf-8') as f:
    f.write(styles_addition)

print("web/styles.css updated with frameless template styling!")
