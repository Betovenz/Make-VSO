import subprocess, time, urllib.request, json, asyncio, websockets, base64, os, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
ARTIFACTS_DIR = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9'

async def main():
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    temp_dir = rf'C:\Users\Betovenz\AppData\Local\Temp\chrome-shot-{int(time.time())}'
    proc = subprocess.Popen([
        chrome, '--headless=new', '--remote-debugging-port=9338',
        '--no-first-run', '--disable-extensions',
        f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'
    ])

    try:
        targets = []
        for _ in range(15):
            time.sleep(0.4)
            try:
                req = urllib.request.urlopen('http://127.0.0.1:9338/json', timeout=1)
                targets = json.loads(req.read().decode())
                if targets:
                    break
            except Exception:
                pass

        target = next((t for t in targets if '8765' in t.get('url', '')), targets[0])
        async with websockets.connect(target['webSocketDebuggerUrl'], max_size=50_000_000) as ws:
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
            await asyncio.sleep(0.8)
            await send('Runtime.evaluate', {'expression': 'document.querySelector("[data-view=\\"dropclip\\"]")?.click();'})
            await asyncio.sleep(0.8)
            # Switch to Layout 2 and click Tab 2
            await send('Runtime.evaluate', {
                'expression': 'window.setDropClipLayout("2"); document.querySelector("[data-step-tab=\\"2\\"]")?.click();'
            })
            await asyncio.sleep(0.8)
            ss = await send('Page.captureScreenshot', {'format': 'png'})
            with open(os.path.join(ARTIFACTS_DIR, 'dropclip_layout_2_tab2.png'), 'wb') as f:
                f.write(base64.b64decode(ss['result']['data']))
            print("Captured Layout 2 Tab 2 screenshot!")
    finally:
        proc.kill()

if __name__ == '__main__':
    asyncio.run(main())
