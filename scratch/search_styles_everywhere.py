import glob, json, os, sys

sys.stdout.reconfigure(encoding='utf-8')

# Search for any styles.css content dumped or written in codex or antigravity
search_dirs = [
    r'C:\Users\Betovenz\.codex\sessions\2026\11\*.jsonl',
    r'C:\Users\Betovenz\.codex\sessions\2026\11\*\*.jsonl',
    r'C:\Users\Betovenz\.gemini\antigravity\brain\*\.system_generated\logs\*.jsonl'
]

print("Searching for styles.css content in sessions...")

for pattern in search_dirs:
    for fpath in glob.glob(pattern):
        size = os.path.getsize(fpath)
        print(f"Checking {fpath} ({size} bytes)...")
        with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
            for lno, line in enumerate(f):
                # We look for lines containing large chunks of styles.css
                if 'web/styles.css' in line and (':root{' in line or ':root {' in line):
                    print(f"  FOUND in {fpath} at line {lno} (len={len(line)})")
