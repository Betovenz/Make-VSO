import json

path_09 = r'C:\Users\Betovenz\.codex\sessions\2026\11\09\rollout-2026-11-09T18-37-06-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792_01a1c019-009b-7aa1-bc88-ec9cee01a65c.jsonl'

with open(path_09, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx in [989, 1171]:
            data = json.loads(line)
            item = data.get('payload', {}).get('item', {})
            cmd = item.get('command')
            agg = item.get('aggregated_output', '')
            print(f"Line {idx} CMD: {cmd}")
            print(f"   Aggregated output len: {len(agg)}")
            print(f"   Aggregated preview: {agg[:300]}")
            print(f"   Aggregated tail: {agg[-300:]}")
            with open(f'scratch/line_{idx}_agg.txt', 'w', encoding='utf-8') as out_f:
                out_f.write(agg)
