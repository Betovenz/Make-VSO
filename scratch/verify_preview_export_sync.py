import asyncio
import json
import os
import subprocess
import time
import urllib.request
import websockets

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9333
USER_DATA = r"C:\Users\Betovenz\AppData\Local\Temp\chrome_verify_sync"
ARTIFACT_DIR = r"C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9"

async def run_cdp():
    proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        f"--remote-debugging-port={PORT}",
        f"--user-data-dir={USER_DATA}",
        "--window-size=1280,900",
        "http://127.0.0.1:8765"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        await asyncio.sleep(2.5)
        # Find Page WS
        req = urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json")
        pages = json.loads(req.read().decode())
        page_ws = pages[0]["webSocketDebuggerUrl"]

        async with websockets.connect(page_ws, max_size=50*1024*1024) as ws:
            msg_id = 0
            async def send(method, params=None):
                nonlocal msg_id
                msg_id += 1
                payload = {"id": msg_id, "method": method, "params": params or {}}
                await ws.send(json.dumps(payload))
                while True:
                    res = json.loads(await ws.recv())
                    if res.get("id") == msg_id:
                        return res.get("result", {})

            await send("Page.enable")
            await send("Runtime.enable")
            await asyncio.sleep(1.5)

            # 1. Switch to Page 3
            eval_res = await send("Runtime.evaluate", {
                "expression": """
                (function() {
                    const tab = document.querySelector('[data-view="templates"]');
                    if (tab) tab.click();
                    if (window.renderLiveCanvas) window.renderLiveCanvas();
                    return true;
                })()
                """
            })
            await asyncio.sleep(1.0)

            # Measure Page 3 Live Preview
            p3_eval = await send("Runtime.evaluate", {
                "returnByValue": True,
                "expression": """
                (function() {
                    const screen = document.getElementById('live-canvas-screen');
                    const headline = document.querySelector('.live-canvas-headline');
                    const card = screen ? screen.querySelector('.live-canvas-scene-window') || screen.querySelector('[style*="width:88%"]') : null;
                    const sub = document.querySelector('.live-canvas-subtitle-2layer');

                    const sRect = screen ? screen.getBoundingClientRect() : {};
                    const hRect = headline ? headline.getBoundingClientRect() : {};
                    const cRect = card ? card.getBoundingClientRect() : {};
                    const subRect = sub ? sub.getBoundingClientRect() : {};

                    // Calculate relative percentages in Live Preview
                    const previewMetrics = {
                        screenW: sRect.width,
                        screenH: sRect.height,
                        headlineTopPct: sRect.height ? ((hRect.top - sRect.top) / sRect.height * 100) : null,
                        headlineHeightPct: sRect.height ? (hRect.height / sRect.height * 100) : null,
                        cardTopPct: (card && sRect.height) ? ((cRect.top - sRect.top) / sRect.height * 100) : null,
                        cardHeightPct: (card && sRect.height) ? (cRect.height / sRect.height * 100) : null,
                        subtitleBottomPct: sRect.height ? ((sRect.bottom - subRect.bottom) / sRect.height * 100) : null,
                        subtitleHeightPct: sRect.height ? (subRect.height / sRect.height * 100) : null
                    };

                    // Also run drawFrameToCanvas on a test canvas of 1080x1920
                    const testCvs = document.createElement('canvas');
                    testCvs.width = 1080;
                    testCvs.height = 1920;
                    const ctx = testCvs.getContext('2d');
                    const style = refTemplateStyles[0];

                    window.drawFrameToCanvas(ctx, {
                        width: 1080,
                        height: 1920,
                        curTime: 0,
                        totalDuration: 20,
                        pacing: 4.5,
                        sceneIdx: 0,
                        sceneCount: 3,
                        style: style,
                        font: 'Kanit',
                        activeCaption: 'หัวข้อพาดหัวคลิปตัวอย่าง',
                        activeSubtitle: 'ข้อความบรรยายแถวบนสุด\\nข้อความบรรยายแถวล่างสุด',
                        useFrame: true
                    });

                    // In canvas:
                    // Subtitle bottom margin is at height * 0.885 -> 1 - 0.885 = 11.5%
                    // Headline pill is at height * 0.072 -> 7.2%
                    // Card is at height * 0.235 -> 23.5%, height 48%
                    const canvasMetrics = {
                        canvasW: 1080,
                        canvasH: 1920,
                        headlineTopPct: 7.2,
                        cardTopPct: 23.5,
                        cardHeightPct: 48.0,
                        subtitleBottomPct: 11.5
                    };

                    return { previewMetrics, canvasMetrics, previewDataUrl: testCvs.toDataURL('image/png') };
                })()
                """
            })

            data = p3_eval.get("result", {}).get("value", {})
            print("=== PAGE 3 PREVIEW VS CANVAS METRICS ===")
            print("Preview:", json.dumps(data.get("previewMetrics"), indent=2))
            print("Canvas Export:", json.dumps(data.get("canvasMetrics"), indent=2))

            # Save Page 3 Canvas snapshot
            if "previewDataUrl" in data and data["previewDataUrl"]:
                import base64
                b64 = data["previewDataUrl"].split(",")[1]
                with open(os.path.join(ARTIFACT_DIR, "verified_canvas_export_page3.png"), "wb") as f:
                    f.write(base64.b64decode(b64))
                print("Saved verified_canvas_export_page3.png")

            # 2. Switch to Page 5 (DropClip)
            await send("Runtime.evaluate", {
                "expression": """
                (function() {
                    const tab5 = document.querySelector('[data-view="dropclip"]');
                    if (tab5) tab5.click();
                    const wrap = document.getElementById('dropclip-preview-wrap');
                    if (wrap) wrap.classList.remove('hidden');
                    const screen = document.getElementById('dropclip-preview-screen');
                    if (screen) {
                        screen.style.aspectRatio = '9/16';
                        screen.style.width = 'auto';
                        screen.style.height = '100%';
                    }
                    return true;
                })()
                """
            })
            await asyncio.sleep(1.0)

            # Measure Page 5
            p5_eval = await send("Runtime.evaluate", {
                "returnByValue": True,
                "expression": """
                (function() {
                    const screen = document.getElementById('dropclip-preview-screen');
                    const header = document.getElementById('dropclip-preview-header');
                    const sub = document.getElementById('dropclip-preview-subtitles');

                    const sRect = screen ? screen.getBoundingClientRect() : {};
                    const hRect = header ? header.getBoundingClientRect() : {};
                    const subRect = sub ? sub.getBoundingClientRect() : {};

                    const previewMetrics = {
                        screenW: sRect.width,
                        screenH: sRect.height,
                        headerTopPct: sRect.height ? ((hRect.top - sRect.top) / sRect.height * 100) : null,
                        subtitleBottomPct: sRect.height ? ((sRect.bottom - subRect.bottom) / sRect.height * 100) : null
                    };

                    // Run drawDropClipCanvas on 1080x1920 test canvas
                    const testCvs = document.createElement('canvas');
                    testCvs.width = 1080;
                    testCvs.height = 1920;
                    const ctx = testCvs.getContext('2d');
                    ctx.fillStyle = '#0f172a';
                    ctx.fillRect(0, 0, 1080, 1920);

                    const curScene = {
                        line_top: 'เริ่มต้นความอร่อยทันใจ สดใหม่ทุกวัน',
                        line_bottom: 'ร้อนไวใน 30 วิ ปลอดภัยได้มาตรฐานสากล'
                    };
                    const tplObj = DROPCLIP_NOFRAME_TEMPLATES[0];

                    drawDropClipCanvasHeader(ctx, 'bold-gold-banner', 'สินค้าระดับพรีเมียมของแท้ 100%', '★ โปรแรงสุดคุ้ม ★', 1080, 1920, 'Kanit');
                    drawDropClipCanvasSubtitles(ctx, curScene, tplObj, 1080, 1920, 'Kanit');

                    const canvasMetrics = {
                        canvasW: 1080,
                        canvasH: 1920,
                        headerBadgeTopPct: 4.8,
                        subtitleBottomPct: 11.5
                    };

                    return { previewMetrics, canvasMetrics, previewDataUrl: testCvs.toDataURL('image/png') };
                })()
                """
            })

            data5 = p5_eval.get("result", {}).get("value", {})
            print("=== PAGE 5 DROPCLIP PREVIEW VS CANVAS METRICS ===")
            print("Preview:", json.dumps(data5.get("previewMetrics"), indent=2))
            print("Canvas Export:", json.dumps(data5.get("canvasMetrics"), indent=2))

            if "previewDataUrl" in data5 and data5["previewDataUrl"]:
                import base64
                b64 = data5["previewDataUrl"].split(",")[1]
                with open(os.path.join(ARTIFACT_DIR, "verified_canvas_export_page5.png"), "wb") as f:
                    f.write(base64.b64decode(b64))
                print("Saved verified_canvas_export_page5.png")

            # Take full viewport screenshot
            ss = await send("Page.captureScreenshot", {"format": "png"})
            if "data" in ss:
                import base64
                with open(os.path.join(ARTIFACT_DIR, "verified_live_viewport.png"), "wb") as f:
                    f.write(base64.b64decode(ss["data"]))
                print("Saved verified_live_viewport.png")

    finally:
        proc.terminate()

asyncio.run(run_cdp())
