import asyncio
from google import genai
from google.genai import types

async def test_live():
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
            role="user", parts=[types.Part(text="คุณคือนักพากย์ อ่านข้อความที่กำหนดอย่างชัดเจนและเป็นธรรมชาติ")]
        )
    )
    print("Connecting to live session with model:", model)
    try:
        async with client.aio.live.connect(model=model, config=config) as session:
            print("Connected successfully!")
            await session.send(input="พูดว่า: สวัสดีครับ ยินดีต้อนรับ", end_of_turn=True)
            print("Sent input, waiting for audio chunks...")
            audio_data = b""
            async for response in session.receive():
                sc = response.server_content
                if sc and sc.model_turn:
                    for part in sc.model_turn.parts:
                        if part.inline_data:
                            audio_data += part.inline_data.data
                if sc and sc.turn_complete:
                    print("Turn complete! Audio bytes:", len(audio_data))
                    break
    except Exception as e:
        print("Live connect exception:", type(e), e)

if __name__ == "__main__":
    asyncio.run(test_live())
