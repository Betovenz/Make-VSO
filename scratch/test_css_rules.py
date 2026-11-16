import asyncio, websockets, json, subprocess, time, urllib.request, sys

sys.stdout.reconfigure(encoding='utf-8')
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
temp_dir = rf"C:\Users\Betovenz\AppData\Local\Temp\chrome-rules-{int(time.time())}"

async def run():
    proc = subprocess.Popen([
        chrome, '--headless=new', '--remote-debugging-port=9422',
        '--no-first-run', '--disable-extensions',
        f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'
    ])
    try:
        await asyncio.sleep(2.0)
        req = urllib.request.urlopen('http://127.0.0.1:9422/json', timeout=1)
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

            analysis = await eval_js("""(() => {
                const stylesSheet = [...document.styleSheets].find(s => s.href && s.href.includes('styles.css'));
                if (!stylesSheet) return 'NO styles.css sheet';
                let totalRules = 0;
                let lastRule = '';
                const sampleRules = [];
                try {
                    totalRules = stylesSheet.cssRules.length;
                    for (let i = 0; i < totalRules; i++) {
                        const r = stylesSheet.cssRules[i];
                        if (r.selectorText && (r.selectorText.includes('batch') || r.selectorText.includes('dropclip'))) {
                            sampleRules.push(r.selectorText);
                        }
                    }
                    lastRule = stylesSheet.cssRules[totalRules - 1].cssText.slice(0, 100);
                } catch(e) {
                    return 'ERROR reading rules: ' + e.message;
                }
                return { totalRules, matchingCount: sampleRules.length, samples: sampleRules.slice(0, 15), lastRule };
            })()""")
            print("CSS rules analysis:", json.dumps(analysis, indent=2, ensure_ascii=False))
    finally:
        proc.kill()

asyncio.run(run())
