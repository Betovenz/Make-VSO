import subprocess, time, urllib.request, json

chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
temp_dir = rf'C:\Users\Betovenz\AppData\Local\Temp\chrome-test-{int(time.time())}'
proc = subprocess.Popen([chrome, '--headless=new', '--remote-debugging-port=9317', f'--user-data-dir={temp_dir}', 'http://127.0.0.1:8765'])

try:
    for _ in range(10):
        time.sleep(0.5)
        try:
            req = urllib.request.urlopen('http://127.0.0.1:9317/json', timeout=1)
            targets = json.loads(req.read().decode())
            print('Success targets:', len(targets), targets[0]['title'])
            break
        except Exception as e:
            pass
finally:
    proc.kill()
