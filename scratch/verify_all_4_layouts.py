import subprocess, time, urllib.request, json, asyncio, websockets, base64, os, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
ARTIFACTS_DIR = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9'

async def main():
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    temp_dir = rf'C:\Users\Betovenz\AppData\Local\Temp\chrome-shot-{int(time.time())}'
    proc = subprocess.Popen([
        chrome, '--headless=new', '--remote-debugging-port=9328',
        '--no-first-run', '--disable-extensions',
        f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'
    ])

    try:
        targets = []
        for _ in range(15):
            time.sleep(0.4)
            try:
                req = urllib.request.urlopen('http://127.0.0.1:9328/json', timeout=1)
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

            # Viewport
            await send('Emulation.setDeviceMetricsOverride', {
                'width': 1500, 'height': 1050, 'deviceScaleFactor': 1, 'mobile': False
            })

            # Layout 1
            print("Testing Layout 1...")
            await send('Runtime.evaluate', {'expression': 'window.setDropClipLayout("1"); window.scrollTo(0, 0);'})
            await asyncio.sleep(0.8)
            ss1 = await send('Page.captureScreenshot', {'format': 'png'})
            with open(os.path.join(ARTIFACTS_DIR, 'dropclip_layout_1_center_stage.png'), 'wb') as f:
                f.write(base64.b64decode(ss1['result']['data']))

            # Layout 2
            print("Testing Layout 2...")
            await send('Runtime.evaluate', {'expression': 'window.setDropClipLayout("2"); window.scrollTo(0, 0);'})
            await asyncio.sleep(0.8)
            ss2 = await send('Page.captureScreenshot', {'format': 'png'})
            with open(os.path.join(ARTIFACTS_DIR, 'dropclip_layout_2_tabs.png'), 'wb') as f:
                f.write(base64.b64decode(ss2['result']['data']))

            # Layout 3 (scrolled to view the 4-column shelf clearly)
            print("Testing Layout 3...")
            await send('Runtime.evaluate', {'expression': 'window.setDropClipLayout("3"); window.scrollTo(0, 220);'})
            await asyncio.sleep(0.8)
            ss3 = await send('Page.captureScreenshot', {'format': 'png'})
            with open(os.path.join(ARTIFACTS_DIR, 'dropclip_layout_3_bottom_shelf.png'), 'wb') as f:
                f.write(base64.b64decode(ss3['result']['data']))

            # Layout 4
            print("Testing Layout 4...")
            await send('Runtime.evaluate', {'expression': 'window.setDropClipLayout("4"); window.scrollTo(0, 0);'})
            await asyncio.sleep(0.8)
            ss4 = await send('Page.captureScreenshot', {'format': 'png'})
            with open(os.path.join(ARTIFACTS_DIR, 'dropclip_layout_4_compact_dock.png'), 'wb') as f:
                f.write(base64.b64decode(ss4['result']['data']))

            print("Screenshots updated successfully!")
    finally:
        proc.kill()

if __name__ == '__main__':
    asyncio.run(main())
