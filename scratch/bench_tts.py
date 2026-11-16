import urllib.request, json, time, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from server import read_settings

key = read_settings().get('GEMINI_API_KEY')
tts_models = [
    "gemini-3.8-flash-lite-tts",
    "gemini-3.1-flash-tts-preview",
    "gemini-2.5-flash-preview-tts",
    "gemini-3.8-flash-tts"
]

for m in tts_models:
    t0 = time.time()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": "ทดสอบเสียง"}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": "Kore"
                    }
                }
            }
        }
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"{m}: SUCCESS 200 in {time.time()-t0:.2f}s!")
    except urllib.error.HTTPError as e:
        print(f"{m}: HTTPError {e.code} in {time.time()-t0:.2f}s - {e.read().decode()[:80]}")
    except Exception as e:
        print(f"{m}: Exception in {time.time()-t0:.2f}s - {e}")
