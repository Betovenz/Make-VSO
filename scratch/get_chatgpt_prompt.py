import json, sys
sys.stdout.reconfigure(encoding='utf-8')

path_09 = r'C:\Users\Betovenz\.codex\sessions\2026\11\09\rollout-2026-11-09T18-37-06-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792_01a1c019-009b-7aa1-bc88-ec9cee01a65c.jsonl'
with open(path_09, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        data = json.loads(line)
        p = data.get('payload', {})
        t = data.get('type')
        # Check user prompt
        if p.get('type') == 'user_message' or 'user' in str(p.get('role', '')).lower():
            print(f"Line {idx} USER:", json.dumps(p, ensure_ascii=False)[:300])
        elif 'message' in p and isinstance(p['message'], dict) and p['message'].get('role') == 'user':
            print(f"Line {idx} USER MSG:", json.dumps(p['message'], ensure_ascii=False)[:300])
