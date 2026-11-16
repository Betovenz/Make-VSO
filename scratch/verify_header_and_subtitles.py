import subprocess
import time
import json
import urllib.request
import asyncio
import os
import sys
import base64

sys.stdout.reconfigure(encoding='utf-8')

chrome_paths = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")
]
chrome_exe = None
for p in chrome_paths:
    if os.path.exists(p):
        chrome_exe = p
        break

if not chrome_exe:
    print("Chrome not found!")
    sys.exit(1)

ws_url = None
try:
    with urllib.request.urlopen("http://127.0.0.1:9222/json/version", timeout=1) as r:
        ver = json.loads(r.read())
        ws_url = ver["webSocketDebuggerUrl"]
except Exception:
    pass

proc = None
if not ws_url:
    proc = subprocess.Popen([
        chrome_exe,
        "--remote-debugging-port=9222",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--window-size=1440,950"
    ])
    time.sleep(2)
    with urllib.request.urlopen("http://127.0.0.1:9222/json/version", timeout=2) as r:
        ver = json.loads(r.read())
        ws_url = ver["webSocketDebuggerUrl"]

import websockets

async def main():
    async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
        msg_id = 0
        async def send(method, params=None):
            nonlocal msg_id; msg_id += 1
            await ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
            while True:
                resp = json.loads(await ws.recv())
                if resp.get("id") == msg_id: return resp.get("result", {})

        target = await send("Target.createTarget", {"url": "http://127.0.0.1:8765"})
        tid = target["targetId"]
        session = (await send("Target.attachToTarget", {"targetId": tid, "flatten": True}))["sessionId"]

        async def send_s(method, params=None):
            nonlocal msg_id; msg_id += 1
            await ws.send(json.dumps({"id": msg_id, "sessionId": session, "method": method, "params": params or {}}))
            while True:
                resp = json.loads(await ws.recv())
                if resp.get("id") == msg_id: return resp

        await send_s("Page.enable")
        await send_s("Runtime.enable")
        await asyncio.sleep(2.5)

        # 1. Check function definitions
        check_js = """
        ({
            headerFunc: typeof drawDropClipCanvasHeader,
            subFunc: typeof drawDropClipCanvasSubtitles,
            buildSub: typeof buildDropClipSubtitleScenes,
            title: document.title
        })
        """
        chk = await send_s("Runtime.evaluate", {"expression": check_js, "returnByValue": True})
        print("Function check:", json.dumps(chk.get("result", {}).get("result", {}).get("value", {}), indent=2, ensure_ascii=False))

        # 2. Frameless test (User example: 'อัปเลเวลลุคคุณให้ปัง!')
        frameless_js = """
        (() => {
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

            // Vignettes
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

            // Header: Frameless Impact Yellow (large, bold, wrapped into 2 lines)
            drawDropClipCanvasHeader(
                ctx,
                'frameless-impact-yellow',
                'อัปเลเวลลุคคุณให้ปัง!',
                '🔥 ตัวท็อปขายดี',
                width,
                height,
                'Kanit'
            );

            // Subtitle: 2 lines matching Menu 3
            const sampleScene = {
                line_top: 'เริ่มต้นความอร่อยทันใจ สดใหม่ทุกวัน',
                line_bottom: 'ร้อนไวใน 30 วิ ปลอดภัยได้มาตรฐานสากล'
            };
            const tplObj = DROPCLIP_NOFRAME_TEMPLATES.find(t => t.id === 'frameless-impact-yellow');
            drawDropClipCanvasSubtitles(ctx, sampleScene, tplObj, width, height, 'Kanit');

            return canvas.toDataURL('image/png').split(',')[1];
        })()
        """
        f_resp = await send_s("Runtime.evaluate", {"expression": frameless_js, "returnByValue": True})
        val = f_resp.get("result", {}).get("result", {}).get("value")
        if val:
            out_path = r"C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\menu5_frameless_canvas_verified.png"
            with open(out_path, "wb") as f:
                f.write(base64.b64decode(val))
            print(f"Captured Frameless Canvas verification: {out_path}")
        else:
            print("Frameless evaluate response:", json.dumps(f_resp, indent=2, ensure_ascii=False))

        # 3. Boxed test (User example: 'สินค้าระดับพรีเมียมของแท้ 100%')
        boxed_js = """
        (() => {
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

            // Header: Boxed Bold Gold Banner
            drawDropClipCanvasHeader(
                ctx,
                'bold-gold-banner',
                'สินค้าระดับพรีเมียมของแท้ 100%',
                '★ โปรแรงสุดคุ้ม ★',
                width,
                height,
                'Kanit'
            );

            // Subtitle: 2 lines matching Menu 3
            const sampleScene = {
                line_top: 'สัมผัสประสบการณ์ความคุ้มค่าที่เหนือกว่า',
                line_bottom: 'สั่งซื้อวันนี้รับส่วนลดและของแถมเพียบ!'
            };
            const tplObj = DROPCLIP_NOFRAME_TEMPLATES.find(t => t.id === 'bold-gold-banner');
            drawDropClipCanvasSubtitles(ctx, sampleScene, tplObj, width, height, 'Kanit');

            return canvas.toDataURL('image/png').split(',')[1];
        })()
        """
        b_resp = await send_s("Runtime.evaluate", {"expression": boxed_js, "returnByValue": True})
        b_val = b_resp.get("result", {}).get("result", {}).get("value")
        if b_val:
            out_boxed_path = r"C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\menu5_boxed_canvas_verified.png"
            with open(out_boxed_path, "wb") as f:
                f.write(base64.b64decode(b_val))
            print(f"Captured Boxed Canvas verification: {out_boxed_path}")
        else:
            print("Boxed evaluate response:", json.dumps(b_resp, indent=2, ensure_ascii=False))

        # 4. Subtitle distribution test
        sub_dist_js = """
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
        """
        sub_resp = await send_s("Runtime.evaluate", {"expression": sub_dist_js, "returnByValue": True})
        print("Subtitle distribution result:", json.dumps(sub_resp.get("result", {}).get("result", {}).get("value", {}), indent=2, ensure_ascii=False))

    if proc:
        proc.terminate()

asyncio.run(main())
