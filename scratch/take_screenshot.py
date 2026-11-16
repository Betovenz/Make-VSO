import subprocess, time, urllib.request, json, asyncio, websockets, base64

async def main():
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    temp_dir = rf'C:\Users\Betovenz\AppData\Local\Temp\chrome-shot-{int(time.time())}'
    proc = subprocess.Popen([
        chrome, '--headless=new', '--remote-debugging-port=9320',
        '--no-first-run', '--disable-extensions',
        f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'
    ])

    try:
        targets = []
        for _ in range(12):
            time.sleep(0.4)
            try:
                req = urllib.request.urlopen('http://127.0.0.1:9320/json', timeout=1)
                targets = json.loads(req.read().decode())
                if targets:
                    break
            except Exception:
                pass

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

            await asyncio.sleep(1.2)
            await send('Runtime.evaluate', {
                'expression': 'document.querySelector("[data-view=\\"batch\\"]")?.click();'
            })
            await asyncio.sleep(0.8)

            # Scroll down to section 3 and 4
            await send('Runtime.evaluate', {
                'expression': 'window.scrollTo(0, 520);'
            })
            await asyncio.sleep(0.5)

            # Screenshot
            await send('Emulation.setDeviceMetricsOverride', {
                'width': 1440, 'height': 950, 'deviceScaleFactor': 1, 'mobile': False
            })
            ss_resp = await send('Page.captureScreenshot', {'format': 'png'})
            png_bytes = base64.b64decode(ss_resp['result']['data'])
            out_file = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\menu4_batch_custom_footage_verified.png'
            with open(out_file, 'wb') as f:
                f.write(png_bytes)
            print('Wrote screenshot:', out_file)
    finally:
        proc.kill()

asyncio.run(main())
