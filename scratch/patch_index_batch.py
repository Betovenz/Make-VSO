with open('web/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

nav_target = '<button class="nav" data-view="templates"><span>▣</span> ตัดต่อแบบเดี่ยว</button>'
nav_replacement = nav_target + '<button class="nav" data-view="batch"><span>❐</span> สร้างทีละหลายคลิป</button>'

print('nav_target exists:', nav_target in text)

batch_view_html = """
<section class="view hidden" id="view-batch">
  <div class="page-heading">
    <div>
      <div class="eyebrow"><span class="spark">✦</span> BATCH VIDEO STUDIO</div>
      <h1>สร้างทีละ <em>หลายคลิป</em></h1>
      <p>เลือกเนื้อหาจากคลังได้หลายรายการ ระบบจะสุ่มเทมเพลตและทรานซิชันไม่ซ้ำกันในชุดนี้ (สูงสุด 8 คลิปต่อชุด) พร้อมสุ่มเสียงจากรายการที่เลือก</p>
    </div>
  </div>

  <div class="batch-studio-layout">
    <!-- LEFT COLUMN: SETTINGS & CONTROLS -->
    <div class="batch-left-panel">
      <!-- 1. เลือกเนื้อหาจากคลัง -->
      <div class="batch-section-card">
        <div class="batch-section-header">
          <div>
            <span class="section-kicker">01 — เนื้อหาต้นฉบับ</span>
            <h3 class="batch-section-title">เลือกเนื้อหาจากคลัง</h3>
          </div>
          <div class="batch-header-actions">
            <button type="button" class="outline-button btn-sm" id="btn-batch-load-library">โหลดคลังเนื้อหา</button>
            <button type="button" class="outline-button btn-sm" id="btn-batch-select-all">เลือกทั้งหมด</button>
            <button type="button" class="outline-button btn-sm" id="btn-batch-clear-select">ล้างที่เลือก</button>
          </div>
        </div>

        <div id="batch-clip-library-list" class="batch-library-scroll-box">
          <p class="batch-empty-hint">กด “โหลดคลังเนื้อหา” เพื่อเลือกร่างหรือรายการที่บันทึกไว้</p>
        </div>
        <div class="batch-selection-counter">
          <span id="batch-selected-count-label">เลือกแล้ว 0 รายการ (สูงสุด 8 คลิปต่อชุด)</span>
        </div>
      </div>

      <!-- 2. Select Resolution First - เลือกสัดส่วนวิดีโอ -->
      <div class="batch-section-card">
        <div class="batch-section-header">
          <div>
            <span class="section-kicker">02 — สัดส่วนภาพ</span>
            <h3 class="batch-section-title">Select Resolution First · เลือกสัดส่วนวิดีโอ</h3>
          </div>
        </div>
        <div id="batch-resolution-grid" class="batch-res-grid">
          <div class="batch-res-card selected" data-aspect="9:16" data-width="1080" data-height="1920">
            <div class="res-card-top">
              <b>9:16 Vertical (TikTok / Reels)</b>
              <span class="res-badge">Selected</span>
            </div>
            <small>1080 × 1920 px (Full HD Vertical)</small>
          </div>
          <div class="batch-res-card" data-aspect="16:9" data-width="1920" data-height="1080">
            <div class="res-card-top">
              <b>16:9 Widescreen (YouTube / FB)</b>
              <span class="res-badge">Select</span>
            </div>
            <small>1920 × 1080 px (Full HD Landscape)</small>
          </div>
          <div class="batch-res-card" data-aspect="1:1" data-width="1080" data-height="1080">
            <div class="res-card-top">
              <b>1:1 Square (Facebook / IG Feed)</b>
              <span class="res-badge">Select</span>
            </div>
            <small>1080 × 1080 px (Square Feed)</small>
          </div>
          <div class="batch-res-card" data-aspect="4:5" data-width="1080" data-height="1350">
            <div class="res-card-top">
              <b>4:5 Portrait (FB Mobile Feed)</b>
              <span class="res-badge">Select</span>
            </div>
            <small>1080 × 1350 px (Mobile Portrait)</small>
          </div>
        </div>
      </div>

      <!-- 3. Form Settings Grid -->
      <div class="batch-section-card">
        <div class="batch-section-header">
          <div>
            <span class="section-kicker">03 — ปรับแต่งเสียง & สคริปต์ & มีเดีย</span>
            <h3 class="batch-section-title">ตั้งค่าการพากย์และองค์ประกอบวิดีโอ</h3>
          </div>
        </div>
        <div class="batch-controls-grid">
          <label class="batch-field">
            <span>สไตล์น้ำเสียง</span>
            <select id="batch-voice-tone" class="batch-select">
              <option value="fast_crisp" selected>เล่าให้ความรู้ กระชับ</option>
              <option value="storyteller">เล่าเรื่อง ชวนติดตาม</option>
              <option value="articulate">ผู้เชี่ยวชาญ น่าเชื่อถือ</option>
              <option value="calm">สุขุม สารคดี</option>
              <option value="friendly">สดใส เป็นกันเอง</option>
              <option value="comedy">ตลก เฮฮา</option>
              <option value="horror">สยองขวัญ</option>
            </select>
          </label>
          <label class="batch-field">
            <span>อารมณ์เสียง</span>
            <select id="batch-emotion" class="batch-select">
              <option value="natural" selected>ธรรมชาติ</option>
              <option value="warm">อบอุ่น</option>
              <option value="energetic">กระตือรือร้น</option>
              <option value="serious">จริงจัง</option>
              <option value="playful">สนุกสนาน</option>
            </select>
          </label>
          <label class="batch-field">
            <span>สปีดความเร็ว (Voice Speed)</span>
            <select id="batch-voice-speed" class="batch-select">
              <option value="1.0x">1.0x ปกติ</option>
              <option value="1.15x" selected>1.15x กระชับ</option>
              <option value="1.25x">1.25x เร็ว</option>
              <option value="1.35x">1.35x เร็วมาก</option>
            </select>
          </label>
          <label class="batch-field">
            <span>โหมดการพากย์ (Narration)</span>
            <select id="batch-narration-mode" class="batch-select">
              <option value="continuous" selected>พูดยาวต่อเนื่อง</option>
              <option value="scenes">แยกพากย์ทีละฉาก</option>
            </select>
          </label>
          <label class="batch-field">
            <span>ความยาวบทพูด</span>
            <div class="batch-duration-row">
              <input type="number" id="batch-duration-val" class="batch-input" min="5" max="3600" value="20" placeholder="ระบุเวลา">
              <select id="batch-duration-unit" class="batch-select batch-unit-select">
                <option value="1" selected>วินาที</option>
                <option value="60">นาที</option>
                <option value="3600">ชั่วโมง</option>
              </select>
            </div>
          </label>
          <label class="batch-field">
            <span>ฟอนต์ตัวหนังสือ</span>
            <select id="batch-font" class="batch-select">
              <option value="Kanit" selected>Kanit</option>
              <option value="Prompt">Prompt</option>
              <option value="Sarabun">Sarabun</option>
              <option value="Mitr">Mitr</option>
              <option value="Chakra Petch">Chakra Petch</option>
              <option value="Pridi">Pridi</option>
              <option value="Krub">Krub</option>
              <option value="Mali">Mali</option>
              <option value="Charm">Charm</option>
              <option value="Bai Jamjuree">Bai Jamjuree</option>
            </select>
          </label>
          <label class="batch-field">
            <span>Script / Voice Language</span>
            <select id="batch-language" class="batch-select">
              <option value="th" selected>ภาษาไทย (TH)</option>
              <option value="en">English (EN)</option>
            </select>
          </label>
          <label class="batch-field">
            <span>จำนวนภาพ</span>
            <input type="number" id="batch-image-count" class="batch-input" min="1" max="50" value="10">
          </label>
          <label class="batch-field">
            <span>จำนวนวิดีโอ</span>
            <input type="number" id="batch-video-count" class="batch-input" min="0" max="50" value="10">
          </label>
          <label class="batch-field">
            <span>ความชัดตอน Export</span>
            <select id="batch-quality" class="batch-select">
              <option value="720p" selected>720p HD (แนะนำ เร็วและชัด)</option>
              <option value="1080p">1080p Full HD</option>
              <option value="540p">540p SD</option>
              <option value="360p">360p Draft</option>
            </select>
          </label>
          <div class="batch-field batch-col-span-2">
            <span>แหล่งสื่อที่จะค้นหา</span>
            <div class="batch-checkboxes-row">
              <label><input type="checkbox" id="batch-src-pexels" checked> Pexels</label>
              <label><input type="checkbox" id="batch-src-pixabay" checked> Pixabay</label>
              <label><input type="checkbox" id="batch-src-youtube" checked> YouTube CC</label>
            </div>
          </div>
        </div>
      </div>

      <!-- 4. เลือกเสียงพากย์ (สุ่มเสียงที่เลือกให้แต่ละคลิป) -->
      <div class="batch-section-card">
        <div class="batch-section-header">
          <div>
            <span class="section-kicker">04 — รายการเสียงพากย์</span>
            <h3 class="batch-section-title">เลือกเสียงพากย์ (ระบบสุ่มเสียงที่เลือกให้แต่ละคลิป)</h3>
          </div>
        </div>
        <div id="batch-voice-choices" class="batch-voice-grid">
          <!-- Populated by JS -->
        </div>
      </div>

      <!-- 5. โฟลเดอร์ปลายทาง & ปุ่มสร้าง -->
      <div class="batch-section-card">
        <div class="batch-destination-row">
          <button type="button" class="outline-button btn-sm" id="btn-batch-choose-folder">เลือกโฟลเดอร์ปลายทาง</button>
          <span id="batch-folder-label" class="batch-folder-label">ยังไม่ได้เลือกโฟลเดอร์ · จะใช้การดาวน์โหลดของเบราว์เซอร์</span>
        </div>
        <button type="button" class="primary-button btn-batch-create-all" id="btn-start-batch-creation">
          สร้างและ Export MP4 ที่เลือก
        </button>
      </div>
    </div>

    <!-- RIGHT COLUMN: BATCH DASHBOARD -->
    <div class="batch-right-panel">
      <div id="batch-video-dashboard" class="batch-dashboard-sticky-card">
        <div class="batch-dashboard-header">
          <div>
            <h3 class="batch-dashboard-title">สถานะการสร้างวิดีโอชุด</h3>
            <p class="batch-dashboard-subtitle">ติดตามขั้นตอนของแต่ละคลิปแบบเรียลไทม์</p>
          </div>
          <span id="batch-dashboard-summary" class="batch-summary-badge">รอเริ่มงาน</span>
        </div>

        <div id="batch-dashboard-rows" class="batch-dashboard-scroll-rows">
          <div class="batch-dashboard-empty">เลือกคลิปแล้วกดสร้าง ระบบจะแสดงสถานะที่นี่</div>
        </div>

        <button type="button" class="primary-button btn-batch-download-all hidden" id="btn-batch-download-all">
          ⬇️ ดาวน์โหลดคลิปที่สร้างทั้งหมด
        </button>
      </div>
    </div>
  </div>
</section>
"""

view_target = '<section class="view hidden" id="view-settings">'
print('view_target exists:', view_target in text)

if nav_target in text and view_target in text:
    text = text.replace(nav_target, nav_replacement, 1)
    text = text.replace(view_target, batch_view_html + '\n' + view_target, 1)
    with open('web/index.html', 'w', encoding='utf-8') as f:
        f.write(text)
    print('Successfully updated web/index.html with batch nav and view!')
else:
    print('Error: Targets not found in web/index.html')
