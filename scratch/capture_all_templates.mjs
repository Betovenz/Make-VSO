import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';

const artifactDir = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9';
const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-all-templates-' + Date.now();

const proc = spawn(chromeExe, [
  '--headless=new',
  '--remote-debugging-port=9274',
  '--user-data-dir=' + userDataDir,
  '--window-size=1440,1100',
  'http://127.0.0.1:8765'
]);

async function run() {
  try {
    await new Promise(r => setTimeout(r, 2200));
    const res = await fetch('http://127.0.0.1:9274/json');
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

    const templates = [
      { id: 'breaking-news-hud', name: 'news' },
      { id: 'creator-kinetic-pop', name: 'creator' },
      { id: 'polaroid-film-showcase', name: 'polaroid' },
      { id: 'podcast-audiogram', name: 'podcast' }
    ];

    for (const t of templates) {
      await send('Runtime.evaluate', {
        expression: `
          (() => {
            const st = window.state;
            st.template.refPreset = '${t.id}';
            st.template.useFrame = true;
            st.script.short_headline = 'ความลับจักรวาล\\nอวกาศ';
            st.script.scenes[0].line_top = 'เริ่มต้นการเดินทางสู่';
            st.script.scenes[0].line_bottom = 'ห้วงอวกาศอันกว้างใหญ่ไพศาล';
            st.media = [{ src: 'https://images.unsplash.com/photo-1451187580459-43490279c0fa', type: 'image' }];
            window.renderLiveCanvas(true);
            const screen = document.getElementById('live-canvas-screen');
            if (screen) screen.scrollIntoView({ behavior: 'instant', block: 'center' });
          })()
        `
      });
      await new Promise(r => setTimeout(r, 600));

      const shot = await send('Page.captureScreenshot', { format: 'png' });
      const outPath = path.join(artifactDir, `template_${t.name}_fixed.png`);
      fs.writeFileSync(outPath, Buffer.from(shot.result.data, 'base64'));
      console.log(`Saved ${t.id} screenshot to:`, outPath);
    }

    ws.close();
  } catch (err) {
    console.error('Error:', err);
  } finally {
    proc.kill();
  }
}

run();
