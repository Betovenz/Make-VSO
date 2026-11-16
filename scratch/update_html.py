import os

html_path = r'web/index.html'
with open(html_path, 'r', encoding='utf-8') as f:
    content = f.read()

start_marker = '  <div class="dropclip-studio-layout">'
end_marker = '    </div>\n  </div>\n</section>'

start_pos = content.find(start_marker)
end_pos = content.find(end_marker, start_pos)
if start_pos == -1 or end_pos == -1:
    print(f"Error: markers not found! start_pos={start_pos}, end_pos={end_pos}")
    exit(1)

end_pos += len('    </div>\n  </div>')

replacement = '''  <!-- LAYOUT SWITCHER BAR -->
  <div class="dropclip-layout-switcher" id="dropclip-layout-switcher">
    <div class="dropclip-switcher-header">
      <div class="dropclip-switcher-badge">🎨 ปรับเลือกหน้าจอ (4 รูปแบบ)</div>
      <div class="dropclip-switcher-title">เลือกการจัดวาง Layout ที่คุณชอบที่สุด (คลิกสลับดูตัวอย่างได้ทันที):</div>
      <span class="dropclip-switcher-hint">ทุกฟังก์ชัน ปุ่ม และการตั้งค่าคงอยู่ครบ 100% ทุกรูปแบบ</span>
    </div>
    <div class="dropclip-switcher-grid">
      <button type="button" class="dropclip-layout-btn active" data-layout="1" id="dropclip-btn-layout-1">
        <div class="layout-btn-top">
          <span class="layout-badge">แบบที่ 1</span>
          <span class="layout-pill recommend">⭐ แนะนำ: สมดุลโปร</span>
        </div>
        <div class="layout-btn-title">Studio Center Stage</div>
        <div class="layout-btn-desc">3 คอลัมน์ จอสตูดิโออยู่ตรงกลางเด่นชัด ด้านซ้ายเป็นคอนฟิก ด้านขวาเป็นเทมเพลตและผลลัพธ์</div>
      </button>

      <button type="button" class="dropclip-layout-btn" data-layout="2" id="dropclip-btn-layout-2">
        <div class="layout-btn-top">
          <span class="layout-badge">แบบที่ 2</span>
          <span class="layout-pill">ลดความรก เป็นระบบ</span>
        </div>
        <div class="layout-btn-title">Step-by-Step Tabs</div>
        <div class="layout-btn-desc">ซ้ายจอสตูดิโอปักหมุดคงที่ ด้านขวาแบ่ง 3 แท็บขั้นตอนชัดเจน ไม่อึดอัดสายตา</div>
      </button>

      <button type="button" class="dropclip-layout-btn" data-layout="3" id="dropclip-btn-layout-3">
        <div class="layout-btn-top">
          <span class="layout-badge">แบบที่ 3</span>
          <span class="layout-pill">โชว์รูมสไตล์ 4 ช่อง</span>
        </div>
        <div class="layout-btn-title">Top Studio + Shelf</div>
        <div class="layout-btn-desc">ด้านบนจอสตูดิโอ & ตั้งค่า แถบกลางเป็นโชว์รูมเทมเพลต 4 ช่องกว้างสะใจ ด้านล่างผลลัพธ์</div>
      </button>

      <button type="button" class="dropclip-layout-btn" data-layout="4" id="dropclip-btn-layout-4">
        <div class="layout-btn-top">
          <span class="layout-badge">แบบที่ 4</span>
          <span class="layout-pill">สไตล์แอปตัดต่อ</span>
        </div>
        <div class="layout-btn-title">Compact Dock & Hero</div>
        <div class="layout-btn-desc">แผงควบคุมสลิม 370px อยู่ซ้ายมือ ด้านขวาเป็นเวทีจอสตูดิโอและกริดผลลัพธ์กว้างเต็มตา</div>
      </button>
    </div>
  </div>

  <div class="dropclip-workspace" id="dropclip-workspace" data-current-layout="1">
    <!-- LAYOUT MODE 1: 3-COLUMN CENTER STAGE -->
    <div id="dropclip-layout-mode-1" class="dropclip-layout-view dropclip-l1-grid">
      <div id="dropclip-l1-left" class="dropclip-col-slot dropclip-l1-col-left"></div>
      <div id="dropclip-l1-center" class="dropclip-col-slot dropclip-l1-col-center"></div>
      <div id="dropclip-l1-right" class="dropclip-col-slot dropclip-l1-col-right"></div>
    </div>

    <!-- LAYOUT MODE 2: STEP-BY-STEP TABS -->
    <div id="dropclip-layout-mode-2" class="dropclip-layout-view dropclip-l2-grid" style="display:none;">
      <div id="dropclip-l2-stage" class="dropclip-col-slot dropclip-l2-col-left"></div>
      <div class="dropclip-l2-col-right">
        <div class="dropclip-l2-tab-nav" id="dropclip-l2-tab-nav">
          <button type="button" class="dropclip-step-tab active" data-step-tab="1">
            <span class="step-num">ขั้นตอนที่ 1</span>
            <span class="step-label">🎨 สไตล์เทมเพลต (8 สไตล์)</span>
          </button>
          <button type="button" class="dropclip-step-tab" data-step-tab="2">
            <span class="step-num">ขั้นตอนที่ 2</span>
            <span class="step-label">⚙️ ตั้งค่า & คีย์เวิร์ด</span>
          </button>
          <button type="button" class="dropclip-step-tab" data-step-tab="3">
            <span class="step-num">ขั้นตอนที่ 3</span>
            <span class="step-label">🎙️ เสียงพากย์ & ผลลัพธ์</span>
          </button>
        </div>
        <div id="dropclip-l2-tab1" class="dropclip-tab-panel active"></div>
        <div id="dropclip-l2-tab2" class="dropclip-tab-panel" style="display:none;"></div>
        <div id="dropclip-l2-tab3" class="dropclip-tab-panel" style="display:none;"></div>
      </div>
    </div>

    <!-- LAYOUT MODE 3: TOP STUDIO + BOTTOM TEMPLATE SHELF -->
    <div id="dropclip-layout-mode-3" class="dropclip-layout-view dropclip-l3-flow" style="display:none;">
      <div class="dropclip-l3-top-row">
        <div id="dropclip-l3-top-left" class="dropclip-col-slot dropclip-l3-top-stage"></div>
        <div id="dropclip-l3-top-right" class="dropclip-col-slot dropclip-l3-top-controls"></div>
      </div>
      <div id="dropclip-l3-shelf" class="dropclip-col-slot dropclip-l3-shelf-wrap"></div>
      <div id="dropclip-l3-bottom" class="dropclip-col-slot dropclip-l3-dashboard-wrap"></div>
    </div>

    <!-- LAYOUT MODE 4: COMPACT DOCK & WIDE HERO -->
    <div id="dropclip-layout-mode-4" class="dropclip-layout-view dropclip-l4-grid" style="display:none;">
      <div id="dropclip-l4-dock" class="dropclip-col-slot dropclip-l4-dock-col"></div>
      <div id="dropclip-l4-stage" class="dropclip-col-slot dropclip-l4-stage-col"></div>
    </div>

    <!-- MASTER CARDS POOL (Slotted dynamically by JS into active layout slots) -->
    <div id="dropclip-cards-pool" class="hidden" style="display:none;">
      <!-- CARD 1: VIDEO UPLOAD & LIVE CANVAS STUDIO -->
      <div class="batch-section-card" id="dropclip-card-video">
        <div class="batch-section-header">
          <div>
            <span class="section-kicker">01 — อัปโหลดวิดีโอต้นฉบับ & พรีวิวสด</span>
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
            <div style="display:flex; gap:8px; flex-wrap:wrap; justify-content:center;">
              <button type="button" class="outline-button btn-sm" id="btn-dropclip-browse">📁 เลือกไฟล์วิดีโอจากเครื่อง</button>
              <button type="button" class="outline-button btn-sm" id="btn-dropclip-demo" style="color:#2563eb; border-color:#93c5fd; background:#eff6ff;">🎬 ทดลองด้วยคลิป Demo</button>
            </div>
          </div>

          <div class="dropclip-preview-wrap hidden" id="dropclip-preview-wrap">
            <!-- LIVE CANVAS STUDIO (MATCHING MENU 3 FULL-BLEED) -->
            <div class="live-canvas-panel dropclip-live-panel">
              <div class="live-canvas-top">
                <b><i></i> DROPCLIP LIVE CANVAS STUDIO</b>
                <span id="dropclip-live-meta">9:16 Vertical • 1080x1920 • 30fps</span>
              </div>
              <div class="live-canvas-stage-wrap dropclip-canvas-wrap">
                <div id="dropclip-preview-screen" class="live-canvas-screen dropclip-preview-screen">
                  <video id="dropclip-video-player" playsinline loop muted></video>
                  
                  <!-- Floating Header Overlay -->
                  <div class="dropclip-overlay-header" id="dropclip-preview-header" data-header-style="bold-gold-banner">
                    <div class="dropclip-header-badge" id="dropclip-header-badge">★ โปรแรงสุดคุ้ม ★</div>
                    <div class="dropclip-header-title" id="dropclip-header-title">สินค้าระดับพรีเมียมของแท้ 100%</div>
                  </div>

                  <!-- Floating 2-Line Subtitles Overlay -->
                  <div class="dropclip-overlay-subtitles" id="dropclip-preview-subtitles">
                    <div class="dropclip-sub-line line-1" id="dropclip-sub-line1">เริ่มต้นความอร่อยทันใจ สดใหม่ทุกวัน</div>
                    <div class="dropclip-sub-line line-2" id="dropclip-sub-line2">ร้อนไวใน 30 วิ ปลอดภัยได้มาตรฐานสากล</div>
                  </div>

                  <div class="live-canvas-watermark">✦ PREVIEW CANVAS • FULL BLEED</div>
                </div>
              </div>
              <div class="live-canvas-controls dropclip-canvas-controls">
                <div class="live-canvas-buttons">
                  <button id="dropclip-canvas-play" class="canvas-play" type="button">Pause</button>
                  <button id="dropclip-canvas-restart" type="button">Restart</button>
                  <input id="dropclip-canvas-scrub" type="range" min="0" max="30" value="0" step="0.1">
                  <span id="dropclip-canvas-time">0.0s / 30.0s</span>
                </div>
                <div class="live-canvas-progress"><i id="dropclip-canvas-progress-fill"></i></div>
                <small id="dropclip-canvas-caption">แสดงตัวอย่างผลลัพธ์จริงแบบเต็มจอ (Full-Bleed) หัวข้อ ซับไตเติล และเส้นเทมเพลตที่เลือก</small>
              </div>
            </div>

            <div class="dropclip-video-meta">
              <span id="dropclip-file-name" class="meta-badge font-bold">clip.mp4</span>
              <span id="dropclip-file-dur" class="meta-badge">ความยาว: 0s</span>
              <span id="dropclip-file-res" class="meta-badge">ความชัด: 1080x1920</span>
              <span id="dropclip-current-tpl-badge" class="meta-badge highlight">เทมเพลต: ป้ายทองขอบหนา 2 ชั้น</span>
            </div>
          </div>
        </div>
      </div>

      <!-- CARD 2: CONFIGURATION -->
      <div class="batch-section-card" id="dropclip-card-config">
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

      <!-- CARD 3: KEYWORDS / TALKING POINTS -->
      <div class="batch-section-card" id="dropclip-card-keywords">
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

      <!-- CARD 4: AI VOICES & STYLES -->
      <div class="batch-section-card" id="dropclip-card-voices">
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

      <!-- CARD 5: GENERATE BUTTON -->
      <div class="batch-section-card dropclip-card-generate-wrap" id="dropclip-card-generate">
        <button type="button" class="primary-button btn-dropclip-generate" id="btn-dropclip-generate">
          🚀 เริ่มวิเคราะห์และตัดคลิป AI (6 รูปแบบ)
        </button>
      </div>

      <!-- CARD 6: TEMPLATE SELECTOR -->
      <div class="batch-section-card dropclip-templates-card" id="dropclip-card-templates">
        <div class="batch-section-header" style="margin-bottom:8px;">
          <div>
            <span class="section-kicker">TEMPLATE STYLES (8 รูปแบบ)</span>
            <h3 class="batch-section-title" style="font-size:13.5px;">เลือก Template สไตล์ Header & ซับไตเติล</h3>
          </div>
          <div class="dropclip-tpl-actions">
            <label class="dropclip-checkbox-label" title="สุ่มเลือกจากทุกสไตล์อัตโนมัติ" style="font-size:11px; padding:3px 7px;">
              <input type="checkbox" id="dropclip-tpl-random-all" checked>
              <span>🎲 สุ่มจากทั้งหมด</span>
            </label>
            <button type="button" class="outline-button btn-xs" id="btn-dropclip-tpl-select-all" style="font-size:10px; padding:2px 6px;">เลือกทั้งหมด</button>
            <button type="button" class="outline-button btn-xs" id="btn-dropclip-tpl-clear-all" style="font-size:10px; padding:2px 6px;">ล้าง</button>
          </div>
        </div>

        <div id="dropclip-template-grid" class="dropclip-template-grid">
          <!-- Populated by JS -->
        </div>

        <div class="dropclip-tpl-footer" style="margin-top:6px; padding-top:6px;">
          <span id="dropclip-tpl-count-badge" class="badge-count" style="font-size:10px; padding:2px 6px;">เลือกแล้ว 8 / 8 สไตล์</span>
          <span class="text-xs text-slate-500" id="dropclip-tpl-hint-text" style="font-size:10px;">เลือกสไตล์ที่ต้องการใช้ หรือติ๊กสุ่มจากทั้งหมด</span>
        </div>
      </div>

      <!-- CARD 7: DASHBOARD & RESULTS -->
      <div class="batch-dashboard-sticky-card" id="dropclip-card-dashboard">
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
  </div>'''

new_content = content[:start_pos] + replacement + content[end_pos:]
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(new_content)

print("web/index.html updated successfully!")
