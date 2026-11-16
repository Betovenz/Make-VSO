const WebSocket = require('ws');
const http = require('http');
const fs = require('fs');

http.get('http://127.0.0.1:9222/json', (res) => {
  let data = '';
  res.on('data', chunk => data += chunk);
  res.on('end', () => {
    const targets = JSON.parse(data);
    const pageTarget = targets.find(t => t.type === 'page' && t.url.includes('8765')) || targets[0];
    if (!pageTarget) {
      console.log('No page target found');
      return;
    }
    const ws = new WebSocket(pageTarget.webSocketDebuggerUrl);
    ws.on('open', () => {
      let id = 1;
      function call(method, params) {
        return new Promise(resolve => {
          const reqId = id++;
          function onMsg(msg) {
            const parsed = JSON.parse(msg);
            if (parsed.id === reqId) {
              ws.removeListener('message', onMsg);
              resolve(parsed.result);
            }
          }
          ws.on('message', onMsg);
          ws.send(JSON.stringify({ id: reqId, method, params }));
        });
      }

      (async () => {
        // First reload the page to load fresh app.js
        console.log('Reloading page...');
        await call('Page.reload', { ignoreCache: true });
        await new Promise(r => setTimeout(r, 2000));

        // Switch to Menu 5
        await call('Runtime.evaluate', {
          expression: `
            const btn = document.querySelector('[data-view="menu-dropclip"]');
            if (btn) btn.click();
          `
        });
        await new Promise(r => setTimeout(r, 500));

        // Test Frameless Impact Yellow (User's exact example)
        const evalRes = await call('Runtime.evaluate', {
          expression: `
            (() => {
              try {
                const width = 1080;
                const height = 1920;
                const canvas = document.createElement('canvas');
                canvas.width = width;
                canvas.height = height;
                const ctx = canvas.getContext('2d');

                // Gradient background simulating video
                const grad = ctx.createLinearGradient(0, 0, 0, height);
                grad.addColorStop(0, '#1e293b');
                grad.addColorStop(0.5, '#0f172a');
                grad.addColorStop(1, '#020617');
                ctx.fillStyle = grad;
                ctx.fillRect(0, 0, width, height);

                // Top & bottom vignettes
                const topGrad = ctx.createLinearGradient(0, 0, 0, Math.round(height * 0.25));
                topGrad.addColorStop(0, 'rgba(0, 0, 0, 0.65)');
                topGrad.addColorStop(1, 'rgba(0, 0, 0, 0)');
                ctx.fillStyle = topGrad;
                ctx.fillRect(0, 0, width, Math.round(height * 0.25));

                const btmGrad = ctx.createLinearGradient(0, Math.round(height * 0.68), 0, height);
                btmGrad.addColorStop(0, 'rgba(0, 0, 0, 0)');
                btmGrad.addColorStop(1, 'rgba(0, 0, 0, 0.75)');
                ctx.fillStyle = btmGrad;
                ctx.fillRect(0, Math.round(height * 0.68), width, Math.round(height * 0.32));

                // 1. Draw Header (Frameless Impact Yellow - Big, Bold, Wrapped)
                drawDropClipCanvasHeader(
                  ctx,
                  'frameless-impact-yellow',
                  'อัปเลเวลลุคคุณให้ปัง!',
                  '🔥 ตัวท็อปขายดี',
                  width,
                  height,
                  'Kanit'
                );

                // 2. Draw Subtitles (Menu 3 style: 2 lines with white top line & yellow bottom line)
                const sampleScene = {
                  line_top: 'เริ่มต้นความอร่อยทันใจ สดใหม่ทุกวัน',
                  line_bottom: 'ร้อนไวใน 30 วิ ปลอดภัยได้มาตรฐานสากล'
                };
                const tplObj = DROPCLIP_NOFRAME_TEMPLATES.find(t => t.id === 'frameless-impact-yellow');
                drawDropClipCanvasSubtitles(ctx, sampleScene, tplObj, width, height, 'Kanit');

                return { success: true, data: canvas.toDataURL('image/png').split(',')[1] };
              } catch (e) {
                return { success: false, error: e.message, stack: e.stack };
              }
            })()
          `,
          returnByValue: true
        });

        console.log('Frameless result status:', evalRes.result?.value?.success, evalRes.result?.value?.error);
        if (evalRes.result?.value?.data) {
          const buf = Buffer.from(evalRes.result.value.data, 'base64');
          fs.writeFileSync('C:/Users/Betovenz/.gemini/antigravity/brain/d961e788-664d-41bf-b0b8-1e907a50c1e9/menu5_frameless_canvas_verified.png', buf);
          console.log('Saved menu5_frameless_canvas_verified.png');
        }

        // Test Boxed Bold Gold Banner
        const boxedRes = await call('Runtime.evaluate', {
          expression: `
            (() => {
              try {
                const width = 1080;
                const height = 1920;
                const canvas = document.createElement('canvas');
                canvas.width = width;
                canvas.height = height;
                const ctx = canvas.getContext('2d');

                const grad = ctx.createLinearGradient(0, 0, 0, height);
                grad.addColorStop(0, '#1e293b');
                grad.addColorStop(0.5, '#0f172a');
                grad.addColorStop(1, '#020617');
                ctx.fillStyle = grad;
                ctx.fillRect(0, 0, width, height);

                // Top & bottom vignettes
                const topGrad = ctx.createLinearGradient(0, 0, 0, Math.round(height * 0.25));
                topGrad.addColorStop(0, 'rgba(0, 0, 0, 0.65)');
                topGrad.addColorStop(1, 'rgba(0, 0, 0, 0)');
                ctx.fillStyle = topGrad;
                ctx.fillRect(0, 0, width, Math.round(height * 0.25));

                const btmGrad = ctx.createLinearGradient(0, Math.round(height * 0.68), 0, height);
                btmGrad.addColorStop(0, 'rgba(0, 0, 0, 0)');
                btmGrad.addColorStop(1, 'rgba(0, 0, 0, 0.75)');
                ctx.fillStyle = btmGrad;
                ctx.fillRect(0, Math.round(height * 0.68), width, Math.round(height * 0.32));

                // 1. Draw Boxed Header (Bold Gold Banner)
                drawDropClipCanvasHeader(
                  ctx,
                  'bold-gold-banner',
                  'สินค้าระดับพรีเมียมของแท้ 100%',
                  '★ โปรแรงสุดคุ้ม ★',
                  width,
                  height,
                  'Kanit'
                );

                // 2. Draw Subtitles (Menu 3 style)
                const sampleScene = {
                  line_top: 'สัมผัสประสบการณ์ความคุ้มค่าที่เหนือกว่า',
                  line_bottom: 'สั่งซื้อวันนี้รับส่วนลดและของแถมเพียบ!'
                };
                const tplObj = DROPCLIP_NOFRAME_TEMPLATES.find(t => t.id === 'bold-gold-banner');
                drawDropClipCanvasSubtitles(ctx, sampleScene, tplObj, width, height, 'Kanit');

                return { success: true, data: canvas.toDataURL('image/png').split(',')[1] };
              } catch (e) {
                return { success: false, error: e.message, stack: e.stack };
              }
            })()
          `,
          returnByValue: true
        });

        console.log('Boxed result status:', boxedRes.result?.value?.success, boxedRes.result?.value?.error);
        if (boxedRes.result?.value?.data) {
          const buf = Buffer.from(boxedRes.result.value.data, 'base64');
          fs.writeFileSync('C:/Users/Betovenz/.gemini/antigravity/brain/d961e788-664d-41bf-b0b8-1e907a50c1e9/menu5_boxed_canvas_verified.png', buf);
          console.log('Saved menu5_boxed_canvas_verified.png');
        }

        // Subtitle distribution test
        const subRes = await call('Runtime.evaluate', {
          expression: `
            (() => {
              const scriptText = 'กระเป๋าสะพาย Enjoy ดีไซน์น่ารักสดใส จุของได้เยอะ ทนทาน ใช้งานได้ทุกวัน เหมาะกับทุกลุค สั่งซื้อวันนี้รับโปรสุดพิเศษ!';
              const totalDur = 15;
              const scenes = buildDropClipSubtitleScenes(scriptText, totalDur);
              return {
                totalDuration: totalDur,
                scenesCount: scenes.length,
                scenes: scenes.map(s => ({
                  start: Number(s.start.toFixed(2)),
                  end: Number(s.end.toFixed(2)),
                  dur: Number((s.end - s.start).toFixed(2)),
                  top: s.line_top,
                  bottom: s.line_bottom
                }))
              };
            })()
          `,
          returnByValue: true
        });
        console.log('Subtitle scenes test:', JSON.stringify(subRes.result?.value, null, 2));

        ws.close();
      })();
    });
  });
});
