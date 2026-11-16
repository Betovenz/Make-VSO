import json

path_09 = r'C:\Users\Betovenz\.codex\sessions\2026\11\09\rollout-2026-11-09T18-37-06-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792_01a1c019-009b-7aa1-bc88-ec9cee01a65c.jsonl'
with open(path_09, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 1131:
            data = json.loads(line)
            p = data.get('payload', {})
            print("Payload keys:", list(p.keys()))
            # Search for styles.css content inside payload
            txt = json.dumps(p)
            print("Payload string length:", len(txt))
            # Find where Get-Content web/styles.css was executed
            pos = txt.find('web/styles.css')
            while pos != -1:
                print(f"Match at {pos}: {txt[max(0, pos-40):pos+120]}")
                pos = txt.find('web/styles.css', pos + 1)
            break
