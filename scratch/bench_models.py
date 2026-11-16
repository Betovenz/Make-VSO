import sys, os, urllib.request, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from server import read_settings

key = read_settings().get('GEMINI_API_KEY')
raw_text = 'จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงสูงมาก แต่น่าแปลกที่จนถึงทุกวันนี้ เรายังไม่เคยได้รับการติดต่อใดๆ เลย นี่คือสิ่งที่นักวิทยาศาสตร์เรียกว่า ปริศนาของแฟร์มี ถ้าสิ่งมีชีวิตทรงปัญญา มีอยู่จริง แล้วพวกเขากำลังซ่อนตัวจากอะไร หรือมีบางสิ่งบางอย่างที่ทำให้ทุกอารยธรรม ต้องเงียบงันลงไปตลอดกาล'
topic = 'ปริศนาดาวเงียบ'
target_sec = 20
prompt_text = f'''คุณคือ AI ผู้กำกับและคนเขียนบทพากย์วิดีโอสั้นระดับมืออาชีพ
หน้าที่สำคัญของคุณ: นำบทความต้นฉบับไปแปลงเป็นบทพูดพากย์วิดีโอความยาว {target_sec} วินาที
หัวข้อ: {topic}
บทความ: {raw_text}
ตอบกลับเป็น JSON เท่านั้น โครงสร้าง:
{{"short_headline": "...", "spoken_script": "...", "scenes": [{{"line_top": "...", "line_bottom": "...", "full_narration": "..."}}]}}'''

for m in ['gemini-2.5-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite']:
    t0 = time.time()
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}'
    payload = {'contents': [{'parts': [{'text': prompt_text}]}], 'generationConfig': {'responseMimeType': 'application/json'}}
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            res = json.loads(r.read().decode('utf-8'))
            print(f'{m}: SUCCESS in {time.time()-t0:.2f}s!')
    except urllib.error.HTTPError as e:
        print(f'{m}: HTTPError {e.code} in {time.time()-t0:.2f}s: {e.read().decode()[:80]}')
    except Exception as e:
        print(f'{m}: Exception in {time.time()-t0:.2f}s: {e}')
