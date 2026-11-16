import glob, json, os

files = glob.glob(r'C:\Users\Betovenz\.codex\sessions\2026\11\09\*.jsonl')
print("Session files found:", len(files))

for fpath in files:
    print(f"Reading {fpath} ({os.path.getsize(fpath)} bytes)...")
    with open(fpath, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            try:
                data = json.loads(line)
                # search for tools, inputs, outputs mentioning styles.css or index.html
                txt = json.dumps(data)
                if 'web/styles.css' in txt or 'web\\styles.css' in txt or 'web/index.html' in txt:
                    # check payload structure
                    role = data.get('role') or data.get('type')
                    keys = list(data.keys())
                    print(f"Line {idx}: keys={keys} role={role}")
            except Exception as e:
                pass
