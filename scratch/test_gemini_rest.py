import requests, json
from pathlib import Path

env_file = Path('.env')
key = None
if env_file.exists():
    for line in env_file.read_text('utf-8').splitlines():
        if line.startswith('GEMINI_API_KEY='):
            key = line.split('=', 1)[1].strip().strip('"').strip("'")

models = [
    'gemini-3.8-flash-tts',
    'gemini-2.5-flash-preview-tts',
    'gemini-3.8-flash-lite-tts',
    'gemini-3.1-flash-tts-preview',
]

for m in models:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": "สวัสดีครับ นี่คือการทดสอบเสียงพากย์ภาษาไทย"}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": "Puck"
                    }
                },
                "languageCode": "th-TH"
            }
        }
    }
    try:
        r = requests.post(url, json=payload, timeout=15)
        print(f"Model {m}: status={r.status_code}")
        if r.status_code == 200:
            data = r.json()
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            for p in parts:
                if "inlineData" in p:
                    print(f"  SUCCESS! mime={p['inlineData'].get('mimeType')}, base64 len={len(p['inlineData'].get('data', ''))}")
                    break
        else:
            print(f"  Error: {r.text[:150]}")
    except Exception as e:
        print(f"  Exception: {e}")
