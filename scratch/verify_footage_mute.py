import subprocess, time, urllib.request, json, asyncio, websockets, os, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

async def test_footage_playback():
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    port = 9337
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

            # Switch to Menu 5
            await send('Runtime.evaluate', {'expression': "go('dropclip')"})
            await asyncio.sleep(1)

            # Test adding a mock video and calling applyActiveDropClipFootage
            res = await send('Runtime.evaluate', {
                'expression': """JSON.stringify((() => {
                    // Simulate footage item
                    dropclipFootageList = [{
                        id: 'test_1',
                        name: 'sample_video.mp4',
                        url: '/demo_sample.mp4',
                        duration: 10,
                        width: 1080,
                        height: 1920,
                        isSelected: true
                    }];
                    dropclipActiveClipIndex = 0;
                    applyActiveDropClipFootage();
                    renderDropClipFootageStrip();

                    const player = document.getElementById('dropclip-video-player');
                    const stripVid = document.querySelector('.footage-thumb-video');

                    return {
                        player_muted: player.muted,
                        player_defaultMuted: player.defaultMuted,
                        player_volume: player.volume,
                        strip_muted: stripVid ? stripVid.muted : null,
                        strip_volume: stripVid ? stripVid.volume : null
                    };
                })())""",
                'returnByValue': True
            })
            val = json.loads(res.get('result', {}).get('value'))
            print("Menu 5 active footage playback test:", val)
            assert val['player_muted'] == True
            assert val['player_defaultMuted'] == True
            assert val['player_volume'] == 0
            assert val['strip_muted'] == True
            assert val['strip_volume'] == 0

            print("SUCCESS: Menu 5 footage is 100% muted during preview and in footage strip!")

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except:
            proc.kill()

if __name__ == '__main__':
    asyncio.run(test_footage_playback())
