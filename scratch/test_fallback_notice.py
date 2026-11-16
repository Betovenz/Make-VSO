import urllib.request, json, time

payload = {
    'text': 'ทดสอบการสลับเสียงสำรองเมื่อโมเดลทั้งสองไม่ตอบสนอง',
    'topic': 'ทดสอบสลับเสียง',
    'duration': 10,
    'voice_name': 'Kore',
    'tone_style': 'fast_crisp',
    'speed_rate': '1.15x',
    'narration_mode': 'continuous',
    'language': 'th',
    'strict_voice': False
}
t0 = time.time()
req = urllib.request.Request(
    'http://127.0.0.1:8765/api/video/generate-voice-subtitles',
    data=json.dumps(payload).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req, timeout=15) as resp:
    res = json.loads(resp.read().decode('utf-8'))
    print(f"Fallback SUCCESS in {time.time()-t0:.2f}s!")
    print("Engine:", res.get('engine'))
    print("Fallback Notice:", res.get('fallback_notice'))
