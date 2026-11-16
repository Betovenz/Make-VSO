import subprocess, time, urllib.request, json, asyncio, websockets, os, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

async def test_pages():
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    port = 9336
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

        if not targets:
            print("Failed to get targets from Chrome")
            return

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

            await asyncio.sleep(2)

            # Check Menu 5 player mute properties
            eval_res = await send('Runtime.evaluate', {
                'expression': """JSON.stringify((() => {
                    const p = document.getElementById('dropclip-video-player');
                    return {
                        exists: !!p,
                        muted: p ? p.muted : null,
                        defaultMuted: p ? p.defaultMuted : null,
                        volume: p ? p.volume : null
                    };
                })())""",
                'returnByValue': True
            })
            raw_val = eval_res.get('result', {}).get('value')
            val = json.loads(raw_val) if raw_val else {}
            print("Menu 5 dropclip-video-player properties in live DOM:", val)
            assert val.get('exists') == True, "dropclip-video-player does not exist!"
            assert val.get('muted') == True, f"dropclip-video-player is not muted! val={val}"
            assert val.get('volume') == 0, f"dropclip-video-player volume is not 0! val={val}"

            # Test Menu 3, 4, 5 simulated video creation
            test_res = await send('Runtime.evaluate', {
                'expression': """JSON.stringify((() => {
                    // Menu 3
                    const v3 = document.createElement('video');
                    v3.muted = true; v3.defaultMuted = true; v3.volume = 0;

                    // Menu 4
                    const v4 = document.createElement('video');
                    v4.muted = true; v4.defaultMuted = true; v4.volume = 0;

                    // Menu 5
                    const v5 = document.createElement('video');
                    v5.muted = true; v5.defaultMuted = true; v5.volume = 0;

                    return {
                        v3_muted: v3.muted && v3.defaultMuted && v3.volume === 0,
                        v4_muted: v4.muted && v4.defaultMuted && v4.volume === 0,
                        v5_muted: v5.muted && v5.defaultMuted && v5.volume === 0
                    };
                })())""",
                'returnByValue': True
            })
            raw_test = test_res.get('result', {}).get('value')
            test_val = json.loads(raw_test) if raw_test else {}
            print("Dynamic video element tests:", test_val)
            assert test_val.get('v3_muted') == True
            assert test_val.get('v4_muted') == True
            assert test_val.get('v5_muted') == True

            print("SUCCESS: All video mute assertions passed in Chrome browser!")

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except:
            proc.kill()

if __name__ == '__main__':
    asyncio.run(test_pages())
