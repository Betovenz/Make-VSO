import asyncio
import json
import os
import subprocess
import time
import urllib.request
import websockets

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9444
USER_DATA = r"C:\Users\Betovenz\AppData\Local\Temp\chrome_test_sticky"
ARTIFACT_DIR = r"C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9"

async def test_sticky():
    proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        f"--remote-debugging-port={PORT}",
        f"--user-data-dir={USER_DATA}",
        "--window-size=1280,950",
        "http://127.0.0.1:8765"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        await asyncio.sleep(2.0)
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
            await asyncio.sleep(1.0)

            # Switch to Page 5
            await send("Runtime.evaluate", {
                "expression": """
                (function() {
                    const tab5 = document.querySelector('[data-view="dropclip"]');
                    if (tab5) tab5.click();
                    const wrap = document.getElementById('dropclip-preview-wrap');
                    if (wrap) wrap.classList.remove('hidden');
                    return true;
                })()
                """
            })
            await asyncio.sleep(1.0)

            # Step 1: Initial (Scroll Y = 0)
            res0 = await send("Runtime.evaluate", {
                "returnByValue": True,
                "expression": """
                (function() {
                    window.scrollTo(0, 0);
                    const card = document.getElementById('dropclip-card-video');
                    const dash = document.getElementById('dropclip-card-dashboard');
                    const cRect = card.getBoundingClientRect();
                    const dRect = dash.getBoundingClientRect();
                    return {
                        scrollY: window.scrollY,
                        cardTop: cRect.top,
                        cardBottom: cRect.bottom,
                        cardHeight: cRect.height,
                        dashTop: dRect.top,
                        dashBottom: dRect.bottom
                    };
                })()
                """
            })
            print("Step 0 (Scroll 0):", json.dumps(res0.get("result", {}).get("value"), indent=2))

            # Step 2: Scroll Y = 300
            res300 = await send("Runtime.evaluate", {
                "returnByValue": True,
                "expression": """
                (function() {
                    window.scrollTo(0, 300);
                    const card = document.getElementById('dropclip-card-video');
                    const dash = document.getElementById('dropclip-card-dashboard');
                    const cRect = card.getBoundingClientRect();
                    const dRect = dash.getBoundingClientRect();
                    return {
                        scrollY: window.scrollY,
                        cardTop: cRect.top,
                        cardBottom: cRect.bottom,
                        dashTop: dRect.top
                    };
                })()
                """
            })
            print("Step 1 (Scroll 300):", json.dumps(res300.get("result", {}).get("value"), indent=2))

            # Capture screenshot at Scroll Y = 300
            ss300 = await send("Page.captureScreenshot", {"format": "png"})
            import base64
            if "data" in ss300:
                with open(os.path.join(ARTIFACT_DIR, "sticky_scroll_300.png"), "wb") as f:
                    f.write(base64.b64decode(ss300["data"]))
                print("Saved sticky_scroll_300.png")

            # Step 3: Scroll Y = 600
            res600 = await send("Runtime.evaluate", {
                "returnByValue": True,
                "expression": """
                (function() {
                    window.scrollTo(0, 600);
                    const card = document.getElementById('dropclip-card-video');
                    const dash = document.getElementById('dropclip-card-dashboard');
                    const cRect = card.getBoundingClientRect();
                    const dRect = dash.getBoundingClientRect();
                    return {
                        scrollY: window.scrollY,
                        cardTop: cRect.top,
                        cardBottom: cRect.bottom,
                        dashTop: dRect.top,
                        distToDash: dRect.top - cRect.bottom
                    };
                })()
                """
            })
            print("Step 2 (Scroll 600):", json.dumps(res600.get("result", {}).get("value"), indent=2))

            # Capture screenshot at Scroll Y = 600
            ss600 = await send("Page.captureScreenshot", {"format": "png"})
            if "data" in ss600:
                with open(os.path.join(ARTIFACT_DIR, "sticky_scroll_600.png"), "wb") as f:
                    f.write(base64.b64decode(ss600["data"]))
                print("Saved sticky_scroll_600.png")

            # Step 4: Scroll down until reaching dashboard
            res_end = await send("Runtime.evaluate", {
                "returnByValue": True,
                "expression": """
                (function() {
                    window.scrollTo(0, 1000);
                    const card = document.getElementById('dropclip-card-video');
                    const dash = document.getElementById('dropclip-card-dashboard');
                    const cRect = card.getBoundingClientRect();
                    const dRect = dash.getBoundingClientRect();
                    return {
                        scrollY: window.scrollY,
                        cardTop: cRect.top,
                        cardBottom: cRect.bottom,
                        dashTop: dRect.top,
                        distToDash: dRect.top - cRect.bottom
                    };
                })()
                """
            })
            print("Step 3 (Scroll 1000):", json.dumps(res_end.get("result", {}).get("value"), indent=2))

            # Capture screenshot at Scroll Y = 1000
            ss_end = await send("Page.captureScreenshot", {"format": "png"})
            if "data" in ss_end:
                with open(os.path.join(ARTIFACT_DIR, "sticky_scroll_bottom.png"), "wb") as f:
                    f.write(base64.b64decode(ss_end["data"]))
                print("Saved sticky_scroll_bottom.png")

    finally:
        proc.terminate()

asyncio.run(test_sticky())
