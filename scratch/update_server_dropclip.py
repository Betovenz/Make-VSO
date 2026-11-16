with open('server.py', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Register route in do_POST
route_target = """            if route == '/api/content/balance-hashtags':
                return self.balance_hashtags(data, keys)"""

route_replacement = """            if route == '/api/content/balance-hashtags':
                return self.balance_hashtags(data, keys)
            if route == '/api/dropclip/remix-plan':
                return self.dropclip_remix_plan(data, keys)"""

if route_target in text:
    text = text.replace(route_target, route_replacement, 1)
    print('Registered /api/dropclip/remix-plan route in do_POST!')
else:
    print('Warning: route_target not found!')

# 2. Add dropclip_remix_plan implementation before "if __name__ == '__main__':"
method_code = '''    def dropclip_remix_plan(self, d, k):
        key = k.get('GEMINI_API_KEY', '')
        clip_count = max(1, min(10, int(d.get('clip_count', 6))))
        target_dur = max(5, min(180, int(d.get('target_duration', 20))))
        video_dur = max(3.0, float(d.get('video_duration', 30.0)))
        keywords = (d.get('keywords') or d.get('topic') or '').strip()
        tone = d.get('tone', 'fast_crisp')
        voices_pool = d.get('voices') or ['Puck', 'Charon', 'Aoede', 'Kore', 'Fenrir', 'th-TH-PremwadeeNeural', 'th-TH-NiwatNeural']
        templates_pool = d.get('templates') or [
            'bold-creator', 'wow-comic', 'y2k-retro', 'podcast-clip', 'news-anchor',
            'polaroid-retro', 'modern-split', 'gradient-glass', 'glow-cyber', 'clean-card',
            'minimal-sub', 'duo-tone-accent', 'slide-zoom', 'cinematic-letterbox'
        ]
        transitions_pool = d.get('transitions') or [
            'cross-zoom', 'whip-slide', 'circle-iris', 'diagonal-wipe',
            'card-flip-3d', 'flash-pop', 'shutter-slices', 'glitch-cut'
        ]

        if not keywords:
            keywords = "สินค้าคุณภาพดี โปรโมชั่นลดราคาพิเศษ ร้อนไว ใช้งานง่าย การันตีความคุ้มค่า"

        variations = []
        if key:
            prompt = f"""คุณคือผู้เชี่ยวชาญด้าน Video Marketing และ AI Content Creator สำหรับคลิปสั้น TikTok / Reels / Shorts / Facebook
ผู้ใช้โยนคลิปวิดีโอ (ความยาววิดีโอต้นฉบับ: {video_dur:.1f} วินาที) และต้องการให้ AI วิเคราะห์และตัดคลิปออกมาเป็น {clip_count} รูปแบบ (เวอร์ชัน 1 ถึง {clip_count})
แต่ละคลิปมีความยาวเป้าหมาย: {target_dur} วินาที
คีย์เวิร์ด / จุดขายที่ต้องการให้พูด:
{keywords}

คำสั่งสำคัญ:
1. ออกแบบคลิปทั้ง {clip_count} รูปแบบให้ "แตกต่างกันอย่างสิ้นเชิง" ทั้ง Header พาดหัวบน, Hook เปิดเรื่อง, มุมมองการนำเสนอ (Angle), และเนื้อหาบทพากย์
2. แต่ละรูปแบบต้องมีข้อมูลดังนี้:
   - version_index: ลำดับที่ (1 ถึง {clip_count})
   - header_top: พาดหัวบนตัวหนา สั้น กระชับ เตะตา ทรงพลัง (ความยาว 12-25 ตัวอักษร) เช่น "Toshiba ลดกระหน่ำ 50%", "ร้อนไวใน 30 วิ", "ตัวเด็ดประจำบ้าน คุ้มสุดๆ", "ของแท้ราคาดีที่สุด" (ห้ามซ้ำกันเลยในทุกเวอร์ชัน!)
   - badge_text: ป้ายสั้น 2-5 คำ เช่น "โปรด่วน", "รีวิวของแท้", "ลด 50%", "ตัวท็อป", "ห้ามพลาด"
   - hook_angle: อธิบายมุมมองการเล่า เช่น "เน้นโปรโมชั่นไฟลุก", "แก้ปัญหาชีวิตประจำวัน", "รีวิวป้ายยาจากใจ", "ชี้ฟังก์ชันเด่น", "การันตีความคุ้มค่า", "เร่งให้ตัดสินใจก่อนหมด"
   - script_text: บทพูดพากย์ภาษาไทยที่กระชับ ฉะฉาน น่าติดตาม ฟังแล้วอยากซื้อ ความยาวเหมาะกับเวลาประมาณ {target_dur} วินาที (เขียนเป็นภาษาพูดธรรมชาติ ไม่มีคำว่า ครับ/ค่ะ)
3. ส่งผลลัพธ์เป็น JSON Object ที่มีคีย์ `variations` เป็น array
"""
            schema = {
                'type': 'OBJECT',
                'properties': {
                    'variations': {
                        'type': 'ARRAY',
                        'items': {
                            'type': 'OBJECT',
                            'properties': {
                                'version_index': {'type': 'INTEGER'},
                                'header_top': {'type': 'STRING'},
                                'badge_text': {'type': 'STRING'},
                                'hook_angle': {'type': 'STRING'},
                                'script_text': {'type': 'STRING'}
                            },
                            'required': ['header_top', 'script_text']
                        }
                    }
                },
                'required': ['variations']
            }
            try:
                out = remote_json(
                    f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}',
                    payload={
                        'contents': [{'parts': [{'text': prompt}]}],
                        'generationConfig': {
                            'responseMimeType': 'application/json',
                            'responseSchema': schema,
                            'temperature': 0.8
                        }
                    }
                )
                raw_vars = json.loads(out.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', '{}')).get('variations', [])
                if isinstance(raw_vars, list) and len(raw_vars) > 0:
                    variations = raw_vars
            except Exception as e:
                print(f"Gemini remix error, falling back to local generator: {e}")

        # Fallback generator if Gemini failed or no key
        if not variations or len(variations) < clip_count:
            kw = keywords.split()[0] if keywords else "สินค้า"
            fallback_angles = [
                ("โปรโมชั่นลดแรง", f"{kw} ลดกระหน่ำ 50% วันนี้", "โปรด่วน", f"โปรโมชั่นสุดเดือด {keywords} ลดพิเศษเฉพาะวันนี้เท่านั้น ห้ามพลาดเด็ดขาด"),
                ("แก้ปัญหาตรงจุด", f"แก้ปัญหาได้จริงด้วย {kw}", "ของมันต้องมี", f"เบื่อไหมกับปัญหาเดิมๆ ลอง {keywords} แล้วชีวิตจะสะดวกขึ้นทันตา"),
                ("รีวิวป้ายยาของแท้", f"รีวิวของจริง {kw} ดีเกินคาด", "รีวิวเด็ด", f"ทดลองใช้ {keywords} แล้วบอกเลยว่าประทับใจสุดๆ คุ้มค่าคุ้มราคามาก"),
                ("ฟังก์ชันเด่นใช้ง่าย", f"ฟังก์ชันครบจบ {kw} ตัวท็อป", "ตัวแรง", f"จุดเด่นที่ทุกคนหลงรัก {keywords} ใช้งานง่าย ทนทาน ดีไซน์สวยงาม"),
                ("การันตีความคุ้มค่า", f"{kw} คุ้มสุดๆ การันตีคุณภาพ", "คุ้มเกินราคา", f"จ่ายน้อยแต่ได้คุณภาพระดับพรีเมียม {keywords} คุ้มค่าที่สุดในรุ่นนี้"),
                ("เตือนก่อนของจะหมด", f"ด่วน {kw} ล็อตสุดท้ายใกล้หมด", "ล็อตสุดท้าย", f"ล็อตสุดท้ายแล้วสำหรับ {keywords} ใครกำลังเล็งอยู่ สั่งก่อนหมดโปรได้เลย")
            ]
            variations = []
            for i in range(clip_count):
                angle, hdr, bdg, scr = fallback_angles[i % len(fallback_angles)]
                variations.append({
                    'version_index': i + 1,
                    'header_top': hdr,
                    'badge_text': bdg,
                    'hook_angle': angle,
                    'script_text': scr
                })

        # Enrich variations with distinct voices, templates, transitions, and video slice offsets
        import random
        shuffled_tpl = templates_pool.copy()
        random.shuffle(shuffled_tpl)
        shuffled_trn = transitions_pool.copy()
        random.shuffle(shuffled_trn)

        enriched = []
        for i, item in enumerate(variations[:clip_count]):
            v_idx = i + 1
            voice = voices_pool[i % len(voices_pool)]
            template = shuffled_tpl[i % len(shuffled_tpl)]
            transition = shuffled_trn[i % len(shuffled_trn)]

            max_start = max(0.0, video_dur - target_dur)
            if clip_count > 1 and max_start > 0:
                start_time = round((i / (clip_count - 1)) * max_start, 2)
            else:
                start_time = 0.0

            enriched.append({
                'version_index': v_idx,
                'version_name': f"เวอร์ชัน {v_idx}",
                'header_top': item.get('header_top', f"เวอร์ชัน {v_idx}"),
                'badge_text': item.get('badge_text', f"V{v_idx}"),
                'hook_angle': item.get('hook_angle', 'คลิปขายหลายแบบ'),
                'script_text': item.get('script_text', keywords),
                'voice_name': voice,
                'template_style': template,
                'transition': transition,
                'video_start_time': start_time,
                'target_duration': target_dur
            })

        return self.send_json({
            'status': 'ok',
            'clip_count': len(enriched),
            'target_duration': target_dur,
            'source_video_duration': video_dur,
            'variations': enriched
        })

if __name__ == '__main__':'''

if "if __name__ == '__main__':" in text:
    text = text.replace("if __name__ == '__main__':", method_code, 1)
    print('Added dropclip_remix_plan method to server.py!')
else:
    print('Warning: if __name__ == __main__ not found!')

with open('server.py', 'w', encoding='utf-8') as f:
    f.write(text)
print('Successfully saved server.py!')
