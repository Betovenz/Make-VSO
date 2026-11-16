import urllib.request, json, time

payload = {
    'text': 'สวัสดีครับ ยินดีต้อนรับสู่โลกแห่งจินตนาการและการสร้างสรรค์วิดีโอ',
    'topic': 'ยินดีต้อนรับ',
    'duration': 10,
    'voice_name': 'Google-Thai',
    'tone_style': 'fast_crisp',
    'speed_rate': '1.15x',
    'narration_mode': 'continuous',
    'language': 'th',
    'strict_voice': True
}
t0 = time.time()
req = urllib.request.Request(
    'http://127.0.0.1:8765/api/video/generate-voice-subtitles',
    data=json.dumps(payload).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req, timeout=15) as resp:
    res = json.loads(resp.read().decode('utf-8'))
    print(f"Google-Thai SUCCESS in {time.time()-t0:.2f}s! Audio bytes: {len(res.get('audio_base64', ''))}")
