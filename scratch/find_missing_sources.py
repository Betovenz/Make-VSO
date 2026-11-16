import os, glob, sys
sys.stdout.reconfigure(encoding='utf-8')

missing_samples = [
    'studio-voice-panel',
    'template-library-search',
    'btn-voice-test-pill',
    'draft-library-container',
    'chroma-global-bar',
    'custom-duration-popover',
    'compact-template-library',
    'dropclip-l1-col-left',
    'aspect-pill',
    'transition-badge-tag'
]

search_dirs = [
    'scratch',
    r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\scratch'
]

for s in missing_samples:
    found_in = []
    for d in search_dirs:
        for f in glob.glob(os.path.join(d, '*.*')):
            if f.endswith(('.py', '.css', '.js', '.txt', '.mjs', '.html')):
                try:
                    c = open(f, encoding='utf-8', errors='ignore').read()
                    if s in c:
                        found_in.append(os.path.basename(f))
                except:
                    pass
    print(f"'{s}' found in: {list(set(found_in))[:5]}")
