import json, sys
sys.stdout.reconfigure(encoding='utf-8')

path_09 = r'C:\Users\Betovenz\.codex\sessions\2026\11\09\rollout-2026-11-09T18-37-06-01a1b1f5-3772-78a1-b3fa-d9ad44bbb792_01a1c019-009b-7aa1-bc88-ec9cee01a65c.jsonl'

print("Scanning for reads of styles.css and index.html in session...")

with open(path_09, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        data = json.loads(line)
        p = data.get('payload', {})
        # check command executions
        item = p.get('item', {})
        cmd = item.get('command')
        if cmd:
            cmd_s = ' '.join(str(c) for c in cmd)
            if 'styles.css' in cmd_s or 'index.html' in cmd_s:
                agg = item.get('aggregated_output', '')
                print(f"Line {idx} CMD: {cmd_s[:120]} | out_len={len(agg)}")
