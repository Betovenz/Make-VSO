with open('web/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Update heading to "4. สร้างทีละหลายคลิป"
old_heading = '''  <div class="page-heading">
    <div>
      <div class="eyebrow"><span class="spark">✦</span> BATCH VIDEO STUDIO</div>
      <h1>สร้างทีละ <em>หลายคลิป</em></h1>
      <p>เลือกเนื้อหาจากคลังได้หลายรายการ ระบบจะสุ่มเทมเพลตและทรานซิชันไม่ซ้ำกันในชุดนี้ (สูงสุด 8 คลิปต่อชุด) พร้อมสุ่มเสียงจากรายการที่เลือก</p>
    </div>
  </div>'''

new_heading = '''  <div class="page-heading">
    <div>
      <div class="eyebrow"><span class="spark">✦</span> เมนูที่ 4 · BATCH VIDEO & AD FACTORY</div>
      <h1>4. สร้างทีละ <em>หลายคลิป</em> <span class="text-xs font-semibold px-2 py-0.5 rounded bg-amber-100 text-amber-700 border border-amber-300 ml-2">มัดรวมฟุตขายหลายเวอร์ชัน</span></h1>
      <p>เลือกเนื้อหาจากคลังหรือฟุตสินค้า ระบบจะสุ่มเทมเพลต ทรานซิชัน และเสียงพากย์ AI สร้างคลิปขายหลายแบบอัตโนมัติ (เวอร์ชัน 1, 2, 3...) ไม่ซ้ำกันในชุดเดียว</p>
    </div>
  </div>'''

if old_heading in html:
    html = html.replace(old_heading, new_heading)
    print('Updated heading!')
else:
    print('Warning: old heading not matched exactly')

# 2. Add custom media upload box in Section 03
old_sources = '''          <div class="batch-field batch-col-span-2">
            <span>แหล่งสื่อที่จะค้นหา</span>
            <div class="batch-checkboxes-row">
              <label><input type="checkbox" id="batch-src-pexels" checked> Pexels</label>
              <label><input type="checkbox" id="batch-src-pixabay" checked> Pixabay</label>
              <label><input type="checkbox" id="batch-src-youtube" checked> YouTube CC</label>
            </div>
          </div>'''

new_sources = '''          <div class="batch-field batch-col-span-2">
            <span>ฟุตวิดีโอ/รูปสินค้าของคุณ (มัดรวมเป็นคลิปขายหลายเวอร์ชัน)</span>
            <div class="batch-custom-media-box">
              <input type="file" id="batch-custom-media-files" multiple accept="video/*,image/*" style="display:none">
              <button type="button" class="outline-button btn-sm" id="btn-batch-custom-media">
                📁 เลือกไฟล์ฟุตสินค้า (วิดีโอ/รูป หลายไฟล์)
              </button>
              <button type="button" class="outline-button btn-sm hidden" id="btn-batch-clear-media" style="color:#ef4444; border-color:#fca5a5;">
                ล้างไฟล์
              </button>
              <span id="batch-custom-media-label" class="batch-media-count-label">ยังไม่ได้เลือกไฟล์ · หากไม่เลือกจะดึงภาพ/วิดีโอสต็อกอัตโนมัติ</span>
            </div>
            <div id="batch-custom-media-previews" class="batch-custom-media-previews hidden"></div>
          </div>
          <div class="batch-field batch-col-span-2">
            <span>แหล่งสื่อสต็อก (ค้นหาอัตโนมัติหากไม่มีฟุตสินค้า)</span>
            <div class="batch-checkboxes-row">
              <label><input type="checkbox" id="batch-src-pexels" checked> Pexels</label>
              <label><input type="checkbox" id="batch-src-pixabay" checked> Pixabay</label>
              <label><input type="checkbox" id="batch-src-youtube" checked> YouTube CC</label>
            </div>
          </div>'''

if old_sources in html:
    html = html.replace(old_sources, new_sources)
    print('Updated sources and added custom media upload box!')
else:
    print('Warning: old_sources not matched exactly')

# Bump cache version in index.html
import re
html = re.sub(r'styles\.css\?v=[^"]+', 'styles.css?v=20261108f', html)
html = re.sub(r'app\.js\?v=[^"]+', 'app.js?v=20261108f', html)

with open('web/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('Successfully saved web/index.html!')
