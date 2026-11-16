import json

path_07 = r'C:\Users\Betovenz\.codex\sessions\2026\11\07\rollout-2026-11-07T00-43-20-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792.jsonl'
with open(path_07, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 32:
            data = json.loads(line)
            agg = data.get('payload', {}).get('item', {}).get('aggregated_output', '')
            with open('scratch/nov7_line32.txt', 'w', encoding='utf-8') as out_f:
                out_f.write(agg)
            print("Successfully written scratch/nov7_line32.txt, length:", len(agg))
            break
