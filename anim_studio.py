"""Animation Studio backend for Make VSO.

Vector stick-figure animation pipeline:
  1. story      - Gemini writes the story, cast and scene list from a title + outline
  2. character  - Gemini writes SVG code for each character on a fixed skeleton
  3. (voice)    - per-scene TTS reuses /api/video/tts in server.py
  4. motion     - Gemini writes a JSON motion timeline per scene, timed to the subtitles
  5. background - Gemini image model paints a background; without image quota the text model draws it as SVG
Projects and generated background images are stored under APP_DIR/anim_projects.
"""
import base64, json, re, time, uuid
import gemini_bridge
from anim_examples import KING_SVG, PIRATE_SVG, LADY_SVG, CHIBI_SVG, CHIBI_GIRL_SVG, PAPER_SVG, FORGE_BG_SVG
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import openrouter_api

_OPENROUTER_CFG = {'key': '', 'model': 'openrouter/free', 'provider': 'auto'}

def sync_openrouter(key='', model='openrouter/free', provider='auto'):
    _OPENROUTER_CFG['key'] = (key or '').strip()
    _OPENROUTER_CFG['model'] = (model or 'openrouter/free').strip()
    _OPENROUTER_CFG['provider'] = (provider or 'auto').strip()

TEXT_MODELS = ['gemini-3.8-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite']  # gemini-2.5-flash is retired (HTTP 404)
MODEL_STATUS = {}  # model -> {'state': 'ok'|'quota'|'error', 'at': epoch, 'msg': str}


QUOTA_SHOW_SECONDS = 30 * 60  # a 'quota' mark older than this is shown as unknown (per-minute limits reset)
_STATUS_KEY = {'key': None}


def sync_key(key):
    """Forget model health recorded with a different API key (the user switched keys)."""
    key = (key or '').strip()
    if _STATUS_KEY['key'] is not None and key != _STATUS_KEY['key']:
        MODEL_STATUS.clear()
    _STATUS_KEY['key'] = key


def _mark(model, state, msg=''):
    MODEL_STATUS[model] = {'state': state, 'at': time.time(), 'msg': str(msg)[:160]}


def status(key=None):
    if key is not None:
        sync_key(key)
    now = time.time()
    for m, st in list(MODEL_STATUS.items()):
        if st['state'] != 'ok' and now - st['at'] > QUOTA_SHOW_SECONDS:
            MODEL_STATUS.pop(m, None)
    rows = []
    for m in TEXT_MODELS + IMAGE_MODELS:
        st = MODEL_STATUS.get(m)
        rows.append({'model': m, 'kind': 'image' if m in IMAGE_MODELS else 'text',
                     'state': st['state'] if st else 'unknown', 'ago': int(now - st['at']) if st else None, 'msg': st['msg'] if st else ''})
    return {'models': rows}, 200
IMAGE_MODELS = ['gemini-2.5-flash-image', 'gemini-3-pro-image-preview']

ACTIONS = ['idle', 'walk', 'run', 'talk', 'wave', 'point', 'jump', 'nod', 'shake_head', 'think',
           'surprised', 'celebrate', 'dance', 'sad', 'angry', 'laugh', 'sit', 'bow', 'work']
PROPS = ['sun', 'moon', 'cloud', 'stars', 'tree', 'pine', 'bush', 'flower', 'house', 'castle',
         'building', 'mountain', 'hill', 'rock', 'table', 'chair', 'lamp', 'barrel', 'crate',
         'sign', 'boat', 'flag', 'fence', 'door', 'window', 'bookshelf']
PARTICLES = ['none', 'rain', 'snow', 'sparkles', 'leaves', 'dust', 'stars']
ITEMS = ['spear', 'sword', 'sword_broken', 'shield', 'bow_arrow', 'net', 'rope', 'hammer', 'axe', 'shovel', 'torch', 'campfire',
         'banana', 'apple', 'fruit_basket', 'meat', 'fish', 'bone', 'bread', 'cake', 'cup', 'bottle', 'pot',
         'book', 'scroll', 'letter', 'map', 'coin', 'coin_bag', 'treasure_chest', 'key', 'crown', 'gift',
         'flower', 'heart', 'phone', 'laptop', 'money', 'bucket', 'rock_small', 'stick', 'egg', 'cannonball']
SETPIECES = ['anvil', 'furnace', 'throne', 'table', 'chair', 'desk', 'bed', 'cauldron', 'barrel', 'crate', 'chest',
             'bookshelf', 'door', 'campfire', 'tree', 'rock', 'cannon', 'market_stall', 'well', 'weapon_rack', 'cart', 'statue',
             'hole', 'mushroom']
STORY_TEMPLATES = {
    'if_you_were': ('ถ้าคุณเกิดเป็น…', 'ฉาก 1 ฮุก "ถ้าคุณเกิดเป็น [อาชีพ/คน] ใน [ยุค/สถานที่]" → 3-5 ฉาก ชีวิตประจำวันที่ยากลำบากหรือแปลก พร้อมข้อเท็จจริงที่คนไม่รู้ '
                    '→ 1 ฉากเหตุการณ์ใหญ่ที่เปลี่ยนชีวิต → ฉากสุดท้ายถามคนดู "คุณคิดว่าจะรอดไหม?"'),
    'day_in_life': ('1 วันในชีวิตของ…', 'เล่าตามเวลา เช้า-สาย-บ่าย-เย็น-ค่ำ แต่ละช่วงมีปัญหาหรือเรื่องตลก 1 อย่าง ใส่เวลาในคำพากย์ เช่น "6 โมงเช้า…" ปิดด้วยข้อคิด'),
    'why': ('ทำไม…ถึง…?', 'ฉาก 1 ตั้งคำถามที่คนสงสัย → อธิบายเหตุผลทีละข้อ 3 ข้อ แต่ละข้อมีภาพเปรียบเทียบที่ตัวละครแสดงให้ดู → สรุปคำตอบที่หักมุมหรือน่าทึ่ง'),
    'legend': ('ตำนาน / ประวัติศาสตร์ย่อ', 'เล่าแบบนิทาน: สถานการณ์เริ่มต้น → ตัวเอกเจออุปสรรค → พยายาม 2 ครั้ง → จุดพลิก → ผลลัพธ์ที่กลายเป็นตำนาน ปิดด้วย "และนั่นคือที่มาของ…"'),
    'twist_comedy': ('ตลกหักมุม', 'ปูเรื่องจริงจัง 2-3 ฉาก ให้คนดูคาดเดาตอนจบ → หักมุมเป็นเรื่องตลกที่ไม่มีใครคาด → ฉากสุดท้ายมุกปิด (punchline) สั้นๆ'),
    'life_lesson': ('บทเรียนชีวิต', 'ตัวละครทำผิดพลาดเพราะนิสัยหนึ่ง → ผลกระทบ → มีคนสอนหรือเจอเหตุการณ์ที่ทำให้เข้าใจ → เปลี่ยนตัวเอง → ข้อคิดสั้นๆ ที่คนอยากแชร์'),
}
BEAT_VERBS = ['enter', 'exit', 'walk_to', 'run_to', 'work_at', 'hold', 'pick_up', 'drop', 'give', 'throw', 'eat',
              'talk', 'point', 'wave', 'nod', 'shake_head', 'think', 'surprised', 'celebrate', 'dance', 'sad', 'angry',
              'laugh', 'bow', 'jump', 'sit', 'idle', 'sit_on', 'appear', 'vanish', 'fall_into', 'drop_in', 'float', 'land']
# code-drawn scene effects (web/anim-studio.js FX); anchors: character id (+ .hand/.handL/.head), item id, spot id, "sky"
FX_TYPES = ['sparks', 'lightning', 'flash', 'glow', 'current', 'attract', 'smoke', 'shake', 'storm', 'wind', 'rain', 'flood', 'speedlines']
FX_HELP = """- sparks at=จุด/ของ/ตัวละคร: ประกายไฟฟ้าแตกเปรี๊ยะ (ไฟฟ้าสถิต ช็อต ลัดวงจร)
- lightning at=เป้าที่ฟ้าผ่าลง (ของ ตัวละคร จุด): สายฟ้าฟาดจากฟ้า + จอสว่างวาบ
- flash: จอสว่างวาบทั้งจอ (ระเบิดแสง ความคิดแวบ)
- glow at=ของ/จุด/ตัวละคร: เรืองแสงเป็นจังหวะ (ของวิเศษ ของมีพลัง หลอดไฟติด)
- current at=ต้นทาง to=ปลายทาง: ลำแสง/กระแสไฟวิ่งเป็นจุดๆ ตามเส้น (ไฟฟ้าวิ่งตามเชือก/สาย พลังส่งต่อ)
- attract at=ต้นทาง to=ปลายทาง: เศษชิ้นเล็กๆ ลอยจากต้นทางไปติดที่ปลายทาง (แม่เหล็กดูดตะปู อำพันดูดกระดาษ)
- smoke at=จุด/ของ: ควันลอยขึ้น (ของไหม้ เครื่องจักร หม้อต้ม)
- shake: จอสั่น (แรงกระแทก ระเบิด ฟ้าผ่าใกล้ๆ)
- storm: พายุทั้งจอ ฟ้ามืด ลมกรรโชก ใบไม้/กระดาษ/ไพ่ปลิวว่อน ฝนตก (พายุ ลมหมุน) — ไม่ต้องใส่ at, dur ไม่ใส่ = ทั้งฉาก
- wind: ลมพัดแรง เส้นลมและใบไม้ปลิว (ลมพัด ลมแรง) — ไม่ต้องใส่ at
- rain: ฝนตกทั้งจอ
- flood: น้ำขึ้นท่วมพื้น มีคลื่น (ทะเลน้ำตา น้ำท่วม กระแสน้ำพัด) at="drain" = น้ำที่ท่วมอยู่ค่อยๆ ลดลง
- speedlines: เส้นวิ่งขึ้นทั้งจอ ให้รู้สึกว่ากำลังร่วงลงหลุม/อุโมงค์ลึก (ใช้คู่กับ float)"""
EMOTES = ['exclaim', 'question', 'heart', 'idea', 'sweat', 'anger', 'zzz', 'music', 'sparkle', 'tears', 'dots', 'skull']

SKELETON_SPEC = '''STYLE (match exactly — popular "stick figure in costume" YouTube animation look):
- Big round WHITE head for humans (about 1/3 of total height; animals/objects/creatures follow the CHARACTER KIND rules instead) with a soft light-grey crescent shadow on the lower-left
  (clipPath trick: grey circle, then a white circle offset up-right, both clipped to the head), outline #222 width 4.
- Face: small solid dark oval eyes, THICK short angled eyebrows (stroke 5-6, round caps) that give a strong expression
  (grumpy / determined / surprised), small simple mouth. Optional mustache/beard/glasses that fit the role.
- Limbs are thin black stick lines (#222, width 5.5-6, round caps), tiny white circle hands, small dark boots/shoes.
- The COSTUME is the star: a full flat-colour garment covering the torso as a trapezoid from shoulders (y≈114) to
  hips/thighs (y≈205-225) — robe, tunic, striped shirt, apron, coat, armour — with 1-2 tone shading on the right side
  (darker overlay, opacity .12), trims, belts, buttons, patterns (stripes via clipPath), short sleeves on the arms.
  Headwear that instantly tells the role (crown, bandana with dots, mortarboard, helmet, chef hat, hood, hair).
  HANDS ARE ALWAYS EMPTY: never draw tools, weapons, sceptres, bags or any held object in the arm groups or anywhere else.
  The animation engine places held objects in the hands itself; anything drawn here would float in the wrong place.
- Bold saturated colours, dark outlines #222 width 2-3 on clothes, clean shapes, no thin noisy detail, no text.
- THE FACE MUST STAY VISIBLE because it is animated: nothing may cover x 70-130, y 40-96 except the face parts.
  Headwear sits ON TOP of the head (its lower edge no lower than y≈36; a bandana/hood may come down to y≈44 at the sides).
  A mustache is small and sits between eyes and mouth (y≈70-77), never over the mouth. Inside the head group draw
  brows, eyes, then mouth_closed and mouth_open LAST so they are on top.
- Objects with depth are drawn in a slight 3/4 view, not as flat front rectangles
  (e.g. mortarboard = a thin rhombus board on top of a small cap band; book = cover + page edge).
- Arm groups contain only: the stick limb line, a sleeve on the upper arm (optional small cuff), and the white hand circle.
- NON-HUMAN characters (animals, dinosaurs, robots, monsters): keep the exact same skeleton and group ids, but replace the
  round white head with that creature's head shape and colour (e.g. green dinosaur snout with teeth, cat ears + whiskers),
  still with clear eyes/brows/mouth groups, and make the torso its body (scales, fur, belly patch, tail drawn in the body group).

SKELETON (mandatory — the engine rotates parts around these pivots):
- Root: <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="2">, front-facing, standing straight,
  feet touching y=296, centred on x=100. Hats/props may go up to y=-40.
- Top-level groups in exactly this order (= layering):
  1. <g id="leg_l">  hip (96,196) -> foot (88,286) + boot ending at y=296, plus trouser leg if any
  2. <g id="leg_r">  hip (104,196) -> foot (112,286) + boot
  3. <g id="body">   neck (100,104) -> hips (100,198) stick line + the whole costume torso
  4. <g id="arm_l">  shoulder (82,122) -> hand (66,186); sleeve near the shoulder; white hand circle at the end
  5. <g id="arm_r">  shoulder (118,122) -> hand (134,186); sleeve; hand (empty)
  6. <g id="head">   head circle cx=100 cy=58 r=48 + shading + hair/headwear, and INSIDE it:
       <g id="brows"> (around y=46-54)  <g id="eyes"> (around y=60)
       <g id="mouth_closed"> (around y=84)  <g id="mouth_open"> (dark open mouth around y=84, same place)
- Gradients and clipPaths go in <defs> at the top; reference them with url(#id).
- Forbidden: <script>, <foreignObject>, <image>, <text>, <use>, <a>, <style>, event attributes, external links, CSS animation.
- Allowed: g, defs, path, circle, ellipse, rect, line, polyline, polygon, linearGradient, radialGradient, stop, clipPath.'''


def _gemini_url(model, key, kind='generateContent'):
    return f'https://generativelanguage.googleapis.com/v1beta/models/{model}:{kind}?key={key}'


def _post_json(url, payload, timeout=90):
    req = Request(url, data=json.dumps(payload).encode('utf-8'),
                  headers={'Content-Type': 'application/json', 'User-Agent': 'MakeVSO/1.0'}, method='POST')
    with urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8'))


def _short_error(ex):
    cached = getattr(ex, '_vso_msg', None)
    if cached:
        return cached
    if isinstance(ex, HTTPError):
        try:
            detail = ex.read().decode('utf-8', errors='replace')
            msg = json.loads(detail).get('error', {}).get('message', detail)
        except Exception:
            msg = str(ex)
        out = f'HTTP {ex.code}: {str(msg)[:300]}'
        if ex.code in (400, 401, 403) and 'key' in out.lower():
            out += ' — ตรวจสอบ Gemini API key ใน Settings (ต้องขึ้นต้นด้วย AIza)'
    else:
        out = str(ex)[:300]
    try:
        ex._vso_msg = out
    except Exception:
        pass
    return out


def gemini_json(key, prompt, schema=None, temperature=0.8, timeout=90, thinking=None, max_tokens=None, raw=False, task='script'):
    """Call Gemini text models with JSON output, trying fallbacks. Returns parsed JSON.
    raw=True asks for plain text instead and returns {'text': ...} (used for SVG, where models often break JSON escaping).
    task ('script' | 'draw' | 'subtitle') decides, per Settings, whether the Chrome extension (Gemini web) does the job."""
    if gemini_bridge.wants(task):
        try:
            return gemini_bridge.call(task, prompt, schema, raw)
        except Exception as ex:
            if not key:
                raise RuntimeError(str(ex))
            print(f'[Make VSO][anim] Gemini web notice ({task}): {ex} — using the API instead')
    orkey = _OPENROUTER_CFG.get('key', '')
    ormodel = _OPENROUTER_CFG.get('model', 'openrouter/free')
    provider = _OPENROUTER_CFG.get('provider', 'auto')

    if provider == 'openrouter_only' or (provider == 'openrouter_first' and orkey) or (not key and orkey):
        try:
            return openrouter_api.openrouter_chat(orkey, ormodel, prompt, schema=schema, temperature=temperature, timeout=timeout, raw=raw, max_tokens=max_tokens)
        except Exception as ex:
            if provider == 'openrouter_only' or not key:
                raise RuntimeError(str(ex))
            print(f'[Make VSO][anim] OpenRouter notice ({task}): {ex} — using Gemini instead')

    if not key:
        raise RuntimeError('ใส่ Gemini API key หรือ OpenRouter API key ที่ Settings หรือเปิดใช้ Extension ก่อนครับ')
    sync_key(key)
    last = None
    for model in TEXT_MODELS:
        cfg = {'responseMimeType': 'text/plain' if raw else 'application/json', 'temperature': temperature}
        if schema and not raw:
            cfg['responseSchema'] = schema
        if max_tokens:  # stops runaway / repeating replies early
            cfg['maxOutputTokens'] = max_tokens
        if thinking == 'low':  # fast planning calls (story, motion)
            cfg['thinkingConfig'] = {'thinkingBudget': 512} if model.startswith('gemini-2.5') else {'thinkingLevel': 'low'}
        elif thinking is not None and model.startswith('gemini-2.5'):
            cfg['thinkingConfig'] = {'thinkingBudget': thinking}
        try:
            out = _post_json(_gemini_url(model, key), {'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': cfg}, timeout)
            parts = out.get('candidates', [{}])[0].get('content', {}).get('parts', [])
            text = ''.join(p.get('text', '') for p in parts if isinstance(p, dict))
            if not text:
                raise ValueError('Gemini ไม่ได้ส่งข้อความกลับมา')
            text = re.sub(r'^```(?:json|svg|xml)?\s*|\s*```$', '', text.strip())
            result = {'text': text} if raw else json.loads(text)
            _mark(model, 'ok')
            return result
        except Exception as ex:
            last = ex
            msg = _short_error(ex)
            _mark(model, 'quota' if ('429' in msg or 'quota' in msg.lower()) else 'error', msg)
            print(f'[Make VSO][anim] {model} notice: {msg}')
    if orkey and provider != 'gemini_only':
        try:
            print(f'[Make VSO][anim] Falling back to OpenRouter ({ormodel})')
            return openrouter_api.openrouter_chat(orkey, ormodel, prompt, schema=schema, temperature=temperature, timeout=timeout, raw=raw, max_tokens=max_tokens)
        except Exception as ex:
            last = ex
    raise RuntimeError('Google AI ตอบกลับไม่สำเร็จ: ' + _short_error(last))


# ---------------------------------------------------------------- sanitizing
_FORBIDDEN_TAGS = re.compile(r'<\s*(script|foreignObject|iframe|image|use|a|style|object|embed|audio|video)\b[\s\S]*?(?:/\s*>|<\s*/\s*\1\s*>)', re.I)
_EVENT_ATTR = re.compile(r'\s(on[a-z]+|href|xlink:href)\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)', re.I)


def clean_svg(svg):
    svg = str(svg or '').strip()
    m = re.search(r'<svg[\s\S]*</svg>', svg, re.I)
    if not m:
        return ''
    svg = m.group(0)
    for _ in range(3):
        svg = _FORBIDDEN_TAGS.sub('', svg)
    svg = re.sub(r'<\s*/\s*(script|foreignObject|iframe|image|use|a|style|object|embed|audio|video)\s*>', '', svg, flags=re.I)
    svg = _EVENT_ATTR.sub('', svg)
    svg = re.sub(r'javascript:', '', svg, flags=re.I)
    return svg


def missing_parts(svg):
    need = ['leg_l', 'leg_r', 'body', 'arm_l', 'arm_r', 'head', 'eyes', 'mouth_closed', 'mouth_open']
    return [p for p in need if not re.search(r'id\s*=\s*["\']' + p + r'["\']', svg)]


# ---------------------------------------------------------------- endpoints
def _slug(v, default='place'):
    return re.sub(r'[^a-z0-9_]', '', str(v or '').lower().replace(' ', '_'))[:40] or default


MAX_STORY_SECONDS = 2 * 3600
SCENE_SECONDS = 6
PART_SCENES = 10  # scenes per call for long stories


NARRATIVE_MODES = {
    'story': ('เล่าเรื่อง', 'ผู้บรรยายเล่าเรื่องเป็นหลัก น้ำเสียงเล่าเรื่องชวนติดตาม ตัวละครพูดเองได้บ้างในจังหวะสำคัญ (speaker = id ตัวละคร)'),
    'fairytale': ('เล่านิทาน', 'น้ำเสียงคนเล่านิทานให้เด็กฟัง อบอุ่น ภาษาง่าย ฉากแรกขึ้นต้นแบบนิทาน (เช่น "กาลครั้งหนึ่งนานมาแล้ว...") '
                  'ผู้บรรยายเล่าเป็นหลัก ตัวละครพูดสั้นๆ ได้บ้าง ฉากสุดท้ายปิดด้วย "นิทานเรื่องนี้สอนให้รู้ว่า..." ห้ามหักมุมน่ากลัว'),
    'podcast': ('Podcast', 'รูปแบบพอดแคสต์: ตัวละคร 2 ตัวเป็นพิธีกรคุยกันเรื่องหัวข้อนี้แบบเป็นกันเอง ถาม-ตอบ แซว ยกตัวอย่าง เล่าเกร็ด '
                'ทุกฉาก speaker ต้องเป็น id ของพิธีกรสลับกันไป (ห้ามใช้ narrator) ใช้สถานที่เดียวคือห้องอัดพอดแคสต์ '
                'ท่าทางเน้น talk, nod, laugh, point, think ปิดท้ายด้วยสรุปและชวนติดตามตอนหน้า'),
    'drama': ('การละคร', 'รูปแบบละคร: ตัวละครพูดบทของตัวเองเป็นหลัก (speaker = id ตัวละครที่พูด) อย่างน้อย 3 ใน 4 ของฉาก '
              'บทพูดมีอารมณ์ ขัดแย้ง โต้ตอบกัน ผู้บรรยายใช้แค่เปิดเรื่องหรือเปลี่ยนฉาก คำพากย์ในฉากที่ตัวละครพูดคือคำพูดของตัวนั้นเท่านั้น'),
}


def _scene_items(raw):
    """Stock item ids pass as-is; anything else becomes a slug the story-object scan will describe and draw."""
    out = []
    for i in raw or []:
        v = str(i or '').strip()
        v = v if v in ITEMS else _slug(v, '')
        if v and v not in out and v not in ('none', 'nothing'):
            out.append(v)
    return out[:3]


def _size(v):
    """normal body size of a character (adult = 1); None when not given or plain 1"""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return round(min(2.5, max(0.3, f)), 2) if f > 0 and abs(f - 1) > 0.04 else None


def story(d, key):
    title = (d.get('title') or '').strip()
    outline = (d.get('outline') or '').strip()
    if not title and not outline:
        return {'error': 'ใส่ชื่อเรื่องหรือเค้าโครงก่อน'}, 400
    duration = max(15, min(MAX_STORY_SECONDS, int(d.get('duration') or 60)))
    mode = d.get('mode') or ''  # '' = whole short story in one call, 'plan' = cast + chapters, 'part' = scenes of one chapter
    scene_count = max(3, round(duration / SCENE_SECONDS))
    chapters_in = [c for c in (d.get('chapters') or []) if isinstance(c, dict)]
    part_i = int(d.get('chapter') or 0)
    if mode == 'part':
        scene_count = max(1, min(PART_SCENES, int(d.get('scene_count') or PART_SCENES)))
    chapter_count = max(2, -(-scene_count // PART_SCENES)) if mode == 'plan' else 0
    mood = (d.get('mood') or 'สนุก ชวนติดตาม').strip()
    default_art = ('ภาพประกอบหนังสือนิทานเด็ก Chibi Storybook สีพาสเทลอบอุ่น น่ารักสดใส สบายตา'
                   if d.get('char_style') == 'chibi'
                   else 'งานตัดกระดาษซ้อนชั้น Paper Cutout Craft สีอบอุ่น มีมิติแสงเงากระดาษ สบายตา'
                   if d.get('char_style') == 'paper'
                   else 'stick figure การ์ตูน หัวกลมขาว ใส่ชุดตามบทบาท ฉากหลังการ์ตูนเรียบง่าย สบายตา')
    art = (d.get('art_style') or default_art).strip()
    brief = style_brief(d.get('char_style'))
    if brief:
        art += f'\nสไตล์ตัวละคร: {brief} — description ของตัวละครทุกตัวต้องเขียนให้เข้ากับสไตล์นี้'
    nmode = NARRATIVE_MODES.get(d.get('narrative') or 'story', NARRATIVE_MODES['story'])
    narr_txt = f'\nวิธีเล่า: {nmode[0]} — {nmode[1]}\n'
    source = (d.get('source_work') or '').strip()
    source_txt = (('\nเรื่องต้นฉบับที่ต้องอ้างอิง: ' + source + '\n') if source else '') + (
        '\nถ้าเรื่องนี้ (จากชื่อเรื่อง เค้าโครง หรือเรื่องต้นฉบับ) เป็นนิทาน วรรณกรรม ตำนาน การ์ตูน หรือเรื่องที่มีอยู่แล้ว '
        '(เช่น สโนว์ไวท์, Alice in Wonderland, หนูน้อยหมวกแดง, สังข์ทอง, ซินเดอเรลล่า):\n'
        '1) ต้องใส่ตัวละครสำคัญและตัวละครเอกลักษณ์ของเรื่องนั้นให้ครบ ห้ามตัดบทสำคัญทิ้งเด็ดขาด '
        '(เช่น สโนว์ไวท์ ต้องมี สโนว์ไวท์, ราชินีใจร้าย, นายพราน, เจ้าชาย และคนแคระทั้ง 7; '
        'อลิซในแดนมหัศจรรย์ ต้องมี อลิซ, กระต่ายขาว, หนอนผีเสื้อ, แมวเชสเชียร์, Mad Hatter, March Hare, ราชินีโพแดง ฯลฯ)\n'
        '2) ต้องมีฉากและเหตุการณ์สำคัญของต้นฉบับครบถ้วนตั้งแต่ต้นจนจบ ห้ามข้ามช่วงสำคัญของเรื่อง\n'
        '3) description ของตัวละครต้องแต่งกายให้คล้ายภาพจำของต้นฉบับมากที่สุด: สีและทรงชุด ลวดลาย ทรงผมและสีผม ผ้ากันเปื้อน หมวก โบว์ '
        'เครื่องประดับ หรือรูปสัตว์ประจำตัว (เช่น Alice = blue knee-length dress, white pinafore apron, long blonde hair, black headband; '
        'Mad Hatter = huge green top hat with a card tucked in band, bow tie, mismatched coat) สถานที่ก็ให้ตรงกับต้นฉบับ '
        'และใส่ชื่อเรื่องต้นฉบับในฟิลด์ source_work (ถ้าเป็นเรื่องแต่งใหม่ให้เว้นว่าง)\n')
    tpl = STORY_TEMPLATES.get(d.get('template') or '')
    tpl_txt = f'\nรูปแบบเรื่อง "{tpl[0]}" ต้องเดินเรื่องตามโครงนี้: {tpl[1]}\n' if tpl else ''
    fixed_chars = [c for c in (d.get('fixed_characters') or []) if c.get('id')]
    fixed_locs = [l for l in (d.get('fixed_locations') or []) if l.get('id')]
    fixed_txt = ''
    if fixed_chars:
        fixed_txt += ('\nตัวละครของเรื่องนี้กำหนดไว้แล้ว (ตัวละครประจำช่อง) ให้ใช้เฉพาะตัวเหล่านี้ ห้ามสร้างตัวใหม่ ใช้ id ตามนี้:\n'
                      + '\n'.join(f'- {c["id"]}: {c.get("name", "")} ({c.get("role", "")}) {str(c.get("description", ""))[:140]}' for c in fixed_chars) + '\n')
    if fixed_locs:
        fixed_txt += ('สถานที่กำหนดไว้แล้ว ให้ใช้เฉพาะสถานที่และจุดเหล่านี้ (id เดิม):\n'
                      + '\n'.join(f'- {l["id"]}: {str(l.get("setting", ""))[:140]} | จุด: ' + ', '.join(f'{sp.get("id")}({sp.get("prop")}, x={sp.get("x")})' for sp in l.get('spots', [])) for l in fixed_locs) + '\n')
    if d.get('aspect') == '16:9':
        layout_rule = ('จอแนวนอนกว้าง: set piece ได้ 2-3 ชิ้น จุดห่างกันอย่างน้อย 0.25 กระจายซ้าย-กลาง-ขวา '
                       'เช่น ร้านตีเหล็ก: furnace x=0.15, anvil x=0.5, door none x=0.88')
    else:
        layout_rule = ('จอแนวตั้งแคบ: set piece ไม่เกิน 2 ชิ้นต่อสถานที่ และต้องอยู่ชิดขอบ (x 0.12-0.22 หรือ 0.78-0.88) '
                       'ตรงกลาง x 0.3-0.7 ต้องว่างไว้ให้ตัวละครยืน (ใส่เป็นจุดยืน prop none ได้) '
                       'เช่น ร้านตีเหล็ก: furnace x=0.15, center none x=0.45, anvil x=0.82')
    per_scene = 'ฉากละ 4-8 วินาที เสียงพากย์ไทยพูดได้ ~12 ตัวอักษรต่อวินาที คำพากย์ฉากละ 1-2 ประโยค ~50-90 ตัวอักษร'
    if mode == 'part':
        outline_txt = '\n'.join(f'  ช่วงที่ {k + 1}: {str(c.get("summary", ""))[:500]}' for k, c in enumerate(chapters_in))
        last = part_i == len(chapters_in) - 1
        length_txt = (f'นี่คือเรื่องยาว แบ่งเป็น {len(chapters_in)} ช่วง โครงเรื่องทั้งหมด:\n{outline_txt}\n'
                      f'งานของคุณ: เขียนเฉพาะ "ช่วงที่ {part_i + 1}" ให้ได้ {scene_count} ฉากพอดี ({per_scene}) '
                      f'เล่าต่อเนื่องจากช่วงก่อนหน้า ห้ามเล่าเหตุการณ์ของช่วงอื่น ห้ามสรุปจบเรื่อง' + ('' if not last else ' — ช่วงนี้คือช่วงสุดท้าย ให้ปิดเรื่องด้วยข้อคิดหรือหักมุม')
                      + ('' if not part_i else ' — นี่ไม่ใช่ช่วงแรก: ห้ามขึ้นต้นด้วยคำเปิดนิทาน ("กาลครั้งหนึ่ง...") ห้ามแนะนำตัวละครที่แนะนำไปแล้วซ้ำ '
                         'และห้ามเล่าซ้ำเหตุการณ์ที่อยู่ในคำพากย์ท้ายช่วงก่อนหน้า ให้เริ่มที่เหตุการณ์ถัดไปทันที')
                      + (f'\nคำพากย์ท้ายช่วงก่อนหน้า: "{str(d.get("prev_tail", ""))[:400]}"' if d.get('prev_tail') else ''))
        scene_field = ('- scenes: ' + ('' if part_i else 'ฉากแรกต้องเป็นฮุกแรง ') + 'narration (คำพากย์ไทย ภาษาพูด ห้ามวงเล็บ),')
    elif mode == 'plan':
        length_txt = (f'ความยาวรวม: ประมาณ {round(duration / 60)} นาที ({scene_count} ฉาก) เป็นเรื่องยาว '
                      f'ตอนนี้ยังไม่ต้องเขียนฉาก ให้วางโครงเรื่องเป็น {chapter_count} ช่วงพอดี (ช่วงละ ~{PART_SCENES} ฉาก) '
                      'เรื่องต้องมีพัฒนาการ ปม อุปสรรคหลายระดับ จุดพลิก และไคลแมกซ์ใกล้ตอนจบ ไม่วนซ้ำ '
                      'และถ้าเป็นนิทานหรือเรื่องที่มีต้นฉบับ ต้องกระจายฉากสำคัญและตัวละครสำคัญทุกตัวให้ครบทุกช่วงตามลำดับ')
        scene_field = ('- chapters: ' + str(chapter_count) + ' ช่วงพอดี เรียงตามเวลา แต่ละช่วงมี title (ไทยสั้น) และ summary '
                       '(ไทย 3-4 ประโยคชัดเจน ระบุชื่อตัวละครสำคัญ สถานที่ และเหตุการณ์สำคัญที่เกิดขึ้นในช่วงนี้ทั้งหมด) — ไม่ต้องมี scenes')
    else:
        length_txt = f'ความยาวรวม: ประมาณ {duration} วินาที แบ่งเป็น {scene_count} ฉากพอดี ({per_scene})'
        scene_field = '- scenes: narration (คำพากย์ไทย ภาษาพูด ฮุกแรงในฉากแรก ปิดด้วยข้อคิดหรือหักมุม ห้ามวงเล็บ),'
    prompt = f'''คุณคือนักเขียนบทและผู้กำกับแอนิเมชันคลิปสั้นมืออาชีพ (TikTok / Reels / YouTube)
สร้างเรื่องสำหรับแอนิเมชันตัวละคร stick figure ใส่ชุดตามบทบาท
ชื่อเรื่อง: {title or '(ให้ตั้งชื่อเอง)'}
เค้าโครง/แนวคิด: {outline or '(คิดเองให้น่าสนใจ)'}
อารมณ์: {mood}
สไตล์ภาพ: {art}
{length_txt}
{narr_txt}{source_txt}{tpl_txt}{fixed_txt}
หัวใจสำคัญ: คนดู "ดูภาพแล้วเข้าใจเรื่อง" แม้ปิดเสียง ระบบแอนิเมชันทำได้เท่านี้:
- ตัวละครเดินเข้า-ออกจอ เดินไปที่จุดต่างๆ ในฉาก ทำงานที่จุดนั้น (เช่น ตีเหล็กที่ทั่ง) หยิบ ถือ ยื่นให้กัน โยน กิน วางของ
- ปีนขึ้นไปนั่งบนของ (เก้าอี้ บัลลังก์ เห็ดยักษ์ กิ่งไม้) ค่อยๆ ปรากฏตัว/หายตัว ตกลงไปในหลุม ร่วงลงมาจากข้างบน ลอยกลางอากาศ/ลอยตามน้ำ
- ย่อตัวเล็ก/ขยายตัวใหญ่ (ขนาดจะคงอยู่ข้ามฉากจนกว่าบทจะบอกว่าเปลี่ยนอีก)
- ตัวละครเดียวกันหลายตัวเป็นกลุ่ม (ทหาร 5 นาย คนแคระ 7 คน) ด้วยฟิลด์ crowd
- ท่าทาง: {', '.join(BEAT_VERBS)}
- สิ่งของที่ถือได้: {', '.join(ITEMS)}
  ถ้าเรื่องต้องใช้ของที่ไม่มีในรายการ (เช่น ก้อนอำพัน ว่าว แผ่นโลหะ แว่นขยาย) ให้ตั้ง id อังกฤษตัวเล็กเองแล้วใส่ใน items ได้เลย ระบบจะวาดของชิ้นนั้นให้
- เอฟเฟกต์ที่ระบบวาดได้: สายฟ้าฟาด แสงวาบ ประกายไฟฟ้า ของเรืองแสง กระแสไฟ/ลำแสงวิ่งตามเส้น เศษชิ้นเล็กลอยไปติดของ ควัน จอสั่น
  พายุ (ฟ้ามืด ลมหมุน ของปลิว ฝน) ลมพัด ฝนตก น้ำท่วม/ทะเล/กระแสน้ำ (น้ำขึ้นท่วมพื้น) เส้นความเร็วตอนร่วงลงหลุมลึก
- ของประกอบฉากที่วางบนพื้น (set piece): {', '.join(SETPIECES)}
- ไอคอนอารมณ์เหนือหัว: {', '.join(EMOTES)}
ดังนั้น:
- แต่ละฉากมีเหตุการณ์เดียวที่ชัดเจน แสดงได้ด้วยการกระทำข้างบน
- ห้ามเหตุการณ์ที่แสดงไม่ได้: ขี่หลัง กอด ต่อสู้ประชิด ระเบิด แปลงร่าง ฝูงคนแปลกหน้าที่ไม่มีในรายชื่อตัวละคร ยานพาหนะวิ่ง ภาพย้อนอดีต
- ทุกสิ่งที่คำพากย์บอกว่า "มี/เกิด" ต้องเห็นบนจอจริง ใส่ใน must_show ของฉากนั้น แล้วเลือกวิธีแสดง:
  หลุม/โพรงที่ตกลงไป = จุดในสถานที่ prop=hole, เห็ดยักษ์ที่นั่งได้ = prop=mushroom, พายุ/ลม/ฝน/น้ำท่วม/ทะเลน้ำตา = เอฟเฟกต์,
  ทหารนับสิบ = crowd, ตัวเล็กลง/ใหญ่ขึ้น = บอกใน visual_beat ว่า shrinks/grows, ของวางบนโต๊ะ = บอกใน visual_beat ว่า "on the table"
- สถานที่ที่ต่างกันจริงในเรื่อง (เช่น อุโมงค์โพรงกระต่ายที่ร่วงลงไป vs ห้องโถงประตู, สวน vs ห้องพิจารณาคดี) ต้องเป็นคนละ location ห้ามยืมสถานที่อื่นมาใช้แทน
- ขนาดตัวละครต้องต่อเนื่อง: ถ้าย่อหรือขยายแล้ว ฉากต่อๆ ไปตัวละครยังขนาดนั้นจนกว่าบทจะบอกว่ากลับมาปกติ
- ใช้สถานที่เฉพาะที่สำคัญ ({'3-8 แห่งสำหรับเรื่องยาว' if mode == 'plan' else '2-5 แห่ง'}) และใช้ต่อเนื่องหลายฉาก
- คำพากย์ต้องตรงกับสิ่งที่เห็นในภาพของฉากนั้น: คนดูต้องชี้ได้ว่าประโยคนี้คือท่าทางไหนของใครบนจอ
- ห้ามเอาของในรายการไปแทนของอื่น (เช่น ห้ามใช้ stick แทนก้อนอำพัน, rope แทนว่าว, pot แทนแบตเตอรี่) ให้ตั้ง id ของจริงแทน
- ห้ามบรรยายสิ่งที่ระบบทำไม่ได้: ฝูงคนแปลกหน้า ผู้คนมามุง ตัวหนังสือบนจอ (ใช้ตัวละครในเรื่อง + crowd หรือเอฟเฟกต์แทน)
- ฉากสรุป/ข้อคิด/ปิดเรื่องก็ต้องมีการกระทำที่ตรงกับประโยค (เช่น พยักหน้า ยิ้มให้กล้อง ยื่นของที่ใช้ในเรื่องให้กัน)
  ห้ามประโยคคติลอยๆ หลายฉากติดกัน และห้ามใส่ของแบบสัญลักษณ์ (กุญแจแทนความรู้ คบเพลิงแทนแสงไฟฟ้า)
- ตัวละครที่ไม่ได้อยู่ในยุค/สถานที่เดียวกันในเนื้อเรื่อง ห้ามมาอยู่ฉากเดียวกัน
- ก่อนตอบ ตรวจทุกฉาก: คำพากย์ ↔ visual_beat ↔ items ต้องเล่าเรื่องเดียวกัน visual_beat บอกของจริงที่ถือและเอฟเฟกต์ที่เกิด

ฟิลด์:
- characters {'3-14 ตัว (ให้ครบทุกตัวละครสำคัญของเรื่อง)' if mode == 'plan' else '2-12 ตัว (ให้ครบทุกตัวละครสำคัญของเรื่อง ห้ามตัดตัวเด่นทิ้ง)'}: id ภาษาอังกฤษตัวเล็ก, name ไทย, role, description ภาษาอังกฤษ บอกให้ครบ: ชุด (สี ลวดลาย ขอบ เข็มขัด)
  สิ่งที่สวมบนหัว ลักษณะหน้า (คิ้ว หนวด แว่น) ถ้าเป็นสัตว์ให้บอกรูปหัว รูปร่าง และสีตัว
  ลักษณะนิสัยต้องเห็นจากหน้าตา: ตัวร้าย/ใจร้าย = คิ้วหนาชี้เฉียงขมวด ตาหรี่ดุ ปากเบะ/ยิ้มเยาะ สีชุดเข้มจัด (ห้ามหน้าตาใจดีแก้มแดงยิ้มหวาน), ตัวดี = ตาโตยิ้มอบอุ่น
  ห้ามใส่ของที่ถือในมือใน description (ของที่ถือจะใส่ในฉากแทน)
  kind: male/female/boy/girl/animal/animal4/object/creature ให้ตรงตัวจริง — animal = สัตว์ยืน 2 ขาแบบคน ใส่เสื้อผ้าได้ (กระต่ายขาวใส่เสื้อกั๊ก),
  animal4 = สัตว์รูปร่างสัตว์จริงเดิน 4 ขา แม้จะพูดได้หรือวิเศษ (หมา แมว ม้า วัว; แมวเชสเชียร์ = แมวลายประหลาดยิ้มกว้าง ไม่ใช่คนใส่ชุดแมว),
  creature = สัตว์ประหลาด/หนอน/งู/มังกร (หนอนผีเสื้อ = ตัวยาวเป็นปล้องๆ ไม่มีขาคน), สิ่งของที่มีชีวิตเช่นไพ่ กาน้ำชา นาฬิกา ต้องเป็น object
  (ทหารไพ่ = ตัวเป็นไพ่ทั้งใบ หัวเล็กโผล่ด้านบน แขนขาโผล่จากขอบไพ่)
  size: ขนาดตัวปกติเทียบผู้ใหญ่ = 1 (เด็ก 0.8, คนแคระ 0.6, ภูตจิ๋ว/หนู 0.4, ยักษ์ 1.6) — ขนาดที่เปลี่ยนตามเรื่องไม่ต้องใส่ตรงนี้
  description ของผู้หญิงต้องระบุทรงผม สีผม และชุดกระโปรง/เดรสให้ชัด ผู้ชายระบุทรงผมสั้น หนวดเครา กางเกง ให้ดูต่างกันทันที
- locations {'3-8' if mode == 'plan' else '2-5'} แห่ง (ครบทุกสถานที่สำคัญของเรื่อง): id (slug ภาษาอังกฤษ), setting (คำบรรยายภาษาอังกฤษละเอียดสำหรับวาดฉากหลัง ไม่มีคน)
  และ spots 2-5 จุด = แผนผังเวที: id (slug), label (ไทย), x (0.1-0.9 ตำแหน่งแนวนอนบนพื้น), prop (set piece ที่วางตรงนั้น หรือ "none" ถ้าเป็นแค่จุดยืน)
  prop ต้องเป็นของจริงตามชื่อจุด: จุดชื่อ rabbit_hole ต้อง prop=hole (ห้ามใช้ rock แทน), จุดเห็ดยักษ์ prop=mushroom, จุดโต๊ะ prop=table
  {layout_rule}
{scene_field}
  speaker ("narrator" หรือ id ตัวละครที่พูดเอง), location (id), cast (id ตัวละครที่อยู่ในฉาก),
  items (ของที่ถือ/ใช้/ยื่น/โยนในฉาก id จากรายการ หรือ id ใหม่ของของจริงที่เรื่องต้องใช้ ห้ามใส่เครื่องแต่งกาย), visual_beat (อังกฤษ 1 ประโยค สิ่งที่คนดูเห็น อ้างชื่อ spot ได้),
  action_hint (ไทย สั้นๆ), must_show (อังกฤษ สิ่งสำคัญที่คำพากย์พูดถึงและต้องเห็นบนจอ เช่น "rabbit hole in the ground", "sea of tears flooding the hall",
  "storm wind blowing cards", "alice shrinks tiny" — ว่างได้), crowd (ถ้าคำพากย์พูดถึงกลุ่มของตัวละครเดียวกัน: character=id, count=2-8)'''
    spot = {'type': 'OBJECT', 'properties': {'id': {'type': 'STRING'}, 'label': {'type': 'STRING'}, 'x': {'type': 'NUMBER'},
                                             'prop': {'type': 'STRING', 'enum': ['none'] + SETPIECES}}, 'required': ['id', 'x', 'prop']}
    schema = {
        'type': 'OBJECT',
        'properties': {
            'title': {'type': 'STRING'},
            'logline': {'type': 'STRING'},
            'source_work': {'type': 'STRING'},
            'characters': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
                'id': {'type': 'STRING'}, 'name': {'type': 'STRING'}, 'role': {'type': 'STRING'},
                'description': {'type': 'STRING'}, 'kind': {'type': 'STRING', 'enum': CHAR_KINDS}, 'size': {'type': 'NUMBER'}},
                'required': ['id', 'name', 'kind', 'description']}},
            'locations': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
                'id': {'type': 'STRING'}, 'setting': {'type': 'STRING'}, 'spots': {'type': 'ARRAY', 'items': spot}},
                'required': ['id', 'setting', 'spots']}},
            'scenes': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
                'narration': {'type': 'STRING'}, 'speaker': {'type': 'STRING'}, 'location': {'type': 'STRING'},
                'cast': {'type': 'ARRAY', 'items': {'type': 'STRING'}},
                'items': {'type': 'ARRAY', 'items': {'type': 'STRING'}},
                'visual_beat': {'type': 'STRING'}, 'action_hint': {'type': 'STRING'},
                'must_show': {'type': 'ARRAY', 'items': {'type': 'STRING'}},
                'crowd': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {'character': {'type': 'STRING'}, 'count': {'type': 'INTEGER'}},
                                                     'required': ['character', 'count']}}},
                'required': ['narration', 'location', 'cast', 'visual_beat']}}
        },
        'required': ['title', 'characters', 'locations', 'scenes']
    }
    if mode == 'part':
        schema = {'type': 'OBJECT', 'properties': {'scenes': schema['properties']['scenes']}, 'required': ['scenes']}
    elif mode == 'plan':
        schema['properties'].pop('scenes')
        schema['properties']['chapters'] = {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
            'title': {'type': 'STRING'}, 'summary': {'type': 'STRING'}}, 'required': ['title', 'summary']}}
        schema['required'] = ['title', 'characters', 'locations', 'chapters']
    if mode != 'plan':
        schema['properties']['scenes']['minItems'] = scene_count
        schema['properties']['scenes']['maxItems'] = scene_count
    out = gemini_json(key, prompt, schema, temperature=0.9, thinking='low', timeout=180,
                      max_tokens=28000 if mode == 'plan' else 6000 + 500 * scene_count)
    chars, seen = [], set()
    for c in out.get('characters', [])[:16]:
        cid = _slug(c.get('id'), f'c{len(chars) + 1}')
        while cid in seen:
            cid += '2'
        seen.add(cid)
        chars.append({'id': cid, 'name': c.get('name', cid), 'role': c.get('role', ''), 'kind': c.get('kind') if c.get('kind') in CHAR_KINDS else '', 'description': c.get('description', ''), 'svg': '',
                      **({'size': _size(c.get('size'))} if _size(c.get('size')) else {})})
    if fixed_chars:
        chars = [{'id': c['id'], 'name': c.get('name', c['id']), 'role': c.get('role', ''), 'kind': c.get('kind', ''), 'description': c.get('description', ''), 'svg': '',
                  **({'size': _size(c.get('size'))} if _size(c.get('size')) else {})} for c in fixed_chars]
    ids = [c['id'] for c in chars]
    locations = []
    for loc in out.get('locations', [])[:10]:
        spots, used = [], set()
        for sp in loc.get('spots', [])[:6]:
            sid = _slug(sp.get('id'), f's{len(spots) + 1}')
            if sid in used:
                continue
            used.add(sid)
            prop = sp.get('prop') if sp.get('prop') in SETPIECES else 'none'
            spots.append({'id': sid, 'label': sp.get('label') or sid, 'x': round(min(0.9, max(0.1, float(sp.get('x', 0.5)))), 3), 'prop': prop})
        locations.append({'id': _slug(loc.get('id')), 'setting': loc.get('setting', ''), 'spots': spots})
    if fixed_locs:
        locations = [{'id': l['id'], 'setting': l.get('setting', ''), 'spots': l.get('spots', [])} for l in fixed_locs]
    if not locations:
        locations = [{'id': 'place', 'setting': title or outline, 'spots': [{'id': 'center', 'label': 'กลาง', 'x': 0.5, 'prop': 'none'}]}]
    loc_ids = [l['id'] for l in locations]
    scenes = []
    for s in out.get('scenes', []):
        narration = re.sub(r'[\(\[][^\)\]]*[\)\]]', '', str(s.get('narration', ''))).strip()
        if not narration:
            continue
        cast = [x for x in (s.get('cast') or []) if x in ids] or ids[:1]
        speaker = s.get('speaker') if s.get('speaker') in ids else 'narrator'
        loc = _slug(s.get('location'))
        if loc not in loc_ids:
            loc = loc_ids[0]
        setting = next(l['setting'] for l in locations if l['id'] == loc)
        crowd = {}
        for g in s.get('crowd') or []:
            if isinstance(g, dict) and g.get('character') in cast:
                try:
                    n = int(g.get('count') or 0)
                except (TypeError, ValueError):
                    n = 0
                if n > 1:
                    crowd[g['character']] = min(8, n)
        sc = {'id': uuid.uuid4().hex[:8], 'narration': narration, 'speaker': speaker, 'location': loc,
              'setting': setting, 'cast': cast, 'items': _scene_items(s.get('items')),
              'visual_beat': s.get('visual_beat', ''), 'action_hint': s.get('action_hint', ''),
              'must_show': [str(x)[:120] for x in (s.get('must_show') or []) if str(x).strip()][:5]}
        if crowd:
            sc['crowd'] = crowd
        scenes.append(sc)
    res = {'title': out.get('title') or title, 'logline': out.get('logline', ''), 'source_work': str(out.get('source_work') or source).strip()[:120], 'characters': chars,
           'locations': locations, 'scenes': scenes}
    if mode == 'plan':
        res['chapters'] = [{'title': str(c.get('title', '')), 'summary': str(c.get('summary', ''))}
                           for c in (out.get('chapters') or []) if c.get('summary')]
        res['scene_total'] = scene_count
    if mode == 'part':
        return {'scenes': scenes}, 200
    return res, 200


def _item_with_owner(it, owners):
    """'watch (คนถือ: white_rabbit)' so the beats AI gives each item to the right character."""
    who = (owners or {}).get(it) if isinstance(owners, dict) else None
    if who is False:
        return f'{it} (วางไว้ ไม่มีใครถือ)'
    return f'{it} (คนถือ: {who})' if who else it


def _scene_extra(s):
    """must-show things, groups and current body sizes of a scene, as lines for the beats prompt"""
    out = ''
    if s.get('must_show'):
        out += '\n  ต้องเห็นบนจอ: ' + '; '.join(str(x) for x in s['must_show'][:5])
    if isinstance(s.get('crowd'), dict) and s['crowd']:
        out += '\n  กลุ่ม (ระบบวาดเพิ่มให้เอง ใส่ beats ให้ตัวหลักตัวเดียว): ' + ', '.join(f'{k} x{v}' for k, v in s['crowd'].items())
    if isinstance(s.get('sizes'), dict) and s['sizes']:
        out += '\n  ขนาดตัวตอนเริ่มฉากนี้ (ต่อจากฉากก่อน, 1 = ปกติ): ' + ', '.join(f'{k}={v}' for k, v in s['sizes'].items())
    return out


def beats(d, key):
    """Plan story beats (who does what, where, with which item, when). The browser compiles them into motion."""
    chars = d.get('characters') or []
    locations = d.get('locations') or []
    scenes = d.get('scenes') or []
    if not scenes:
        return {'error': 'ไม่มีฉากให้วางท่าทาง'}, 400
    instruction = (d.get('instruction') or '').strip()
    char_txt = '\n'.join(f'- {c.get("id")}: {c.get("name")} ({c.get("role", "")})' for c in chars)
    loc_txt = '\n'.join(f'- {l.get("id")}: ' + ', '.join(f'{s.get("id")} (x={s.get("x")}{", " + s.get("prop") if s.get("prop") not in (None, "none") else ""})'
                                                        for s in l.get('spots', [])) for l in locations)
    sc_txt = []
    for s in scenes:
        cues = ' | '.join(f'{float(c.get("start", 0)):.1f}s "{c.get("text", "")}"' for c in (s.get('cues') or []))
        sc_txt.append(f'''ฉาก index={s.get("index")} ยาว {float(s.get("duration") or 5):.2f}s สถานที่={s.get("location")} ตัวละคร={",".join(s.get("cast") or [])} ผู้พูด={s.get("speaker")}
  ภาพที่ต้องเห็น: {s.get("visual_beat", "")}{_props_line(s)}
  สิ่งที่ทำ: {s.get("action_hint", "")}  ของ: {",".join(_item_with_owner(it, s.get("item_owners")) for it in (s.get("items") or [])) or "-"}
  คำพากย์: {s.get("narration", "")}{_scene_extra(s)}
  ซับ: {cues or "-"}''')
    custom = [x for x in (d.get('custom_items') or []) if isinstance(x, dict) and x.get('id')]
    custom_ids = [_slug(x.get('id'), '') for x in custom if _slug(x.get('id'), '')]
    item_ids = ITEMS + [c for c in custom_ids if c not in ITEMS]
    custom_txt = ('ของถือที่วาดเฉพาะเรื่องนี้ (ใช้ item=id เหมือนของทั่วไป): ' + ', '.join(f'{_slug(x.get("id"), "")} ({x.get("name", "")})' for x in custom)) if custom else ''
    prev = d.get('previous_end') or {}
    prev_txt = ('ตำแหน่งตัวละครตอนจบฉากก่อนหน้า: ' + json.dumps(prev, ensure_ascii=False)) if prev else ''
    prompt = f'''คุณคือผู้กำกับแอนิเมชัน วาง "จังหวะเรื่อง" (beats) ของแต่ละฉาก ให้คนดูเข้าใจเรื่องจากภาพ และตรงกับคำพากย์
ระบบจะคำนวณตำแหน่ง การเดิน ทิศหน้า และการส่งของเอง คุณแค่บอกว่า ใคร ทำอะไร กับอะไร/ใคร ที่วินาทีไหน

ตัวละคร:
{char_txt}
แผนผังเวที (จุดบนพื้นของแต่ละสถานที่):
{loc_txt}
{prev_txt}
{custom_txt}

ฉาก:
{chr(10).join(sc_txt)}
{('คำสั่งจากผู้ใช้ (ต้องทำตาม): ' + instruction) if instruction else ''}

คำสั่ง (do) ที่ใช้ได้:
- enter: เดินเข้าจอ target=จุดที่จะไปยืน (เข้าจากขอบที่ใกล้กว่า)   - exit: เดินออกจอ target="left" หรือ "right"
- walk_to / run_to: target=id จุด หรือ id ตัวละคร (จะไปยืนข้างๆ)
- work_at: target=id จุดที่มี set piece (เช่น anvil) ไปยืนข้างๆ แล้วทำงาน (ถ้าถือ hammer จะตีค้อน)
- hold: item=ของ ถือไว้ (ใส่ t=0 ถ้าถือตั้งแต่ต้นฉาก)   - pick_up: item=ของ หยิบขึ้นมา   - drop: item=ของ วางลงพื้น
- give: item=ของ target=id ตัวละครที่รับ (จะเดินไปยื่นให้เอง)   - throw: item=ของ target=id ตัวละครหรือจุด   - eat: item=ของ
- talk, point (target=ตัวละครหรือจุด), wave, nod, shake_head, think, surprised, celebrate, dance, sad, angry, laugh, bow, jump, sit, idle
- sit_on: target=id จุดที่มีของให้นั่ง (chair, throne, mushroom, tree, table, rock หรือของสำคัญบนเวที) ปีนขึ้นไปนั่งบนนั้น
  ใส่ t=0 ถ้านั่งอยู่บนนั้นตั้งแต่ต้นฉาก (เช่น หนอนผีเสื้อนั่งบนเห็ดยักษ์, แมวนั่งบนกิ่งไม้) — "sit" เฉยๆ คือนั่งกับพื้น
- appear: ค่อยๆ ปรากฏตัวขึ้นมาตรงที่ยืน (start ที่จุดนั้น)   - vanish: ค่อยๆ หายตัวไป (แมวเชสเชียร์ ผี เวทมนตร์)
- fall_into: target=id จุดหลุม/โพรง/บ่อ (prop hole หรือ well) วิ่งไปแล้วตกลงไปหายลับ
- drop_in: target=id จุด ร่วงลงมาจากข้างบนจอแล้วลงพื้นที่จุดนั้น (ตกจากโพรง ตกจากฟ้า)
- float: ลอยขึ้นกลางอากาศ target=id จุด/ตัวละครที่ลอยไปหา (ถูกน้ำพัด ลมพัด ร่วงในอุโมงค์) หรือ target="up" ลอยสูง   - land: ลงมายืนที่พื้น
กฎ:
- start = ตำแหน่งตอนเริ่มฉากของตัวละครทุกตัวใน cast: at=id จุด หรือ "offscreen_left"/"offscreen_right" (ถ้าจะเดินเข้ามาทีหลัง)
  ถ้าสถานที่เดิมกับฉากก่อน ให้เริ่มที่เดิมที่จบฉากก่อน (ความต่อเนื่อง)
- ขนาดตัว: ระบบจำขนาดตัวต่อจากฉากก่อนเอง ห้ามใส่ scale ถ้าบทไม่ได้บอกว่าตัวเปลี่ยนขนาด
  ถ้าฉากนี้มีการย่อ/ขยาย/กลับขนาดปกติ ให้ใส่ scale ใน beat ที่เกิดเหตุการณ์ เทียบขนาดปกติของตัวนั้น (ย่อจิ๋ว 0.35, ใหญ่ยักษ์ 1.8, กลับปกติ 1)
  เช่น กินเห็ดแล้วกลับเป็นปกติ: eat item=mushroom t=1.0 แล้ว celebrate scale=1 t=2.0
- beats เรียงตามเวลา t (วินาทีภายในฉาก) ให้ตรงกับคำในซับ เช่น พูดว่า "หักครึ่ง" ตอน 2.1s ก็ throw/drop ตอน 2.1s
- "ต้องเห็นบนจอ" ของแต่ละฉากต้องทำให้เห็นจริงด้วยท่าหรือเอฟเฟกต์: หลุม → fall_into จุด hole, ทะเลน้ำตา/น้ำท่วม → fx flood + float,
  พายุ → fx storm (+ float ถ้าตัวละครปลิว), ร่วงลงโพรง → fx speedlines + float, ปรากฏ/หายตัว → appear/vanish, นั่งบนเห็ด/กิ่งไม้ → sit_on
- ของที่บทบอกว่าวางอยู่บนโต๊ะ ไม่ต้องให้ใครถือ (ระบบวางบนโต๊ะเอง) จนกว่าจะมีคนหยิบ (pick_up)
- ทุกฉากต้องมีอย่างน้อย 3 beats ตัวละครที่ไม่ได้ทำอะไรให้มีปฏิกิริยา (nod, think, surprised, laugh)
- ผู้พูดไม่ต้องใส่ talk ทั้งฉาก ระบบขยับปากเอง ใส่ท่าที่สื่อความหมายแทน
- ตัวละครที่จะ give/throw/eat ของ ต้องถือของนั้นก่อน (hold หรือ pick_up)
- emote = ไอคอนเหนือหัว ใส่ในจังหวะสำคัญ, expression = สีหน้า
- fx = เอฟเฟกต์ของฉาก ใส่เมื่อคำพากย์/ภาพพูดถึงสิ่งนั้น (ฟ้าผ่า ไฟฟ้า แสง ควัน ดึงดูด) t ตรงกับคำในซับ dur = วินาที
  at/to อ้างได้: id ตัวละคร, id ตัวละคร+".hand" (มือขวา) ".handL" ".head", id ของที่ถือ/วางอยู่ในฉาก, id จุด, "sky"
{FX_HELP}
  ภาพต้องตรงคำพูด: ถ้าพูดว่า "สายฟ้าฟาด" ต้องมี lightning ตรงคำนั้น ถ้าพูดว่า "ดึงดูดกระดาษ" ต้องมี attract'''
    beat = {'type': 'OBJECT', 'properties': {
        't': {'type': 'NUMBER'}, 'character': {'type': 'STRING'}, 'do': {'type': 'STRING', 'enum': BEAT_VERBS},
        'target': {'type': 'STRING'}, 'item': {'type': 'STRING', 'enum': ['none'] + item_ids},
        'emote': {'type': 'STRING', 'enum': ['none'] + EMOTES},
        'expression': {'type': 'STRING', 'enum': ['neutral', 'happy', 'sad', 'angry', 'surprised', 'worried']},
        'scale': {'type': 'NUMBER'}},
        'required': ['t', 'character', 'do']}
    start = {'type': 'OBJECT', 'properties': {'character': {'type': 'STRING'}, 'at': {'type': 'STRING'},
                                              'facing': {'type': 'STRING', 'enum': ['left', 'right', 'auto']}},
             'required': ['character', 'at']}
    schema = {'type': 'OBJECT', 'properties': {'scenes': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
        'index': {'type': 'INTEGER'}, 'summary': {'type': 'STRING'},
        'start': {'type': 'ARRAY', 'items': start}, 'beats': {'type': 'ARRAY', 'items': beat},
        'fx': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
            't': {'type': 'NUMBER'}, 'type': {'type': 'STRING', 'enum': FX_TYPES}, 'at': {'type': 'STRING'},
            'to': {'type': 'STRING'}, 'dur': {'type': 'NUMBER'}}, 'required': ['t', 'type']}}},
        'required': ['index', 'start', 'beats']}}}, 'required': ['scenes']}
    out = gemini_json(key, prompt, schema, temperature=0.6, timeout=180, thinking='low', max_tokens=6000 + 1500 * len(scenes))
    ids = [c.get('id') for c in chars]
    by_index = {int(s.get('index', -1)): s for s in scenes}
    got = [sc for sc in (out.get('scenes') or []) if isinstance(sc, dict)]
    # models without schema enforcement (Gemini web, OpenRouter) sometimes renumber a batch from 0 (asked 45-49, answer 0-4):
    # when no returned index matches, map the answers to the requested scenes in order
    def _idx(sc):
        try:
            return int(sc.get('index', -1))
        except (TypeError, ValueError):
            return -1
    if got and not any(_idx(sc) in by_index for sc in got):
        for sc, src in zip(got, scenes):
            sc['index'] = src.get('index')
    result = []
    for sc in got:
        src = by_index.get(_idx(sc))
        if not src:
            continue
        cast = [c for c in (src.get('cast') or []) if c in ids]
        dur = float(src.get('duration') or 5)
        loc = next((l for l in locations if l.get('id') == src.get('location')), {'spots': []})
        spot_ids = {s.get('id') for s in loc.get('spots', [])}

        def fix_char(cid):
            if cid in cast:
                return cid
            k = str(cid or '').lower()
            return next((c.get('id') for c in chars if c.get('id') in cast and k and (k in str(c.get('name', '')).lower() or k in str(c.get('role', '')).lower())), None)

        starts, got = [], set()
        for st in sc.get('start', []):
            cid = fix_char(st.get('character'))
            if cid and cid not in got:
                got.add(cid)
                at = st.get('at') if (st.get('at') in spot_ids or str(st.get('at', '')).startswith('offscreen')) else None
                st_obj = {'character': cid, 'at': at, 'facing': st.get('facing', 'auto')}
                if st.get('scale') is not None:
                    try:
                        sc_val = float(st.get('scale'))
                        if sc_val > 0:
                            st_obj['scale'] = round(min(2.5, max(0.25, sc_val)), 3)
                    except (TypeError, ValueError):
                        pass
                starts.append(st_obj)
        bl = []
        for b in sc.get('beats', []):
            cid = fix_char(b.get('character'))
            if not cid:
                continue
            nb = {'t': round(min(dur - 0.1, max(0.0, float(b.get('t', 0)))), 2), 'character': cid, 'do': b.get('do', 'idle')}
            tgt = b.get('target')
            if tgt:
                tf = fix_char(tgt) if tgt not in spot_ids and tgt not in ('left', 'right', 'up') else tgt
                if tf:
                    nb['target'] = tf
            for k in ('item', 'emote'):
                if b.get(k) and b.get(k) != 'none':
                    nb[k] = b[k]
            if b.get('expression'):
                nb['expression'] = b['expression']
            if b.get('scale') is not None:
                try:
                    sc_val = float(b.get('scale'))
                    if sc_val > 0:
                        nb['scale'] = round(min(2.5, max(0.25, sc_val)), 3)
                except (TypeError, ValueError):
                    pass
            bl.append(nb)
        bl.sort(key=lambda b: b['t'])
        fx = []
        for f in (sc.get('fx') or [])[:8]:
            if not isinstance(f, dict) or f.get('type') not in FX_TYPES:
                continue
            try:
                ft = round(min(dur - 0.1, max(0.0, float(f.get('t', 0)))), 2)
                fd = round(min(dur, max(0.2, float(f.get('dur')))), 2) if f.get('dur') else None
            except (TypeError, ValueError):
                continue
            nf = {'t': ft, 'type': f['type']}
            for k in ('at', 'to'):
                if f.get(k):
                    nf[k] = str(f[k])[:60]
            if fd:
                nf['dur'] = fd
            fx.append(nf)
        result.append({'index': src.get('index'), 'summary': sc.get('summary', ''), 'start': starts, 'beats': bl, 'fx': fx})
    if not result:
        return {'error': 'AI ไม่ได้ส่งจังหวะเรื่องกลับมา ลองใหม่อีกครั้ง'}, 502
    done = {r['index'] for r in result}
    missing = [s.get('index') for s in scenes if s.get('index') not in done]
    return {'scenes': result, 'missing': missing}, 200


SKELETON_ONLY = SKELETON_SPEC[SKELETON_SPEC.index('SKELETON (mandatory'):]
COMMON_RULES = '''RULES FOR EVERY STYLE:
- HANDS ARE ALWAYS EMPTY: never draw tools, weapons, bags or any held object. The engine places held objects in the hands.
- Each arm group contains only: ONE straight <line> from shoulder to hand (the engine re-draws it bent at the elbow and keeps
  its stroke colour and width), an optional sleeve polygon on the upper arm, and ONE hand <circle> at the hand point with r <= 9.
  Never draw the limb twice (no outline line under a fill line) — a second line is removed by the engine.
- Legs: one straight <line> hip -> foot (any stroke colour/width) plus a shoe/boot; trouser colour = the leg line colour.
- THE FACE MUST STAY VISIBLE (x 70-130, y 40-96): hair/headwear may not cover the eyes or mouth. Inside the head group draw
  brows, eyes, then mouth_closed and mouth_open LAST so they are on top. Always include brows (they carry the expression).
- No text, no thin noisy detail.'''

CHAR_KINDS = ['male', 'female', 'boy', 'girl', 'animal', 'animal4', 'object', 'creature']
KIND_RULES = {
    'female': """WOMAN — must read as female at first glance (never just a male figure in a dress):
  * Visible HAIR is mandatory (long hair, bob, ponytail, bun or braids in a real hair colour, filled, outline matching the style).
    Hair is a SOLID MASS attached to the head, never thin strips or floating sausages. CRITICAL LAYERING RULE so arms are NEVER covered:
      1. LONG BACK HAIR (anything below y=104, e.g. flowing down to y=150-175): draw it as the VERY FIRST shape inside <g id="body">
         (BEFORE the neck and dress) so it sits BEHIND the torso AND BEHIND arm_l / arm_r! Never let hair in <g id="head"> hang down
         over the arms (x 55-86 or x 114-145 below y=112) — otherwise the arms disappear and hands look detached!
      2. UPPER BACK HAIR inside <g id="head"> (first element of head): stays above y=104 behind the head circle and ears.
      3. the head circle/face + shading + outline.
      4. FRONT HAIR CAP & SHORT SIDE LOCKS inside <g id="head"> — drawn ON TOP of the head: covers the top of the head down to bangs
         at y≈34-42, plus short cheek-framing side locks hugging the face sides (x 46-64 and 136-154) ending cleanly at y≈95-106.
    Headbands, bows, crowns and tiaras sit ON the hair (after layer 4), crowns on top of the hair mass.
  * Feminine face: thin arched brows (stroke 2.8-3), eyelashes (2 short strokes at outer top of each eye), rosy cheek
    ellipses (opacity .35-.6), cute lips/smile.
  * Silhouette: dress or skirt that FLARES out (A-line / bell) from a narrow waist to y≈226-245, wider than the hips,
    puff sleeves or fitted sleeves; cute shoes. Slimmer neck and shoulders than a man.""",
    'girl': """GIRL (child) — like WOMAN rules (long back hair placed first inside <g id="body"> so arms are 100% visible,
  short cheek-framing side locks ending by y≈104, eyelashes, rosy cheeks, flared A-line dress or skirt),
  plus bigger sparkling eyes, rounder cuter face, no make-up, playful colours.""",
    'male': """MAN — must read as male at first glance:
  * Short hair (crew cut, side part, messy, bald, or covered by headwear) — never long flowing hair unless the role demands it.
  * Thick straight or angled brows (stroke 5-6), optional beard / stubble / mustache that fits the role.
  * Silhouette: broad squared torso (tunic, shirt, coat, armour), trousers on the legs (leg lines in trouser colour), sturdy shoes.""",
    'boy': """BOY (child) — short messy hair or cap, big eyes, no facial hair, shorts or trousers, t-shirt/overalls, playful colours.""",
    'animal': """ANIMAL — the character IS that animal standing on two legs. NEVER a white human head with animal ears stuck on,
  and NEVER a person wearing an animal costume or mascot suit (no human hair, no human skin-coloured face, no costume hood edge
  around the face, no human body shape with a zipper-suit look): fur covers the whole head and body, the head is the animal's
  head with its own big species features (a hare/rabbit has LONG upright ears at least as tall as the head; a cat has pointed
  ears and a short muzzle), and the body keeps the animal's proportions (round furry belly, short legs, paws, visible tail).
  * Head (centred near cx=100 cy=58, ears up to y=-38): the species' own head SHAPE, NOT a plain circle — e.g. a wider
    oval with fluffy cheek bumps, a muzzle/snout that bulges out, fur tufts on top — in its fur/skin colour, outline #222.
    Even for a white animal, add soft grey fur shading and pink/grey details so it reads as fur, not a human face.
    Use the species' eyes (e.g. rabbit: red or black round eyes; cat: almond eyes), not a human face —
    e.g. rabbit: long upright ears with pink inner ear, pink triangle nose, whisker lines, buck teeth;
    cat: triangle ears, whiskers, small nose; dog: floppy ears, snout with black nose; bear: round ears, light muzzle;
    bird: beak; mouse: big round ears; caterpillar/worm/snake: follow the WORM-LIKE creature rules (segmented body, no human legs).
  * Lighter muzzle / face patch around the mouth, the species' markings (stripes, spots).
  * Torso: a rounded fur-coloured body that starts right under the head (the head overlaps the top of the torso, no gap, no
    floating head) and widens to the hips, lighter belly patch; TAIL drawn first inside the body group; hands = paws in fur colour
    (circle r<=9), feet = paws in fur colour. Limb lines in fur colour or dark #222.
  * Clothes only if the story gives them (waistcoat, coat, collar) and they must leave the animal clearly recognisable.
  * CUTE, CLEAN FACE (study the ORANGE CAT reference): a light muzzle/face patch, big clear eyes with white sclera, coloured
    iris and pupil + a small highlight, a small nose, a simple mouth under the nose. Stripes, spots and other markings go on the
    forehead, cheeks edge, body and tail ONLY — never across the eyes, nose or mouth. Draw markings ONLY if the species/description
    has them (tabby, tiger, zebra, Cheshire cat stripes; dalmatian spots) — few, bold, evenly spaced, opaque, clipped to the shape.
    Harmonious 2-3 colour palette, smooth curves, no scribbles, no translucent overlays on the face or body.""",
    'animal4': """FOUR-LEGGED ANIMAL in its NATURAL pose (walks on all fours like a real animal, side view facing RIGHT, no clothes
  unless the story says so — a collar/scarf at most). Uses the QUADRUPED skeleton below instead of the human one.
  Same cute, clean face rules: light muzzle patch, big clear eyes (white sclera, coloured iris, pupil, highlight), small nose,
  markings ONLY if the species/description has them (a plain brown horse has NO stripes) and never across the eyes/nose/mouth,
  2-3 colour palette. Get the species anatomy right: horse = long face with a muzzle, mane along the neck, long legs with hooves;
  dog = snout with black nose, floppy or pointed ears; cow = wide muzzle, small horns, udder-free cartoon body.""",
    'object': """OBJECT / personified thing (teapot, playing card, clock, mirror, egg, book, candle, car...) — NO human head and NO
  human torso: the OBJECT ITSELF is the character.
  * Draw the object big and recognisable: its main shape centred on x=100 spanning roughly y=-20..200 (head group holds the
    top part where the face is, body group holds the rest of the object). Examples: playing card = tall white rounded
    rectangle with suit symbols in the corners; teapot = round pot with spout and handle; clock = round face with numbers
    as dots and hands; egg = big oval.
  * The face (brows, eyes, mouth_closed, mouth_open) is drawn ON the object surface inside the head group, around y 40-96.
  * Show ALL identifying details as shapes (no <text>): suit symbols and the card number as shape pips (e.g. Two of Hearts =
    two big red heart paths in the centre + small hearts in the corners), clock numerals as dots, teapot lid and spout.
    Keep the face area x 70-130, y 40-96 clear of those details.
  * Thin dark stick arms and legs (#222) come out of the object's sides/bottom at the normal pivots; small hands and shoes.
  * PLAYING-CARD SOLDIER / card guard: the card IS the whole torso — a big flat upright card (rounded rectangle about x 50-150,
    y 96-262, white/cream with a thin outline) with one big suit symbol (heart/spade/club/diamond) in the centre and small
    pips in two corners; a SMALL round head sits ON TOP of the card (inside the head group, face around y 40-96) wearing a
    hood or helmet in the suit colour, with a scalloped/zigzag collar where the head meets the card; arms come out of the
    card's sides at shoulder height, legs come out of the bottom edge with dark boots. Serious guard face (straight brows).""",
    'creature': """FANTASY CREATURE (dragon, monster, ghost, robot, alien, fairy...) — use the creature's own head shape, skin/colour,
  horns, wings (drawn first inside the body group), tail, scales or metal panels. Never a plain white human head.
  WORM-LIKE creatures (caterpillar, worm, snake, slug): NO human legs and NO human torso. The body is a chain of round
  segments: the upper body rises upright from the hips as 3-4 stacked round segments (inside <g id="body">), and the lower body
  is a long row of 4-6 segments lying on the ground curling to one side (also in the body group, drawn FIRST so it is behind),
  each segment with a lighter belly patch and a pair of tiny stubby feet underneath. The leg_l / leg_r groups contain only a
  tiny stub foot hidden under the front segment (still with the line hip -> foot so the engine works). Caterpillar: round head
  with two antennae ending in balls, big eyes; small stubby arms. It must read as a caterpillar at first glance, never as an
  alien, robot or person.""",
}


_KIND_WORDS = [
    ('object', r'\b(card|teapot|clock|mirror|egg|candle|book|lamp|cup|chair|pencil|robot vacuum)s?\b|ไพ่|กาน้ำชา|นาฬิกา|กระจก|ไข่|เทียน'),
    ('creature', r'\b(dragon|monster|ghost|robot|alien|fairy|unicorn|goblin|troll)s?\b|มังกร|ปีศาจ|ผี|หุ่นยนต์|นางฟ้า|ยักษ์'),
    ('animal4', r'\b(on all fours|four[- ]legged|quadruped|natural pose|real animal)\b|สี่ขา|4 ขา|ตามธรรมชาติ'),
    ('animal', r'\b(animal|anthropomorphic|rabbit|bunny|hare|cat|kitten|dog|puppy|bear|mouse|dormouse|rat|fox|wolf|lion|tiger|'
               r'monkey|pig|cow|horse|bird|duck|chicken|owl|frog|turtle|tortoise|elephant|caterpillar|fish|sheep|goat|deer|'
               r'squirrel|panda|penguin|crocodile|snake)s?\b|กระต่าย|แมว|หมา|สุนัข|หมี|หนู|จิ้งจอก|หมาป่า|สิงโต|เสือ|ลิง|หมู|วัว|ม้า|นก|เป็ด|ไก่|นกฮูก|กบ|เต่า|ช้าง|หนอน|ปลา|แกะ|แพะ|กวาง|กระรอก|แพนด้า|เพนกวิน|จระเข้|งู'),
    ('girl', r'\b(girl|little girl)\b|เด็กหญิง'),
    ('boy', r'\b(boy|little boy)\b|เด็กชาย'),
    ('female', r'\b(woman|lady|queen|princess|mother|grandmother|witch|she|her|dress|skirt|gown)\b|ผู้หญิง|ราชินี|เจ้าหญิง|คุณแม่|คุณยาย|แม่มด'),
    ('male', r'\b(man|king|prince|father|grandfather|he|his|beard|mustache)\b|ผู้ชาย|พระราชา|เจ้าชาย|คุณพ่อ|คุณตา|คุณปู่'),
]


def guess_kind(c):
    """Best-effort kind from name/role/description when the story did not give one (older projects)."""
    txt = f"{c.get('name', '')} {c.get('role', '')} {c.get('description', '')}".lower()
    for kind, pat in _KIND_WORDS:
        if re.search(pat, txt):
            return kind
    return ''


QUAD_SPEC = '''QUADRUPED SKELETON (mandatory — the engine swings the legs and turns the head around these pivots):
- Root: <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 200 340" data-skel="q">, side view, the animal faces RIGHT,
  paws touching y=292-296. The whole animal fits x 10-196.
- Top-level groups in exactly this order (= layering):
  1. <g id="leg_l">  BACK far leg: hip (62,228) -> paw (60,291); slightly darker colour (it is behind)
  2. <g id="leg_r">  BACK near leg: hip (76,230) -> paw (82,291)
  3. <g id="body">   TAIL first (from the rump around x≈44 y≈210, curving up/back), then the torso: a horizontal body centred
                     near (95,220), about 116 wide and 60 tall (x 37-153, y 190-250), belly patch and markings clipped to it
  4. <g id="arm_l">  FRONT far leg: shoulder (128,226) -> paw (126,291); slightly darker colour
  5. <g id="arm_r">  FRONT near leg: shoulder (142,226) -> paw (144,291)
  6. <g id="head">   head centred near (150,160), about 84 wide and 72 tall, joined to the front of the body (neck around
                     (135,195)), ears / horns / snout / beak / mane on it, and INSIDE it:
       <g id="brows"> (around y=140)  <g id="eyes"> (around y=154)
       <g id="mouth_closed"> (around y=177)  <g id="mouth_open"> (open mouth around y=178, same place)
- Each leg group: a thick leg (a fur-coloured line of width 9-11 over a dark #222 line 4-5 wider for the outline, round caps)
  from the hip/shoulder straight down to the paw, plus a paw/hoof ellipse at the bottom. Legs stay straight and vertical.
- Long-bodied or tall animals (horse, giraffe, dog, lion, elephant) keep the same pivots; adjust body and head shapes around them.
- Gradients and clipPaths go in <defs> at the top; reference them with url(#id).
- Forbidden: <script>, <foreignObject>, <image>, <text>, <use>, <a>, <style>, event attributes, external links, CSS animation.
- Allowed: g, defs, path, circle, ellipse, rect, line, polyline, polygon, linearGradient, radialGradient, stop, clipPath.'''


VILLAIN_RULE = """VILLAIN / MEAN CHARACTER — the face must look mean at first glance, never sweet or friendly, whatever the art style:
  * Brows: thick, angled sharply DOWN toward the nose (a V shape), close to the eyes. Eyes: narrowed, half-closed heavy upper
    lids, small pupils, no sparkles, no big round cute eyes. Mouth_closed: a downturned frown or a one-sided cruel smirk;
    mouth_open: shouting, showing teeth. NO rosy blush cheeks, no smile.
  * Costume and colours bold and dramatic (deep red, black, purple, gold), sharp angular shapes (pointed collar, spiky crown,
    high stiff ruff); posture upright and proud."""
_VILLAIN_WORDS = re.compile(r'villain|evil|wicked|cruel|tyrant|\bmean\b|furious|bad guy|antagonist|ตัวร้าย|ใจร้าย|ชั่วร้าย|โหดร้าย|เผด็จการ|เจ้าอารมณ์|เอาแต่ใจ|ขี้โมโห|เกรี้ยวกราด|กริ้ว|ราชินีโพแดง|queen of hearts|แม่มดใจร้าย', re.I)


def is_villain(c):
    return bool(_VILLAIN_WORDS.search(f"{c.get('name', '')} {c.get('role', '')} {c.get('description', '')}"))


def kind_rules(kind):
    if kind in KIND_RULES:
        return 'CHARACTER KIND (this overrides any head/costume rule of the style below):\n' + KIND_RULES[kind]
    return ('CHARACTER KIND: first decide from the name, role and look whether this is a man, woman, boy, girl, animal, object '
            'or fantasy creature, then follow the matching rules (they override any head/costume rule of the style below):\n'
            + '\n'.join(KIND_RULES[k] for k in ('female', 'male', 'animal', 'object', 'creature')))


# key -> (label, style description, [(reference name, svg)])
CHAR_STYLES = {
    'stick': ('Stick ใส่ชุดหัวกลมขาว', None, [('KING', KING_SVG), ('PIRATE', PIRATE_SVG), ('LADY', LADY_SVG)]),
    'chibi': ('Chibi Storybook', '''STYLE: warm Chibi Storybook children's picture-book character with soft rounded brown outlines (#5a3a2e, stroke-width 2.8-3.2, never harsh pure black).
- Proportions & Head: squishy rounded chubby face (ellipse rx≈50 ry≈44 centred near cx=100 cy=56) with warm skin tone (never pure paper white #ffffff), cute round ears (r≈9), tiny soft nose curve, rosy blush cheeks (#ff8fa3 opacity 0.55-0.6), and fluffy layered hair with soft highlight and cute accessories (e.g. hairclip, ahoge, ribbon).
- Neck & Chin: draw the neck in <g id="body"> starting at y=90 (height 26) so the head and neck connect seamlessly with NO gap; keep any upper back-hair shape inside <g id="head"> above y=90 so no hair edge peeks out between the chin and neck.
- Eyes: big sparkling kawaii eyes (white sclera, rich coloured iris, dark pupil, 2 bright white highlight dots, soft arched upper lash stroke).
- Limbs & Outfit: soft rounded chibi limbs with warm outfits/overalls/dresses, subtle flat shadow panels for depth, cute chunky rounded sneakers or boots, and gentle pastel/storybook palette (warm yellows, sky blues, coral reds, mint greens, soft browns).''', [('CHIBI KID', CHIBI_SVG)]),
    'paper': ('Paper Cutout', '''STYLE: warm Paper Cutout / Craft Layered storybook character — NO black outlines anywhere.
- Construction: every part (head, hair, torso, sleeves, buttons, legs, shoes) looks like a flat cut-out piece of textured craft paper layered on top of each other.
- Depth & Shadows: place a subtle dark offset shadow shape (fill="#000" opacity="0.14", shifted +3px x / +3px y, stroke="none") directly BEHIND major paper layers (head, torso) to give crisp paper-cut depth.
- Neck & Chin: draw the neck in <g id="body"> starting at y=90 (height 26) so the head and neck connect seamlessly with NO gap.
- Craft Details: add delicate stitched dashed accents (stroke-dasharray="5 4", stroke-width="2", soft cream #f4f1de or gold #f2cc8f) inside garments, hair, and shoes; warm earthy craft palette (terracotta #e07a5f, cream #f4f1de, mustard #f2cc8f, sage #81b29a, navy #3d405b, dusty rose #b56576).''', [('PAPER CRAFT', PAPER_SVG)]),
}


def style_brief(style='stick'):
    """Short English line telling the story writer how characters of this style should be described."""
    if style == 'chibi':
        return 'cute warm Chibi Storybook character with soft brown outlines, chubby rosy cheeks, sparkling big eyes, and pastel storybook outfit'
    if style == 'paper':
        return 'layered Paper Cutout craft character with no black outlines, subtle paper drop-shadows, stitched dashed details, and warm earthy craft palette'
    return 'classic stick figure in costume with a big round white head and bold flat costume'


def character(d, key):
    c = d.get('character') or {}
    desc = (c.get('description') or '').strip()
    if not desc:
        return {'error': 'ตัวละครยังไม่มีคำอธิบาย'}, 400
    feedback = (d.get('feedback') or '').strip()
    style = c.get('style') or d.get('style') or 'stick'
    if style not in CHAR_STYLES:
        style = 'stick'
    _, style_desc, style_refs = CHAR_STYLES[style]
    kind = c.get('kind') if c.get('kind') in CHAR_KINDS else guess_kind(c)
    quad = kind == 'animal4'
    spec = QUAD_SPEC if quad else SKELETON_SPEC
    if quad:  # the human references would pull the drawing back onto two legs: only keep one for the line/colour style
        refs = [(f'{name} (STYLE ONLY — copy the outline, colouring and face style, NOT the two-legged human skeleton)', svg)
                for name, svg in list(style_refs)[:1]]
    elif style == 'chibi':
        refs = [('CHIBI GIRL (female: copy this hair layering & flared dress)', CHIBI_GIRL_SVG)] + list(style_refs) if kind in ('female', 'girl') else list(style_refs)
    elif style == 'paper':
        refs = list(style_refs)
    else:
        refs = [('KING', KING_SVG), ('PIRATE', PIRATE_SVG)]
        if kind in ('female', 'girl'):
            refs = [('LADY (female: copy this hair construction)', LADY_SVG)] + refs

    ref_txt = '\n'.join(f'=== {name} ===\n{svg}' for name, svg in refs)
    style_txt = f'\n{style_desc}\n' if style_desc else ''
    prompt = f'''You are a senior vector illustrator for a 2D cartoon animation channel. Write the SVG code for ONE character.
Character name: {c.get("name", "")}   Role: {c.get("role", "")}
Look / costume: {desc}
{kind_rules(kind)}
{VILLAIN_RULE if is_villain(c) else ""}
{("This character comes from the existing story \"" + str(d.get("source_work"))[:120] + "\". Make the costume, colours, hair and signature accessories closely resemble how this character is classically depicted in that story, while keeping the target art style below.") if d.get("source_work") else ""}
{("Revision request from the user (must apply): " + feedback) if feedback else ""}
{style_txt}
{spec}

Reference character{"s" if len(refs) > 1 else ""} in the exact target style and skeleton (study the structure, shading, proportions and layering,
then design a NEW character for the role above in the SAME style — do not copy the costume, gender, species or head shape;
the CHARACTER KIND rules decide those):
{ref_txt}

Reply with the raw SVG code only, starting with <svg and ending with </svg> — no JSON, no markdown, no explanation.'''
    svg = ''
    missing = []
    for attempt in range(3):
        if attempt == 0:
            p = prompt
        elif missing == ['svg']:  # reply was cut off mid-way (no closing </svg>)
            p = prompt + '\n\nThe previous answer was cut off before </svg>. Send the COMPLETE SVG, keep it compact (no comments, short ids).'
        else:
            p = prompt + f'\n\nThe previous answer was missing group ids: {", ".join(missing)}. Include all of them.'
        try:
            out = gemini_json(key, p, None, temperature=0.7, max_tokens=24000, raw=True, task='draw')
        except Exception:
            if svg:  # keep the earlier usable result
                break
            if attempt == 2:
                raise
            continue
        new = clean_svg(out.get('text', ''))
        new_missing = missing_parts(new) if new else ['svg']
        if new and (not svg or len(new_missing) <= len(missing)):
            svg, missing = new, new_missing
        elif not svg:
            missing = ['svg']
        want = 'q' if quad else '2'
        if svg and f'data-skel="{want}"' not in svg[:300]:
            svg = re.sub(r'\sdata-skel="[^"]*"', '', svg, count=1).replace('<svg', f'<svg data-skel="{want}"', 1)
        if not missing:
            break
    if not svg:
        return {'error': 'AI ไม่ได้ส่งโค้ด SVG กลับมา ลองใหม่อีกครั้ง'}, 502
    return {'svg': svg, 'missing': missing, 'style': style}, 200


BG_STYLE = '''Draw a BACKGROUND ILLUSTRATION (no characters, no people, no animals, no text) as one SVG.
Look: polished 2D cartoon storybook background like popular YouTube stick-figure history animations: warm cinematic light,
rich but clean flat shapes with 2-3 tone shading, dark outlines (#2b2b2b, width 4-7) on main objects, soft atmospheric
perspective (far layers lighter and bluer, no outlines), some texture detail (bricks, planks, leaves, stones, cloth banners).
Composition (very important):
- The bottom ~22% is the walkable floor (stone tiles, planks, dirt path, grass) drawn in perspective and OPEN in the middle,
  so characters can stand there. Put tall set pieces at the left and right edges and in the far background, not in the centre.
- Horizon / far background in the upper-middle area, sky or ceiling at the top.
- A strong sense of place with 3 depth layers: far (sky, mountains, city silhouette), middle (buildings, walls, trees,
  furniture), near (floor and a few edge objects partly cropped by the frame).
Technique:
- Use linearGradient/radialGradient for sky, light pools and shading; use opacity for light rays and shadows.
- 60-160 shapes, compact path data, total under 30 KB. Allowed: g, defs, path, rect, circle, ellipse, line, polyline,
  polygon, linearGradient, radialGradient, stop, clipPath, pattern (great for bricks, planks, tiles, leaves).
  Forbidden: text, image, use, script, style, foreignObject, filter.'''


PROP_SIZES = ['small', 'medium', 'large', 'huge']


def story_props(d, key):
    """Find the key objects the plot revolves around (a skeleton being assembled, a machine being built, a magic tree...)
    that the stock item/set-piece lists cannot show, and decide in which scenes, where, and how complete each one is."""
    scenes = d.get('scenes') or []
    locations = d.get('locations') or []
    if not scenes:
        return {'error': 'ยังไม่มีฉาก'}, 400
    loc_txt = '\n'.join(f'- {l.get("id")}: ' + ', '.join(f'{s.get("id")} (x={s.get("x")}, {s.get("prop") or "none"})'
                                                        for s in l.get('spots', [])) for l in locations)
    sc_txt = '\n'.join(f'{i}. [{s.get("location")}] {str(s.get("narration", ""))[:200]} | ภาพ: {str(s.get("visual_beat", ""))[:200]}'
                       + (f' | ถือ: {",".join(s.get("items") or [])}' if s.get('items') else '')
                       for i, s in enumerate(scenes))
    custom_ids = []
    for s in scenes:
        for it in s.get('items') or []:
            if it not in ITEMS and it not in custom_ids:
                custom_ids.append(it)
    prompt = f'''คุณคือผู้กำกับศิลป์แอนิเมชัน อ่านบททั้งเรื่องแล้วหา "ของสำคัญของเรื่อง" ที่คนดูต้องเห็นบนจอถึงจะเข้าใจเรื่อง
ชื่อเรื่อง: {d.get('title', '')}
ระบบมีของสำเร็จรูปอยู่แล้ว (ไม่ต้องใส่ซ้ำ): ของถือ {', '.join(ITEMS)} / ของวางพื้น {', '.join(SETPIECES)}
ให้หาเฉพาะของที่ไม่มีในรายการและสำคัญต่อเนื้อเรื่อง 0-3 ชิ้น (ของวางบนพื้น) เช่น โครงกระดูกไดโนเสาร์ที่ค่อยๆ ถูกประกอบ, ยานหรือเครื่องจักรที่กำลังสร้าง,
ต้นไม้วิเศษที่โตขึ้น, รูปปั้นที่กำลังแกะสลัก, ภาพวาดที่กำลังวาด, บ้านที่กำลังสร้าง, กองสมบัติ, ไข่ยักษ์ ฯลฯ
ถ้าบทพูดถึงการสร้าง/ประกอบ/ซ่อม/ปลูก/เติบโตทีละขั้น ของนั้นต้อง builds=true และต้องเห็นความคืบหน้าในแต่ละฉาก

แผนผังเวที (จุดบนพื้นของแต่ละสถานที่ — id (x, ของที่วางอยู่)):
{loc_txt}

บท (index. [สถานที่] คำพากย์ | ภาพ):
{sc_txt}

ฟิลด์:
- props: id (slug อังกฤษ), name (ไทย), description (อังกฤษ ละเอียด: หน้าตาตอนสมบูรณ์ สี วัสดุ รูปทรง ถ้าเป็นโครงกระดูกให้บอกชนิดและท่า),
  size (เทียบกับคนสูง 1 คน: small = ไม่เกินเข่า, medium = ประมาณคน, large = ใหญ่กว่าคน, huge = ใหญ่มากเกือบเต็มจอ), builds (true/false)
- appearances: ทุกฉากที่ของนั้นควรมองเห็นบนจอ (รวมฉากหลังจากสร้างเสร็จที่ยังอยู่ในสถานที่เดิม เช่นจัดแสดง):
  scene (index), prop (id), spot (id จุดในสถานที่ของฉากนั้น เลือกจุดที่ "ไม่มีของวาง" ถ้ามี — ไม่ใช่จุดประตู/ทางเข้า),
  progress (0-1 ความสมบูรณ์ "ตอนจบฉาก": กองชิ้นส่วนเริ่มต้น ~0.1, ประกอบไปครึ่งทาง 0.5, เสร็จ 1)
  progress ต้องไม่ลดลงตามเวลา ห้ามกระโดดเป็น 1 ก่อนบทบอกว่าเสร็จ ของที่ builds=false ให้ progress=1 เสมอ
  ฉากที่อยู่คนละสถานที่กับของ ห้ามใส่ (ยกเว้นบทบอกว่ามันถูกย้ายไปที่นั่น เช่น ไปจัดแสดงที่พิพิธภัณฑ์)
- ถ้าเรื่องไม่มีของแบบนี้เลย ส่ง props และ appearances เป็นรายการว่าง
- items: ของถือในมือที่ไม่มีในรายการสำเร็จรูป ต้องใส่ "ทุกตัว" ในรายการนี้: {', '.join(custom_ids) or '(ไม่มี)'}
  แต่ละชิ้น: id (ตามรายการ), name (ไทย), description (อังกฤษ ละเอียดพอวาด: รูปทรง สี วัสดุ ขนาดเทียบมือ ถ้าเป็นว่าวให้บอกว่ามีเชือกยาวห้อย)'''
    schema = {'type': 'OBJECT', 'properties': {
        'props': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
            'id': {'type': 'STRING'}, 'name': {'type': 'STRING'}, 'description': {'type': 'STRING'},
            'size': {'type': 'STRING', 'enum': PROP_SIZES}, 'builds': {'type': 'BOOLEAN'}},
            'required': ['id', 'name', 'description', 'size', 'builds']}},
        'appearances': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
            'scene': {'type': 'INTEGER'}, 'prop': {'type': 'STRING'}, 'spot': {'type': 'STRING'}, 'progress': {'type': 'NUMBER'}},
            'required': ['scene', 'prop', 'spot', 'progress']}},
        'items': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
            'id': {'type': 'STRING'}, 'name': {'type': 'STRING'}, 'description': {'type': 'STRING'}},
            'required': ['id', 'name', 'description']}}},
        'required': ['props', 'appearances']}
    out = gemini_json(key, prompt, schema, temperature=0.4, thinking='low', timeout=180, max_tokens=4000 + 120 * len(scenes))
    props, seen = [], set()
    for p in (out.get('props') or [])[:3]:
        pid = _slug(p.get('id'), f'prop{len(props) + 1}')
        if pid in seen:
            continue
        seen.add(pid)
        props.append({'id': pid, 'name': str(p.get('name') or pid)[:60], 'description': str(p.get('description') or '')[:600],
                      'size': p.get('size') if p.get('size') in PROP_SIZES else 'medium', 'builds': bool(p.get('builds')), 'svg': ''})
    builds = {p['id']: p['builds'] for p in props}
    loc_spots = {l.get('id'): [s.get('id') for s in l.get('spots', [])] for l in locations}
    per_scene = {}
    for a in out.get('appearances') or []:
        try:
            i = int(a.get('scene'))
        except (TypeError, ValueError):
            continue
        pid = _slug(a.get('prop'))
        if pid not in builds or not (0 <= i < len(scenes)):
            continue
        spots = loc_spots.get(scenes[i].get('location')) or []
        spot = a.get('spot') if a.get('spot') in spots else (spots[len(spots) // 2] if spots else '')
        try:
            prog = float(a.get('progress') or 0)
        except (TypeError, ValueError):
            prog = 0.0
        prog = 1.0 if not builds[pid] else min(1.0, max(0.0, prog))
        per_scene.setdefault(i, {})[pid] = {'id': pid, 'spot': spot, 'progress': round(prog, 2)}
    # once placed, a prop stays visible in later scenes at the same location until the plot moves it elsewhere
    for pid in builds:
        last = None
        for i, sc in enumerate(scenes):
            e = per_scene.get(i, {}).get(pid)
            if e:
                last = (sc.get('location'), e)
            elif last and sc.get('location') == last[0]:
                per_scene.setdefault(i, {})[pid] = dict(last[1])
    # progress never goes backwards for things being built
    last = {}
    for i in sorted(per_scene):
        for pid, e in per_scene[i].items():
            if builds[pid]:
                e['progress'] = max(e['progress'], last.get(pid, 0.0))
                last[pid] = e['progress']
    described = {_slug(x.get('id'), ''): x for x in (out.get('items') or []) if isinstance(x, dict)}
    items = [{'id': cid, 'name': str((described.get(cid) or {}).get('name') or cid)[:60],
              'description': str((described.get(cid) or {}).get('description') or cid.replace('_', ' '))[:600], 'svg': ''}
             for cid in custom_ids]
    return {'props': props, 'items': items, 'scenes': [{'index': i, 'props': list(v.values())} for i, v in sorted(per_scene.items())]}, 200


def item_svg(d, key):
    """Draw a hand-held story object (amber, kite, magnifying glass...) in the same frame as the stock items:
    centred on the grip point (0,0), in character units where a character is ~280 tall."""
    it = d.get('item') or {}
    desc = (it.get('description') or it.get('name') or '').strip()
    if not desc:
        return {'error': 'ของยังไม่มีคำอธิบาย'}, 400
    feedback = (d.get('feedback') or '').strip()
    style = d.get('style') if d.get('style') in CHAR_STYLES else 'stick'
    outline = '#5a3a2e' if style == 'chibi' else '#222'
    prompt = f"""You draw ONE hand-held object for a 2D cartoon animation as SVG code.
Object: {it.get('name', '')} — {desc}
{('Change request: ' + feedback) if feedback else ''}
Rules:
- Root exactly: <svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -60 120 120">
- The point (0,0) is where the character's hand grips it. Draw the object around that point at hand-held size:
  small things (a stone, a coin, a gem) about 30-40 units wide centred on (0,0); long things (a stick, a magnifying glass)
  up to 100 units with the handle at (0,0). A kite: the kite body up-right of (0,0) with its string running down to (0,0).
- Flat bright colours, outline {outline} stroke-width 3, round joins, one small highlight. Slight 3/4 view for objects with depth.
- No text, no hands, no people, no background. Do not use ids, gradients or defs.
- Use only path, circle, ellipse, rect, line, polyline, polygon, g.
Reply with the raw SVG code only, starting with <svg and ending with </svg>."""
    for _ in range(3):
        out = gemini_json(key, prompt, None, temperature=0.6, timeout=180, raw=True, task='draw')
        svg = clean_svg(out.get('text', ''))
        m = re.search(r'<svg[^>]*>([\s\S]*)</svg>', svg or '', re.I)
        inner = (m.group(1) if m else '').strip()
        if inner and inner.count('<') >= 2:
            return {'svg': inner}, 200
    return {'error': 'AI วาดของไม่สำเร็จ ลองใหม่อีกครั้ง'}, 502


def prop_svg(d, key):
    p = d.get('prop') or {}
    desc = (p.get('description') or '').strip()
    if not desc:
        return {'error': 'ของยังไม่มีคำอธิบาย'}, 400
    builds = bool(p.get('builds'))
    feedback = (d.get('feedback') or '').strip()
    style = d.get('style') if d.get('style') in CHAR_STYLES else 'stick'
    look = ('warm cute children\'s storybook cartoon with soft brown outlines (#5a3a2e, stroke-width 3-4, round joins) and cheerful pastel colours'
            if style == 'chibi'
            else 'layered Paper Cutout craft object with NO black outlines, subtle offset paper shadows, stitched dashed accents, and warm earthy craft colours'
            if style == 'paper'
            else 'bold flat cartoon like a popular stick-figure YouTube animation: flat bright fills, thick dark outlines (#222, stroke-width 5-7, round joins), a few simple highlights')
    order = ('They are revealed one by one as the characters BUILD it, so number them in a believable build order '
             '(e.g. a skeleton: display stand / feet, legs, hips + spine, ribs, neck, skull, tail, arms; a house: foundation, walls, '
             'door, windows, roof). Each part must look fine on its own while the later parts are still missing.') if builds else 'Number them from back to front.'
    source = f' (from the story "{str(d.get("source_work"))[:100]}")' if d.get('source_work') else ''
    prompt = f'''You draw a single story object for a 2D cartoon animation as SVG code.
Object: {p.get('name', '')} — {desc}
{('Change request: ' + feedback) if feedback else ''}
Style: {look}{source}.
Rules:
- Root: <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 W H"> — choose W and H (each 200-800) to fit the object's real proportions
  (a dinosaur skeleton is wide, a statue is tall). The object stands on the ground: its lowest point touches y=H exactly, centred on x=W/2.
- Side view, the object only: NO background, NO sky, NO floor, NO text, NO people.
- Split the drawing into 6-14 top-level groups <g data-part="1"> ... <g data-part="N"> that together make the whole object.
  {order}
- Use only path, circle, ellipse, rect, line, polyline, polygon, g, defs, linearGradient, radialGradient, stop. No text, images, scripts or styles.
Reply with the raw SVG code only, starting with <svg and ending with </svg> — no JSON, no markdown, no explanation.'''
    for _ in range(3):
        out = gemini_json(key, prompt, None, temperature=0.7, timeout=180, thinking=2048, raw=True, task='draw')
        svg = clean_svg(out.get('text', ''))
        if svg and 'data-part' in svg and svg.count('<') >= 8:
            return {'svg': svg}, 200
    return {'error': 'AI วาดของไม่สำเร็จ ลองใหม่อีกครั้ง'}, 502


def _props_line(s):
    ps = s.get('story_props') or []
    if not ps:
        return ''
    out = []
    for p in ps:
        line = f'{p.get("name") or p.get("id")} อยู่ที่จุด {p.get("spot")}'
        a, b = float(p.get('from', 0) or 0), float(p.get('progress', 1) or 0)
        if p.get('builds') and b > a:
            line += f' (ถูกประกอบ/สร้างจาก {round(a * 100)}% เป็น {round(b * 100)}% ในฉากนี้ — ตัวละครที่ทำงานต้อง work_at จุด {p.get("spot")})'
        out.append(line)
    return '\n  ของสำคัญบนเวที: ' + '; '.join(out)


def background_svg(d, key):
    setting = (d.get('setting') or '').strip()
    if not setting:
        return {'error': 'ฉากยังไม่มีคำบรรยายสถานที่'}, 400
    wide = d.get('aspect') == '16:9'
    w, h = (1920, 1080) if wide else (1080, 1920)
    pieces = [sp for sp in (d.get('spots') or []) if sp.get('prop') not in (None, 'none')]
    clear_txt = ''
    if pieces:
        clear_txt = ('These objects are drawn SEPARATELY on the floor by the animation engine, so do NOT draw them and keep the floor '
                     'clear at those spots: ' + ', '.join(f"{sp['prop']} at x={int(float(sp.get('x', 0.5)) * w)}" for sp in pieces) + '.\n')
    prompt = f'''You are a background artist for a 2D cartoon animation. {BG_STYLE}
Canvas: <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"> ({'landscape 16:9' if wide else 'portrait 9:16'}); fill the whole canvas.
Floor zone: y from {int(h * 0.78)} to {h}.
{clear_txt}Location: {setting}

Reference background in the exact target style (portrait medieval forge). Match its quality, layering, outline
weight, patterns, light rays, glow and vignette, but draw the NEW location above. Do not copy the forge's objects (barrel, anvil, furnace, banner, weapon rack)
unless the new location really contains them:
{FORGE_BG_SVG}

Reply with the raw SVG code only, starting with <svg and ending with </svg> — no JSON, no markdown, no explanation.'''
    svg = ''
    for _ in range(2):  # replies are sometimes cut off before </svg>; one retry fixes almost all of them
        out = gemini_json(key, prompt, None, temperature=0.8, timeout=180, thinking=2048, raw=True, task='draw')
        svg = clean_svg(out.get('text', ''))
        if svg and svg.count('<') >= 15:
            return {'svg': svg}, 200
    return {'error': 'AI วาดฉากหลังไม่สำเร็จ ลองใหม่อีกครั้ง'}, 502


def background(d, key, assets_dir: Path):
    """Try a painted image first (needs paid image quota); fall back to an SVG background written by the text model."""
    if d.get('mode') != 'svg':
        obj, status = background_image(d, key, assets_dir)
        if status == 200:
            return obj, status
        print('[Make VSO][anim] image background unavailable, drawing an SVG background instead')
    return background_svg(d, key)


def background_image(d, key, assets_dir: Path):
    setting = (d.get('setting') or '').strip()
    if not setting:
        return {'error': 'ฉากยังไม่มีคำบรรยายสถานที่'}, 400
    aspect = '16:9' if d.get('aspect') == '16:9' else '9:16'
    default_bg = ('warm cute children\'s picture-book watercolor and soft flat illustration, pastel palette, cozy storybook lighting'
                  if d.get('char_style') == 'chibi'
                  else 'layered paper cutout diorama illustration, textured craft paper layers with soft drop shadows, warm earthy palette'
                  if d.get('char_style') == 'paper'
                  else 'clean flat cartoon storybook illustration, bright appealing colours, warm simple lighting')
    style = (d.get('art_style') or default_bg).strip()
    prompt = (f'Background plate for a 2D cartoon animation, {aspect} frame. Scene: {setting}. '
              f'Style: richly detailed hand-painted storybook cartoon illustration, warm cinematic lighting, '
              f'vibrant colors, clean shapes, depth with foreground and background layers{", " + style if style else ""}. '
              f'The lower 25% of the image is open walkable floor or ground with nothing on it, so characters can be placed there. '
              f'Absolutely no people, no characters, no animals, no text, no letters, no watermark.')
    last = None
    for model in IMAGE_MODELS:
        payload = {'contents': [{'parts': [{'text': prompt}]}],
                   'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': aspect}}}
        try:
            out = _post_json(_gemini_url(model, key), payload, timeout=120)
            for part in out.get('candidates', [{}])[0].get('content', {}).get('parts', []):
                inline = part.get('inlineData') or part.get('inline_data')
                if inline and inline.get('data'):
                    mime = inline.get('mimeType') or inline.get('mime_type') or 'image/png'
                    ext = '.jpg' if 'jpeg' in mime else ('.webp' if 'webp' in mime else '.png')
                    name = 'bg-' + uuid.uuid4().hex + ext
                    assets_dir.mkdir(parents=True, exist_ok=True)
                    (assets_dir / name).write_bytes(base64.b64decode(inline['data']))
                    _mark(model, 'ok')
                    return {'url': '/api/anim/asset?name=' + name, 'model': model}, 200
            last = ValueError('โมเดลไม่ได้ส่งภาพกลับมา')
        except Exception as ex:
            last = ex
            _mark(model, 'quota' if '429' in _short_error(ex) else 'error', _short_error(ex))
            print(f'[Make VSO][anim] image {model} notice: {_short_error(ex)}')
    return {'error': 'สร้างภาพพื้นหลังไม่สำเร็จ (' + _short_error(last) + ')'}, 502


# ---------------------------------------------------------------- projects
def _safe_id(value):
    return re.sub(r'[^A-Za-z0-9_-]', '', str(value or ''))[:64]


def save_project(d, projects_dir: Path):
    pid = _safe_id(d.get('id')) or uuid.uuid4().hex[:12]
    d['id'] = pid
    d['updatedAt'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    projects_dir.mkdir(parents=True, exist_ok=True)
    tmp = projects_dir / (pid + '.json.tmp')
    tmp.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
    tmp.replace(projects_dir / (pid + '.json'))
    return {'ok': True, 'id': pid, 'updatedAt': d['updatedAt']}, 200


def list_projects(projects_dir: Path):
    items = []
    if projects_dir.is_dir():
        for f in projects_dir.glob('*.json'):
            try:
                data = json.loads(f.read_text(encoding='utf-8'))
                items.append({'id': data.get('id', f.stem), 'title': data.get('title', '(ไม่มีชื่อ)'),
                              'updatedAt': data.get('updatedAt', ''), 'scenes': len(data.get('scenes', []))})
            except Exception:
                continue
    items.sort(key=lambda x: x['updatedAt'], reverse=True)
    return {'items': items}, 200


def load_project(pid, projects_dir: Path):
    f = projects_dir / (_safe_id(pid) + '.json')
    if not _safe_id(pid) or not f.is_file():
        return {'error': 'ไม่พบโปรเจกต์'}, 404
    return json.loads(f.read_text(encoding='utf-8')), 200


def delete_project(d, projects_dir: Path):
    """Move a project file into projects_dir/_trash (recoverable) instead of hard-deleting it."""
    pid = _safe_id(d.get('id'))
    f = projects_dir / (pid + '.json')
    if not pid or not f.is_file():
        return {'error': 'ไม่พบโปรเจกต์'}, 404
    trash = projects_dir / '_trash'
    trash.mkdir(parents=True, exist_ok=True)
    f.replace(trash / f'{pid}-{time.strftime("%Y%m%d%H%M%S")}.json')
    return {'ok': True, 'id': pid}, 200


def asset_path(name, assets_dir: Path):
    if not re.fullmatch(r'bg-[0-9a-f]{32}\.(png|jpg|webp)', str(name or '')):
        return None
    p = assets_dir / name
    return p if p.is_file() else None
