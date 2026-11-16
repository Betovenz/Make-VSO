import urllib.request, json, time

voices = ["Puck", "Charon", "Aoede", "Fenrir"]
for v in voices:
    payload = {
        "text": f"สวัสดีครับ นี่คือการทดสอบเสียง {v} ผ่านระบบ Gemini Live Audio",
        "topic": f"ทดสอบ {v}",
        "duration": 10,
        "voice_name": v,
        "tone_style": "fast_crisp",
        "speed_rate": "1.15x",
        "strict_voice": True
    }
    t0 = time.time()
    req = urllib.request.Request(
        "http://127.0.0.1:8765/api/video/generate-voice-subtitles",
        data=json.dumps(payload).encode('utf-8'),
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            print(f"Voice {v}: SUCCESS in {time.time()-t0:.2f}s! Engine: {res.get('engine')}, Audio bytes: {len(res.get('audio_base64', ''))}")
    except Exception as e:
        print(f"Voice {v} FAILED in {time.time()-t0:.2f}s: {e}")
