import { spawn } from 'child_process';
import fs from 'fs';

const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-verify-menu4-' + Date.now();
const proc = spawn(chromeExe, ['--headless=new', '--remote-debugging-port=9316', '--user-data-dir=' + userDataDir, 'http://127.0.0.1:8765']);

async function run() {
  await new Promise(r => setTimeout(r, 2200));
  const res = await fetch('http://127.0.0.1:9316/json');
  const targets = await res.json();
  const ws = new WebSocket(targets[0].webSocketDebuggerUrl);
  let id = 1;
  const send = (method, params = {}) => new Promise(r => {
    const cur = id++;
    const handler = (m) => {
      const d = JSON.parse(m.data);
      if (d.id === cur) { ws.removeEventListener('message', handler); r(d); }
    };
    ws.addEventListener('message', handler);
    ws.send(JSON.stringify({ id, method, params }));
  });

  await new Promise(r => ws.onopen = r);
  await send('Runtime.enable');
  await send('Page.enable');

  // Go to batch view
  await send('Runtime.evaluate', { expression: 'window.go("batch");' });
  await new Promise(r => setTimeout(r, 800));

  // Check heading text and media box
  const info = await send('Runtime.evaluate', {
    expression: `(() => {
      return {
        h1: document.querySelector('#view-batch h1')?.textContent,
        crumb: document.getElementById('page-name')?.textContent,
        hasCustomMediaBtn: !!document.getElementById('btn-batch-custom-media'),
        sidebarActive: document.querySelector('.sidebar .nav.active')?.textContent?.trim()
      };
    })()`,
    returnByValue: true
  });
  console.log('Menu 4 Info:', info.result.result.value);

  // Set window size and capture screenshot
  await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 950, deviceScaleFactor: 1, mobile: false });
  const ss = await send('Page.captureScreenshot', { format: 'png' });
  const outPath = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9\\menu4_batch_ad_factory_verified.png';
  fs.writeFileSync(outPath, Buffer.from(ss.result.data, 'base64'));
  console.log('Saved screenshot to:', outPath);

  ws.close();
  proc.kill();
}

run().catch(err => {
  console.error('Error:', err);
  proc.kill();
});
