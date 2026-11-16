import urllib.request, json, time, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from server import synthesize_gemini_tts, read_settings

key = read_settings().get('GEMINI_API_KEY')

print("=== 1. Testing synthesize_gemini_tts directly ===")
t0 = time.time()
try:
    wav, voice, model = synthesize_gemini_tts("ทดสอบเสียงพากย์ด้วยโมเดลความเร็วสูง", voice_name='Kore', api_key=key, strict_voice=True)
    print(f"Direct TTS SUCCESS in {time.time()-t0:.2f}s! Model used: {model}, Bytes: {len(wav)}, Voice: {voice}")
except Exception as e:
    print(f"Direct TTS result: {str(e).encode('ascii', errors='replace').decode('ascii')}")

print("\n=== 2. Testing /api/video/generate-voice-subtitles endpoint with strict_voice=True ===")
payload = {
    "text": "การเดินทางสู่อวกาศอันไกลโพ้น เป็นหนึ่งในความฝันที่ยิ่งใหญ่ที่สุดของมนุษยชาติ",
    "topic": "สู่อวกาศ",
    "duration": 15,
    "voice_name": "Kore",
    "tone_style": "fast_crisp",
    "speed_rate": "1.15x",
    "narration_mode": "continuous",
    "language": "th",
    "strict_voice": True
}
t0 = time.time()
req = urllib.request.Request(
    "http://127.0.0.1:8765/api/video/generate-voice-subtitles",
    data=json.dumps(payload).encode('utf-8'),
    headers={"Content-Type": "application/json"}
)
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        res = json.loads(resp.read().decode('utf-8'))
        print(f"Endpoint SUCCESS in {time.time()-t0:.2f}s!")
        print("Engine:", res.get("engine"))
        print("Scenes count:", len(res.get("scenes", [])))
        print("Audio length bytes:", len(res.get("audio_base64", "")))
except urllib.error.HTTPError as he:
    body = he.read().decode('utf-8', errors='replace')
    print(f"Endpoint HTTPError {he.code}: {body.encode('ascii', errors='replace').decode('ascii')}")
except Exception as e:
    print(f"Endpoint Exception: {e}")
