import json, sys
sys.stdout.reconfigure(encoding='utf-8')

transcript_full_path = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\.system_generated\logs\transcript_full.jsonl'
with open(transcript_full_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 2975:
            data = json.loads(line)
            tc = data.get('tool_calls', [{}])[0]
            print(tc.get('args', {}).get('Replacement'))
            break
