import json

path_06 = r'C:\Users\Betovenz\.codex\sessions\2026\11\06\rollout-2026-11-06T18-52-33-01a1b0b4-12c3-7602-a778-e38a8c6cdab5.jsonl'

with open(path_06, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 805:
            data = json.loads(line)
            inp = data.get('payload', {}).get('input', '')
            marker = '*** Add File: web/styles.css\\n+'
            start = inp.find(marker)
            if start != -1:
                start += len(marker)
                end = inp.find('\\n*** End Patch', start)
                css_raw = inp[start:end]
                # unescape \n and + at line starts
                css_lines = []
                for l in css_raw.split('\\n'):
                    if l.startswith('+'):
                        css_lines.append(l[1:])
                    else:
                        css_lines.append(l)
                full_css = '\n'.join(css_lines)
                with open('scratch/css_base_nov6.css', 'w', encoding='utf-8') as out_f:
                    out_f.write(full_css)
                print("Written scratch/css_base_nov6.css, length:", len(full_css))
            break
