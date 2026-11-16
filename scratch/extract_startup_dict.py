import json

path_09 = r'C:\Users\Betovenz\.codex\sessions\2026\11\09\rollout-2026-11-09T18-37-06-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792_01a1c019-009b-7aa1-bc88-ec9cee01a65c.jsonl'

def find_outputs(obj, path=""):
    if isinstance(obj, dict):
        if 'aggregated_output' in obj:
            cmd = obj.get('command') or obj.get('cmd') or ''
            print(f"Found aggregated_output at {path} len={len(obj['aggregated_output'])} cmd={cmd}")
            if 'styles.css' in str(cmd) or 'index.html' in str(cmd):
                return obj['aggregated_output']
        for k, v in obj.items():
            res = find_outputs(v, f"{path}.{k}")
            if res: return res
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            res = find_outputs(item, f"{path}[{i}]")
            if res: return res
    return None

with open(path_09, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 1131:
            data = json.loads(line)
            res = find_outputs(data)
            if res:
                print("Extracted output length:", len(res))
                with open('scratch/startup_dump.txt', 'w', encoding='utf-8') as out_f:
                    out_f.write(res)
                print("Saved to scratch/startup_dump.txt successfully!")
            break
