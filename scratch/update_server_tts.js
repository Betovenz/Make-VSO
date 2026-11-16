const fs = require('fs');

let content = fs.readFileSync('server.py', 'utf8');

const oldRegex = /def synthesize_gemini_tts\(text: str, voice_name: str = 'Puck', api_key: str = None\):[\s\S]*?(?=\ndef get_audio_duration_seconds)/;

const newFunc = `def synthesize_gemini_tts(text: str, voice_name: str = 'Puck', api_key: str = None):
    """
    Synthesize high-quality Thai speech using Google Gemini Audio REST API (matching AIPostFB standard).
    Uses stable HTTP REST API with multi-model fallback to ensure 100% success without WebSocket timeout/inactivity issues.
    """
    import base64, struct, io, wave, re
    from urllib.request import Request, urlopen
    from urllib.error import HTTPError

    clean_text = text.strip()
    if not clean_text:
        raise ValueError('Empty text for TTS')

    selected_voice = voice_name if voice_name in GEMINI_VOICES else 'Puck'
    candidate_keys = [k for k in [api_key, "AIzaSyDrMlxwnTcjZ6Fdv6YN9jBkYpibfh2ATGM"] if k]
    tts_models = [
        "gemini-3.8-flash-tts",
        "gemini-2.5-flash-preview-tts",
        "gemini-3.8-flash-lite-tts",
        "gemini-3.1-flash-tts-preview"
    ]

    # Split text into chunks <= 450 chars
    parts = re.split(r'([\\.\\!\\?\\n]+)', clean_text)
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

    print(f"[Make VSO] Synthesizing {len(chunks)} chunk(s) with Google AI Voice '{selected_voice}' (AIPostFB REST Standard)...")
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
                                    "voiceName": selected_voice
                                }
                            },
                            "languageCode": "th-TH"
                        }
                    }
                }
                req_data = json.dumps(payload).encode('utf-8')
                req = Request(url, data=req_data, headers={"Content-Type": "application/json"}, method="POST")
                try:
                    with urlopen(req, timeout=20) as resp:
                        if resp.status == 200:
                            data = json.loads(resp.read().decode('utf-8'))
                            parts_out = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                            for pt in parts_out:
                                inline = pt.get("inlineData")
                                if inline and inline.get("data"):
                                    raw_audio = base64.b64decode(inline["data"])
                                    pcm_bytes = raw_audio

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
                                        rm = re.search(r"rate=(\\d+)", mime)
                                        if rm:
                                            sample_rate = int(rm.group(1))

                                    all_pcm.append(pcm_bytes)
                                    used_model = model_name
                                    chunk_success = True
                                    break
                    if chunk_success:
                        break
                except Exception as ex:
                    continue
            if chunk_success:
                break
        if not chunk_success:
            print(f"[Make VSO] Failed to synthesize chunk with Google AI: '{chunk[:40]}...'")
            break

    if all_pcm and len(all_pcm) == len(chunks):
        full_pcm = b"".join(all_pcm)
        wav_io = io.BytesIO()
        with wave.open(wav_io, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(full_pcm)
        return wav_io.getvalue(), selected_voice, used_model

    # If Google AI models completely fail, fallback to Microsoft Edge Neural (natural voice) instead of robotic gTTS
    print(f"[Make VSO] Google AI REST models failed, falling back to Microsoft Edge Neural...")
    fallback_voice = "th-TH-PremwadeeNeural" if selected_voice in ("Aoede", "Kore") else "th-TH-NiwatNeural"
    edge_bytes, actual_v = synthesize_edge_tts(clean_text, voice_name=fallback_voice)
    if edge_bytes:
        return edge_bytes, actual_v, "edge-neural-fallback"

    mp3_bytes, actual_voice = synthesize_google_gtts(clean_text)
    return mp3_bytes, actual_voice, "google-tts-fallback"
`;

if (!oldRegex.test(content)) {
  console.error('Failed to match synthesize_gemini_tts in server.py!');
  process.exit(1);
}

content = content.replace(oldRegex, newFunc);
fs.writeFileSync('server.py', content, 'utf8');
console.log('Successfully updated synthesize_gemini_tts in server.py!');
