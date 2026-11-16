import json, sys
sys.stdout.reconfigure(encoding='utf-8')

path_09 = r'C:\Users\Betovenz\.codex\sessions\2026\11\09\rollout-2026-11-09T18-37-06-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792_01a1c019-009b-7aa1-bc88-ec9cee01a65c.jsonl'

with open(path_09, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx >= 1350: break
        data = json.loads(line)
        p = data.get('payload', {})
        inp = p.get('input', '')
        if isinstance(inp, str) and any(w in inp for w in ['write_text', 'write_bytes', 'writeFileSync', 'Set-Content', 'Patch', 'replace']):
            print(f"Line {idx} INP: {inp[:250]}")
