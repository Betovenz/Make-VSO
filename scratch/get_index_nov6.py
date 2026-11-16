import json, difflib

# Let's inspect index.html in rollout Nov 6 vs current web/index.html
path_06 = r'C:\Users\Betovenz\.codex\sessions\2026\11\06\rollout-2026-11-06T18-52-33-01a1b0b4-12c3-7602-a778-e38a8c6cdab5.jsonl'
with open(path_06, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 2004:
            data = json.loads(line)
            agg = data.get('payload', {}).get('item', {}).get('aggregated_output', '')
            p_html = agg.find('</html>')
            if p_html != -1:
                html_06 = agg[:p_html+7]
                with open('scratch/index_nov6.html', 'w', encoding='utf-8') as f_out:
                    f_out.write(html_06)
                print("Wrote scratch/index_nov6.html, len:", len(html_06))
            break
