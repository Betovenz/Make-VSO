import server, urllib.request, json, time

keys = server.read_settings()
key = keys['GEMINI_API_KEY']
print("Testing Gemini Key length:", len(key))

raw_text = "จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงสูงมาก แต่น่าแปลกที่จนถึงทุกวันนี้ เรายังไม่เคยได้รับการติดต่อใดๆ เลย นี่คือสิ่งที่นักวิทยาศาสตร์เรียกว่า ปริศนาของแฟร์มี ถ้าสิ่งมีชีวิตทรงปัญญา มีอยู่จริง แล้วพวกเขากำลังซ่อนตัวจากอะไร หรือมีบางสิ่งบางอย่างที่ทำให้ทุกอารยธรรม ต้องเงียบงันลงไปตลอดกาล"

prompt_text = f"""คุณคือ AI ผู้กำกับและคนเขียนบทพากย์วิดีโอสั้นระดับมืออาชีพ (TikTok / Reels / YouTube Shorts)
หน้าที่สำคัญของคุณ: นำ "บทความต้นฉบับ" ด้านล่างนี้ ไปดัดแปลงและเรียบเรียงใหม่ทั้งหมดให้กลายเป็น "บทพูดพากย์จริงที่น่าฟัง ชวนติดตาม ไม่ตัดทอนเนื้อหาสำคัญ"
ความยาวเป้าหมาย: 20 วินาที
หัวข้อ: ปริศนาดาวเงียบ
บทความต้นฉบับ:
{raw_text}

ตอบกลับเป็น JSON เท่านั้น โครงสร้าง:
{{
  "short_headline": "หัวข้อสั้นกระชับ 3-6 คำ ไม่เกิน 25 ตัวอักษร",
  "spoken_script": "บทพูดพากย์รวมทั้งหมดที่เรียบเรียงใหม่แล้วสำหรับ 20 วินาที",
  "scenes": [
    {{
      "line_top": "...",
      "line_bottom": "...",
      "full_narration": "..."
    }}
  ]
}}"""

# Test with candidate_models as server.py does
models = ['gemini-3.8-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite', 'gemini-flash-latest', 'gemini-2.5-flash']
for m in models:
    t0 = time.time()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            res = json.loads(r.read().decode('utf-8'))
            print(f"Model {m}: SUCCESS in {time.time()-t0:.2f}s")
            break
    except Exception as e:
        print(f"Model {m}: FAILED in {time.time()-t0:.2f}s: {e}")
