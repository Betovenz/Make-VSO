import asyncio, time, io, wave
from google import genai
from google.genai import types

def synthesize_via_gemini_live(text: str, voice_name: str = "Kore", api_key: str = None):
    t0 = time.time()
    client = genai.Client(api_key=api_key)
    model = "gemini-3.1-flash-live-preview"
    
    config = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice_name)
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
            # Send text to read
            prompt = f"อ่านข้อความต่อไปนี้:\n{text}"
            await session.send(input=prompt, end_of_turn=True)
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
    
    # Wrap PCM16 24kHz mono into standard WAV
    wav_io = io.BytesIO()
    with wave.open(wav_io, 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(24000)
        wav_file.writeframes(pcm_bytes)
    
    wav_bytes = wav_io.getvalue()
    print(f"Synthesized {len(wav_bytes)} wav bytes in {time.time()-t0:.2f}s with voice {voice_name}")
    return wav_bytes

if __name__ == "__main__":
    k = "AIzaSyDrMlxwnTcjZ6Fdv6YN9jBkYpibfh2ATGM"
    w = synthesize_via_gemini_live("จักรวาลกว้างใหญ่ไพศาล เต็มไปด้วยดวงดาวนับพันล้านล้านดวง", voice_name="Kore", api_key=k)
    print("SUCCESS! File size:", len(w))
