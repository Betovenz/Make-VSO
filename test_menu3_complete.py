import asyncio
import json
import os
import subprocess
import sys
import urllib.request
import base64
import websockets

sys.stdout.reconfigure(encoding='utf-8')

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9944

async def main():
    chrome_proc = subprocess.Popen([
        CHROME_PATH,
        f"--remote-debugging-port={PORT}",
        f"--user-data-dir=C:\\tmp\\chrome_prof_{PORT}",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-first-run",
        "--window-size=1600,1200",
        "--remote-allow-origins=*",
        "http://127.0.0.1:8765"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ws_url = None
    for _ in range(25):
        await asyncio.sleep(0.3)
        try:
            req = urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list", timeout=1)
            tabs = json.loads(req.read().decode())
            for t in tabs:
                if "127.0.0.1" in t.get("url", ""):
                    ws_url = t["webSocketDebuggerUrl"]
                    break
            if ws_url:
                break
        except Exception:
            pass

    if not ws_url:
        chrome_proc.kill()
        return

    try:
        async with websockets.connect(ws_url, max_size=50_000_000) as ws:
            msg_id = 0
            async def send_cmd(method, params=None):
                nonlocal msg_id
                msg_id += 1
                curr_id = msg_id
                await ws.send(json.dumps({"id": curr_id, "method": method, "params": params or {}}))
                while True:
                    raw = await ws.recv()
                    data = json.loads(raw)
                    if data.get("id") == curr_id:
                        return data.get("result", {})

            await send_cmd("Page.enable")
            await send_cmd("Runtime.enable")
            await asyncio.sleep(2)

            # Switch to view-templates (Menu 3)
            await send_cmd("Runtime.evaluate", {
                "expression": """
                (function() {
                    const btn = document.querySelector('button[data-view="templates"]');
                    if (btn) btn.click();
                    return state.view;
                })()
                """,
                "returnByValue": True
            })
            await asyncio.sleep(1)

            # Check if there are scripts in library
            lib_info = await send_cmd("Runtime.evaluate", {
                "expression": """
                (function() {
                    const items = document.querySelectorAll('.repo-item, [id^="repo-item-"]');
                    return { count: items.length, libraryItems: state.library ? state.library.length : 0 };
                })()
                """,
                "returnByValue": True
            })
            print("Library info:", lib_info.get("result", {}).get("value"), flush=True)

            # Check export button in Menu 3
            btn_info = await send_cmd("Runtime.evaluate", {
                "expression": """
                (function() {
                    const btnExport = document.getElementById('btn-render-mp4');
                    const btnQuick = document.getElementById('btn-quick-render-top');
                    const btnVoice = document.getElementById('btn-generate-voice-sub');
                    return {
                        hasExportBtn: Boolean(btnExport),
                        exportBtnDisabled: btnExport ? btnExport.disabled : null,
                        hasQuickBtn: Boolean(btnQuick),
                        hasVoiceBtn: Boolean(btnVoice)
                    };
                })()
                """,
                "returnByValue": True
            })
            print("Button info:", btn_info.get("result", {}).get("value"), flush=True)

            # Test template switching
            switch_test = await send_cmd("Runtime.evaluate", {
                "expression": """
                (function() {
                    const errs = [];
                    window.addEventListener('error', e => errs.push(e.message));
                    for (let i = 0; i < refTemplateStyles.length; i++) {
                        const style = refTemplateStyles[i];
                        try {
                            selectTemplatePreset(style.id);
                        } catch (e) {
                            errs.push(`selectTemplatePreset ${style.id}: ${e.message}`);
                        }
                    }
                    return { errs, activePreset: state.template.refPreset };
                })()
                """,
                "returnByValue": True
            })
            print("Switch test:", switch_test.get("result", {}).get("value"), flush=True)

    finally:
        chrome_proc.terminate()
        try:
            chrome_proc.wait(timeout=2)
        except Exception:
            chrome_proc.kill()

asyncio.run(main())
