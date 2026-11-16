import json

path_06 = r'C:\Users\Betovenz\.codex\sessions\2026\11\06\rollout-2026-11-06T18-52-33-01a1b0b4-12c3-7602-a778-e38a8c6cdab5.jsonl'
with open(path_06, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 2004:
            data = json.loads(line)
            item = data.get('payload', {}).get('item', {})
            print("Item keys:", list(item.keys()))
            cmd = item.get('command')
            print("Command:", str(cmd)[:200])
            res = item.get('result') or item.get('output')
            print("Result/Output type:", type(res), "len:", len(str(res)))
            agg = item.get('aggregated_output')
            if agg:
                print("Aggregated output len:", len(agg), "preview:", agg[:150])
            break
