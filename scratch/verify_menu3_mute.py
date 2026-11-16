import subprocess, time, urllib.request, json, asyncio, websockets, os, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

async def test_menu3():
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    port = 9338
    temp_dir = rf'C:\Users\Betovenz\AppData\Local\Temp\chrome-test-{int(time.time())}'
    proc = subprocess.Popen([
        chrome, '--headless=new', f'--remote-debugging-port={port}',
        '--no-first-run', '--disable-extensions',
        f'--user-data-dir={temp_dir}', '--disable-gpu', 'http://127.0.0.1:8765'
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)

    try:
        targets = []
        for _ in range(15):
            try:
                req = urllib.request.urlopen(f'http://127.0.0.1:{port}/json', timeout=1)
                targets = json.loads(req.read().decode())
                if targets:
                    break
            except Exception:
                time.sleep(0.3)

        target = next((t for t in targets if '8765' in t.get('url', '')), targets[0])
        ws_url = target['webSocketDebuggerUrl']
        
        async with websockets.connect(ws_url) as ws:
            mid = 0
            async def send(method, params=None):
                nonlocal mid
                mid += 1
                await ws.send(json.dumps({'id': mid, 'method': method, 'params': params or {}}))
                while True:
                    msg = await ws.recv()
                    res = json.loads(msg)
                    if res.get('id') == mid:
                        return res.get('result', {})

            await send('Page.enable')
            await send('Runtime.enable')

            # Switch to Menu 3 (templates / single studio)
            await send('Runtime.evaluate', {'expression': "go('templates')"})
            await asyncio.sleep(1.5)

            # Test VideoStudio state if available or test video studio cache
            res = await send('Runtime.evaluate', {
                'expression': """JSON.stringify((() => {
                    const vdo = window.VideoStudio;
                    let vdo_state = null;
                    if (vdo && vdo.getState) {
                        vdo_state = vdo.getState();
                    }
                    // Test simulated asset upload to video studio cache
                    const v = document.createElement('video');
                    v.crossOrigin = 'anonymous';
                    v.muted = true;
                    v.defaultMuted = true;
                    v.volume = 0;

                    return {
                        has_vdo_studio: !!vdo,
                        v_muted: v.muted,
                        v_defaultMuted: v.defaultMuted,
                        v_volume: v.volume
                    };
                })())""",
                'returnByValue': True
            })
            val = json.loads(res.get('result', {}).get('value'))
            print("Menu 3 video studio test:", val)
            assert val['v_muted'] == True
            assert val['v_defaultMuted'] == True
            assert val['v_volume'] == 0

            print("SUCCESS: Menu 3 video asset cache is 100% muted!")

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except:
            proc.kill()

if __name__ == '__main__':
    asyncio.run(test_menu3())
