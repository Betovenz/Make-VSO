import json, glob, sys
sys.stdout.reconfigure(encoding='utf-8')
fpath = glob.glob('C:/Users/Betovenz/.codex/sessions/2026/11/09/*.jsonl')[0]

with open(fpath, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 1465:
            data = json.loads(line)
            inp = data.get('payload', {}).get('input', '')
            # find css=r''' ... '''
            s = inp.find("css=r'''") + len("css=r'''")
            e = inp.find("'''", s)
            css_1465 = inp[s:e].strip()
            with open('scratch/chatgpt_1465.css', 'w', encoding='utf-8') as out:
                out.write(css_1465)
            print('Written scratch/chatgpt_1465.css:', len(css_1465), 'bytes')
        elif idx == 1485:
            data = json.loads(line)
            inp = data.get('payload', {}).get('input', '')
            s = inp.find("css=r'''") + len("css=r'''")
            e = inp.find("'''", s)
            css_1485 = inp[s:e].strip()
            with open('scratch/chatgpt_1485.css', 'w', encoding='utf-8') as out:
                out.write(css_1485)
            print('Written scratch/chatgpt_1485.css:', len(css_1485), 'bytes')
