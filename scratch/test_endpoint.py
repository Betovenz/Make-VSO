import urllib.request, json

req = urllib.request.Request(
    'http://127.0.0.1:8765/api/video/generate-voice-subtitles',
    data=json.dumps({
        'text': 'จักรวาลกว้างใหญ่ไพศาลเต็มไปด้วยดวงดาวนับพันล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงดูเหมือนจะมีสูงมาก แต่ทำไมจนถึงตอนนี้เรายังไม่เคยพบเจอกับร่องรอยของอารยธรรมต่างดาวเลยแม้แต่ครั้งเดียว',
        'voice_name': 'Puck',
        'duration': 20
    }).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

try:
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.loads(res.read().decode('utf-8'))
        print('Status:', res.status)
        print('Engine:', data.get('engine'))
        print('Audio Duration:', data.get('audio_duration'))
        print('Short headline:', data.get('short_headline'))
        print('Scenes count:', len(data.get('scenes', [])))
        for idx, sc in enumerate(data.get('scenes', [])[:3]):
            print(f'Scene {idx+1}: line_top="{sc.get("line_top")}", line_bottom="{sc.get("line_bottom")}"')
except Exception as e:
    print('Error:', e)
