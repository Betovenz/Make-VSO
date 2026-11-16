import json

path_07 = r'C:\Users\Betovenz\.codex\sessions\2026\11\07\rollout-2026-11-07T00-43-20-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792.jsonl'
with open(path_07, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if 'web/styles.css' in line:
            data = json.loads(line)
            txt = json.dumps(data)
            print(f"Line {idx}: len={len(txt)}")
            p = data.get('payload', {})
            item = p.get('item', {})
            cmd = item.get('command')
            if cmd:
                print(f"   cmd: {cmd}")
            agg = item.get('aggregated_output', '')
            if agg:
                print(f"   agg len: {len(agg)}")
