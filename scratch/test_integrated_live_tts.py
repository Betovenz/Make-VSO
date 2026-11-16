import asyncio, io, wave, time
from google import genai
from google.genai import types

GEMINI_VOICES = {"Aoede", "Kore", "Puck", "Fenrir", "Charon"}

def synthesize_gemini_live_audio(text: str, voice_name: str = 'Puck', api_key: str = None):
    selected_voice = voice_name if voice_name in GEMINI_VOICES else 'Puck'
    candidate_keys = [k for k in [api_key, "AIzaSyDrMlxwnTcjZ6Fdv6YN9jBkYpibfh2ATGM"] if k]

    for c_key in candidate_keys:
        try:
            client = genai.Client(api_key=c_key)
            model = "gemini-3.1-flash-live-preview"
            config = types.LiveConnectConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=selected_voice)
                    ),
                    language_code="th-TH",
                ),
                system_instruction=types.Content(
                    role="user", parts=[types.Part(text="คุณคือผู้พากย์เสียงมืออาชีพ หน้าที่ของคุณคืออ่านออกเสียงข้อความภาษาไทยที่ได้รับอย่างชัดเจน ถูกต้อง และเป็นธรรมชาติ ห้ามตอบโต้หรือพูดสิ่งอื่นนอกเหนือจากข้อความที่ให้อ่าน")]
                )
            )

            async def _run():
                pcm_data = bytearray()
                async with client.aio.live.connect(model=model, config=config) as session:
                    prompt = f"อ่านออกเสียงคำพากย์ต่อไปนี้:\n{text.strip()}"
                    await session.send_realtime_input(text=prompt)
                    async for response in session.receive():
                        sc = response.server_content
                        if sc and sc.model_turn:
                            for part in sc.model_turn.parts:
                                if part.inline_data and part.inline_data.data:
                                    pcm_data.extend(part.inline_data.data)
                        if sc and sc.turn_complete:
                            break
                return bytes(pcm_data)

            pcm_bytes = asyncio.run(_run())
            if pcm_bytes and len(pcm_bytes) > 100:
                wav_io = io.BytesIO()
                with wave.open(wav_io, 'wb') as wav_file:
                    wav_file.setnchannels(1)
                    wav_file.setsampwidth(2)
                    wav_file.setframerate(24000)
                    wav_file.writeframes(pcm_bytes)
                print(f"[Make VSO] Gemini Live Audio synthesized {len(pcm_bytes)} bytes successfully via gemini-3.1-flash-live-preview ({selected_voice})")
                return wav_io.getvalue(), selected_voice, "gemini-3.1-flash-live-preview"
        except Exception as ex:
            print(f"[Make VSO] Gemini Live Audio attempt notice: {ex}")
            continue

    raise RuntimeError("Gemini Live Audio failed on all keys")

if __name__ == "__main__":
    k = "AIzaSyDrMlxwnTcjZ6Fdv6YN9jBkYpibfh2ATGM"
    t0 = time.time()
    wav, voice, model = synthesize_gemini_live_audio("สวัสดีครับ นี่คือเสียงพากย์จากระบบ Gemini Live Audio API แบบเดียวกับ TestVoice", voice_name="Charon", api_key=k)
    print(f"SUCCESS in {time.time()-t0:.2f}s! Model: {model}, Voice: {voice}, WAV Bytes: {len(wav)}")
