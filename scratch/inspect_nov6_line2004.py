import json

path_06 = r'C:\Users\Betovenz\.codex\sessions\2026\11\06\rollout-2026-11-06T18-52-33-01a1b0b4-12c3-7602-a778-e38a8c6cdab5.jsonl'
with open(path_06, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 2004:
            data = json.loads(line)
            txt = json.dumps(data)
            print("Line 2004 len:", len(txt))
            p = data.get('payload', {})
            print("Payload keys:", list(p.keys()))
            out = p.get('output', '')
            if isinstance(out, list):
                for item in out:
                    t = item.get('text', '')
                    print("Output item text len:", len(t), "preview:", t[:100])
            elif isinstance(out, str):
                print("Output str len:", len(out), "preview:", out[:100])
            break
