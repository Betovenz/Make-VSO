import json

transcript_path = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\.system_generated\logs\transcript_full.jsonl'
with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        data = json.loads(line)
        idx = data.get('step_index')
        if idx in range(7514, 7532):
            for tc in data.get('tool_calls', []):
                print(f"Step {idx} CALL: {tc.get('name')} {tc.get('args')}")
            content = data.get('content', '')
            if content.startswith('Showing lines') or 'Showing lines' in content:
                first_line = content.split('\n')[2] if len(content.split('\n')) > 2 else ''
                last_line = content.split('\n')[-2] if len(content.split('\n')) > 2 else ''
                print(f"Step {idx} RESULT len={len(content)} first={first_line[:60]} last={last_line[:60]}")
