import subprocess, time, urllib.request, json, asyncio, websockets, base64

async def main():
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    temp_dir = rf'C:\Users\Betovenz\AppData\Local\Temp\chrome-tray-zoom-{int(time.time())}'
    proc = subprocess.Popen([
        chrome, '--headless=new', '--remote-debugging-port=9325',
        '--no-first-run', '--disable-extensions',
        f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'
    ])

    try:
        targets = []
        for _ in range(15):
            time.sleep(0.4)
            try:
                req = urllib.request.urlopen('http://127.0.0.1:9325/json', timeout=1)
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
            await asyncio.sleep(2.0)

            await send('Runtime.evaluate', {'expression': 'window.go("dropclip");'})
            await asyncio.sleep(1.0)

            # Add demo clips
            add_multi = """(async () => {
                const resp = await fetch('/demo_sample.mp4');
                const blob = await resp.blob();
                const file1 = new File([blob], 'Scene_01_Hook.mp4', { type: 'video/mp4' });
                const file2 = new File([blob], 'Scene_02_Demo.mp4', { type: 'video/mp4' });
                const file3 = new File([blob], 'Scene_03_Review.mp4', { type: 'video/mp4' });
                await addDropClipFiles([file1, file2, file3]);
            })()"""
            await send('Runtime.evaluate', {'expression': add_multi, 'awaitPromise': True})
            await asyncio.sleep(1.5)

            # Scroll into view
            await send('Runtime.evaluate', {'expression': 'document.getElementById("dropclip-footage-tray")?.scrollIntoView({block: "center"});'})
            await asyncio.sleep(0.5)

            # Set large viewport
            await send('Emulation.setDeviceMetricsOverride', {
                'width': 1440, 'height': 1600, 'deviceScaleFactor': 1, 'mobile': False
            })
            await asyncio.sleep(0.5)

            rect_expr = """(() => {
                const el = document.getElementById('dropclip-footage-tray');
                const r = el.getBoundingClientRect();
                return { x: Math.max(0, r.x), y: Math.max(0, r.y), width: r.width, height: r.height };
            })()"""
            r_resp = await send('Runtime.evaluate', {'expression': rect_expr, 'returnByValue': True})
            rect = r_resp['result']['result']['value']
            print('Rect:', rect)

            ss_resp = await send('Page.captureScreenshot', {
                'format': 'png',
                'clip': {
                    'x': rect['x'],
                    'y': rect['y'],
                    'width': rect['width'],
                    'height': rect['height'],
                    'scale': 2
                }
            })
            if 'result' in ss_resp and 'data' in ss_resp['result']:
                png_bytes = base64.b64decode(ss_resp['result']['data'])
                out_file = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\menu5_tray_closeup.png'
                with open(out_file, 'wb') as f:
                    f.write(png_bytes)
                print('Saved tray closeup screenshot:', out_file)
            else:
                print('Screenshot response error:', ss_resp)
    finally:
        proc.kill()

if __name__ == '__main__':
    asyncio.run(main())
