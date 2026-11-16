import urllib.request, json, time, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from server import read_settings

key = read_settings().get('GEMINI_API_KEY')
raw_text = 'จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงสูงมาก แต่น่าแปลกที่จนถึงทุกวันนี้ เรายังไม่เคยได้รับการติดต่อใดๆ เลย นี่คือสิ่งที่นักวิทยาศาสตร์เรียกว่า ปริศนาของแฟร์มี ถ้าสิ่งมีชีวิตทรงปัญญา มีอยู่จริง แล้วพวกเขากำลังซ่อนตัวจากอะไร หรือมีบางสิ่งบางอย่างที่ทำให้ทุกอารยธรรม ต้องเงียบงันลงไปตลอดกาล'
topic = 'ปริศนาดาวเงียบ'
target_sec = 20

prompt_text = f"""คุณคือ AI ผู้กำกับและคนเขียนบทพากย์วิดีโอสั้นระดับมืออาชีพ
หน้าที่สำคัญของคุณ: นำบทความต้นฉบับไปดัดแปลงเป็นบทพูดพากย์วิดีโอ {target_sec} วินาที
หัวข้อ: {topic}
บทความต้นฉบับ: {raw_text}
ตอบกลับเป็น JSON เท่านั้น โครงสร้าง:
{{"short_headline": "หัวข้อสั้น", "spoken_script": "บทพูด", "scenes": [{{"line_top": "...", "line_bottom": "...", "full_narration": "..."}}]}}"""

candidate_models = ['gemini-2.5-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite']
scenes = []
t0 = time.time()
for m in candidate_models:
    t_start = time.time()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            res = json.loads(r.read().decode('utf-8'))
            raw_json = res['candidates'][0]['content']['parts'][0]['text']
            parsed = json.loads(raw_json)
            scenes = parsed.get('scenes', [])
            if scenes:
                print(f"Model {m} SUCCEEDED in {time.time()-t_start:.2f}s! Scenes: {len(scenes)}")
                break
    except Exception as ex:
        print(f"Model {m} failed in {time.time()-t_start:.2f}s: {ex}")

print(f"Total time taken: {time.time()-t0:.2f}s")
