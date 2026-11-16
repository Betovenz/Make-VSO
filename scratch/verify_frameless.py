import subprocess, time, urllib.request, json, asyncio, websockets, base64, os, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
ARTIFACTS_DIR = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9'

async def main():
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    temp_dir = rf'C:\Users\Betovenz\AppData\Local\Temp\chrome-shot-{int(time.time())}'
    proc = subprocess.Popen([
        chrome, '--headless=new', '--remote-debugging-port=9350',
        '--no-first-run', '--disable-extensions',
        f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'
    ])

    try:
        targets = []
        for _ in range(15):
            time.sleep(0.4)
            try:
                req = urllib.request.urlopen('http://127.0.0.1:9350/json', timeout=1)
                targets = json.loads(req.read().decode())
                if targets:
                    break
            except Exception:
                pass

        if not targets:
            print("Failed to get targets from Chrome")
            return

        target = next((t for t in targets if '8765' in t.get('url', '')), targets[0])
        ws_url = target['webSocketDebuggerUrl']

        async with websockets.connect(ws_url, max_size=50_000_000) as ws:
            req_id = 1
            async def send(method, params=None):
                nonlocal req_id
                cid = req_id
                req_id += 1
                await ws.send(json.dumps({'id': cid, 'method': method, 'params': params or {}}))
                while True:
                    resp = json.loads(await ws.recv())
                    if resp.get('id') == cid:
                        return resp

            await send('Runtime.enable')
            await send('Page.enable')
            await asyncio.sleep(1.0)

            # Navigate to Menu 5: Dropclip
            print("Navigating to Menu 5...")
            await send('Runtime.evaluate', {
                'expression': 'document.querySelector("[data-view=\\"dropclip\\"]")?.click();'
            })
            await asyncio.sleep(0.8)

            # Click Demo Video button
            print("Clicking Demo Video button...")
            await send('Runtime.evaluate', {
                'expression': 'document.querySelector("#btn-dropclip-demo")?.click();'
            })
            await asyncio.sleep(1.5)

            # Set viewport to standard desktop width
            await send('Emulation.setDeviceMetricsOverride', {
                'width': 1500, 'height': 1050, 'deviceScaleFactor': 1, 'mobile': False
            })

            # 1. Capture Top Live Studio View with Frameless Header
            print("Capturing Live Studio View with Frameless Header...")
            await send('Runtime.evaluate', {'expression': 'window.scrollTo(0, 0);'})
            await asyncio.sleep(0.8)
            ss_top = await send('Page.captureScreenshot', {'format': 'png'})
            with open(os.path.join(ARTIFACTS_DIR, 'frameless_header_live_preview.png'), 'wb') as f:
                f.write(base64.b64decode(ss_top['result']['data']))

            # 2. Scroll to Shelf Showcase
            print("Capturing Shelf with Frameless Templates...")
            await send('Runtime.evaluate', {
                'expression': 'document.querySelector("#dropclip-l3-shelf")?.scrollIntoView({behavior: "instant", block: "start"});'
            })
            await asyncio.sleep(0.8)
            ss_shelf = await send('Page.captureScreenshot', {'format': 'png'})
            with open(os.path.join(ARTIFACTS_DIR, 'frameless_templates_shelf.png'), 'wb') as f:
                f.write(base64.b64decode(ss_shelf['result']['data']))

            # 3. Click "✨ ไร้กรอบ (10)" filter pill
            print("Clicking '✨ ไร้กรอบ' filter pill...")
            await send('Runtime.evaluate', {
                'expression': 'document.querySelector("[data-filter=\\"frameless\\"]")?.click(); document.querySelector("#dropclip-l3-shelf")?.scrollIntoView({behavior: "instant", block: "start"});'
            })
            await asyncio.sleep(0.8)
            ss_filter = await send('Page.captureScreenshot', {'format': 'png'})
            with open(os.path.join(ARTIFACTS_DIR, 'frameless_filter_active.png'), 'wb') as f:
                f.write(base64.b64decode(ss_filter['result']['data']))

            print("All Frameless verification screenshots captured successfully!")

    finally:
        proc.kill()

if __name__ == '__main__':
    asyncio.run(main())
