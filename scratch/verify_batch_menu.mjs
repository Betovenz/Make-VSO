import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';

const artifactDir = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9';
const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-batch-' + Date.now();

const proc = spawn(chromeExe, [
  '--headless=new',
  '--remote-debugging-port=9298',
  '--user-data-dir=' + userDataDir,
  '--window-size=1440,1100',
  'http://127.0.0.1:8765'
]);

async function run() {
  try {
    await new Promise(r => setTimeout(r, 2200));
    const res = await fetch('http://127.0.0.1:9298/json');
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
    console.log('Connected to Chrome via CDP');

    // 1. Check sidebar nav items
    const navItems = await send('Runtime.evaluate', {
      expression: `
        (() => {
          return Array.from(document.querySelectorAll('.nav[data-view]')).map((b, i) => ({
            order: i + 1,
            view: b.dataset.view,
            text: b.textContent.trim(),
            active: b.classList.contains('active')
          }));
        })()
      `,
      returnByValue: true
    });
    console.log('Sidebar Navigation Items:', navItems.result.result.value);

    // 2. Click on "สร้างทีละหลายคลิป" (menu item #4)
    console.log('Clicking on menu #4 (data-view="batch")...');
    await send('Runtime.evaluate', {
      expression: `
        (() => {
          const btn = document.querySelector('.nav[data-view="batch"]');
          if (btn) btn.click();
          else window.go('batch');
        })()
      `
    });

    await new Promise(r => setTimeout(r, 1500));

    // 3. Inspect the Batch Studio view state
    const batchState = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const view = document.getElementById('view-batch');
          const isVisible = view && !view.classList.contains('hidden');
          const pageName = document.getElementById('page-name')?.textContent;
          const libItems = document.querySelectorAll('.batch-library-item');
          const resCards = document.querySelectorAll('.batch-res-card');
          const selectedRes = document.querySelector('.batch-res-card.selected b')?.textContent;
          const voices = document.querySelectorAll('.batch-voice-item');
          const checkedVoices = document.querySelectorAll('.batch-voice-check:checked');
          const startBtn = document.getElementById('btn-start-batch-creation');
          const dashSummary = document.getElementById('batch-dashboard-summary');

          return {
            isVisible,
            pageName,
            libraryItemsCount: libItems.length,
            selectedScriptsCount: window.batchSelectedIndices ? window.batchSelectedIndices.size : 0,
            resolutionCardsCount: resCards.length,
            selectedResolution: selectedRes,
            voicesCount: voices.length,
            checkedVoicesCount: checkedVoices.length,
            startBtnText: startBtn?.textContent?.trim(),
            dashboardSummary: dashSummary?.textContent?.trim()
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Batch Studio State:', batchState.result.result.value);

    // 4. Test selecting 16:9 resolution card
    console.log('Testing resolution card click (16:9)...');
    await send('Runtime.evaluate', {
      expression: `
        (() => {
          const card16_9 = document.querySelector('.batch-res-card[data-aspect="16:9"]');
          if (card16_9) card16_9.click();
        })()
      `
    });
    await new Promise(r => setTimeout(r, 400));

    const resCheck = await send('Runtime.evaluate', {
      expression: `
        (() => {
          return {
            activeAspect: window.batchSelectedResolution?.aspect,
            cardSelected: document.querySelector('.batch-res-card[data-aspect="16:9"]')?.classList.contains('selected')
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Resolution 16:9 Click Result:', resCheck.result.result.value);

    // Switch back to 9:16
    await send('Runtime.evaluate', {
      expression: `
        (() => {
          const card9_16 = document.querySelector('.batch-res-card[data-aspect="9:16"]');
          if (card9_16) card9_16.click();
        })()
      `
    });
    await new Promise(r => setTimeout(r, 400));

    // 5. Capture screenshot of the entire batch studio
    const snap = await send('Page.captureScreenshot', { format: 'png' });
    const outPath = path.join(artifactDir, 'batch_studio_verified.png');
    fs.writeFileSync(outPath, Buffer.from(snap.result.data, 'base64'));
    console.log('Saved batch studio screenshot to:', outPath);

    ws.close();
  } catch (err) {
    console.error('Error:', err);
  } finally {
    proc.kill();
  }
}

run();
