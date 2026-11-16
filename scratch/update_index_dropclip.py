with open('web/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Add Sidebar button for Menu 5
nav_target = '<button class="nav" data-view="batch"><span>❐</span> สร้างทีละหลายคลิป</button>'
nav_replacement = '<button class="nav" data-view="batch"><span>❐</span> 4. สร้างทีละหลายคลิป</button><button class="nav" data-view="dropclip"><span>⚡</span> 5. โยนคลิป</button>'

# Also let's number the other nav buttons if not already numbered
html = html.replace('<button class="nav active" data-view="create"><span>✳</span> สร้างคอนเทนต์สคริป</button>', '<button class="nav active" data-view="create"><span>✳</span> 1. สร้างคอนเทนต์สคริป</button>')
html = html.replace('<button class="nav" data-view="library"><span>▤</span> สคริปที่บันทึกไว้', '<button class="nav" data-view="library"><span>▤</span> 2. สคริปที่บันทึกไว้')
html = html.replace('<button class="nav" data-view="templates"><span>▣</span> ตัดต่อแบบเดี่ยว</button>', '<button class="nav" data-view="templates"><span>▣</span> 3. ตัดต่อแบบเดี่ยว</button>')

if nav_target in html:
    html = html.replace(nav_target, nav_replacement, 1)
    print('Added Menu 5 to sidebar!')
else:
    print('Warning: nav_target not found in html')

# 2. Add view-dropclip section right after view-batch
batch_end_marker = '⬇️ ดาวน์โหลดคลิปที่สร้างทั้งหมด\n        </button>\n      </div>\n    </div>\n  </div>\n</section>'

dropclip_section = '''
<section class="view hidden" id="view-dropclip">
  <div class="page-heading">
    <div>
      <div class="eyebrow"><span class="spark">✦</span> เมนูที่ 5 · DROP CLIP & AI REMIX FACTORY</div>
      <h1>5. โยนคลิป <em>(Drop Video & AI Auto-Remix)</em> <span class="text-xs font-semibold px-2 py-0.5 rounded bg-emerald-100 text-emerald-700 border border-emerald-300 ml-2">ตัดคลิป 6 รูปแบบอัตโนมัติ</span></h1>
      <p>อัปโหลดคลิปวิดีโอเพียงคลิปเดียว ระบุคีย์เวิร์ดและเวลา ระบบ AI จะวิเคราะห์บท คิด Header สั้นๆ พากย์เสียง และตัดคลิปออกมา 6 รูปแบบ ต่างกันทั้ง Header และเสียงพากย์อัตโนมัติ</p>
    </div>
  </div>

  <div class="dropclip-studio-layout">
    <!-- LEFT PANEL: SETUP & CONTROLS -->
    <div class="dropclip-left-panel">
      <!-- 01: DROP VIDEO ZONE -->
      <div class="batch-section-card">
        <div class="batch-section-header">
          <div>
            <span class="section-kicker">01 — อัปโหลดวิดีโอต้นฉบับ</span>
            <h3 class="batch-section-title">โยนคลิปวิดีโอ (Drop Video)</h3>
          </div>
          <button type="button" class="outline-button btn-sm hidden" id="btn-dropclip-clear-video" style="color:#ef4444; border-color:#fca5a5;">
            เปลี่ยนคลิป
          </button>
        </div>

        <div id="dropclip-dropzone" class="dropclip-dropzone">
          <input type="file" id="dropclip-file-input" accept="video/mp4,video/webm,video/quicktime,video/*" style="display:none">
          <div class="dropclip-zone-empty" id="dropclip-zone-empty">
            <div class="dropclip-icon">🎬</div>
            <div class="dropclip-text-main">ลากไฟล์วิดีโอมาวางที่นี่ หรือคลิกเพื่อเลือกไฟล์</div>
            <p class="dropclip-text-sub">รองรับ MP4, MOV, WebM (วิดีโอสินค้า, รีวิว, หรือฟุตที่ถ่ายไว้)</p>
            <button type="button" class="outline-button btn-sm" id="btn-dropclip-browse">📁 เลือกไฟล์วิดีโอจากเครื่อง</button>
          </div>

          <div class="dropclip-preview-wrap hidden" id="dropclip-preview-wrap">
            <video id="dropclip-video-player" playsinline muted controls></video>
            <div class="dropclip-video-meta">
              <span id="dropclip-file-name" class="meta-badge font-bold">clip.mp4</span>
              <span id="dropclip-file-dur" class="meta-badge">ความยาว: 0s</span>
              <span id="dropclip-file-res" class="meta-badge">ความชัด: 1080x1920</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 02: CONFIGURATION (Count, Duration, Resolution) -->
      <div class="batch-section-card">
        <div class="batch-section-header">
          <div>
            <span class="section-kicker">02 — ตั้งค่าจำนวนคลิป & ความยาว & สัดส่วน</span>
            <h3 class="batch-section-title">กำหนดรูปแบบผลลัพธ์</h3>
          </div>
        </div>

        <div class="batch-controls-grid">
          <label class="batch-field">
            <span>จำนวนคลิปที่อยากได้</span>
            <select id="dropclip-count" class="batch-select">
              <option value="6" selected>6 รูปแบบ (แนะนำ ครบทุกมุมมอง)</option>
              <option value="3">3 รูปแบบ (เวอร์ชัน 1 - 3)</option>
              <option value="4">4 รูปแบบ</option>
              <option value="5">5 รูปแบบ</option>
              <option value="8">8 รูปแบบ</option>
            </select>
          </label>

          <label class="batch-field">
            <span>ระยะเวลาของแต่ละคลิป</span>
            <div class="batch-duration-row">
              <input type="number" id="dropclip-duration-val" class="batch-input" min="5" max="300" value="20" placeholder="ระบุเวลา">
              <select id="dropclip-duration-unit" class="batch-select batch-unit-select">
                <option value="1" selected>วินาที</option>
                <option value="60">นาที</option>
              </select>
            </div>
          </label>
        </div>

        <!-- RESOLUTION SELECTION -->
        <div style="margin-top:14px;">
          <span class="section-kicker" style="margin-bottom:6px; display:block;">สัดส่วนวิดีโอ (Aspect Ratio)</span>
          <div id="dropclip-resolution-grid" class="batch-res-grid">
            <div class="batch-res-card dropclip-res-card selected" data-aspect="9:16" data-width="1080" data-height="1920">
              <div class="res-card-top">
                <b>9:16 Vertical (TikTok / Reels)</b>
                <span class="res-badge">Selected</span>
              </div>
              <small>1080 × 1920 px (Full HD Vertical)</small>
            </div>
            <div class="batch-res-card dropclip-res-card" data-aspect="16:9" data-width="1920" data-height="1080">
              <div class="res-card-top">
                <b>16:9 Widescreen (YouTube / FB)</b>
                <span class="res-badge">Select</span>
              </div>
              <small>1920 × 1080 px (Full HD Landscape)</small>
            </div>
            <div class="batch-res-card dropclip-res-card" data-aspect="1:1" data-width="1080" data-height="1080">
              <div class="res-card-top">
                <b>1:1 Square (Facebook / IG)</b>
                <span class="res-badge">Select</span>
              </div>
              <small>1080 × 1080 px (Square Feed)</small>
            </div>
            <div class="batch-res-card dropclip-res-card" data-aspect="4:5" data-width="1080" data-height="1350">
              <div class="res-card-top">
                <b>4:5 Portrait (FB Mobile Feed)</b>
                <span class="res-badge">Select</span>
              </div>
              <small>1080 × 1350 px (Mobile Portrait)</small>
            </div>
          </div>
        </div>
      </div>

      <!-- 03: KEYWORDS / TALKING POINTS -->
      <div class="batch-section-card">
        <div class="batch-section-header">
          <div>
            <span class="section-kicker">03 — ข้อมูลสินค้า / บทพูด</span>
            <h3 class="batch-section-title">คีย์เวิร์ดที่ต้องการให้ AI พูด</h3>
          </div>
        </div>

        <div class="dropclip-keywords-wrap">
          <textarea id="dropclip-keywords" class="topic-input" rows="3" placeholder="ระบุชื่อสินค้า, จุดขาย, โปรโมชั่น หรือสิ่งที่ต้องการให้ AI พูด เช่น: ไมโครเวฟ Toshiba ร้อนไวใน 30 วิ ลด 50% วันนี้ รับประกัน 2 ปี ส่งฟรีทั่วประเทศ"></textarea>
          <div class="dropclip-pills-row">
            <span class="text-xs text-slate-500 font-semibold">ตัวช่วยด่วน:</span>
            <button type="button" class="dropclip-pill-btn" data-tag="ลด 50% วันนี้เท่านั้น">🔥 ลด 50% วันนี้</button>
            <button type="button" class="dropclip-pill-btn" data-tag="ร้อนไวทันใจใน 30 วิ">⚡ ร้อนไวทันใจ</button>
            <button type="button" class="dropclip-pill-btn" data-tag="ของแท้ 100% รับประกันศูนย์ 2 ปี">🛡️ รับประกัน 2 ปี</button>
            <button type="button" class="dropclip-pill-btn" data-tag="มีเก็บเงินปลายทาง ส่งฟรีทั่วไทย">📦 ส่งฟรีทั่วไทย</button>
          </div>
        </div>
      </div>

      <!-- 04: AI VOICES & STYLES -->
      <div class="batch-section-card">
        <div class="batch-section-header">
          <div>
            <span class="section-kicker">04 — เสียงพากย์ & สไตล์ตัวหนังสือ</span>
            <h3 class="batch-section-title">เลือกกลุ่มเสียงพากย์ AI และฟอนต์</h3>
          </div>
        </div>

        <div class="batch-controls-grid">
          <label class="batch-field">
            <span>สไตล์น้ำเสียง</span>
            <select id="dropclip-voice-tone" class="batch-select">
              <option value="fast_crisp" selected>พูดเร็ว กระชับ มีพลัง (TikTok / Reels)</option>
              <option value="storyteller">เล่าเรื่อง ชวนติดตาม น่าสนใจ</option>
              <option value="articulate">ผู้เชี่ยวชาญ น่าเชื่อถือ เป็นทางการ</option>
              <option value="friendly">สดใส เป็นกันเอง ป้ายยา</option>
            </select>
          </label>

          <label class="batch-field">
            <span>ความเร็วเสียง (Voice Speed)</span>
            <select id="dropclip-voice-speed" class="batch-select">
              <option value="1.0x">1.0x ปกติ</option>
              <option value="1.15x" selected>1.15x กระชับ</option>
              <option value="1.25x">1.25x เร็ว</option>
            </select>
          </label>

          <label class="batch-field batch-col-span-2">
            <span>ฟอนต์ตัวหนังสือ Header & Subtitles</span>
            <select id="dropclip-font" class="batch-select">
              <option value="Kanit" selected>Kanit (ยอดนิยม ชัดเจน อ่านง่าย)</option>
              <option value="Prompt">Prompt</option>
              <option value="Sarabun">Sarabun</option>
              <option value="Mitr">Mitr</option>
              <option value="Chakra Petch">Chakra Petch</option>
              <option value="Pridi">Pridi</option>
            </select>
          </label>
        </div>

        <div style="margin-top:12px;">
          <span class="section-kicker" style="margin-bottom:6px; display:block;">เสียง AI ที่จะสลับใช้ในแต่ละรูปแบบ</span>
          <div id="dropclip-voice-choices" class="batch-voice-grid">
            <!-- Rendered by JS -->
          </div>
        </div>
      </div>

      <!-- 05: GENERATE BUTTON -->
      <div class="batch-section-card">
        <button type="button" class="primary-button btn-dropclip-generate" id="btn-dropclip-generate">
          🚀 เริ่มวิเคราะห์และตัดคลิป AI (6 รูปแบบ)
        </button>
      </div>
    </div>

    <!-- RIGHT PANEL: DASHBOARD & RESULTS -->
    <div class="dropclip-right-panel">
      <div class="batch-dashboard-sticky-card">
        <div class="batch-dashboard-header">
          <div>
            <h3 class="batch-dashboard-title">สถานะและผลลัพธ์คลิป AI</h3>
            <p class="batch-dashboard-subtitle">ตัดคลิป 6 รูปแบบ ต่างกันทั้ง Header และเสียงพากย์</p>
          </div>
          <span id="dropclip-dashboard-status" class="batch-summary-badge">รอโยนคลิป</span>
        </div>

        <!-- PROGRESS SECTION -->
        <div id="dropclip-progress-box" class="dropclip-progress-box hidden">
          <div class="dropclip-progress-bar-wrap">
            <div id="dropclip-progress-bar-fill" class="dropclip-progress-bar-fill" style="width:0%;"></div>
          </div>
          <div id="dropclip-progress-text" class="dropclip-progress-text">กำลังประมวลผล...</div>
          <div class="dropclip-stage-chips">
            <span class="stage-chip" data-step="1">1. วิเคราะห์บท & Header</span>
            <span class="stage-chip" data-step="2">2. เสียงพากย์ AI</span>
            <span class="stage-chip" data-step="3">3. ซับไตเติล 2 ชั้น</span>
            <span class="stage-chip" data-step="4">4. ตัดท่อนวิดีโอ</span>
            <span class="stage-chip" data-step="5">5. เรนเดอร์ MP4</span>
          </div>
        </div>

        <!-- EMPTY STATE -->
        <div id="dropclip-results-empty" class="dropclip-empty-card">
          <div class="dropclip-empty-icon">✨</div>
          <b>ยังไม่มีผลลัพธ์คลิป</b>
          <p>โยนคลิปวิดีโอทางซ้าย ใส่คีย์เวิร์ด แล้วกดปุ่ม “เริ่มวิเคราะห์และตัดคลิป AI” ระบบจะตัดคลิป 6 รูปแบบมาแสดงตรงนี้</p>
        </div>

        <!-- RESULTS GRID (6 VERSIONS) -->
        <div id="dropclip-results-grid" class="dropclip-results-grid hidden">
          <!-- 6 video cards rendered here -->
        </div>

        <!-- BULK DOWNLOAD BUTTON -->
        <button type="button" class="primary-button btn-batch-download-all hidden" id="btn-dropclip-download-all">
          ⬇️ ดาวน์โหลดคลิปทั้งหมด (6 รูปแบบ)
        </button>
      </div>
    </div>
  </div>
</section>
'''

if batch_end_marker in html:
    html = html.replace(batch_end_marker, batch_end_marker + dropclip_section, 1)
    print('Added view-dropclip section right after view-batch!')
else:
    print('Warning: batch_end_marker not found exactly')

with open('web/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('Successfully saved web/index.html!')
