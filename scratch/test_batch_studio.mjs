import { spawn } from 'child_process';

const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-test-' + Date.now();
const proc = spawn(chromeExe, ['--headless=new', '--remote-debugging-port=9315', '--user-data-dir=' + userDataDir, 'http://127.0.0.1:8765']);

async function run() {
  await new Promise(r => setTimeout(r, 2000));
  const res = await fetch('http://127.0.0.1:9315/json');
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
  await new Promise(r => setTimeout(r, 600));

  // Load library
  await send('Runtime.evaluate', { expression: 'window.loadBatchClipLibrary();' });
  await new Promise(r => setTimeout(r, 800));

  // Select all
  await send('Runtime.evaluate', { expression: 'window.selectAllBatchClipItems();' });
  await new Promise(r => setTimeout(r, 400));

  // Check state
  const stateCheck = await send('Runtime.evaluate', {
    expression: `(() => {
      return {
        selectedCount: window.batchSelectedIndices?.length,
        label: document.getElementById('batch-selected-count-label')?.textContent,
        itemsCount: document.querySelectorAll('.batch-clip-item').length,
        voiceCount: document.querySelectorAll('.batch-voice-chip').length,
        activeRes: document.querySelector('.batch-res-card.selected')?.getAttribute('data-aspect')
      };
    })()`,
    returnByValue: true
  });
  console.log('Batch Studio State:', stateCheck.result.result.value);

  // Take screenshot of batch studio
  await send('Emulation.setDeviceMetricsOverride', { width: 1400, height: 900, deviceScaleFactor: 1, mobile: false });
  const ss = await send('Page.captureScreenshot', { format: 'png' });
  const fs = await import('fs');
  fs.writeFileSync('C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9\\batch_studio_live_verified.png', Buffer.from(ss.result.data, 'base64'));
  console.log('Saved screenshot batch_studio_live_verified.png');

  ws.close();
  proc.kill();
}

run().catch(console.error);
