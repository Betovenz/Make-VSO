const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

const chromePath = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = path.join(__dirname, 'chrome_test_profile_menu5');

const chromeProc = spawn(chromePath, [
  '--headless=new',
  '--remote-debugging-port=9225',
  `--user-data-dir=${userDataDir}`,
  '--disable-gpu',
  '--no-sandbox',
  'http://127.0.0.1:8765/'
]);

async function waitPort() {
  for (let i = 0; i < 30; i++) {
    try {
      const res = await new Promise((resolve, reject) => {
        http.get('http://127.0.0.1:9225/json', (r) => {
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
    const ws = new WebSocket(pageTab.webSocketDebuggerUrl);

    await new Promise((res, rej) => {
      ws.onopen = res;
      ws.onerror = rej;
    });

    let msgId = 1;
    function sendCdp(method, params = {}) {
      return new Promise((resolve) => {
        const id = msgId++;
        const handler = (evt) => {
          const msg = JSON.parse(evt.data);
          if (msg.id === id) {
            ws.removeEventListener('message', handler);
            resolve(msg.result);
          }
        };
        ws.addEventListener('message', handler);
        ws.send(JSON.stringify({ id, method, params }));
      });
    }

    await sendCdp('Page.enable');
    await sendCdp('Runtime.enable');
    await sendCdp('Emulation.setDeviceMetricsOverride', {
      width: 1366,
      height: 900,
      deviceScaleFactor: 1,
      mobile: false
    });

    await new Promise(r => setTimeout(r, 1500));

    // Navigate to Menu 5 (โยนคลิป)
    console.log('Switching to Menu 5...');
    await sendCdp('Runtime.evaluate', {
      expression: `(() => {
        const btn = document.querySelector('[data-view="dropclip"]');
        if (btn) btn.click();
      })()`
    });

    await new Promise(r => setTimeout(r, 2000));

    // Check footage list length
    const evalRes = await sendCdp('Runtime.evaluate', {
      expression: `(() => {
        const countBadge = document.querySelector('#dropclip-footage-count-badge');
        const items = document.querySelectorAll('.dropclip-footage-item');
        return {
          footageListLength: window.dropclipFootageList ? window.dropclipFootageList.length : -1,
          badgeText: countBadge ? countBadge.textContent.trim() : null,
          itemsCount: items.length
        };
      })()`,
      returnByValue: true
    });

    console.log('Menu 5 state:', JSON.stringify(evalRes.result.value));

    // Take screenshot
    const screenshot = await sendCdp('Page.captureScreenshot', { format: 'png' });
    const artifactPath = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9\\menu5_clean_no_default.png';
    fs.writeFileSync(artifactPath, Buffer.from(screenshot.data, 'base64'));
    console.log('Saved screenshot to:', artifactPath);

    ws.close();
    chromeProc.kill();
    process.exit(0);
  } catch (err) {
    console.error('Test error:', err);
    chromeProc.kill();
    process.exit(1);
  }
})();
