import time, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from server import synthesize_gemini_tts, read_settings

key = read_settings().get('GEMINI_API_KEY')
t0 = time.time()
wav, voice, model = synthesize_gemini_tts("สวัสดีครับ ทดสอบระบบเสียงพากย์", voice_name='Kore', api_key=key, strict_voice=False)
print(f"TTS finished in {time.time()-t0:.2f}s: voice={voice}, model={model}, bytes={len(wav)}")
