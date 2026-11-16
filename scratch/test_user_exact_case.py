import urllib.request, json, time

def test():
    t0 = time.time()
    payload = {
        "text": "จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงสูงมาก แต่น่าแปลกที่จนถึงทุกวันนี้ เรายังไม่เคยได้รับการติดต่อใดๆ เลย นี่คือสิ่งที่นักวิทยาศาสตร์เรียกว่า ปริศนาของแฟร์มี ถ้าสิ่งมีชีวิตทรงปัญญา มีอยู่จริง แล้วพวกเขากำลังซ่อนตัวจากอะไร หรือมีบางสิ่งบางอย่างที่ทำให้ทุกอารยธรรม ต้องเงียบงันลงไปตลอดกาล",
        "topic": "ปริศนาดาวเงียบ",
        "duration": 20,
        "voice_name": "Kore",
        "tone_style": "fast_crisp",
        "speed_rate": "1.15x",
        "narration_mode": "continuous",
        "language": "th"
    }
    req = urllib.request.Request(
        "http://127.0.0.1:8765/api/video/generate-voice-subtitles",
        data=json.dumps(payload).encode('utf-8'),
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"SUCCESS in {time.time()-t0:.2f}s!")
            print("Scenes count:", len(data.get("scenes", [])))
            print("Audio bytes:", len(data.get("audio_base64", "")))
            print("Voice used:", data.get("actual_voice") or data.get("voice_name") or data.get("engine"))
            if data.get("scenes"):
                print("Scene 1:", data["scenes"][0])
    except urllib.error.HTTPError as he:
        body = he.read().decode('utf-8')
        print(f"HTTPError {he.code} in {time.time()-t0:.2f}s: {body}")
    except Exception as ex:
        print(f"Exception in {time.time()-t0:.2f}s: {ex}")

if __name__ == '__main__':
    test()
