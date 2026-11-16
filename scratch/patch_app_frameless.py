import os

app_path = r'web/app.js'
with open(app_path, 'r', encoding='utf-8') as f:
    js = f.read()

# 1. Replace template array
start_marker = '// 8 DISTINCT NO-FRAME TEMPLATES WITH CUSTOM HEADER LINES & SAMPLE SUBTITLES'
end_marker = 'let dropclipSelectedTemplateIds = new Set(DROPCLIP_NOFRAME_TEMPLATES.map(t => t.id));'

start_idx = js.find(start_marker)
end_idx = js.find(end_marker)

assert start_idx != -1 and end_idx != -1, "Template array markers not found in app.js"

new_templates_code = """// 18 TEMPLATES (10 FRAMELESS NO-BOX STYLES + 8 BOXED BANNER STYLES)
const DROPCLIP_NOFRAME_TEMPLATES = [
  // ========================================================
  // 10 FRAMELESS HEADERS (NO BOX / NO BORDER / FLOATING TEXT)
  // ========================================================
  {
    id: 'frameless-impact-yellow',
    category: 'frameless',
    name: 'อิมแพ็ค เหลือง ขอบดำ 3D',
    subtitle: 'ไร้กรอบ · อักษรเหลืองนีออน ขอบดำ 3D หนาพิเศษ ลอยบนคลิป',
    badge: '🔥 ตัวท็อปขายดี',
    header: 'สินค้าระดับพรีเมียมของแท้ 100%',
    sub1: 'เริ่มต้นความอร่อยทันใจ สดใหม่ทุกวัน',
    sub2: 'ร้อนไวใน 30 วิ ปลอดภัยได้มาตรฐานสากล',
    subColor: '#fde047',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#000000',
    miniBadgeColor: '#fde047',
    miniTitleColor: '#fde047',
    miniTitleStroke: '2.5px #000'
  },
  {
    id: 'frameless-pure-white',
    category: 'frameless',
    name: 'ไวท์ ซีนีม่า ขาวคมชัด',
    subtitle: 'ไร้กรอบ · อักษรขาวล้วน เงาลึก Drop Shadow คมกริบ สไตล์โฆษณา',
    badge: '✨ ของแท้ 100%',
    header: 'ไอเทมที่ต้องมีติดบ้าน ใช้จริงทุกวัน',
    sub1: 'ดีไซน์เรียบหรู คมชัดทุกมุมมอง',
    sub2: 'สัมผัสประสบการณ์ที่ดีกว่าเดิม',
    subColor: '#ffffff',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: 'rgba(0,0,0,0.7)',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#ffffff',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-fire-gradient',
    category: 'frameless',
    name: 'ไฟลุก ไล่เฉดส้มทอง',
    subtitle: 'ไร้กรอบ · อักษรสีไฟ แดง-ส้ม-ทอง ขอบดำคมกริบ',
    badge: '🚨 ลดด่วน 50%',
    header: 'โปรเดือดไฟลุก วันนี้วันเดียวเท่านั้น!',
    sub1: 'จัดหนักลดราคาสูงสุด คุ้มค่าที่สุดแห่งปี',
    sub2: 'ส่งฟรีทั่วประเทศ มีเก็บเงินปลายทาง!',
    subColor: '#fef08a',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#dc2626',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#f97316',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-neon-cyan',
    category: 'frameless',
    name: 'ไซเบอร์ บลู นีออนเรืองแสง',
    subtitle: 'ไร้กรอบ · อักษรฟ้านีออน เรืองแสงสีฟ้าสว่างวาบ ไฮเทค',
    badge: '⚡ HOT DEAL',
    header: 'นวัตกรรมล้ำสมัย ชีวิตง่ายขึ้นทันตา',
    sub1: 'ประสิทธิภาพเหนือชั้นในทุกมิติ',
    sub2: 'ฟังก์ชันครบ จบในเครื่องเดียว',
    subColor: '#67e8f9',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#06b6d4',
    miniBadgeColor: '#080f1a',
    miniTitleColor: '#67e8f9',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-tiktok-duo',
    category: 'frameless',
    name: 'ติ๊กต๊อก ทูโทน ขาว-เหลือง',
    subtitle: 'ไร้กรอบ · สไตล์คลิปไวรัล ท่อนแรกขาว ท่อนสองเหลือง ขอบดำหนา',
    badge: '💥 ว้าวมาก!',
    header: 'ตกใจมากไม่คิดว่าจะดีขนาดนี้ คุ้มเกินราคา!',
    sub1: 'ลองใช้ครั้งแรกร้องว้าว ถูกใจทั้งบ้าน',
    sub2: 'ราคาหลักร้อยแต่คุณภาพหลักพัน สั่งด่วน!',
    subColor: '#fde047',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#fde047',
    miniBadgeColor: '#000000',
    miniTitleColor: '#fef08a',
    miniTitleStroke: '2.5px #000'
  },
  {
    id: 'frameless-flame-line',
    category: 'frameless',
    name: 'มินิมอล ขีดเส้นไฟนีออน',
    subtitle: 'ไร้กรอบ · อักษรขาวมินิมอล มีขีดเส้นไฟเรืองแสงด้านล่าง',
    badge: '🔥 ตัวท็อป',
    header: 'แก้ปัญหาตรงจุด สะดวกประหยัดเวลา',
    sub1: 'ตอบโจทย์การใช้งานจริงในชีวิตประจำวัน',
    sub2: 'ใครได้ลองใช้เป็นต้องบอกต่อแน่นอน',
    subColor: '#fb923c',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#f97316',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#ffffff',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-hot-pink',
    category: 'frameless',
    name: 'ชมพูมาเจนต้า ป้ายยาตัวแม่',
    subtitle: 'ไร้กรอบ · อักษรชมพูนีออน ขอบดำเข้ม สไตล์บิวตี้/แฟชั่น',
    badge: '💜 ตัวแม่ป้ายยา',
    header: 'ไอเทมไวรัลที่ทุกคนพูดถึง ฮิตติดเทรนด์',
    sub1: 'สวยปังสะกดทุกสายตา ใช้แล้วชอบมาก',
    sub2: 'การันตีรีวิวจากผู้ใช้จริงยอดขายอันดับ 1',
    subColor: '#f472b6',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#ec4899',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#f472b6',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-lime-flash',
    category: 'frameless',
    name: 'เขียวนีออน สปอร์ต/ไอที',
    subtitle: 'ไร้กรอบ · อักษรเขียวเลมอนสะท้อนแสง ขอบดำหนาปึ้ก',
    badge: '⚡ SPEED MAX',
    header: 'แรงเร็วทันใจ ตอบสนองไวทุกคำสั่ง',
    sub1: 'อัปเกรดความเร็วให้ชีวิตคุณก้าวนำใคร',
    sub2: 'ทดสอบแล้วคุ้มค่าที่สุดในคลาสนี้',
    subColor: '#a3e635',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#84cc16',
    miniBadgeColor: '#000000',
    miniTitleColor: '#a3e635',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-luxury-gold',
    category: 'frameless',
    name: 'โกลด์ฟอยล์ ทองคำเปลวหรู',
    subtitle: 'ไร้กรอบ · อักษรทองคำประกายเงา ดรอปแชโดว์ลึก พรีเมียม',
    badge: '👑 LUXURY EDITION',
    header: 'สัมผัสความหรูหรา มาตรฐานระดับโลก',
    sub1: 'คัดสรรวัสดุชั้นยอดเพื่อความสมบูรณ์แบบ',
    sub2: 'สะท้อนรสนิยมที่เหนือกว่าในทุกมุมมอง',
    subColor: '#fef08a',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#f59e0b',
    miniBadgeColor: '#000000',
    miniTitleColor: '#fbbf24',
    miniTitleStroke: '2px #000'
  },
  {
    id: 'frameless-breaking-red',
    category: 'frameless',
    name: 'ข่าวด่วน อักษรแดง-เหลืองไฟ',
    subtitle: 'ไร้กรอบ · อักษรแดงเพลิงสลับเหลือง ขอบดำหนา สไตล์เกาะติดสถานการณ์',
    badge: '🔴 BREAKING NEWS',
    header: 'ประกาศด่วน! ล็อตใหม่ล่าสุดจำนวนจำกัด',
    sub1: 'อย่ารอช้า สินค้าล็อตนี้หมดแล้วหมดเลย',
    sub2: 'กดสั่งด่วนตอนนี้เพื่อรับสิทธิ์พิเศษทันที',
    subColor: '#fde047',
    miniHeaderBg: 'transparent',
    miniHeaderBorder: 'none',
    miniBadgeBg: '#dc2626',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#fde047',
    miniTitleStroke: '2.5px #991b1b'
  },

  // ========================================================
  // 8 BOXED BANNER HEADERS (ORIGINAL WITH CARD CONTAINER)
  // ========================================================
  {
    id: 'bold-gold-banner',
    category: 'boxed',
    name: 'ป้ายทองขอบหนา 2 ชั้น',
    subtitle: 'มีกรอบ · เส้นขอบทองคู่หรูหรา + ป้ายดาวแดง (Double Gold)',
    badge: '★ โปรแรงสุดคุ้ม ★',
    header: 'สินค้าระดับพรีเมียมของแท้ 100%',
    sub1: 'เริ่มต้นความอร่อยทันใจ สดใหม่ทุกวัน',
    sub2: 'ร้อนไวใน 30 วิ ปลอดภัยได้มาตรฐานสากล',
    subColor: '#fef08a',
    miniHeaderBg: 'rgba(15, 23, 42, 0.95)',
    miniHeaderBorder: '2px double #f59e0b',
    miniBadgeBg: '#ef4444',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#fef08a'
  },
  {
    id: 'neon-cyber-glow',
    category: 'boxed',
    name: 'นีออนไซเบอร์โกลว์',
    subtitle: 'มีกรอบ · เส้นขอบฟ้านีออนสะท้อนแสง + ป้ายไฮเทค (Cyan Glow)',
    badge: '⚡ HOT DEAL',
    header: 'นวัตกรรมล้ำสมัย ชีวิตง่ายขึ้นทันตา',
    sub1: 'สัมผัสประสิทธิภาพใหม่ที่เหนือกว่าเดิม',
    sub2: 'ฟังก์ชันครบ จบในเครื่องเดียว คุ้มค่าที่สุด',
    subColor: '#67e8f9',
    miniHeaderBg: 'rgba(8, 15, 26, 0.95)',
    miniHeaderBorder: '1.5px solid #06b6d4',
    miniBadgeBg: '#06b6d4',
    miniBadgeColor: '#080f1a',
    miniTitleColor: '#ffffff'
  },
  {
    id: 'comic-pop-black',
    category: 'boxed',
    name: 'การ์ตูนป๊อป ขอบดำหนา 3D',
    subtitle: 'มีกรอบ · พื้นเหลืองสดใส + เส้นดำหนา 3D เงาทึบ (Comic 3D)',
    badge: '💥 ว้าวมาก!',
    header: 'ตกใจมากไม่คิดว่าจะดีขนาดนี้ คุ้มเกินราคา!',
    sub1: 'ลองใช้ครั้งแรกร้องว้าว ถูกใจทั้งบ้าน',
    sub2: 'ราคาหลักร้อยแต่คุณภาพหลักพัน สั่งด่วน!',
    subColor: '#fde047',
    miniHeaderBg: '#fde047',
    miniHeaderBorder: '2px solid #000000',
    miniBadgeBg: '#000000',
    miniBadgeColor: '#fde047',
    miniTitleColor: '#000000'
  },
  {
    id: 'minimal-accent-underline',
    category: 'boxed',
    name: 'มินิมอล เส้นใต้ขีดไฟนีออน',
    subtitle: 'มีกรอบ · เรียบหรูโทนดาร์ก + ขีดเส้นใต้ไฟเรืองแสง (Flame Underline)',
    badge: '🔥 ป้ายยาแรง',
    header: 'ไอเทมที่ต้องมีติดบ้าน ใช้จริงทุกวัน',
    sub1: 'แก้ปัญหาเดิมๆ ได้ตรงจุดอย่างเห็นผล',
    sub2: 'สะดวก ประหยัดเวลา ใครได้ลองก็ติดใจ',
    subColor: '#fb923c',
    miniHeaderBg: 'rgba(18, 18, 24, 0.95)',
    miniHeaderBorder: 'none; border-bottom: 3px solid #f97316',
    miniBadgeBg: '#f97316',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#ffffff'
  },
  {
    id: 'glass-frost-luxury',
    category: 'boxed',
    name: 'กระจกฝ้าขอบขาวเมทัลลิก',
    subtitle: 'มีกรอบ · กลาสมอร์ฟิซึมโปร่งแสง + เส้นเงินประกาย (Frosted Glass)',
    badge: '✨ LUXURY QUALITY',
    header: 'สัมผัสความพรีเมียม สวยหรูลงตัวทุกมุม',
    sub1: 'ดีไซน์มินิมอลระดับพรีเมียม แข็งแรงทนทาน',
    sub2: 'ยกระดับการใช้งานสู่มาตรฐานที่ดีที่สุด',
    subColor: '#fef08a',
    miniHeaderBg: 'rgba(255, 255, 255, 0.22)',
    miniHeaderBorder: '1.5px solid rgba(255, 255, 255, 0.75)',
    miniBadgeBg: 'rgba(255, 255, 255, 0.35)',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#ffffff'
  },
  {
    id: 'gradient-fire-badge',
    category: 'boxed',
    name: 'เกรเดียนต์ไฟร้อนแรง',
    subtitle: 'มีกรอบ · ไล่เฉดไฟแดงส้ม + เส้นขอบเหลืองนีออน (Fire Gradient)',
    badge: '🚨 ลดด่วน 50%',
    header: 'โปรเดือดไฟลุก วันนี้วันเดียวเท่านั้น!',
    sub1: 'จัดหนักลดราคาสูงสุด คุ้มค่าที่สุดแห่งปี',
    sub2: 'ส่งฟรีทั่วประเทศ มีเก็บเงินปลายทาง!',
    subColor: '#fef08a',
    miniHeaderBg: 'linear-gradient(135deg, #dc2626, #ea580c)',
    miniHeaderBorder: '1.5px solid #fde047',
    miniBadgeBg: '#ffffff',
    miniBadgeColor: '#dc2626',
    miniTitleColor: '#ffffff'
  },
  {
    id: 'duo-capsule-tag',
    category: 'boxed',
    name: 'แคปซูลคู่ ขอบม่วง-ชมพู',
    subtitle: 'มีกรอบ · ทรงมนแคปซูล + เส้นนีออนม่วงมาเจนต้า (Duo Capsule)',
    badge: '💜 ตัวท็อปยอดฮิต',
    header: 'ไอเทมไวรัลที่ทุกคนพูดถึง ฮิตติดเทรนด์',
    sub1: 'ใช้งานง่ายสุดๆ แม้เป็นมือใหม่ก็ทำได้',
    sub2: 'การันตียอดขายและรีวิวจากผู้ใช้จริง',
    subColor: '#f472b6',
    miniHeaderBg: 'rgba(255, 12, 45, 0.95)',
    miniHeaderBorder: '1.5px solid #a855f7',
    miniBadgeBg: 'linear-gradient(90deg, #ec4899, #a855f7)',
    miniBadgeColor: '#ffffff',
    miniTitleColor: '#ffffff'
  },
  {
    id: 'breaking-broadcast-line',
    category: 'boxed',
    name: 'ข่าวด่วน เส้นคู่บนล่าง',
    subtitle: 'มีกรอบ · ป้ายข่าวแดงเข้ม + ขีดเส้นคู่เหลืองเตือนภัย (Breaking News)',
    badge: '🔴 BREAKING NEWS',
    header: 'ประกาศด่วน! เปิดตัวสินค้าล็อตใหม่ล่าสุด',
    sub1: 'สต็อกมีจำนวนจำกัด ช้าหมดอดแน่นอน',
    sub2: 'กดสั่งด่วนตอนนี้เพื่อรับสิทธิ์ก่อนใคร',
    subColor: '#fde047',
    miniHeaderBg: '#991b1b',
    miniHeaderBorder: 'none; border-top: 2px solid #fbbf24; border-bottom: 2px solid #fbbf24',
    miniBadgeBg: '#fbbf24',
    miniBadgeColor: '#7f1d1d',
    miniTitleColor: '#ffffff'
  }
];

"""

js = js[:start_idx] + new_templates_code + js[end_idx:]

# Update active template to frameless
js = js.replace("let dropclipActivePreviewTemplateId = 'bold-gold-banner';", "let dropclipActivePreviewTemplateId = 'frameless-impact-yellow';")

# 2. Update renderDropClipTemplateGrid to support filter
old_render_grid = """function renderDropClipTemplateGrid() {
  const container = $('#dropclip-template-grid');
  if (!container) return;

  container.innerHTML = DROPCLIP_NOFRAME_TEMPLATES.map(t => {
    const isChecked = dropclipSelectedTemplateIds.has(t.id);
    const isActive = t.id === dropclipActivePreviewTemplateId;
    return `
      <div class="dropclip-tpl-card ${isActive ? 'active-preview' : ''}" data-tpl-id="${escapeHtml(t.id)}">
        <div class="dropclip-tpl-top-row">
          <div class="dropclip-tpl-info">
            <input type="checkbox" class="dropclip-tpl-check" data-tpl-id="${escapeHtml(t.id)}" ${isChecked ? 'checked' : ''}>
            <span class="dropclip-tpl-name" title="${escapeHtml(t.name)}">${escapeHtml(t.name)}</span>
          </div>
          <span class="dropclip-tpl-active-badge">แสดงอยู่</span>
        </div>

        <!-- MINI VISUAL PREVIEW OF HEADER LINE & SUBTITLES -->
        <div class="dropclip-tpl-card-mini">
          <div class="dropclip-tpl-mini-header" style="background:${t.miniHeaderBg}; border:${t.miniHeaderBorder};">
            <span class="dropclip-tpl-mini-badge" style="background:${t.miniBadgeBg}; color:${t.miniBadgeColor};">${escapeHtml(t.badge)}</span>
            <div class="dropclip-tpl-mini-title" style="color:${t.miniTitleColor};">${escapeHtml(t.header)}</div>
          </div>
          <div class="dropclip-tpl-mini-subs">
            <div class="dropclip-tpl-mini-sub" style="color:#ffffff;">${escapeHtml(t.sub1)}</div>
            <div class="dropclip-tpl-mini-sub" style="color:${t.subColor};">${escapeHtml(t.sub2)}</div>
          </div>
        </div>

        <button type="button" class="dropclip-tpl-btn-preview" data-tpl-id="${escapeHtml(t.id)}">
          👁️ ดูตัวอย่าง
        </button>
      </div>
    `;
  }).join('');"""

new_render_grid = """let dropclipActiveFilter = 'all';

function renderDropClipTemplateGrid(filter = dropclipActiveFilter) {
  dropclipActiveFilter = filter;
  const container = $('#dropclip-template-grid');
  if (!container) return;

  // Update filter pills active state
  $$('.dropclip-filter-pill').forEach(pill => {
    pill.classList.toggle('active', pill.dataset.filter === dropclipActiveFilter);
  });

  const templatesToShow = DROPCLIP_NOFRAME_TEMPLATES.filter(t => {
    if (dropclipActiveFilter === 'frameless') return t.category === 'frameless';
    if (dropclipActiveFilter === 'boxed') return t.category === 'boxed';
    return true;
  });

  container.innerHTML = templatesToShow.map(t => {
    const isChecked = dropclipSelectedTemplateIds.has(t.id);
    const isActive = t.id === dropclipActivePreviewTemplateId;
    const isFrameless = (t.category === 'frameless');
    return `
      <div class="dropclip-tpl-card ${isActive ? 'active-preview' : ''} ${isFrameless ? 'is-frameless-card' : ''}" data-tpl-id="${escapeHtml(t.id)}">
        <div class="dropclip-tpl-top-row">
          <div class="dropclip-tpl-info">
            <input type="checkbox" class="dropclip-tpl-check" data-tpl-id="${escapeHtml(t.id)}" ${isChecked ? 'checked' : ''}>
            <span class="dropclip-tpl-name" title="${escapeHtml(t.name)}">${escapeHtml(t.name)}</span>
          </div>
          <div style="display:flex; gap:4px; align-items:center;">
            <span class="dropclip-tpl-tag ${isFrameless ? 'frameless-tag' : 'boxed-tag'}">${isFrameless ? '✨ ไร้กรอบ' : '🎨 มีกรอบ'}</span>
            <span class="dropclip-tpl-active-badge">แสดงอยู่</span>
          </div>
        </div>

        <!-- MINI VISUAL PREVIEW OF HEADER LINE & SUBTITLES -->
        <div class="dropclip-tpl-card-mini ${isFrameless ? 'mini-frameless' : ''}">
          <div class="dropclip-tpl-mini-header" style="background:${t.miniHeaderBg}; border:${t.miniHeaderBorder};">
            <span class="dropclip-tpl-mini-badge" style="background:${t.miniBadgeBg}; color:${t.miniBadgeColor};">${escapeHtml(t.badge)}</span>
            <div class="dropclip-tpl-mini-title" style="color:${t.miniTitleColor}; ${t.miniTitleStroke ? `-webkit-text-stroke:${t.miniTitleStroke};` : ''}">${escapeHtml(t.header)}</div>
          </div>
          <div class="dropclip-tpl-mini-subs">
            <div class="dropclip-tpl-mini-sub" style="color:#ffffff;">${escapeHtml(t.sub1)}</div>
            <div class="dropclip-tpl-mini-sub" style="color:${t.subColor};">${escapeHtml(t.sub2)}</div>
          </div>
        </div>

        <button type="button" class="dropclip-tpl-btn-preview" data-tpl-id="${escapeHtml(t.id)}">
          👁️ ดูตัวอย่างขึ้นจอ
        </button>
      </div>
    `;
  }).join('');"""

assert old_render_grid in js, "old_render_grid not found in app.js"
js = js.replace(old_render_grid, new_render_grid)

# 3. Add filter clicks in bindDropClipEvents
old_bind = """  const selectAllBtn = $('#btn-dropclip-tpl-select-all');"""
new_bind = """  // Template filter pills
  $$('.dropclip-filter-pill').forEach(pill => {
    pill.onclick = () => {
      const f = pill.dataset.filter;
      if (f) renderDropClipTemplateGrid(f);
    };
  });

  const selectAllBtn = $('#btn-dropclip-tpl-select-all');"""

assert old_bind in js, "old_bind not found in app.js"
js = js.replace(old_bind, new_bind)

# 4. Canvas rendering for frameless templates
old_canvas_header = """  ctx.save();

  if (templateId === 'bold-gold-banner') {"""

new_canvas_header = """  ctx.save();

  if (templateId && templateId.startsWith('frameless-')) {
    // ==========================================
    // FRAMELESS HEADERS (NO BACKGROUND BOX)
    // ==========================================
    // 1. Draw floating badge if present
    if (badgeText) {
      let bBg = '#ef4444', bFg = '#ffffff';
      if (templateId === 'frameless-impact-yellow') { bBg = '#000000'; bFg = '#fde047'; }
      else if (templateId === 'frameless-pure-white') { bBg = 'rgba(0,0,0,0.7)'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-fire-gradient') { bBg = '#dc2626'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-neon-cyan') { bBg = '#06b6d4'; bFg = '#080f1a'; }
      else if (templateId === 'frameless-tiktok-duo') { bBg = '#fde047'; bFg = '#000000'; }
      else if (templateId === 'frameless-flame-line') { bBg = '#f97316'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-hot-pink') { bBg = '#ec4899'; bFg = '#ffffff'; }
      else if (templateId === 'frameless-lime-flash') { bBg = '#84cc16'; bFg = '#000000'; }
      else if (templateId === 'frameless-luxury-gold') { bBg = '#f59e0b'; bFg = '#000000'; }
      else if (templateId === 'frameless-breaking-red') { bBg = '#dc2626'; bFg = '#ffffff'; }

      drawCanvasBadge(ctx, badgeText, outWidth / 2, headerBoxY + 6, bBg, bFg, outHeight, font);
    }

    // 2. Draw thick stroke & floating title
    ctx.font = `900 ${Math.round(outHeight * 0.034)}px ${font}, sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    const textY = headerBoxY + headerBoxH * 0.60;

    // Thick black stroke
    ctx.lineWidth = Math.round(outHeight * 0.009);
    ctx.lineJoin = 'round';
    ctx.miterLimit = 2;
    ctx.strokeStyle = (templateId === 'frameless-breaking-red') ? '#991b1b' : '#000000';
    ctx.strokeText(headerText, outWidth / 2, textY);

    // Text Fill
    if (templateId === 'frameless-impact-yellow' || templateId === 'frameless-tiktok-duo' || templateId === 'frameless-breaking-red') {
      ctx.fillStyle = '#fde047';
    } else if (templateId === 'frameless-pure-white') {
      ctx.fillStyle = '#ffffff';
    } else if (templateId === 'frameless-neon-cyan') {
      ctx.fillStyle = '#67e8f9';
      ctx.shadowColor = '#06b6d4';
      ctx.shadowBlur = 14;
    } else if (templateId === 'frameless-fire-gradient') {
      const fg = ctx.createLinearGradient(0, textY - 20, 0, textY + 20);
      fg.addColorStop(0, '#fef08a');
      fg.addColorStop(0.5, '#ea580c');
      fg.addColorStop(1, '#dc2626');
      ctx.fillStyle = fg;
    } else if (templateId === 'frameless-hot-pink') {
      ctx.fillStyle = '#f472b6';
      ctx.shadowColor = '#ec4899';
      ctx.shadowBlur = 10;
    } else if (templateId === 'frameless-lime-flash') {
      ctx.fillStyle = '#a3e635';
    } else if (templateId === 'frameless-luxury-gold') {
      const gg = ctx.createLinearGradient(0, textY - 20, 0, textY + 20);
      gg.addColorStop(0, '#ffffff');
      gg.addColorStop(0.4, '#fef08a');
      gg.addColorStop(1, '#d97706');
      ctx.fillStyle = gg;
    } else {
      ctx.fillStyle = '#ffffff';
    }

    ctx.fillText(headerText, outWidth / 2, textY);

    // Underline if flame-line
    if (templateId === 'frameless-flame-line') {
      const textMetrics = ctx.measureText(headerText);
      const lineW = Math.min(outWidth * 0.85, textMetrics.width + 20);
      ctx.fillStyle = '#f97316';
      ctx.fillRect((outWidth - lineW) / 2, textY + Math.round(outHeight * 0.022), lineW, 5);
    }

  } else if (templateId === 'bold-gold-banner') {"""

assert old_canvas_header in js, "old_canvas_header not found in app.js"
js = js.replace(old_canvas_header, new_canvas_header)

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(js)

print("web/app.js updated successfully with 10 frameless templates!")
