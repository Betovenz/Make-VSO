import json

path_06 = r'C:\Users\Betovenz\.codex\sessions\2026\11\06\rollout-2026-11-06T18-52-33-01a1b0b4-12c3-7602-a778-e38a8c6cdab5.jsonl'
with open(path_06, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 2004:
            data = json.loads(line)
            agg = data.get('payload', {}).get('item', {}).get('aggregated_output', '')
            # Find :root in agg
            pos = agg.find(':root')
            print("Found :root at:", pos)
            if pos != -1:
                css_part = agg[pos:]
                print("CSS length:", len(css_part))
                print("CSS preview:", css_part[:300])
                print("CSS tail:", css_part[-300:])
            break
