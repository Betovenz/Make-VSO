"""Animation Studio: reusable library (characters, locations), captions, export extras and AI status."""
import base64, json, re, threading, time
import gemini_bridge
from pathlib import Path

_LOCK = threading.Lock()
_KINDS = {'character': 'characters.json', 'location': 'locations.json'}


def _slug(v, default='item'):
    return re.sub(r'[^a-z0-9_]', '', str(v or '').lower().replace(' ', '_'))[:40] or default


def _read(lib_dir: Path, kind):
    f = lib_dir / _KINDS[kind]
    if not f.is_file():
        return []
    try:
        data = json.loads(f.read_text(encoding='utf-8'))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _write(lib_dir: Path, kind, items):
    lib_dir.mkdir(parents=True, exist_ok=True)
    f = lib_dir / _KINDS[kind]
    tmp = f.with_suffix('.tmp')
    tmp.write_text(json.dumps(items, ensure_ascii=False), encoding='utf-8')
    tmp.replace(f)


def library(lib_dir: Path):
    return {'characters': _read(lib_dir, 'character'), 'locations': _read(lib_dir, 'location')}, 200


def save_item(d, lib_dir: Path):
    kind = d.get('kind')
    item = d.get('item') or {}
    if kind not in _KINDS:
        return {'error': 'ชนิดไม่ถูกต้อง'}, 400
    if kind == 'character':
        if not item.get('svg'):
            return {'error': 'ตัวละครยังไม่มีโค้ด SVG'}, 400
        clean = {k: item.get(k, '') for k in ('id', 'name', 'role', 'description', 'svg', 'style', 'kind')}
    else:
        clean = {'id': item.get('id'), 'name': item.get('name') or item.get('id'), 'setting': item.get('setting', ''),
                 'spots': item.get('spots') or [], 'bg_svg': item.get('bg_svg', ''), 'aspect': item.get('aspect', '9:16')}
    clean['id'] = _slug(clean.get('id'), kind)
    clean['savedAt'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    with _LOCK:
        items = [x for x in _read(lib_dir, kind) if x.get('id') != clean['id']]
        items.insert(0, clean)
        _write(lib_dir, kind, items[:200])
    return {'ok': True, 'id': clean['id']}, 200


def delete_item(d, lib_dir: Path):
    kind = d.get('kind')
    if kind not in _KINDS:
        return {'error': 'ชนิดไม่ถูกต้อง'}, 400
    with _LOCK:
        _write(lib_dir, kind, [x for x in _read(lib_dir, kind) if x.get('id') != d.get('id')])
    return {'ok': True}, 200


# ---------------------------------------------------------------- caption + hashtags
def caption(d, key, gemini_json):
    title = (d.get('title') or '').strip()
    hook = (d.get('hook') or '').strip()
    story = (d.get('story') or '').strip()[:2500]
    fallback_tags = ['#แอนิเมชัน', '#เรื่องเล่า', '#สาระน่ารู้', '#คลิปสั้น', '#fyp', '#animation', '#storytime']
    if key or gemini_bridge.wants('script'):
        prompt = f'''เขียนแคปชันโพสต์ TikTok / Reels / YouTube Shorts ภาษาไทยสำหรับคลิปแอนิเมชันนี้
ชื่อเรื่อง: {title}
ฮุก: {hook}
เนื้อเรื่อง: {story}
กฎ: caption 2-3 บรรทัด บรรทัดแรกเป็นฮุกชวนกดดู บรรทัดสุดท้ายชวนคอมเมนต์ ใช้อีโมจิ 1-3 ตัว ไม่ใส่แฮชแท็กใน caption
hashtags 8-12 อัน ผสมไทยและอังกฤษ เฉพาะเจาะจงกับเรื่อง + ทั่วไป 2-3 อัน ขึ้นต้นด้วย #'''
        schema = {'type': 'OBJECT', 'properties': {'caption': {'type': 'STRING'}, 'hashtags': {'type': 'ARRAY', 'items': {'type': 'STRING'}}},
                  'required': ['caption', 'hashtags']}
        try:
            out = gemini_json(key, prompt, schema, temperature=0.9, thinking='low', max_tokens=2000)
            tags = []
            for t in out.get('hashtags', []):
                t = '#' + re.sub(r'[\s#]+', '', str(t))
                if len(t) > 1 and t not in tags:
                    tags.append(t)
            return {'caption': str(out.get('caption', '')).strip(), 'hashtags': tags[:12], 'ai': True}, 200
        except Exception as ex:
            print('[Make VSO][anim] caption notice:', ex)
    text = (hook or title) + '\n' + 'ดูจนจบแล้วคอมเมนต์บอกหน่อยว่าคุณคิดยังไง 👇'
    return {'caption': text, 'hashtags': fallback_tags, 'ai': False}, 200


# ---------------------------------------------------------------- export extras (cover image, caption text)
def save_extra(d, exports_dir: Path):
    name = Path(str(d.get('name') or '')).name
    mp4 = exports_dir / name
    if not name.endswith('.mp4') or not mp4.is_file():
        return {'error': 'ไม่พบไฟล์วิดีโอ'}, 404
    kind = d.get('kind')
    if kind == 'cover':
        raw = base64.b64decode(str(d.get('data') or '').split(',')[-1])
        if raw[:2] != b'\xff\xd8':
            return {'error': 'ภาพปกต้องเป็น JPEG'}, 400
        out = mp4.with_suffix('.jpg')
        out.write_bytes(raw)
    elif kind == 'caption':
        out = mp4.with_suffix('.txt')
        out.write_text(str(d.get('data') or ''), encoding='utf-8')
    else:
        return {'error': 'ชนิดไม่ถูกต้อง'}, 400
    return {'ok': True, 'path': str(out.resolve())}, 200
