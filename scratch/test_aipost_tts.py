import requests, json, base64, struct, io, wave, re
from pathlib import Path

env_file = Path('.env')
key = None
if env_file.exists():
    for line in env_file.read_text('utf-8').splitlines():
        if line.startswith('GEMINI_API_KEY='):
            key = line.split('=', 1)[1].strip().strip('"').strip("'")

candidate_keys = [k for k in [key, "AIzaSyDrMlxwnTcjZ6Fdv6YN9jBkYpibfh2ATGM"] if k]
tts_models = [
    "gemini-3.8-flash-tts",
    "gemini-2.5-flash-preview-tts",
    "gemini-3.8-flash-lite-tts",
    "gemini-3.1-flash-tts-preview"
]

def synthesize_gemini_rest(text: str, voice_name: str = 'Puck'):
    gemini_voice = voice_name if voice_name in {"Aoede", "Charon", "Fenrir", "Kore", "Puck"} else "Puck"
    clean_text = text.strip()
    
    # Split text into chunks <= 450 chars
    parts = re.split(r'([\.\!\?\n]+)', clean_text)
    chunks = []
    cur = ""
    for i in range(0, len(parts), 2):
        s = parts[i].strip()
        p = parts[i+1] if i+1 < len(parts) else " "
        piece = s + p
        if len(cur) + len(piece) > 450 and cur:
            chunks.append(cur.strip())
            cur = piece
        else:
            cur += (" " if cur else "") + piece
    if cur.strip():
        chunks.append(cur.strip())

    all_pcm = []
    sample_rate = 24000
    used_model = tts_models[0]

    for chunk in chunks:
        chunk_success = False
        for c_key in candidate_keys:
            for model_name in tts_models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={c_key}"
                payload = {
                    "contents": [{"parts": [{"text": chunk}]}],
                    "generationConfig": {
                        "responseModalities": ["AUDIO"],
                        "speechConfig": {
                            "voiceConfig": {
                                "prebuiltVoiceConfig": {
                                    "voiceName": gemini_voice
                                }
                            },
                            "languageCode": "th-TH"
                        }
                    }
                }
                try:
                    resp = requests.post(url, json=payload, timeout=20)
                    if resp.status_code == 200:
                        data = resp.json()
                        parts_out = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                        for pt in parts_out:
                            inline = pt.get("inlineData")
                            if inline and inline.get("data"):
                                raw_audio = base64.b64decode(inline["data"])
                                pcm_bytes = raw_audio

                                # If WAV, extract raw PCM
                                if len(raw_audio) > 44 and raw_audio[:4] == b"RIFF" and raw_audio[8:12] == b"WAVE":
                                    pos = 12
                                    while pos + 8 <= len(raw_audio):
                                        chunk_id = raw_audio[pos:pos + 4]
                                        chunk_size = struct.unpack("<I", raw_audio[pos + 4:pos + 8])[0]
                                        chunk_data_start = pos + 8
                                        if chunk_id == b"fmt " and chunk_size >= 16:
                                            sample_rate = struct.unpack("<I", raw_audio[chunk_data_start + 4:chunk_data_start + 8])[0]
                                        elif chunk_id == b"data":
                                            pcm_bytes = raw_audio[chunk_data_start:min(len(raw_audio), chunk_data_start + chunk_size)]
                                            break
                                        pos = chunk_data_start + chunk_size + (chunk_size % 2)
                                else:
                                    mime = inline.get("mimeType", "audio/L16;rate=24000")
                                    rm = re.search(r"rate=(\d+)", mime)
                                    if rm:
                                        sample_rate = int(rm.group(1))

                                all_pcm.append(pcm_bytes)
                                used_model = model_name
                                chunk_success = True
                                break
                    if chunk_success:
                        break
                except Exception as ex:
                    print(f"Model {model_name} err: {ex}")
                    continue
            if chunk_success:
                break
        if not chunk_success:
            print("Chunk failed across all models and keys!")
            return None, None, None

    if all_pcm:
        full_pcm = b"".join(all_pcm)
        wav_io = io.BytesIO()
        with wave.open(wav_io, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(full_pcm)
        return wav_io.getvalue(), gemini_voice, used_model
    return None, None, None

wav_bytes, v_name, mod = synthesize_gemini_rest("สวัสดีครับ นี่คือเสียงพากย์ Puck จาก Google AI ในระบบ AIPostFB ครับผม", "Puck")
print(f"Generated WAV: len={len(wav_bytes) if wav_bytes else 0}, voice={v_name}, model={mod}")
