import asyncio, websockets, json, subprocess, time, urllib.request

async def check():
    chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
    temp_dir = rf'C:\Users\Betovenz\AppData\Local\Temp\chrome-m4-{int(time.time())}'
    proc = subprocess.Popen([chrome, '--headless=new', '--remote-debugging-port=9329', '--no-first-run', '--disable-extensions', f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'])
    try:
        time.sleep(2.0)
        req = urllib.request.urlopen('http://127.0.0.1:9329/json', timeout=2)
        targets = json.loads(req.read().decode())
        ws_url = targets[0]['webSocketDebuggerUrl']
        async with websockets.connect(ws_url) as ws:
            async def send(m, p=None):
                await ws.send(json.dumps({'id': 1, 'method': m, 'params': p or {}}))
                return json.loads(await ws.recv())
            await send('Runtime.enable')
            await send('Runtime.evaluate', {'expression': 'window.go("batch");'})
            await asyncio.sleep(1.0)
            res = await send('Runtime.evaluate', {'expression': 'typeof startBatchClipCreation', 'returnByValue': True})
            print('startBatchClipCreation type:', res.get('result', {}).get('result', {}).get('value'))
    finally:
        proc.kill()

if __name__ == '__main__':
    asyncio.run(check())
