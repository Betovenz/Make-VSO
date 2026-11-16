const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = path.join(__dirname, 'chrome_test_profile');

const chromeProc = spawn(chromePath, [
  '--headless=new',
  '--remote-debugging-port=9222',
  `--user-data-dir=${userDataDir}`,
  '--disable-gpu',
  '--no-sandbox',
  'http://127.0.0.1:8765/'
]);

chromeProc.on('error', (err) => {
  console.error('Failed to spawn chrome:', err);
  process.exit(1);
});

async function waitPort() {
  for (let i = 0; i < 30; i++) {
    try {
      const res = await new Promise((resolve, reject) => {
        http.get('http://127.0.0.1:9222/json', (r) => {
          let body = '';
          r.on('data', c => body += c);
          r.on('end', () => resolve(JSON.parse(body)));
        }).on('error', reject);
      });
      if (res && res.length) return res;
    } catch (_) {}
    await new Promise(r => setTimeout(r, 300));
  }
  throw new Error('Chrome debugging port timed out');
}

(async () => {
  try {
    const tabs = await waitPort();
    const pageTab = tabs.find(t => t.type === 'page');
    console.log('Found page tab:', pageTab.id, pageTab.title, pageTab.url);

    const wsUrl = pageTab.webSocketDebuggerUrl;
    const ws = new WebSocket(wsUrl);

    await new Promise((res, rej) => {
      ws.onopen = res;
      ws.onerror = rej;
    });

    let msgId = 1;
    function sendCdp(method, params = {}) {
      return new Promise((resolve, reject) => {
        const id = msgId++;
        const handler = (evt) => {
          const msg = JSON.parse(evt.data);
          if (msg.id === id) {
            ws.removeEventListener('message', handler);
            if (msg.error) reject(new Error(msg.error.message));
            else resolve(msg.result);
          }
        };
        ws.addEventListener('message', handler);
        ws.send(JSON.stringify({ id, method, params }));
      });
    }

    await sendCdp('Runtime.enable');
    await sendCdp('Page.enable');

    // Wait 2 seconds for app to initialize
    await new Promise(r => setTimeout(r, 2000));

    // Test 1: Check Menu 3 duration and getMasterClipDuration
    console.log('--- Testing getMasterClipDuration in Menu 3 ---');
    const durTest = await sendCdp('Runtime.evaluate', {
      expression: `(() => {
        // switch to menu 3
        const navItem = document.querySelector('[data-menu="single"]');
        if (navItem) navItem.click();

        const sel = document.getElementById('vdo-story-duration');
        if (!sel) return { error: 'No vdo-story-duration found' };

        // Test default
        const durDefault = getMasterClipDuration();

        // Change to 180 (3 minutes)
        sel.value = '180';
        sel.dispatchEvent(new Event('change'));
        const dur180 = getMasterClipDuration();

        // Change to 60 (1 minute)
        sel.value = '60';
        sel.dispatchEvent(new Event('change'));
        const dur60 = getMasterClipDuration();

        return { durDefault, dur180, dur60, storyDurationState: state.template?.storyDuration };
      })()`,
      returnByValue: true
    });
    console.log('Duration test result:', durTest.result.value);

    // Test 2: Draw a frame to offscreen canvas and export PNG
    console.log('--- Testing drawFrameToCanvas layout fidelity ---');
    const drawTest = await sendCdp('Runtime.evaluate', {
      expression: `(() => {
        const offCanvas = document.createElement('canvas');
        offCanvas.width = 1080;
        offCanvas.height = 1920;
        const ctx = offCanvas.getContext('2d');

        const style = refTemplateStyles.find(x => x.id === state.template.refPreset) || refTemplateStyles[0];

        // Create a test image to draw inside the card frame
        const testImg = document.createElement('canvas');
        testImg.width = 800;
        testImg.height = 600;
        const tctx = testImg.getContext('2d');
        const igrad = tctx.createLinearGradient(0, 0, 800, 600);
        igrad.addColorStop(0, '#f97316');
        igrad.addColorStop(1, '#ec4899');
        tctx.fillStyle = igrad;
        tctx.fillRect(0, 0, 800, 600);
        tctx.fillStyle = '#ffffff';
        tctx.font = 'bold 48px sans-serif';
        tctx.textAlign = 'center';
        tctx.fillText('PRODUCT DEMO VIDEO / IMAGE', 400, 300);

        // Draw with card frame
        drawFrameToCanvas(ctx, {
          width: 1080,
          height: 1920,
          curTime: 2.5,
          totalDuration: 180,
          pacing: 4.5,
          sceneIdx: 0,
          sceneCount: 4,
          style: style,
          font: 'Kanit',
          activeCaption: '🔥 โปรแรงสุดคุ้ม สินค้าระดับพรีเมียมของแท้ 100%',
          activeSubtitle: 'เริ่มต้นความอร่อยทันใจ สดใหม่ทุกวัน\\nร้อนไวใน 30 วิ ปลอดภัยได้มาตรฐานสากล',
          mediaEl: testImg,
          isChroma: false,
          useFrame: true
        });

        const cardPng = offCanvas.toDataURL('image/png');

        // Draw with frameless (full-bleed)
        drawFrameToCanvas(ctx, {
          width: 1080,
          height: 1920,
          curTime: 2.5,
          totalDuration: 180,
          pacing: 4.5,
          sceneIdx: 0,
          sceneCount: 4,
          style: style,
          font: 'Kanit',
          activeCaption: '🔥 โปรแรงสุดคุ้ม สินค้าระดับพรีเมียมของแท้ 100%',
          activeSubtitle: 'เริ่มต้นความอร่อยทันใจ สดใหม่ทุกวัน\\nร้อนไวใน 30 วิ ปลอดภัยได้มาตรฐานสากล',
          mediaEl: testImg,
          isChroma: false,
          useFrame: false
        });

        const framelessPng = offCanvas.toDataURL('image/png');

        return { cardPng, framelessPng };
      })()`,
      returnByValue: true
    });

    const artifactDir = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9';
    if (drawTest.result.value.cardPng) {
      const b64 = drawTest.result.value.cardPng.split(',')[1];
      fs.writeFileSync(path.join(artifactDir, 'menu3_card_frame_export_sample.png'), Buffer.from(b64, 'base64'));
      console.log('Saved menu3_card_frame_export_sample.png');
    }
    if (drawTest.result.value.framelessPng) {
      const b64 = drawTest.result.value.framelessPng.split(',')[1];
      fs.writeFileSync(path.join(artifactDir, 'menu3_frameless_export_sample.png'), Buffer.from(b64, 'base64'));
      console.log('Saved menu3_frameless_export_sample.png');
    }

    // Take full page screenshot of Menu 3
    const ss = await sendCdp('Page.captureScreenshot');
    fs.writeFileSync(path.join(artifactDir, 'menu3_verified_page.png'), Buffer.from(ss.data, 'base64'));
    console.log('Saved menu3_verified_page.png');

    ws.close();
  } catch (err) {
    console.error('Test error:', err);
  } finally {
    try { chromeProc.kill(); } catch (_) {}
  }
})();
