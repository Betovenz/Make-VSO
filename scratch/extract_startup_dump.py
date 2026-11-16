import json

path_09 = r'C:\Users\Betovenz\.codex\sessions\2026\11\09\rollout-2026-11-09T18-37-06-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792_01a1c019-009b-7aa1-bc88-ec9cee01a65c.jsonl'
with open(path_09, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 1131:
            data = json.loads(line)
            txt = json.dumps(data)
            # Find aggregated_output at 6322636
            start = txt.find('"aggregated_output":"', 6322000)
            if start != -1:
                start += len('"aggregated_output":"')
                end = txt.find('"', start)
                print("Aggregated output found! len =", end - start)
                content = json.loads('"' + txt[start:end] + '"')
                print("Content unescaped len:", len(content))
                # Check what content contains
                print("Content preview:", content[:300])
                print("Content tail:", content[-300:])
                with open('scratch/startup_dump.txt', 'w', encoding='utf-8') as out_f:
                    out_f.write(content)
                print("Saved to scratch/startup_dump.txt")
            break
