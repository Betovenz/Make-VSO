const fs = require('fs');

let html = fs.readFileSync('web/index.html', 'utf8');

const oldCardRegex = /<!-- CARD 1: VIDEO UPLOAD & LIVE CANVAS STUDIO -->[\s\S]*?<!-- CARD 2: CONFIGURATION -->/;

const newCard1 = `<!-- CARD 1: VIDEO UPLOAD & LIVE CANVAS STUDIO -->
      <div class="batch-section-card" id="dropclip-card-video">
        <div class="batch-section-header">
          <div>
            <span class="section-kicker">01 — สตูดิโอพรีวิวสด & คลังคลิปฟุตเทจ</span>
            <h3 class="batch-section-title">พรีวิวผลลัพธ์จริง (Live Canvas Studio)</h3>
          </div>
          <div style="display:flex; gap:8px; align-items:center;">
            <button type="button" class="primary-button btn-sm" id="btn-dropclip-upload-main" style="padding:5px 12px; font-size:12px; display:inline-flex; align-items:center; gap:5px; box-shadow: 0 2px 8px rgba(37,99,235,0.25);">
              📁 + เพิ่มคลิป (เลือกหลายไฟล์ได้)
            </button>
            <button type="button" class="outline-button btn-sm" id="btn-dropclip-demo" style="color:#2563eb; border-color:#93c5fd; background:#eff6ff;">
              🎬 คลิป Demo
            </button>
            <button type="button" class="outline-button btn-sm hidden" id="btn-dropclip-clear-video" style="display:none;">
              เปลี่ยนคลิป
            </button>
          </div>
        </div>

        <input type="file" id="dropclip-file-input" accept="video/mp4,video/webm,video/quicktime,video/*" multiple style="display:none">

        <!-- ASPECT RATIO COMPACT PILLS (LIKE SAMPLE IMAGE 1) -->
        <div class="dropclip-aspect-bar" id="dropclip-aspect-bar">
          <div class="dropclip-aspect-row">
            <span class="dropclip-aspect-label">สัดส่วน:</span>
            <div class="dropclip-aspect-pills" id="dropclip-aspect-pills">
              <button type="button" class="dropclip-aspect-pill active" data-aspect="9:16" data-width="1080" data-height="1920">9:16 แนวตั้ง</button>
              <button type="button" class="dropclip-aspect-pill" data-aspect="16:9" data-width="1920" data-height="1080">16:9 แนวนอน</button>
              <button type="button" class="dropclip-aspect-pill" data-aspect="1:1" data-width="1080" data-height="1080">1:1 สี่เหลี่ยม</button>
              <button type="button" class="dropclip-aspect-pill" data-aspect="4:5" data-width="1080" data-height="1350">4:5 ฟีด</button>
            </div>
            <span id="dropclip-aspect-size-text" class="dropclip-aspect-size">ขนาด: 1080 × 1920 px</span>
          </div>
        </div>

        <div class="dropclip-preview-wrap" id="dropclip-preview-wrap">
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

        <!-- FOOTAGE TRAY (UNDER PREVIEW: COMPACT HORIZONTAL SCROLL STRIP) -->
        <div class="dropclip-footage-tray" id="dropclip-footage-tray">
          <div class="dropclip-footage-tray-header">
            <div class="dropclip-footage-title-wrap">
              <span class="dropclip-footage-title">🎬 คลังคลิปฟุตเทจ (FOOTAGE TRAY)</span>
              <span id="dropclip-footage-count-badge" class="badge-tag tag-emerald">0 คลิป · พร้อมใช้งาน</span>
            </div>
            <div class="dropclip-footage-actions">
              <button type="button" class="btn-xs-pill outline" id="btn-dropclip-tray-browse">
                📁 + เพิ่มวิดีโอ (เลือกหลายไฟล์ได้)
              </button>
              <button type="button" class="btn-xs-pill outline" id="btn-dropclip-tray-demo" style="color:#2563eb; background:#eff6ff;">
                🎬 เติมคลิป Demo
              </button>
              <button type="button" class="btn-xs-pill danger hidden" id="btn-dropclip-clear-all-clips" style="display:none;">
                ล้างทั้งหมด
              </button>
            </div>
          </div>

          <!-- Single-Row Horizontal Scroll Strip -->
          <div class="dropclip-footage-strip" id="dropclip-footage-strip">
            <button type="button" class="dropclip-add-tile" id="btn-dropclip-strip-add" title="คลิกเพื่อเลือกไฟล์วิดีโอเพิ่ม (เลือกหลายไฟล์พร้อมกันได้)">
              <span class="add-icon">+</span>
              <span class="add-text">เพิ่มคลิป</span>
            </button>
            <div class="dropclip-strip-items" id="dropclip-strip-items">
              <!-- Dynamically populated video thumbnail items -->
            </div>
          </div>

          <div class="dropclip-footage-hint">
            <span>💡 <b>คลิกที่คลิป:</b> เพื่อสลับดูพรีวิวบนจอ | <b>ติ๊กถูก (✓):</b> เลือกคลิปที่จะส่งไปทำวิดีโอ | <b>วนซ้ำอัตโนมัติ:</b> หากคลิปสั้นกว่าเวลาที่กำหนด ระบบจะ Loop วิดีโอพร้อมใส่ Transition สุ่มให้อัตโนมัติ</span>
          </div>
        </div>
      </div>

      <!-- CARD 2: CONFIGURATION -->`;

if (!oldCardRegex.test(html)) {
  console.error('Could not match CARD 1 in web/index.html!');
  process.exit(1);
}

html = html.replace(oldCardRegex, newCard1);
fs.writeFileSync('web/index.html', html, 'utf8');
console.log('Successfully updated CARD 1 in web/index.html!');
