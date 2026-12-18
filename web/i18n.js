(() => {
  const STORAGE_KEY = 'makevso_ui_lang';

  // Exact Thai -> English map derived from Make VSO's actual UI controls and handlers.
  const DICT = {
    'เมนูหลัก': 'Main Menu',
    '1. สร้างคอนเทนต์สคริป': '1. Script Studio',
    '2. สคริปที่บันทึกไว้': '2. Saved Scripts',
    '3. ตัดต่อแบบเดี่ยว': '3. Single Video Editor',
    '4. สร้างทีละหลายคลิป': '4. Batch Video Factory',
    '5. โยนคลิป': '5. Drop Clip & Remix',
    '6. แอนิเมชันเวกเตอร์': '6. Vector Animation',
    'เริ่มจากหัวข้อที่คุณมี': 'Start from any topic',
    'ให้ AI ช่วยเรียบเรียงเป็นสคริปที่พร้อมนำไปใช้ต่อ': 'Let AI craft ready-to-use video scripts',
    'พื้นที่ทำงานส่วนตัว': 'Local Workspace',
    'บันทึกอัตโนมัติในเครื่อง': 'Auto-saved locally',
    'สร้างคอนเทนต์สคริป': 'Content Script Studio',
    'เปลี่ยนหัวข้อให้เป็น': 'Turn any topic into',
    'เรื่องเล่าของคุณ': 'your story',
    'ใส่หัวข้อ เลือกแนวทาง แล้วให้ Google AI ช่วยร่างสคริป': 'Enter a topic, pick a style, and let Google AI draft your script',
    '＋ เริ่มสคริปใหม่': '+ New Script',
    '01 — ตั้งต้นจากไอเดีย': '01 — Start With an Idea',
    'อยากเล่าเรื่องอะไร?': 'What story do you want to tell?',
    'เขียนหัวข้อหรือแนวคิดสั้น ๆ แล้วกำหนดทิศทางของเรื่อง': 'Write a brief topic or concept and set the narrative direction',
    'หัวข้อที่ต้องการทำคอนเทนต์': 'Content Topic',
    'อารมณ์ของเรื่อง': 'Story Mood / Tone',
    'รูปแบบการเล่าเรื่อง': 'Storytelling Format',
    'ข้อมูลเพิ่มเติม / คำสั่งพิเศษที่ต้องการเสริม (ไม่บังคับ)': 'Extra Notes / Custom Instructions (Optional)',
    'สร้างบทด้วย Google Gemini': 'Powered by Google Gemini',
    'สร้างสคริป': 'Generate Script',
    '02 — สคริปของคุณ': '02 — Your Script',
    'เนื้อหาที่สร้าง': 'Generated Content',
    'ตรวจทานและแก้ไขสคริปได้ก่อนบันทึก': 'Review and edit your script before saving',
    'ยังไม่มีสคริป': 'No Script Yet',
    'ชื่อสคริป': 'Script Title',
    'Header พาดหัวคลิป (แสดงบนแถบการ์ดวิดีโอ สั้นกระชับ 2-5 คำ)': 'Video Hook Header (2–5 short words shown on video card)',
    'เนื้อหาสคริป': 'Script Body',
    'แฮชแท็กคำค้นหาภาพ (อังกฤษ 3-5 คำเดี่ยว · ไทย 2)': 'Media Search Hashtags (3–5 English keywords)',
    '0 คำ': '0 words',
    '0 ตัวอักษร': '0 chars',
    'บันทึกสคริปไว้เปิดแก้ไขภายหลังได้': 'Save scripts locally to edit or render later',
    'บันทึกสคริป': 'Save Script',
    'ค้นหารูปและวิดีโอประกอบ': 'Search Stock Photos & Videos',
    'ค้นหาสื่อ แล้วนำเข้าเก็บไว้ในโปรเจกต์ของคุณ': 'Find media assets and import them into your project',
    'รูปภาพ': 'Images',
    'วิดีโอ': 'Videos',
    'ค้นหา': 'Search',
    'ต้องตั้งค่า Pixabay API key ก่อนค้นหา': 'Configure your Pixabay API key in Settings before searching',
    'สคริปที่บันทึกไว้จะอยู่ในเมนู': 'Saved scripts are stored in',
    'บนเครื่องนี้': 'on this device',
    'สคริปทั้งหมด': 'All Your',
    'ของคุณ': 'Scripts',
    'สคริปที่บันทึกไว้': 'Saved Scripts',
    'ค้นหา เปิดกลับมาแก้ไข หรือจัดการสคริปที่บันทึกไว้': 'Search, reopen, edit, or manage your saved scripts',
    '＋ สร้างสคริปใหม่': '+ Create New Script',
    'เลือกทั้งหมด': 'Select All',
    'ล้างที่เลือก': 'Clear Selection',
    '0 สคริป': '0 scripts',
    'ยังไม่มีสคริปที่บันทึกไว้': 'No saved scripts yet',
    'สร้างสคริปแรกของคุณ แล้วบันทึกไว้ที่หน้านี้': 'Create your first script and save it here',
    'ไปสร้างสคริป →': 'Go to Script Studio →',
    'เลือกสไตล์เทมเพลต ลูกเล่นเปลี่ยนฉาก และดู Live Preview วิดีโอได้ทันที': 'Choose a template style, transitions, and preview your video live',
    'เลือกเนื้อหาจากคลัง': 'Select Content from Library',
    'เลือกเนื้อหาฉบับร่างเพื่อดึงมาแสดงบน Live Preview และพากย์เสียง AI ทันที': 'Pick a saved draft to load into the Live Preview and synthesize AI voice',
    'โหลดคลังเนื้อหา': 'Load Library',
    'ระบบเสียงพากย์สตูดิโอ & บทวิดีโอ (Studio AI Voice & Script)': 'Studio AI Voice & Script Engine',
    'ทดสอบเสียง': 'Test Voice',
    'เสียงพากย์ AI (VOICE)': 'AI Voice',
    'สไตล์น้ำเสียง (VOICE TONE)': 'Voice Tone',
    'อารมณ์เสียง': 'Voice Emotion',
    'สปีดความเร็ว (VOICE SPEED)': 'Voice Speed',
    'ความเร็วพูด': 'Speech Speed',
    'โหมดการพากย์': 'Narration Mode',
    'ความยาวบทความ / เล่าเรื่อง': 'Target Script Length',
    'ใส่ตัวเลขเอง': 'Custom',
    '+ เพิ่ม': '+ Add',
    'สร้างเสียง & ซับไตเติล (AI 2 ชั้น)': 'Generate AI Voice & Subtitles',
    'สร้างเสียงและซับไตเติล AI': 'Generate AI Voice & Subtitles',
    'กำลังเตรียมงาน...': 'Preparing...',
    'จอ Preview จำลอง': 'Simulated Preview',
    'สัดส่วน:': 'Aspect Ratio:',
    '9:16 แนวตั้ง': '9:16 Portrait',
    '16:9 แนวนอน': '16:9 Landscape',
    '1:1 สี่เหลี่ยม': '1:1 Square',
    '4:5 ฟีด': '4:5 Feed',
    'กรุณาสร้างเสียงพากย์ก่อน': 'Please generate voiceover first',
    'กำลังเตรียมเรนเดอร์...': 'Preparing render...',
    'ยกเลิก': 'Cancel',
    'มัดรวมฟุตขายหลายเวอร์ชัน': 'Batch Product Video Variants',
    '01 — เนื้อหาต้นฉบับ': '01 — Source Content',
    '02 — สัดส่วนภาพ': '02 — Aspect Ratio',
    '03 — ปรับแต่งเสียง & สคริปต์ & มีเดีย': '03 — Voice, Script & Media',
    '04 — รายการเสียงพากย์': '04 — Voiceover Selection',
    'สไตล์น้ำเสียง': 'Voice Tone',
    'สปีดความเร็ว (Voice Speed)': 'Voice Speed',
    'โหมดการพากย์ (Narration)': 'Narration Mode',
    'ความยาวบทพูด': 'Script Length',
    'ฟอนต์ตัวหนังสือ': 'Font Family',
    'จำนวนภาพ': 'Image Count',
    'ความชัดตอน Export': 'Export Resolution',
    'ลูกเล่นเปลี่ยนภาพ/คลิป (MEDIA TRANSITION)': 'Media Transition',
    '📁 เลือกไฟล์ฟุตสินค้า (วิดีโอ/รูป หลายไฟล์)': 'Select Product Media (Videos/Images)',
    'ล้างไฟล์': 'Clear Files',
    'เลือกโฟลเดอร์ปลายทาง': 'Choose Output Folder',
    'สร้างและ Export MP4 ที่เลือก': 'Generate & Export Selected MP4s',
    'สถานะการสร้างวิดีโอชุด': 'Batch Render Queue',
    'รอเริ่มงาน': 'Waiting to start',
    'ยกเลิกการสร้าง': 'Cancel Batch',
    '⬇️ ดาวน์โหลดคลิปที่สร้างทั้งหมด': 'Download All Rendered Clips',
    'ตัดคลิป 6 รูปแบบอัตโนมัติ': 'Auto-Cut 6 Video Variants',
    'ตัดต่อแบบเดี่ยว': 'Single Video Editor',
    'สร้างทีละหลายคลิป': 'Batch Video Factory',
    'โยนคลิป': 'Drop Clip & Remix',
    'แอนิเมชันเวกเตอร์': 'Vector Animation',
    'เล่นวนซ้ำ': 'Loop',
    'แสดงฮุก': 'Show Hook',
    'วาดฉากหลังด้วย AI': 'Generate Background with AI',
    'ภาพปก (thumbnail)': 'Thumbnail',
  };

  const PLACEHOLDER_DICT = {
    'ตัวอย่าง: นิสัยเล็ก ๆ ที่ช่วยให้ฉันจัดการเงินได้ดีขึ้น': 'Example: Small daily habits that helped me manage money better',
    'พิมพ์ข้อความที่ต้องการเสริม เช่น กำหนดกลุ่มเป้าหมาย, ประเด็นที่อยากเน้นเป็นพิเศษ, ข้อมูลอ้างอิง, ข้อควรระวัง หรือคำเฉพาะ...': 'Optional notes: target audience, key points, references, or style constraints...',
    'ชื่อเรื่องจะแสดงตรงนี้': 'Script title will appear here',
    'เช่น ความลับห้วงอวกาศ, ปริศนาดาวเงียบ, เปิดโลกอวกาศ': 'e.g. Secrets of Deep Space, Silent Planet Mystery',
    'เมื่อสร้างสคริปแล้ว เนื้อหาจะแสดงตรงนี้ คุณสามารถแก้ไขได้ตามต้องการ…': 'Generated script content will appear here for editing…',
    'ค้นหา เช่น morning coffee, city night': 'Search e.g. morning coffee, city night',
    'ค้นหาจากชื่อหรือเนื้อหา': 'Search by title or content',
  };

  const origText = new WeakMap();
  const origPlaceholder = new WeakMap();
  let lang = localStorage.getItem(STORAGE_KEY) === 'th' ? 'th' : 'en';
  let applying = false;

  function translateTextNodes(root) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      const parentTag = node.parentElement?.tagName;
      if (parentTag === 'SCRIPT' || parentTag === 'STYLE') continue;
      if (!origText.has(node)) {
        origText.set(node, node.nodeValue);
      }
      const raw = origText.get(node);
      const trimmed = raw.trim();
      if (!trimmed) continue;

      if (lang === 'en') {
        if (DICT[trimmed]) {
          node.nodeValue = raw.replace(trimmed, DICT[trimmed]);
        }
      } else {
        node.nodeValue = raw;
      }
    }

    root.querySelectorAll('input[placeholder], textarea[placeholder]').forEach((el) => {
      if (!origPlaceholder.has(el)) {
        origPlaceholder.set(el, el.getAttribute('placeholder') || '');
      }
      const rawPh = origPlaceholder.get(el);
      if (lang === 'en' && PLACEHOLDER_DICT[rawPh]) {
        el.setAttribute('placeholder', PLACEHOLDER_DICT[rawPh]);
      } else if (lang === 'th') {
        el.setAttribute('placeholder', rawPh);
      }
    });
  }

  function applyLang(nextLang) {
    lang = nextLang === 'th' ? 'th' : 'en';
    localStorage.setItem(STORAGE_KEY, lang);
    document.documentElement.lang = lang;
    applying = true;
    try {
      translateTextNodes(document.body);
      const thBtn = document.getElementById('makevso-lang-th');
      const enBtn = document.getElementById('makevso-lang-en');
      if (thBtn && enBtn) {
        thBtn.style.background = lang === 'th' ? '#3b82f6' : 'transparent';
        thBtn.style.color = lang === 'th' ? '#ffffff' : '#64748b';
        enBtn.style.background = lang === 'en' ? '#3b82f6' : 'transparent';
        enBtn.style.color = lang === 'en' ? '#ffffff' : '#64748b';
      }
    } finally {
      applying = false;
    }
  }

  function mountToggle() {
    const actions = document.querySelector('.top-actions');
    if (!actions || document.getElementById('makevso-lang-toggle')) return;
    const wrap = document.createElement('div');
    wrap.id = 'makevso-lang-toggle';
    wrap.style.cssText = 'display:inline-flex;align-items:center;background:#f1f5f9;border:1px solid #cbd5e1;border-radius:8px;padding:2px;gap:2px;';
    wrap.innerHTML =
      '<button type="button" id="makevso-lang-th" style="border:none;padding:4px 9px;border-radius:6px;font-size:11px;font-weight:700;cursor:pointer;">TH</button>' +
      '<button type="button" id="makevso-lang-en" style="border:none;padding:4px 9px;border-radius:6px;font-size:11px;font-weight:700;cursor:pointer;">ENG</button>';
    actions.prepend(wrap);
    document.getElementById('makevso-lang-th').addEventListener('click', () => applyLang('th'));
    document.getElementById('makevso-lang-en').addEventListener('click', () => applyLang('en'));
  }

  document.addEventListener('DOMContentLoaded', () => {
    mountToggle();
    applyLang(lang);
    const pageName = document.getElementById('page-name');
    if (pageName) {
      new MutationObserver(() => {
        if (!applying && lang === 'en') {
          origText.delete(pageName.firstChild);
          applyLang('en');
        }
      }).observe(pageName, { childList: true, characterData: true, subtree: true });
    }
  });
})();
