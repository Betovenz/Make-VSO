import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';

const artifactDir = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-sub-test-' + Date.now();
const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';

const proc = spawn(chromeExe, [
  '--headless=new',
  '--remote-debugging-port=9264',
  '--user-data-dir=' + userDataDir,
  '--window-size=1440,1400',
  'http://127.0.0.1:8765'
]);

async function run() {
  try {
    await new Promise(r => setTimeout(r, 2500));
    const res = await fetch('http://127.0.0.1:9264/json');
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
    await new Promise(r => setTimeout(r, 1500));

    // Wait until app is ready and call go('templates')
    await send('Runtime.evaluate', {
      expression: `
        (() => {
          if (typeof window.go === 'function') {
            window.go('templates');
          }
        })()
      `
    });
    await new Promise(r => setTimeout(r, 1500));

    // Inject text and select template
    const evalRes = await send('Runtime.evaluate', {
      expression: `
        (() => {
          const st = window.state;
          if (!st) return { error: 'no state' };
          if (!st.script) {
            st.script = {
              title: 'ปริศนาดาวเงียบ',
              headline: 'ปริศนาดาวเงียบ',
              scenes: [{
                narration: 'ท่องอวกาศอันกว้างใหญ่ไพศาล ค้นพบความลับบิ๊กแบง',
                full_narration: 'ท่องอวกาศอันกว้างใหญ่ไพศาล ค้นพบความลับบิ๊กแบง',
                line_top: 'ท่องอวกาศอันกว้างใหญ่ไพศาล',
                line_bottom: 'ค้นพบความลับบิ๊กแบง'
              }]
            };
          } else {
            if (!st.script.scenes || st.script.scenes.length === 0) {
              st.script.scenes = [{}];
            }
            st.script.scenes[0].line_top = 'ท่องอวกาศอันกว้างใหญ่ไพศาล';
            st.script.scenes[0].line_bottom = 'ค้นพบความลับบิ๊กแบง';
            st.script.scenes[0].narration = 'ท่องอวกาศอันกว้างใหญ่ไพศาล ค้นพบความลับบิ๊กแบง';
            st.script.scenes[0].full_narration = 'ท่องอวกาศอันกว้างใหญ่ไพศาล ค้นพบความลับบิ๊กแบง';
          }
          st.currentSceneIdx = 0;
          if (typeof window.renderLiveCanvas === 'function') {
            window.renderLiveCanvas(true);
          }

          const screen = document.getElementById('live-canvas-screen');
          if (screen) {
            screen.scrollIntoView({ behavior: 'instant', block: 'center' });
          }

          const topEl = document.querySelector('.sub-line-top');
          const botEl = document.querySelector('.sub-line-bottom');
          const boxEl = document.querySelector('.sub-2layer-box');

          return {
            screenWidth: screen ? screen.offsetWidth : 0,
            screenHeight: screen ? screen.offsetHeight : 0,
            boxWidth: boxEl ? boxEl.offsetWidth : 0,
            boxHeight: boxEl ? boxEl.offsetHeight : 0,
            topText: topEl ? topEl.textContent : '',
            topWidth: topEl ? topEl.offsetWidth : 0,
            topHeight: topEl ? topEl.offsetHeight : 0,
            topFont: topEl ? window.getComputedStyle(topEl).fontSize : '',
            topWhiteSp: topEl ? window.getComputedStyle(topEl).whiteSpace : '',
            botText: botEl ? botEl.textContent : '',
            botWidth: botEl ? botEl.offsetWidth : 0,
            botHeight: botEl ? botEl.offsetHeight : 0,
            botFont: botEl ? window.getComputedStyle(botEl).fontSize : '',
            botWhiteSp: botEl ? window.getComputedStyle(botEl).whiteSpace : ''
          };
        })()
      `,
      returnByValue: true
    });

    console.log('DOM Evaluation:', JSON.stringify(evalRes.result.result.value, null, 2));

    await new Promise(r => setTimeout(r, 1000));

    const shot = await send('Page.captureScreenshot', { format: 'png' });
    const outPath = path.join(artifactDir, 'subtitles_2lines_verified.png');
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
