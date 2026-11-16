import glob, json

files = glob.glob(r'C:\Users\Betovenz\.codex\sessions\2026\11\09\*.jsonl')
fpath = files[0]

with open(fpath, 'r', encoding='utf-8') as f:
    for idx in range(150):
        line = f.readline()
        if not line: break
        try:
            data = json.loads(line)
            txt = json.dumps(data)
            if 'styles.css' in txt or 'index.html' in txt:
                p = data.get('payload', {})
                name = p.get('name') or p.get('type')
                print(f"Line {idx}: {name}")
                # check if there's content or command
                call = p.get('call', {})
                if call:
                    print(f"   call: {call.get('name')} {list(call.get('arguments', {}).keys())}")
                out = p.get('output')
                if out:
                    print(f"   output len: {len(str(out))}")
                item = p.get('item', {})
                if item:
                    print(f"   item type: {item.get('type')}")
        except Exception as e:
            pass
