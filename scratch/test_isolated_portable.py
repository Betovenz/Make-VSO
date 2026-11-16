import os, shutil, subprocess, time, urllib.request

temp_dir = os.path.expandvars(r"%TEMP%\TestMakeVSOIsolated")
if os.path.exists(temp_dir):
    shutil.rmtree(temp_dir, ignore_errors=True)
os.makedirs(temp_dir, exist_ok=True)

exe_src = os.path.abspath(r"dist\MakeVSO.exe")
exe_dst = os.path.join(temp_dir, "MakeVSO.exe")
shutil.copy2(exe_src, exe_dst)
print(f"Copied standalone MakeVSO.exe to {temp_dir}")

proc = subprocess.Popen([exe_dst], cwd=temp_dir)
try:
    success = False
    for attempt in range(12):
        time.sleep(1)
        for port in (8765, 8766, 8767):
            try:
                url = f"http://127.0.0.1:{port}"
                req = urllib.request.urlopen(f"{url}/index.html", timeout=1)
                if req.status == 200:
                    html = req.read().decode('utf-8', errors='ignore')
                    if "Make VSO" in html:
                        print(f"[VERIFIED] MakeVSO.exe runs 100% standalone in isolated folder! Port: {port}, HTML length: {len(html)}")
                        success = True
                        break
            except Exception:
                pass
        if success:
            break
    if not success:
        print("[FAIL] Could not verify standalone run")
finally:
    proc.terminate()
    try:
        proc.wait(timeout=3)
    except Exception:
        proc.kill()
    shutil.rmtree(temp_dir, ignore_errors=True)
    print("Isolated test completed & cleaned up.")
