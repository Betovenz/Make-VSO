import subprocess, time, urllib.request, json

print("Starting MakeVSO.exe...")
proc = subprocess.Popen(['dist\\MakeVSO.exe'])

try:
    # Wait for server to bind
    for attempt in range(15):
        time.sleep(1)
        for port in (8766, 8765, 8767):
            try:
                url = f"http://127.0.0.1:{port}"
                req = urllib.request.urlopen(f"{url}/api/scripts", timeout=1)
                if req.status == 200:
                    data = json.loads(req.read().decode('utf-8'))
                    print(f"[SUCCESS] MakeVSO.exe responded on {url} with {len(data)} scripts!")
                    break
            except Exception:
                pass
        else:
            continue
        break
    else:
        print("[FAIL] Could not connect to MakeVSO.exe within timeout.")
finally:
    print("Terminating MakeVSO.exe...")
    proc.terminate()
    try:
        proc.wait(timeout=3)
    except Exception:
        proc.kill()
    print("Test finished.")
