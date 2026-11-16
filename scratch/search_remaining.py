import os, glob, sys
sys.stdout.reconfigure(encoding='utf-8')

remaining = [
    'compact-transition-studio',
    'library-batch-actions',
    'library-select-all-label',
    'btn-clear-selection',
    'btn-danger-delete',
    'voice-studio-section',
    'voice-test-icon',
    'voice-test-label',
    'btn-tts-icon',
    'btn-tts-text',
    'chroma-global-bar'
]

search_dirs = [
    'scratch',
    r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\scratch'
]

for r in remaining:
    matches = []
    for d in search_dirs:
        for f in glob.glob(os.path.join(d, '*.*')):
            if f.endswith(('.py', '.css', '.js', '.txt', '.mjs')):
                try:
                    c = open(f, encoding='utf-8', errors='ignore').read()
                    if r in c:
                        matches.append(os.path.basename(f))
                except:
                    pass
    print(f"'{r}': {matches[:4]}")
