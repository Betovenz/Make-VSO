import json

path_09 = r'C:\Users\Betovenz\.codex\sessions\2026\11\09\rollout-2026-11-09T18-37-06-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792_01a1c019-009b-7aa1-bc88-ec9cee01a65c.jsonl'
with open(path_09, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx in [1030, 1077, 1086, 1100, 1131]:
            data = json.loads(line)
            txt = json.dumps(data)
            print(f"Index {idx}: type={data.get('type')} keys={list(data.keys())} len={len(txt)}")
            # Search where styles.css appears
            pos = txt.find('web/styles.css')
            if pos != -1:
                print(f"   snippet around web/styles.css: {txt[max(0, pos-50):pos+150]}")
