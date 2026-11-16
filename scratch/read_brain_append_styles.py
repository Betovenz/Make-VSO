import sys
sys.stdout.reconfigure(encoding='utf-8')
brain = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\scratch'

with open(brain + '/append_styles.py', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

print('Length of brain/append_styles.py:', len(text))
print(text[:1000])
