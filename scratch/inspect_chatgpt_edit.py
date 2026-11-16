import json

path_09 = r'C:\Users\Betovenz\.codex\sessions\2026\11\09\rollout-2026-11-09T18-37-06-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792_01a1c019-009b-7aa1-bc88-ec9cee01a65c.jsonl'
with open(path_09, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx in range(1455, 1475):
            data = json.loads(line)
            p = data.get('payload', {})
            inp = p.get('input', '')
            item = p.get('item', {})
            cmd = item.get('command')
            if inp:
                print(f"Line {idx} INP: {inp}")
            if cmd:
                print(f"Line {idx} CMD: {cmd}")
