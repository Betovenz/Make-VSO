import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';

const artifactDir = 'C:\\Users\\Betovenz\\.gemini\\antigravity\\brain\\d961e788-664d-41bf-b0b8-1e907a50c1e9';
const chromeExe = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const userDataDir = 'C:\\Users\\Betovenz\\AppData\\Local\\Temp\\chrome-cdp-inspect-' + Date.now();

const proc = spawn(chromeExe, [
  '--headless=new',
  '--remote-debugging-port=9272',
  '--user-data-dir=' + userDataDir,
  '--window-size=1440,1100',
  'http://127.0.0.1:8765'
]);

async function run() {
  try {
    await new Promise(r => setTimeout(r, 2200));
    const res = await fetch('http://127.0.0.1:9272/json');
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

    const templatesToTest = ['y2k-comic-speech', 'creator-kinetic-pop', 'breaking-news-hud', 'podcast-audiogram', 'polaroid-film-showcase', 'slide-zoom'];

    for (const tId of templatesToTest) {
      const inspectRes = await send('Runtime.evaluate', {
        expression: `
          (() => {
            const st = window.state;
            st.template.refPreset = '${tId}';
            st.template.useFrame = true;
            if (!st.script) st.script = { scenes: [{}] };
            st.script.short_headline = 'ความลับจักรวาล\\nอวกาศ';
            st.script.scenes[0].line_top = 'เริ่มต้นการเดินทางสู่';
            st.script.scenes[0].line_bottom = 'ห้วงอวกาศอันกว้างใหญ่ไพศาล';
            st.currentSceneIdx = 0;
            st.media = [{ src: 'https://images.unsplash.com/photo-1451187580459-43490279c0fa', type: 'image' }];
            window.renderLiveCanvas(true);

            const screen = document.getElementById('live-canvas-screen');
            const headline = document.querySelector('.live-canvas-headline');
            const badge = document.querySelector('.headline-pill-badge');
            const mediaItem = document.querySelector('#live-canvas-overlays .live-canvas-media-item');
            const mediaCard = mediaItem ? (mediaItem.closest('.live-polaroid-frame') || mediaItem.closest('.live-podcast-disc') || mediaItem.parentElement) : null;
            const subtitle = document.querySelector('.sub-2layer-box');

            const sR = screen.getBoundingClientRect();
            const hR = headline ? headline.getBoundingClientRect() : null;
            const bR = badge ? badge.getBoundingClientRect() : null;
            const mR = mediaCard ? mediaCard.getBoundingClientRect() : null;
            const subR = subtitle ? subtitle.getBoundingClientRect() : null;

            return {
              template: '${tId}',
              screen: { w: sR.width, h: sR.height },
              headlineRel: hR ? { top: hR.top - sR.top, bottom: hR.bottom - sR.top, h: hR.height } : null,
              badgeRel: bR ? { top: bR.top - sR.top, bottom: bR.bottom - sR.top, h: bR.height } : null,
              mediaCardRel: mR ? { top: mR.top - sR.top, bottom: mR.bottom - sR.top, h: mR.height } : null,
              subtitleRel: subR ? { top: subR.top - sR.top, bottom: subR.bottom - sR.top, h: subR.height } : null,
              gapBetweenHeadlineAndMedia: (bR && mR) ? (mR.top - bR.bottom) : null,
              gapBetweenMediaAndSubtitle: (mR && subR) ? (subR.top - mR.bottom) : null
            };
          })()
        `,
        returnByValue: true
      });
      const data = inspectRes.result.result.value;
      console.log('--- ' + tId + ' ---');
      console.log('Badge Bottom Y:', data.badgeRel?.bottom);
      console.log('Media Top Y:', data.mediaCardRel?.top);
      console.log('Gap (Headline to Card):', data.gapBetweenHeadlineAndMedia, 'px');
      console.log('Gap (Card to Subtitles):', data.gapBetweenMediaAndSubtitle, 'px');
    }

    // Now capture a high-res screenshot of y2k-comic-speech
    await send('Runtime.evaluate', {
      expression: `
        (() => {
          const st = window.state;
          st.template.refPreset = 'y2k-comic-speech';
          st.template.useFrame = true;
          st.script.short_headline = 'ความลับจักรวาล\\nอวกาศ';
          st.script.scenes[0].line_top = 'เริ่มต้นการเดินทางสู่';
          st.script.scenes[0].line_bottom = 'ห้วงอวกาศอันกว้างใหญ่ไพศาล';
          window.renderLiveCanvas(true);
          const screen = document.getElementById('live-canvas-screen');
          if (screen) screen.scrollIntoView({ behavior: 'instant', block: 'center' });
        })()
      `
    });

    await new Promise(r => setTimeout(r, 800));

    const shot = await send('Page.captureScreenshot', { format: 'png' });
    const outPath = path.join(artifactDir, 'y2k_comic_composition_fixed.png');
    fs.writeFileSync(outPath, Buffer.from(shot.result.data, 'base64'));
    console.log('Saved verified screenshot to:', outPath);

    ws.close();
  } catch (err) {
    console.error('Error:', err);
  } finally {
    proc.kill();
  }
}

run();
