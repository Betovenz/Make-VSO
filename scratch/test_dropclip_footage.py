import subprocess, time, urllib.request, json, asyncio, websockets, base64, sys

async def main():
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    temp_dir = rf'C:\Users\Betovenz\AppData\Local\Temp\chrome-menu5-footage-{int(time.time())}'
    proc = subprocess.Popen([
        chrome, '--headless=new', '--remote-debugging-port=9323',
        '--no-first-run', '--disable-extensions',
        f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'
    ])

    try:
        targets = []
        for _ in range(15):
            time.sleep(0.4)
            try:
                req = urllib.request.urlopen('http://127.0.0.1:9323/json', timeout=1)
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

            # Navigate to dropclip
            await send('Runtime.evaluate', {
                'expression': 'window.go("dropclip");'
            })
            await asyncio.sleep(1.5)

            # Check status of Menu 5 elements
            check_script = """(() => {
                const tray = document.getElementById('dropclip-footage-tray');
                const strip = document.getElementById('dropclip-footage-strip');
                const badge = document.getElementById('dropclip-footage-count-badge');
                const player = document.getElementById('dropclip-video-player');
                const stripItems = document.querySelectorAll('#dropclip-strip-items .dropclip-footage-item');
                return {
                    hasTray: !!tray,
                    hasStrip: !!strip,
                    badgeText: badge ? badge.textContent : null,
                    playerSrc: player ? player.src : null,
                    stripItemsCount: stripItems.length,
                    footageListLen: typeof dropclipFootageList !== 'undefined' ? dropclipFootageList.length : -1,
                    activeClipIndex: typeof dropclipActiveClipIndex !== 'undefined' ? dropclipActiveClipIndex : -1
                };
            })()"""

            res = await send('Runtime.evaluate', {
                'expression': check_script,
                'returnByValue': True
            })
            data = res['result']['result'].get('value')
            sys.stdout.buffer.write((json.dumps(data, ensure_ascii=False) + '\n').encode('utf-8'))

            # Set viewport to capture full Card 1 & footage tray
            await send('Emulation.setDeviceMetricsOverride', {
                'width': 1440, 'height': 1200, 'deviceScaleFactor': 1, 'mobile': False
            })
            await asyncio.sleep(0.5)

            ss_resp = await send('Page.captureScreenshot', {'format': 'png'})
            png_bytes = base64.b64decode(ss_resp['result']['data'])
            out_file = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\menu5_footage_tray_initial.png'
            with open(out_file, 'wb') as f:
                f.write(png_bytes)
            print('Saved initial screenshot:', out_file)

            # Now test clicking "+ เพิ่มวิดีโอ (Demo)" or adding multiple demo clips to tray to test strip scrolling & multiple items
            add_multi_test = """(async () => {
                // Fetch demo blob and add multiple clips to test multi-footage tray
                const resp = await fetch('/demo_sample.mp4');
                const blob = await resp.blob();
                const file1 = new File([blob], 'Clip_01_Intro_Hook.mp4', { type: 'video/mp4' });
                const file2 = new File([blob], 'Clip_02_Product_Angle.mp4', { type: 'video/mp4' });
                const file3 = new File([blob], 'Clip_03_Customer_Review.mp4', { type: 'video/mp4' });
                const file4 = new File([blob], 'Clip_04_Call_To_Action.mp4', { type: 'video/mp4' });
                await addDropClipFiles([file1, file2, file3, file4]);
                return {
                    newListLen: dropclipFootageList.length,
                    stripTilesCount: document.querySelectorAll('#dropclip-strip-items .dropclip-footage-item').length,
                    badgeText: document.getElementById('dropclip-footage-count-badge')?.textContent
                };
            })()"""

            res_add = await send('Runtime.evaluate', {
                'expression': add_multi_test,
                'awaitPromise': True,
                'returnByValue': True
            })
            add_data = res_add['result']['result'].get('value')
            sys.stdout.buffer.write((json.dumps(add_data, ensure_ascii=False) + '\n').encode('utf-8'))

            await asyncio.sleep(1.0)

            # Capture second screenshot with multi-footage items in the tray!
            ss_resp2 = await send('Page.captureScreenshot', {'format': 'png'})
            png_bytes2 = base64.b64decode(ss_resp2['result']['data'])
            out_file2 = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\menu5_footage_tray_multiclips.png'
            with open(out_file2, 'wb') as f:
                f.write(png_bytes2)
            print('Saved multiclips screenshot:', out_file2)

    finally:
        proc.kill()

if __name__ == '__main__':
    asyncio.run(main())
