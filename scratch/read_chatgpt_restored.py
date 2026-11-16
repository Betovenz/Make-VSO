import json, glob, sys
sys.stdout.reconfigure(encoding='utf-8')
fpath = glob.glob('C:/Users/Betovenz/.codex/sessions/2026/11/09/*.jsonl')[0]

with open(fpath, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx in (1465, 1485):
            data = json.loads(line)
            inp = data.get('payload', {}).get('input', '')
            print(f"=== Line {idx} ===")
            print(inp[:800])
