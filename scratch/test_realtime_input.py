import asyncio, time, io, wave
from google import genai
from google.genai import types

async def test_realtime_input():
    t0 = time.time()
    api_key = "AIzaSyDrMlxwnTcjZ6Fdv6YN9jBkYpibfh2ATGM"
    client = genai.Client(api_key=api_key)
    model = "gemini-3.1-flash-live-preview"
    
    config = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Kore")
            ),
            language_code="th-TH",
        ),
        system_instruction=types.Content(
            role="user", parts=[types.Part(text="คุณคือผู้พากย์เสียงมืออาชีพ หน้าที่ของคุณคืออ่านออกเสียงข้อความภาษาไทยที่ได้รับอย่างชัดเจน ถูกต้อง และเป็นธรรมชาติ ห้ามตอบโต้หรือพูดสิ่งอื่นนอกเหนือจากข้อความที่ให้อ่าน")]
        )
    )

    pcm_data = bytearray()
    async with client.aio.live.connect(model=model, config=config) as session:
        prompt = "อ่านออกเสียงคำพากย์ต่อไปนี้:\nจักรวาลกว้างใหญ่ไพศาล เต็มไปด้วยดวงดาวนับพันล้านล้านดวง"
        await session.send_realtime_input(text=prompt)
        async for response in session.receive():
            sc = response.server_content
            if sc and sc.model_turn:
                for part in sc.model_turn.parts:
                    if part.inline_data and part.inline_data.data:
                        pcm_data.extend(part.inline_data.data)
            if sc and sc.turn_complete:
                break

    print(f"send_realtime_input OK: {len(pcm_data)} bytes in {time.time()-t0:.2f}s!")

if __name__ == "__main__":
    asyncio.run(test_realtime_input())
