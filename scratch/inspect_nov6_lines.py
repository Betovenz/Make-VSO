import json

path_06 = r'C:\Users\Betovenz\.codex\sessions\2026\11\06\rollout-2026-11-06T18-52-33-01a1b0b4-12c3-7602-a778-e38a8c6cdab5.jsonl'
lines_to_check = [805, 807, 932, 938, 942, 944, 2106]

with open(path_06, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx in lines_to_check:
            data = json.loads(line)
            p = data.get('payload', {})
            item = p.get('item', {})
            cmd = item.get('command') or p.get('input')
            agg = item.get('aggregated_output') or ''
            print(f"Line {idx}: cmd={cmd}")
            print(f"   agg len: {len(agg)} preview: {agg[:150]}")
            if len(agg) > 10000:
                with open(f'scratch/nov6_line_{idx}.txt', 'w', encoding='utf-8') as out_f:
                    out_f.write(agg)
