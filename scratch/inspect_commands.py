import glob, json

files = glob.glob(r'C:\Users\Betovenz\.codex\sessions\2026\11\09\*.jsonl')
fpath = files[0]

with open(fpath, 'r', encoding='utf-8') as f:
    for idx in range(150):
        line = f.readline()
        if not line: break
        data = json.loads(line)
        p = data.get('payload', {})
        if 'call' in p:
            print(f"Line {idx} CALL: {p['call'].get('name')} {p['call'].get('arguments')}")
        if 'cmd' in p:
            print(f"Line {idx} CMD: {p['cmd']}")
        if p.get('type') == 'CommandExecution':
            print(f"Line {idx} CMD_EXEC: {p.get('command')}")
