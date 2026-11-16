import asyncio, websockets, json, subprocess, time, urllib.request, sys

sys.stdout.reconfigure(encoding='utf-8')
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
temp_dir = rf"C:\Users\Betovenz\AppData\Local\Temp\chrome-dbg5-{int(time.time())}"

async def run():
    proc = subprocess.Popen([
        chrome, '--headless=new', '--remote-debugging-port=9433',
        '--window-size=1440,920',
        '--no-first-run', '--disable-extensions',
        f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'
    ])
    try:
        await asyncio.sleep(2.0)
        req = urllib.request.urlopen('http://127.0.0.1:9433/json', timeout=1)
        targets = json.loads(req.read().decode())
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
            async def eval_js(expr):
                res = await send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
                return res.get('result', {}).get('result', {}).get('value')

            await eval_js("window.go('batch');")
            rules = await eval_js("""(() => {
                const el = document.querySelector('#view-batch .batch-studio-layout');
                if (!el) return 'NO EL';
                const matched = [];
                for (const sheet of document.styleSheets) {
                    try {
                        for (const rule of sheet.cssRules) {
                            if (rule.selectorText && rule.selectorText.includes('batch-studio-layout')) {
                                matched.push({ sel: rule.selectorText, css: rule.cssText });
                            }
                        }
                    } catch(e) {}
                }
                const cs = window.getComputedStyle(el);
                return { matched, display: cs.display, gridCols: cs.gridTemplateColumns };
            })()""")
            print("Batch layout CSS analysis:", json.dumps(rules, indent=2, ensure_ascii=False))
    finally:
        proc.kill()

asyncio.run(run())
