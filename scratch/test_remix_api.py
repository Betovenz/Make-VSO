import urllib.request, json

req = urllib.request.Request(
    'http://127.0.0.1:8765/api/dropclip/remix-plan',
    data=json.dumps({
        'clip_count': 6,
        'target_duration': 20,
        'video_duration': 65.0,
        'keywords': 'ไมโครเวฟ Toshiba ร้อนไวใน 30 วิ ลด 50% วันนี้ รับประกัน 2 ปี ส่งฟรี',
        'tone': 'fast_crisp'
    }).encode('utf-8'),
    headers={'Content-Type': 'application/json'},
    method='POST'
)

resp = urllib.request.urlopen(req)
data = json.loads(resp.read().decode('utf-8'))
print('Status:', data.get('status'))
print('Clip count:', data.get('clip_count'))
for v in data.get('variations', []):
    print(f"[{v['version_name']}] Voice: {v['voice_name']} | Template: {v['template_style']} | Offset: {v['video_start_time']}s | Header: {v['header_top']}")
    print(f"   Script: {v['script_text'][:80]}...")
