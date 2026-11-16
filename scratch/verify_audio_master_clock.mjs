import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';

const artifactDir = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9';
const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-clock-' + Date.now();

const proc = spawn(chromeExe, [
  '--headless=new',
  '--remote-debugging-port=9280',
  '--user-data-dir=' + userDataDir,
  '--window-size=1440,1100',
  'http://127.0.0.1:8765'
]);

async function run() {
  try {
    await new Promise(r => setTimeout(r, 2200));
    const res = await fetch('http://127.0.0.1:9280/json');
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

    // Test 1: Change dropdown to 30s
    console.log('--- TEST 1: Dropdown changed to 30s ---');
    const test1 = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const sel = document.getElementById('vdo-story-duration');
          if (sel) {
            sel.value = '30';
            sel.dispatchEvent(new Event('change'));
          }
          const timeEl = document.getElementById('live-canvas-time');
          const scrub = document.getElementById('live-canvas-scrub');
          return {
            dropdown: sel?.value,
            timeText: timeEl?.textContent,
            scrubMax: scrub?.max
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Test 1 Result:', test1.result.result.value);

    // Test 2: Set audio with duration 24.5s
    console.log('--- TEST 2: Active Audio with 24.5s ---');
    const test2 = await send('Runtime.evaluate', {
      expression: `
        (() => {
          window.state.template.audioDuration = 24.5;
          window.state.template.previewTime = 12.0;
          paintLiveClock();

          const timeEl = document.getElementById('live-canvas-time');
          const scrub = document.getElementById('live-canvas-scrub');
          const prog = document.getElementById('live-canvas-progress-fill');
          return {
            timeText: timeEl?.textContent,
            scrubMax: scrub?.max,
            scrubVal: scrub?.value,
            progressWidth: prog?.style?.width
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Test 2 Result:', test2.result.result.value);

    // Test 3: Audio with custom duration 60.0s at 25.5s
    console.log('--- TEST 3: Audio with 60s duration ---');
    const test3 = await send('Runtime.evaluate', {
      expression: `
        (() => {
          window.state.template.audioDuration = 60.0;
          window.state.template.previewTime = 25.5;
          paintLiveClock();

          const timeEl = document.getElementById('live-canvas-time');
          const scrub = document.getElementById('live-canvas-scrub');
          const prog = document.getElementById('live-canvas-progress-fill');
          return {
            timeText: timeEl?.textContent,
            scrubMax: scrub?.max,
            scrubVal: scrub?.value,
            progressWidth: prog?.style?.width
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Test 3 Result:', test3.result.result.value);

    // Capture screenshot of live canvas with audio-bound duration
    await send('Runtime.evaluate', {
      expression: `
        (() => {
          const screen = document.getElementById('live-canvas-screen');
          if (screen) screen.scrollIntoView({ behavior: 'instant', block: 'center' });
        })()
      `
    });
    await new Promise(r => setTimeout(r, 600));

    const shot = await send('Page.captureScreenshot', { format: 'png' });
    const outPath = path.join(artifactDir, 'audio_duration_timeline_verified.png');
    fs.writeFileSync(outPath, Buffer.from(shot.result.data, 'base64'));
    console.log('Saved screenshot to:', outPath);

    ws.close();
  } catch (err) {
    console.error('Error:', err);
  } finally {
    proc.kill();
  }
}

run();
