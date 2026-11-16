import json

path_06 = r'C:\Users\Betovenz\.codex\sessions\2026\11\06\rollout-2026-11-06T18-52-33-01a1b0b4-12c3-7602-a778-e38a8c6cdab5.jsonl'
with open(path_06, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 2004:
            data = json.loads(line)
            item = data.get('payload', {}).get('item', {})
            agg = item.get('aggregated_output', '')
            print("Aggregated output total length:", len(agg))
            # Split where Get-Content web/styles.css starts
            # Usually powershell output separates them or index.html ends with </html>
            html_end = agg.find('</html>')
            if html_end != -1:
                print("HTML ends at:", html_end)
                rest = agg[html_end+7:]
                print("Rest length:", len(rest))
                print("Rest preview:", rest[:200])
            break
