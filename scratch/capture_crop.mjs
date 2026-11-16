import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';

const artifactDir = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9';
const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-crop-' + Date.now();

const proc = spawn(chromeExe, [
  '--headless=new',
  '--remote-debugging-port=9294',
  '--user-data-dir=' + userDataDir,
  '--window-size=1440,1100',
  'http://127.0.0.1:8765'
]);

async function run() {
  try {
    await new Promise(r => setTimeout(r, 2200));
    const res = await fetch('http://127.0.0.1:9294/json');
    const targets = await res.json();
    const pageTarget = targets.find(t => t.type === 'page');
    const ws = new WebSocket(pageTarget.webSocketDebuggerUrl);

    let idCounter = 1;
    const pending = new Map();
    ws.onmessage = (msg) => {
      const data = JSON.parse(msg.data);
      if (data.id && pending.has(data.id)) {
        pending.get(data.id)(data);
        pending.delete(data.id);
      }
    };
    const send = (method, params = {}) => new Promise((resolve) => {
      const id = idCounter++;
      pending.set(id, resolve);
      ws.send(JSON.stringify({ id, method, params }));
    });

    await new Promise(resolve => ws.onopen = resolve);

    await send('Runtime.evaluate', { expression: `window.go('templates');` });
    await new Promise(r => setTimeout(r, 1200));

    await send('Runtime.evaluate', {
      expression: `
        (() => {
          const st = window.state;
          st.template.refPreset = 'creator-kinetic-pop';
          st.template.useFrame = true;
          st.script = {
            short_headline: 'ปริศนาลับห้วงอวกาศ',
            scenes: [
              {
                line_top: 'ที่ซึ่งกฎเกณฑ์',
                line_bottom: 'บนโลกใช้การไม่ได้',
                full_narration: 'ที่ซึ่งกฎเกณฑ์บนโลกใช้การไม่ได้'
              }
            ]
          };
          st.media = [
            { src: 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23', type: 'image' }
          ];
          window.renderLiveCanvas(true);
        })()
      `
    });

    await new Promise(r => setTimeout(r, 200));

    // Get live-canvas-screen bounding box
    const box = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const el = document.getElementById('live-canvas-screen');
          const r = el.getBoundingClientRect();
          return { x: r.x, y: r.y, width: r.width, height: r.height };
        })()
      `,
      returnByValue: true
    });
    const clip = box.result.result.value;

    const snap = await send('Page.captureScreenshot', {
      format: 'png',
      clip: {
        x: clip.x,
        y: clip.y,
        width: clip.width,
        height: clip.height,
        scale: 1
      }
    });

    const outPath = path.join(artifactDir, 'live_canvas_transition_clean.png');
    fs.writeFileSync(outPath, Buffer.from(snap.result.data, 'base64'));
    console.log('Saved cropped live canvas screenshot to:', outPath);

    ws.close();
  } catch (err) {
    console.error(err);
  } finally {
    proc.kill();
  }
}

run();
