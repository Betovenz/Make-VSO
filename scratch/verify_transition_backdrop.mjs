import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';

const artifactDir = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9';
const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-trans-' + Date.now();

const proc = spawn(chromeExe, [
  '--headless=new',
  '--remote-debugging-port=9292',
  '--user-data-dir=' + userDataDir,
  '--window-size=1440,1100',
  'http://127.0.0.1:8765'
]);

async function run() {
  try {
    await new Promise(r => setTimeout(r, 2200));
    const res = await fetch('http://127.0.0.1:9292/json');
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
    await new Promise(r => setTimeout(r, 1200));

    // Setup state with creator-kinetic-pop and media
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
              },
              {
                line_top: 'เริ่มต้นการเดินทางสู่',
                line_bottom: 'ห้วงอวกาศอันกว้างใหญ่ไพศาล',
                full_narration: 'เริ่มต้นการเดินทางสู่ห้วงอวกาศอันกว้างใหญ่ไพศาล'
              }
            ]
          };
          st.media = [
            { src: 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23', type: 'image' },
            { src: 'https://images.unsplash.com/photo-1451187580459-43490279c0fa', type: 'image' }
          ];
          window.renderLiveCanvas(false);
          const screen = document.getElementById('live-canvas-screen');
          if (screen) screen.scrollIntoView({ behavior: 'instant', block: 'center' });
        })()
      `
    });

    await new Promise(r => setTimeout(r, 800));

    // Check backdrop state before transition
    const beforeState = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const bd = document.getElementById('live-canvas-backdrop');
          const screen = document.getElementById('live-canvas-screen');
          const cardImg = document.querySelector('.live-canvas-overlays .live-canvas-media-item');
          const bdStyle = window.getComputedStyle(bd);
          return {
            backdropChildren: bd ? bd.children.length : null,
            backdropDisplay: bdStyle.display,
            backdropVisibility: bdStyle.visibility,
            cardImageSrc: cardImg?.src,
            screenBg: screen.style.background
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Before Transition State:', beforeState.result.result.value);

    // Trigger slide transition
    console.log('Triggering slide transition (transitionNow = true)...');
    await send('Runtime.evaluate', {
      expression: `
        (() => {
          window.state.template.previewTime = 5.0; // Advance to scene 2
          window.renderLiveCanvas(true);
        })()
      `
    });

    // Check MID-TRANSITION state (at ~200ms into the transition)
    await new Promise(r => setTimeout(r, 200));

    const midTransState = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const bd = document.getElementById('live-canvas-backdrop');
          const screen = document.getElementById('live-canvas-screen');
          const bdImg = bd ? bd.querySelector('img, video') : null;
          const cardImg = document.querySelector('.live-canvas-overlays .live-canvas-media-item');
          const isTransitionRunning = screen.classList.contains('transition-run');
          const bdStyle = window.getComputedStyle(bd);
          return {
            isTransitionRunning: isTransitionRunning,
            transitionName: screen.dataset.transition,
            backdropChildren: bd ? bd.children.length : null,
            hasBackdropMedia: !!bdImg,
            backdropDisplay: bdStyle.display,
            cardImageExists: !!cardImg,
            screenBg: screen.style.background
          };
        })()
      `,
      returnByValue: true
    });
    console.log('Mid-Transition State:', midTransState.result.result.value);

    // Capture screenshot right in the middle of transition!
    const midShot = await send('Page.captureScreenshot', { format: 'png' });
    const midPath = path.join(artifactDir, 'transition_no_big_image_verified.png');
    fs.writeFileSync(midPath, Buffer.from(midShot.result.data, 'base64'));
    console.log('Saved mid-transition screenshot to:', midPath);

    // Also test all transition effects (whip-slide, circle-iris, glitch-cut, cross-zoom)
    const transitions = ['cross-zoom', 'whip-slide', 'circle-iris', 'flash-pop', 'glitch-cut'];
    for (const tr of transitions) {
      await send('Runtime.evaluate', {
        expression: `
          (() => {
            const screen = document.getElementById('live-canvas-screen');
            screen.dataset.transition = '${tr}';
            window.triggerLiveTransition(true);
          })()
        `
      });
      await new Promise(r => setTimeout(r, 150));
      const trCheck = await send('Runtime.evaluate', {
        expression: `
          (() => {
            const bd = document.getElementById('live-canvas-backdrop');
            return {
              transition: '${tr}',
              backdropChildren: bd ? bd.children.length : 0,
              hasMediaInBackdrop: !!bd?.querySelector('img, video')
            };
          })()
        `,
        returnByValue: true
      });
      console.log(`Transition [${tr}] check:`, trCheck.result.result.value);
    }

    console.log('All transition tests completed successfully!');
    ws.close();
  } catch (err) {
    console.error('Error:', err);
  } finally {
    proc.kill();
  }
}

run();
