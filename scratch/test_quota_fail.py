import urllib.request, json

def test():
    # Pass an unknown gemini voice to see strict_voice 429 handling
    payload = {
        "text": "ทดสอบเสียงพากย์ระบบอัตโนมัติ",
        "topic": "ทดสอบ",
        "duration": 5,
        "voice_name": "NonExistentVoice",
        "tone_style": "fast_crisp",
        "speed_rate": "1.15x",
        "narration_mode": "continuous",
        "language": "th",
        "strict_voice": True
    }
    req = urllib.request.Request(
        "http://127.0.0.1:8765/api/video/generate-voice-subtitles",
        data=json.dumps(payload).encode('utf-8'),
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print("Status:", resp.status, data.get("voice_name"))
    except urllib.error.HTTPError as he:
        body = he.read().decode('utf-8')
        print(f"HTTPError {he.code}: {body}")

if __name__ == '__main__':
    test()
