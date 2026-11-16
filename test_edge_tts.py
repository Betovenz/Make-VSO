import asyncio
import edge_tts
import base64

async def test_tts():
    text = "ยินดีต้อนรับสู่สตูดิโอเทมเพลตวิดีโอ Make VSO"
    voice = "th-TH-NiwatNeural"
    comm = edge_tts.Communicate(text, voice, rate="+15%")
    buf = bytearray()
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            buf.extend(chunk["data"])
    print(f"Generated {len(buf)} bytes of audio for: {text}")
    b64 = base64.b64encode(buf).decode('ascii')
    print(f"Base64 length: {len(b64)}")

asyncio.run(test_tts())
