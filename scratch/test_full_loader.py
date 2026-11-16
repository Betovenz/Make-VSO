import os, sys, zlib, marshal, base64, subprocess, time, urllib.request
from pathlib import Path
from cryptography.fernet import Fernet

server_source = Path("server.py").read_text(encoding="utf-8")
code_obj = compile(server_source, "<make_vso_core>", "exec")
compressed = zlib.compress(marshal.dumps(code_obj), 9)

key = Fernet.generate_key()
cipher = Fernet(key)
payload = cipher.encrypt(compressed)

# Split key into 3 parts
k1 = key[:14]
k2 = key[14:28]
k3 = key[28:]

loader_code = f"""# -*- coding: utf-8 -*-
import sys, os, io, wave, re, json, time, uuid, hashlib, subprocess, tempfile, threading, webbrowser, base64, random
from pathlib import Path
from urllib.parse import urlparse, parse_qs, quote, unquote
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import imageio_ffmpeg
try:
    import edge_tts
except ImportError:
    pass
try:
    import gtts
except ImportError:
    pass
try:
    from google import genai
    from google.genai import types
except ImportError:
    pass
import zlib, marshal
from cryptography.fernet import Fernet

_K1 = {repr(k1)}
_K2 = {repr(k2)}
_K3 = {repr(k3)}
_PAYLOAD = {repr(payload)}

def _launch():
    try:
        key = _K1 + _K2 + _K3
        f = Fernet(key)
        raw = zlib.decompress(f.decrypt(_PAYLOAD))
        code = marshal.loads(raw)
        del raw, key
        g = globals()
        g['__file__'] = os.path.abspath(__file__)
        exec(code, g)
    except Exception as err:
        print("[Fatal] Launch failed:", err)
        sys.exit(1)

if __name__ == '__main__':
    _launch()
"""

test_loader_path = Path("scratch/test_loader_server.py")
test_loader_path.write_text(loader_code, encoding="utf-8")
print(f"Wrote loader to {test_loader_path} (size: {len(loader_code):,} bytes)")

# Test running the loader in a subprocess
proc = subprocess.Popen([sys.executable, str(test_loader_path)])
try:
    connected = False
    for i in range(10):
        time.sleep(1)
        for p in (8765, 8766, 8767):
            try:
                res = urllib.request.urlopen(f"http://127.0.0.1:{p}/api/scripts", timeout=1)
                if res.status == 200:
                    data = res.read().decode('utf-8')
                    print(f"[SUCCESS] Loader running! Responded on port {p} with {len(data)} bytes of scripts data!")
                    connected = True
                    break
            except Exception:
                pass
        if connected:
            break
    if not connected:
        print("[FAIL] Could not connect to loader server.")
finally:
    proc.terminate()
    try:
        proc.wait(timeout=3)
    except Exception:
        proc.kill()
    print("Test server terminated.")
