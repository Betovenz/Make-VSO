import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';

const artifactDir = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9';
const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-e2e-' + Date.now();

const proc = spawn(chromeExe, [
  '--headless=new',
  '--remote-debugging-port=9288',
  '--user-data-dir=' + userDataDir,
  '--window-size=1440,1100',
  'http://127.0.0.1:8765'
]);

async function run() {
  try {
    await new Promise(r => setTimeout(r, 2500));
    const res = await fetch('http://127.0.0.1:9288/json');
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

    // Go to templates studio
    await send('Runtime.evaluate', { expression: `window.go('templates');` });
    await new Promise(r => setTimeout(r, 1500));

    // Check initial state
    const initState = await send('Runtime.evaluate', {
      expression: `
        (() => {
          return {
            voiceVal: document.getElementById('vdo-voice-select')?.value,
            timeText: document.getElementById('live-canvas-time')?.textContent,
            scrubMax: document.getElementById('live-canvas-scrub')?.max,
            headline: document.querySelector('.live-canvas-headline')?.textContent?.trim(),
            lineTop: document.querySelector('.sub-line-top')?.textContent?.trim(),
            lineBottom: document.querySelector('.sub-line-bottom')?.textContent?.trim()
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Initial Studio State:', initState.result.result.value);

    // Click "สร้างเสียงและซับไตเติล AI"
    console.log('Triggering btn-test-voice click...');
    await send('Runtime.evaluate', {
      expression: `
        (() => {
          const btn = document.getElementById('btn-test-voice');
          if (btn) btn.click();
        })()
      `
    });

    // Wait for voice generation to complete (poll for completion)
    let completed = false;
    for (let i = 0; i < 30; i++) {
      await new Promise(r => setTimeout(r, 1000));
      const check = await send('Runtime.evaluate', {
        expression: `
          (() => {
            const btn = document.getElementById('btn-test-voice');
            const timeEl = document.getElementById('live-canvas-time');
            const scrub = document.getElementById('live-canvas-scrub');
            const audioDur = window.state?.template?.audioDuration;
            const hasAudio = !!window.currentTtsAudio;
            const isPlaying = window.currentTtsAudio && !window.currentTtsAudio.paused;
            return {
              btnDisabled: btn?.disabled,
              btnText: btn?.textContent,
              timeText: timeEl?.textContent,
              scrubMax: scrub?.max,
              audioDur: audioDur,
              hasAudio: hasAudio,
              isPlaying: isPlaying,
              audioCurrentTime: window.currentTtsAudio?.currentTime,
              masterDur: window.getMasterClipDuration ? window.getMasterClipDuration() : null
            };
          })()
        `,
        returnByValue: true
      });
      const val = check.result.result.value;
      console.log(`Poll [${i+1}s]:`, val);
      if (!val.btnDisabled && val.hasAudio && val.audioDur) {
        completed = true;
        break;
      }
    }

    // Let it play for 3 seconds to verify timeline advancement
    await new Promise(r => setTimeout(r, 3000));

    const playingState = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const timeEl = document.getElementById('live-canvas-time');
          const scrub = document.getElementById('live-canvas-scrub');
          const prog = document.getElementById('live-canvas-progress-fill');
          const card = document.querySelector('.live-card-frame');
          const headline = document.querySelector('.live-canvas-headline');
          const sub = document.querySelector('.live-canvas-subtitle-2layer');
          const cardRect = card ? card.getBoundingClientRect() : null;
          const headRect = headline ? headline.getBoundingClientRect() : null;
          const subRect = sub ? sub.getBoundingClientRect() : null;
          return {
            timeText: timeEl?.textContent,
            scrubMax: scrub?.max,
            scrubVal: scrub?.value,
            progressWidth: prog?.style?.width,
            audioDuration: window.currentTtsAudio?.duration,
            currentTime: window.currentTtsAudio?.currentTime,
            cardTop: cardRect?.top,
            cardHeight: cardRect?.height,
            headBottom: headRect?.bottom,
            subTop: subRect?.top,
            gapHeadToCard: cardRect && headRect ? cardRect.top - headRect.bottom : null,
            gapCardToSub: cardRect && subRect ? subRect.top - cardRect.bottom : null,
            subLineTop: document.querySelector('.sub-line-top')?.textContent?.trim(),
            subLineBottom: document.querySelector('.sub-line-bottom')?.textContent?.trim()
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Playing State Verification:', playingState.result.result.value);

    // Capture screenshot of live studio canvas
    const snap = await send('Page.captureScreenshot', { format: 'png' });
    const outPath = path.join(artifactDir, 'audio_master_live_verified.png');
    fs.writeFileSync(outPath, Buffer.from(snap.result.data, 'base64'));
    console.log('Saved screenshot to:', outPath);

  } catch (err) {
    console.error('Error:', err);
  } finally {
    proc.kill();
  }
}

run();
