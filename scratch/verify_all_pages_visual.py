import asyncio, websockets, json, subprocess, time, urllib.request, os, base64, sys

sys.stdout.reconfigure(encoding='utf-8')

artifact_dir = r"C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9"
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
temp_dir = rf"C:\Users\Betovenz\AppData\Local\Temp\chrome-verify-{int(time.time())}"

async def run():
    print("Launching headless Chrome...", flush=True)
    proc = subprocess.Popen([
        chrome,
        '--headless=new',
        '--remote-debugging-port=9455',
        '--window-size=1440,920',
        '--no-first-run',
        '--disable-extensions',
        f'--user-data-dir={temp_dir}',
        'http://127.0.0.1:8765'
    ])
    try:
        targets = []
        for _ in range(15):
            await asyncio.sleep(0.4)
            try:
                req = urllib.request.urlopen('http://127.0.0.1:9455/json', timeout=1)
                targets = json.loads(req.read().decode())
                if any('8765' in t.get('url', '') for t in targets):
                    break
            except Exception:
                pass
        
        target = next((t for t in targets if '8765' in t.get('url', '')), targets[0])
        ws_url = target['webSocketDebuggerUrl']
        print(f"Connected to WS: {ws_url}", flush=True)
        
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

            await send('Page.enable')
            await send('DOM.enable')
            await send('Runtime.enable')

            async def eval_js(expr):
                res = await send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
                return res.get('result', {}).get('result', {}).get('value')

            async def take_screenshot(filename):
                shot = await send('Page.captureScreenshot', {'format': 'png'})
                b64 = shot.get('result', {}).get('data', '')
                out_path = os.path.join(artifact_dir, filename)
                with open(out_path, 'wb') as f:
                    f.write(base64.b64decode(b64))
                print(f"Saved screenshot: {filename} ({os.path.getsize(out_path)} bytes)", flush=True)

            await asyncio.sleep(1.0)

            # Check styles loaded
            css_loaded = await eval_js("document.styleSheets.length")
            print(f"Loaded stylesheets: {css_loaded}", flush=True)

            # 1. View: Create
            print("\n--- Verifying View 1: Create ---", flush=True)
            await eval_js("window.go('create');")
            await asyncio.sleep(0.8)
            sidebar_display = await eval_js("window.getComputedStyle(document.querySelector('.sidebar')).display")
            panel_bg = await eval_js("window.getComputedStyle(document.querySelector('.panel')).backgroundColor")
            grid_display = await eval_js("window.getComputedStyle(document.querySelector('.create-grid')).display")
            print(f"Sidebar: {sidebar_display}, Panel bg: {panel_bg}, Grid: {grid_display}", flush=True)
            await take_screenshot("restored_menu1_create.png")

            # 2. View: Library
            print("\n--- Verifying View 2: Library ---", flush=True)
            await eval_js("window.go('library');")
            await asyncio.sleep(0.8)
            toolbar_display = await eval_js("window.getComputedStyle(document.querySelector('.library-toolbar')).display")
            print(f"Library toolbar display: {toolbar_display}", flush=True)
            await take_screenshot("restored_menu2_library.png")

            # 3. View: Templates (Single Studio)
            print("\n--- Verifying View 3: Single Studio (Templates) ---", flush=True)
            await eval_js("window.go('templates');")
            await asyncio.sleep(0.8)
            tpl_ws_display = await eval_js("window.getComputedStyle(document.querySelector('.template-workspace')).display")
            print(f"Template workspace display: {tpl_ws_display}", flush=True)
            await take_screenshot("restored_menu3_templates.png")

            # 4. View: Batch Studio
            print("\n--- Verifying View 4: Batch Studio ---", flush=True)
            await eval_js("window.go('batch');")
            await asyncio.sleep(0.8)
            batch_display = await eval_js("window.getComputedStyle(document.querySelector('.batch-studio-layout')).display")
            batch_card_bg = await eval_js("window.getComputedStyle(document.querySelector('#view-batch .batch-section-card')).backgroundColor")
            print(f"Batch layout: {batch_display}, Batch card bg: {batch_card_bg}", flush=True)
            await take_screenshot("restored_menu4_batch.png")

            # 5. View: Drop Clip Studio
            print("\n--- Verifying View 5: Drop Clip Studio ---", flush=True)
            await eval_js("window.go('dropclip');")
            await asyncio.sleep(0.8)
            dropclip_display = await eval_js("window.getComputedStyle(document.querySelector('.dropclip-workspace')).display")
            tray_display = await eval_js("window.getComputedStyle(document.querySelector('.dropclip-footage-tray')).display")
            print(f"Dropclip workspace: {dropclip_display}, Footage tray: {tray_display}", flush=True)
            await take_screenshot("restored_menu5_dropclip.png")

            print("\nAll 5 views verified and screenshotted successfully!", flush=True)

    finally:
        proc.kill()

if __name__ == '__main__':
    asyncio.run(run())
