import sys, os, time, json, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from server import synthesize_gemini_tts, synthesize_google_gtts, synthesize_edge_tts, read_settings

k = read_settings()
key = k.get('GEMINI_API_KEY')
print("Testing Gemini 2.5 flash scene generation...")
raw_text = 'จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงสูงมาก'
url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}'
t0 = time.time()
payload = {
    "contents": [{"parts": [{"text": "Generate JSON: {\"scenes\": [{\"line_top\": \"ซับ1\", \"line_bottom\": \"ซับ2\", \"full_narration\": \"คำพากย์\"}]} for: " + raw_text}]}],
    "generationConfig": {"responseMimeType": "application/json"}
}
req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
try:
    with urllib.request.urlopen(req, timeout=15) as r:
        res = json.loads(r.read().decode('utf-8'))
        print(f"Gemini scene gen OK in {time.time()-t0:.2f}s")
        print("Candidate text:", res['candidates'][0]['content']['parts'][0]['text'][:100])
except Exception as e:
    print(f"Gemini scene gen failed in {time.time()-t0:.2f}s: {e}")

print("\nTesting synthesize_gemini_tts...")
t0 = time.time()
try:
    wav, voice, model = synthesize_gemini_tts("สวัสดีครับ ทดสอบเสียง", voice_name='Kore', api_key=key, strict_voice=False)
    print(f"Gemini TTS OK in {time.time()-t0:.2f}s: voice={voice}, model={model}, len={len(wav)}")
except Exception as e:
    print(f"Gemini TTS failed in {time.time()-t0:.2f}s: {e}")
