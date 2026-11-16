import sys
sys.stdout.reconfigure(encoding='utf-8')
brain = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\scratch'

with open(brain + '/verify_chroma_key.py', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

idx = text.find('chroma')
print(text[max(0, idx-50):idx+400])
