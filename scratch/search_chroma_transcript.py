import sys
sys.stdout.reconfigure(encoding='utf-8')

transcript_path = r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\.system_generated\logs\transcript.jsonl'
with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if 'chroma-global-bar' in line:
            print(f"Transcript line {idx} mentions chroma-global-bar")
