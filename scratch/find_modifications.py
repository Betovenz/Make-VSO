import glob, json, sys
sys.stdout.reconfigure(encoding='utf-8')

files = glob.glob(r'C:\Users\Betovenz\.codex\sessions\2026\11\09\*.jsonl')
fpath = files[0]

with open(fpath, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        data = json.loads(line)
        p = data.get('payload', {})
        inp = p.get('input', '')
        if isinstance(inp, str) and ('styles.css' in inp or 'index.html' in inp):
            if any(k in inp for k in ['writeFileSync', 'writeFile', 'Set-Content', 'Out-File', 'truncate', '>']):
                print(f"Line {idx} INP: {inp[:200]}")
        cmd = p.get('command', [])
        if isinstance(cmd, list) and len(cmd) > 0:
            cmd_str = ' '.join(str(c) for c in cmd)
            if 'styles.css' in cmd_str or 'index.html' in cmd_str:
                if any(k in cmd_str for k in ['writeFileSync', 'writeFile', 'Set-Content', 'Out-File', 'truncate', '>']):
                    print(f"Line {idx} CMD: {cmd_str[:200]}")
