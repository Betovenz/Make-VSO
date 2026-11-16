import asyncio, websockets, json, subprocess, time, urllib.request, sys

sys.stdout.reconfigure(encoding='utf-8')
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
temp_dir = rf"C:\Users\Betovenz\AppData\Local\Temp\chrome-dbg3-{int(time.time())}"

async def run():
    proc = subprocess.Popen([
        chrome, '--headless=new', '--remote-debugging-port=9488',
        '--no-first-run', '--disable-extensions',
        f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'
    ])
    try:
        await asyncio.sleep(2.0)
        req = urllib.request.urlopen('http://127.0.0.1:9488/json', timeout=1)
        ws_url = json.loads(req.read().decode())[0]['webSocketDebuggerUrl']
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
            async def eval_js(expr):
                res = await send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
                return res.get('result', {}).get('result', {}).get('value')

            info = await eval_js("""(() => {
                const vb = document.querySelector('#view-batch');
                if (!vb) return 'NO #view-batch';
                return {
                    id: vb.id,
                    className: vb.className,
                    childrenCount: vb.children.length,
                    innerHTMLPreview: vb.innerHTML.slice(0, 300)
                };
            })()""")
            print("view-batch DOM info:", info)
    finally:
        proc.kill()

asyncio.run(run())
