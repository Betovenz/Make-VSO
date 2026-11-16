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
from anim_examples import KING_SVG, PIRATE_SVG, FORGE_BG_SVG, FLAT_SVG, DOODLE_SVG, CAT_SVG, LADY_SVG, QUAD_SVG
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

TEXT_MODELS = ['gemini-2.5-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite']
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
             'bookshelf', 'door', 'campfire', 'tree', 'rock', 'cannon', 'market_stall', 'well', 'weapon_rack', 'cart', 'statue']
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
              'laugh', 'bow', 'jump', 'sit', 'idle']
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


def gemini_json(key, prompt, schema=None, temperature=0.8, timeout=90, thinking=None, max_tokens=None, raw=False):
    """Call Gemini text models with JSON output, trying fallbacks. Returns parsed JSON.
    raw=True asks for plain text instead and returns {'text': ...} (used for SVG, where models often break JSON escaping)."""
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
    art = (d.get('art_style') or 'stick figure การ์ตูน ฉากหลังภาพวาดละเอียดแบบ storybook').strip()
    brief = style_brief(d.get('char_style'))
    if brief:
        art += f'\nสไตล์ตัวละคร: {brief} — description ของตัวละครทุกตัวต้องเขียนให้เข้ากับสไตล์นี้'
    nmode = NARRATIVE_MODES.get(d.get('narrative') or 'story', NARRATIVE_MODES['story'])
    narr_txt = f'\nวิธีเล่า: {nmode[0]} — {nmode[1]}\n'
    source = (d.get('source_work') or '').strip()
    source_txt = (('\nเรื่องต้นฉบับที่ต้องอ้างอิง: ' + source + '\n') if source else '') + (
        '\nถ้าเรื่องนี้ (จากชื่อเรื่อง เค้าโครง หรือเรื่องต้นฉบับ) เป็นนิทาน วรรณกรรม ตำนาน การ์ตูน หรือเรื่องที่มีอยู่แล้ว '
        '(เช่น Alice in Wonderland, หนูน้อยหมวกแดง, สังข์ทอง, ซินเดอเรลล่า) ให้ตัวละครคือตัวละครของเรื่องนั้นจริง '
        'และ description ต้องแต่งกายให้คล้ายภาพจำของต้นฉบับมากที่สุด: สีและทรงชุด ลวดลาย ทรงผมและสีผม ผ้ากันเปื้อน หมวก โบว์ '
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
        outline_txt = '\n'.join(f'  ช่วงที่ {k + 1}: {str(c.get("summary", ""))[:300]}' for k, c in enumerate(chapters_in))
        last = part_i == len(chapters_in) - 1
        length_txt = (f'นี่คือเรื่องยาว แบ่งเป็น {len(chapters_in)} ช่วง โครงเรื่องทั้งหมด:\n{outline_txt}\n'
                      f'งานของคุณ: เขียนเฉพาะ "ช่วงที่ {part_i + 1}" ให้ได้ {scene_count} ฉากพอดี ({per_scene}) '
                      f'เล่าต่อเนื่องจากช่วงก่อนหน้า ห้ามเล่าเหตุการณ์ของช่วงอื่น ห้ามสรุปจบเรื่อง' + ('' if not last else ' — ช่วงนี้คือช่วงสุดท้าย ให้ปิดเรื่องด้วยข้อคิดหรือหักมุม')
                      + (f'\nคำพากย์ท้ายช่วงก่อนหน้า: "{str(d.get("prev_tail", ""))[:400]}"' if d.get('prev_tail') else ''))
        scene_field = ('- scenes: ' + ('' if part_i else 'ฉากแรกต้องเป็นฮุกแรง ') + 'narration (คำพากย์ไทย ภาษาพูด ห้ามวงเล็บ),')
    elif mode == 'plan':
        length_txt = (f'ความยาวรวม: ประมาณ {round(duration / 60)} นาที ({scene_count} ฉาก) เป็นเรื่องยาว '
                      f'ตอนนี้ยังไม่ต้องเขียนฉาก ให้วางโครงเรื่องเป็น {chapter_count} ช่วงพอดี (ช่วงละ ~{PART_SCENES} ฉาก) '
                      'เรื่องต้องมีพัฒนาการ ปม อุปสรรคหลายระดับ จุดพลิก และไคลแมกซ์ใกล้ตอนจบ ไม่วนซ้ำ')
        scene_field = ('- chapters: ' + str(chapter_count) + ' ช่วงพอดี เรียงตามเวลา แต่ละช่วงมี title (ไทยสั้น) และ summary '
                       '(ไทย 2-3 ประโยคกระชับ เกิดอะไรขึ้นในช่วงนี้ ใครอยู่ที่ไหน ทำอะไร ลงท้ายอย่างไร) — ไม่ต้องมี scenes')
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
- ท่าทาง: {', '.join(BEAT_VERBS)}
- สิ่งของที่ถือได้: {', '.join(ITEMS)}
- ของประกอบฉากที่วางบนพื้น (set piece): {', '.join(SETPIECES)}
- ไอคอนอารมณ์เหนือหัว: {', '.join(EMOTES)}
ดังนั้น:
- แต่ละฉากมีเหตุการณ์เดียวที่ชัดเจน แสดงได้ด้วยการกระทำข้างบน
- ห้ามเหตุการณ์ที่แสดงไม่ได้: ขี่หลัง กอด ต่อสู้ประชิด ระเบิด แปลงร่าง ฝูงชน ยานพาหนะวิ่ง ภาพย้อนอดีต
- ใช้สถานที่น้อย ({'2-5 แห่งสำหรับเรื่องยาว' if mode == 'plan' else '1-2 แห่ง'}) และใช้ต่อเนื่องหลายฉาก
- คำพากย์ต้องตรงกับสิ่งที่เห็นในภาพของฉากนั้น

ฟิลด์:
- characters {'2-5' if mode == 'plan' else '1-3'} ตัว: id ภาษาอังกฤษตัวเล็ก, name ไทย, role, description ภาษาอังกฤษ บอกให้ครบ: ชุด (สี ลวดลาย ขอบ เข็มขัด)
  สิ่งที่สวมบนหัว ลักษณะหน้า (คิ้ว หนวด แว่น) ถ้าเป็นสัตว์ให้บอกรูปหัวและสีตัว (จะวาดเป็นตัวการ์ตูนยืนสองขา)
  ห้ามใส่ของที่ถือในมือใน description (ของที่ถือจะใส่ในฉากแทน)
  kind: male/female/boy/girl/animal/animal4/object/creature ให้ตรงตัวจริง — animal = สัตว์ยืน 2 ขาแบบคน ใส่เสื้อผ้าได้ (นิทาน การ์ตูน),
  animal4 = สัตว์ตามธรรมชาติเดิน 4 ขา (หมา แมว ม้า วัว ที่ทำตัวเป็นสัตว์จริง ไม่ถือของ), สิ่งของที่มีชีวิตเช่นไพ่ กาน้ำชา นาฬิกา ต้องเป็น object
  description ของผู้หญิงต้องระบุทรงผม สีผม และชุดกระโปรง/เดรสให้ชัด ผู้ชายระบุทรงผมสั้น หนวดเครา กางเกง ให้ดูต่างกันทันที
- locations {'2-5' if mode == 'plan' else '1-2'} แห่ง: id (slug ภาษาอังกฤษ), setting (คำบรรยายภาษาอังกฤษละเอียดสำหรับวาดฉากหลัง ไม่มีคน)
  และ spots 2-5 จุด = แผนผังเวที: id (slug), label (ไทย), x (0.1-0.9 ตำแหน่งแนวนอนบนพื้น), prop (set piece ที่วางตรงนั้น หรือ "none" ถ้าเป็นแค่จุดยืน)
  {layout_rule}
{scene_field}
  speaker ("narrator" หรือ id ตัวละครที่พูดเอง), location (id), cast (id ตัวละครที่อยู่ในฉาก),
  items (ของที่ถือ/ใช้/ยื่น/โยนในฉาก จากรายการ ห้ามใส่เครื่องแต่งกาย), visual_beat (อังกฤษ 1 ประโยค สิ่งที่คนดูเห็น อ้างชื่อ spot ได้),
  action_hint (ไทย สั้นๆ)'''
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
                'description': {'type': 'STRING'}, 'kind': {'type': 'STRING', 'enum': CHAR_KINDS}}, 'required': ['id', 'name', 'kind', 'description']}},
            'locations': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
                'id': {'type': 'STRING'}, 'setting': {'type': 'STRING'}, 'spots': {'type': 'ARRAY', 'items': spot}},
                'required': ['id', 'setting', 'spots']}},
            'scenes': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
                'narration': {'type': 'STRING'}, 'speaker': {'type': 'STRING'}, 'location': {'type': 'STRING'},
                'cast': {'type': 'ARRAY', 'items': {'type': 'STRING'}},
                'items': {'type': 'ARRAY', 'items': {'type': 'STRING', 'enum': ITEMS}},
                'visual_beat': {'type': 'STRING'}, 'action_hint': {'type': 'STRING'}},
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
                      max_tokens=28000 if mode == 'plan' else 4000 + 450 * scene_count)
    chars, seen = [], set()
    for c in out.get('characters', [])[:6]:
        cid = _slug(c.get('id'), f'c{len(chars) + 1}')
        while cid in seen:
            cid += '2'
        seen.add(cid)
        chars.append({'id': cid, 'name': c.get('name', cid), 'role': c.get('role', ''), 'kind': c.get('kind') if c.get('kind') in CHAR_KINDS else '', 'description': c.get('description', ''), 'svg': ''})
    if fixed_chars:
        chars = [{'id': c['id'], 'name': c.get('name', c['id']), 'role': c.get('role', ''), 'kind': c.get('kind', ''), 'description': c.get('description', ''), 'svg': ''} for c in fixed_chars]
    ids = [c['id'] for c in chars]
    locations = []
    for loc in out.get('locations', [])[:6]:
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
        scenes.append({'id': uuid.uuid4().hex[:8], 'narration': narration, 'speaker': speaker, 'location': loc,
                       'setting': setting, 'cast': cast, 'items': [i for i in (s.get('items') or []) if i in ITEMS],
                       'visual_beat': s.get('visual_beat', ''), 'action_hint': s.get('action_hint', '')})
    res = {'title': out.get('title') or title, 'logline': out.get('logline', ''), 'source_work': str(out.get('source_work') or source).strip()[:120], 'characters': chars,
           'locations': locations, 'scenes': scenes}
    if mode == 'plan':
        res['chapters'] = [{'title': str(c.get('title', '')), 'summary': str(c.get('summary', ''))}
                           for c in (out.get('chapters') or []) if c.get('summary')]
        res['scene_total'] = scene_count
    if mode == 'part':
        return {'scenes': scenes}, 200
    return res, 200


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
  ภาพที่ต้องเห็น: {s.get("visual_beat", "")}
  สิ่งที่ทำ: {s.get("action_hint", "")}  ของ: {",".join(s.get("items") or []) or "-"}
  คำพากย์: {s.get("narration", "")}
  ซับ: {cues or "-"}''')
    prev = d.get('previous_end') or {}
    prev_txt = ('ตำแหน่งตัวละครตอนจบฉากก่อนหน้า: ' + json.dumps(prev, ensure_ascii=False)) if prev else ''
    prompt = f'''คุณคือผู้กำกับแอนิเมชัน วาง "จังหวะเรื่อง" (beats) ของแต่ละฉาก ให้คนดูเข้าใจเรื่องจากภาพ และตรงกับคำพากย์
ระบบจะคำนวณตำแหน่ง การเดิน ทิศหน้า และการส่งของเอง คุณแค่บอกว่า ใคร ทำอะไร กับอะไร/ใคร ที่วินาทีไหน

ตัวละคร:
{char_txt}
แผนผังเวที (จุดบนพื้นของแต่ละสถานที่):
{loc_txt}
{prev_txt}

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
กฎ:
- start = ตำแหน่งตอนเริ่มฉากของตัวละครทุกตัวใน cast: at=id จุด หรือ "offscreen_left"/"offscreen_right" (ถ้าจะเดินเข้ามาทีหลัง)
  ถ้าสถานที่เดิมกับฉากก่อน ให้เริ่มที่เดิมที่จบฉากก่อน (ความต่อเนื่อง)
- beats เรียงตามเวลา t (วินาทีภายในฉาก) ให้ตรงกับคำในซับ เช่น พูดว่า "หักครึ่ง" ตอน 2.1s ก็ throw/drop ตอน 2.1s
- ทุกฉากต้องมีอย่างน้อย 3 beats ตัวละครที่ไม่ได้ทำอะไรให้มีปฏิกิริยา (nod, think, surprised, laugh)
- ผู้พูดไม่ต้องใส่ talk ทั้งฉาก ระบบขยับปากเอง ใส่ท่าที่สื่อความหมายแทน
- ตัวละครที่จะ give/throw/eat ของ ต้องถือของนั้นก่อน (hold หรือ pick_up)
- emote = ไอคอนเหนือหัว ใส่ในจังหวะสำคัญ, expression = สีหน้า'''
    beat = {'type': 'OBJECT', 'properties': {
        't': {'type': 'NUMBER'}, 'character': {'type': 'STRING'}, 'do': {'type': 'STRING', 'enum': BEAT_VERBS},
        'target': {'type': 'STRING'}, 'item': {'type': 'STRING', 'enum': ['none'] + ITEMS},
        'emote': {'type': 'STRING', 'enum': ['none'] + EMOTES},
        'expression': {'type': 'STRING', 'enum': ['neutral', 'happy', 'sad', 'angry', 'surprised', 'worried']}},
        'required': ['t', 'character', 'do']}
    start = {'type': 'OBJECT', 'properties': {'character': {'type': 'STRING'}, 'at': {'type': 'STRING'},
                                              'facing': {'type': 'STRING', 'enum': ['left', 'right', 'auto']}},
             'required': ['character', 'at']}
    schema = {'type': 'OBJECT', 'properties': {'scenes': {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'properties': {
        'index': {'type': 'INTEGER'}, 'summary': {'type': 'STRING'},
        'start': {'type': 'ARRAY', 'items': start}, 'beats': {'type': 'ARRAY', 'items': beat}},
        'required': ['index', 'start', 'beats']}}}, 'required': ['scenes']}
    out = gemini_json(key, prompt, schema, temperature=0.6, timeout=180, thinking='low', max_tokens=6000 + 1500 * len(scenes))
    ids = [c.get('id') for c in chars]
    by_index = {int(s.get('index', -1)): s for s in scenes}
    result = []
    for sc in out.get('scenes', []):
        src = by_index.get(int(sc.get('index', -1)))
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
                starts.append({'character': cid, 'at': at, 'facing': st.get('facing', 'auto')})
        bl = []
        for b in sc.get('beats', []):
            cid = fix_char(b.get('character'))
            if not cid:
                continue
            nb = {'t': round(min(dur - 0.1, max(0.0, float(b.get('t', 0)))), 2), 'character': cid, 'do': b.get('do', 'idle')}
            tgt = b.get('target')
            if tgt:
                tf = fix_char(tgt) if tgt not in spot_ids and tgt not in ('left', 'right') else tgt
                if tf:
                    nb['target'] = tf
            for k in ('item', 'emote'):
                if b.get(k) and b.get(k) != 'none':
                    nb[k] = b[k]
            if b.get('expression'):
                nb['expression'] = b['expression']
            bl.append(nb)
        bl.sort(key=lambda b: b['t'])
        result.append({'index': src.get('index'), 'summary': sc.get('summary', ''), 'start': starts, 'beats': bl})
    if not result:
        return {'error': 'AI ไม่ได้ส่งจังหวะเรื่องกลับมา ลองใหม่อีกครั้ง'}, 502
    return {'scenes': result}, 200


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
  * Visible HAIR is mandatory (long hair, bob, ponytail, bun or braids in a real hair colour, filled, outline #222 width 3).
    Hair is a SOLID MASS attached to the head, never thin strips or lines floating beside it. Build it in 3 layers exactly like
    the LADY reference:
      1. BACK HAIR — first element of the head group, BEHIND the head circle: one big filled shape wider than the head
         (x≈44-156) from the crown (y≈0) down past the jaw to the shoulders/back (y≈130-150 for long hair, y≈100 for a bob).
      2. the head circle + shading + outline.
      3. FRONT HAIR CAP — drawn ON TOP of the head circle: covers the whole top of the head from the outline down to a
         fringe/parting line at y≈34-42, following the head curve, plus a side lock on each side hugging the head outline
         (x 50-70 and 130-150) down to y≈100-108. It must cover the head outline at the top so no bald white skull shows.
    Headbands, bows, crowns and tiaras sit ON the hair (after layer 3), crowns on top of the hair mass.
  * Feminine face: thin arched brows (stroke 3), eyelashes (2-3 short strokes at the outer top of each eye), rosy cheek
    ellipses (opacity .35), small coloured lips (mouth_closed in rose/red).
  * Silhouette: dress or skirt that FLARES out (A-line / bell) from a narrow waist to y≈230-245, wider than the hips,
    puff sleeves or fitted sleeves; small shoes. Slimmer neck and shoulders than a man.""",
    'girl': """GIRL (child) — like WOMAN rules (visible long hair / pigtails / bow, eyelashes, rosy cheeks, flared dress or skirt),
  plus bigger eyes, rounder cuter face, no make-up, playful colours.""",
    'male': """MAN — must read as male at first glance:
  * Short hair (crew cut, side part, messy, bald, or covered by headwear) — never long flowing hair unless the role demands it.
  * Thick straight or angled brows (stroke 5-6), optional beard / stubble / mustache that fits the role.
  * Silhouette: broad squared torso (tunic, shirt, coat, armour), trousers on the legs (leg lines in trouser colour), sturdy shoes.""",
    'boy': """BOY (child) — short messy hair or cap, big eyes, no facial hair, shorts or trousers, t-shirt/overalls, playful colours.""",
    'animal': """ANIMAL — the character IS that animal standing on two legs. NEVER a white human head with animal ears stuck on.
  * Head (centred near cx=100 cy=58, ears up to y=-38): the species' own head SHAPE, NOT a plain circle — e.g. a wider
    oval with fluffy cheek bumps, a muzzle/snout that bulges out, fur tufts on top — in its fur/skin colour, outline #222.
    Even for a white animal, add soft grey fur shading and pink/grey details so it reads as fur, not a human face.
    Use the species' eyes (e.g. rabbit: red or black round eyes; cat: almond eyes), not a human face —
    e.g. rabbit: long upright ears with pink inner ear, pink triangle nose, whisker lines, buck teeth;
    cat: triangle ears, whiskers, small nose; dog: floppy ears, snout with black nose; bear: round ears, light muzzle;
    bird: beak; mouse: big round ears; caterpillar: green segmented head with antennae.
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
  * Thin dark stick arms and legs (#222) come out of the object's sides/bottom at the normal pivots; small hands and shoes.""",
    'creature': """FANTASY CREATURE (dragon, monster, ghost, robot, alien, fairy...) — use the creature's own head shape, skin/colour,
  horns, wings (drawn first inside the body group), tail, scales or metal panels. Never a plain white human head.""",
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


def kind_rules(kind):
    if kind in KIND_RULES:
        return 'CHARACTER KIND (this overrides any head/costume rule of the style below):\n' + KIND_RULES[kind]
    return ('CHARACTER KIND: first decide from the name, role and look whether this is a man, woman, boy, girl, animal, object '
            'or fantasy creature, then follow the matching rules (they override any head/costume rule of the style below):\n'
            + '\n'.join(KIND_RULES[k] for k in ('female', 'male', 'animal', 'object', 'creature')))


# key -> (label, style description, [(reference name, svg)])
CHAR_STYLES = {
    'stick': ('Stick figure ใส่ชุด', None, [('KING', KING_SVG), ('PIRATE', PIRATE_SVG)]),
    'flat': ('Flat vector คนจริง', '''STYLE: modern flat vector illustration of a REAL-LOOKING person (explainer-video look), NO outlines anywhere.
- Head: skin-tone circle (cx=100 cy=60 r≈46) — pick a skin tone that fits the character (light, tan, brown, dark).
  Real hairstyle as a solid flat shape on top (may come down the sides beside the ears, never over the eyes), small ear circles.
  Simple face: small dark dot eyes, short rounded-rect brows, a small mouth. Optional glasses, beard, hijab, cap that fit the role.
- Arms: skin-tone lines (width 9) with a flat sleeve polygon, skin-tone hand circle r≈6.
- Legs: trouser-colour lines (width 12-13) with light flat shoes. Torso: flat garment with ONE darker flat side panel for depth
  (no opacity overlays, no outlines, no gradients), collar/neckline in skin tone, belt or details as flat shapes.
- Harmonious modern palette (teal, navy, mustard, coral, off-white).''', [('OFFICE WORKER', FLAT_SVG)]),
    'doodle': ('Doodle ลายเส้นมือ', '''STYLE: hand-drawn doodle / sketchbook look, monochrome ink (#2a2a2a) on off-white paper fill (#fffdf6).
- Every shape is filled #fffdf6 (or none) and outlined with #2a2a2a; NO other colours (optionally ONE small accent colour on a detail).
- Wobbly hand-drawn contours: build the head and costume with slightly irregular quadratic curves instead of perfect circles/rects.
- Hatching lines (short parallel strokes, width 2) for shadows on the right side of the costume; a few doodle details
  (scribbled hair, sketchy glasses, patches, stitches). Limb lines width 4, small hand circles r≈5.''', [('SKETCHY GUY', DOODLE_SVG)]),
    'animal': ('สัตว์ / มาสคอต', '''STYLE: cute cartoon ANIMAL MASCOT standing on two legs (any animal: cat, dog, bear, rabbit, dinosaur, bird...).
- Head: the animal's head shape and fur/skin colour centred on cx=100 cy=58 r≈48, with its ears / horns / beak / snout,
  a lighter muzzle patch around the mouth, whiskers or spots as fits. Ears may stick up to y=-30.
- Body: torso in the animal colour with a lighter belly patch and markings (stripes, spots, scales); the TAIL is drawn inside
  the body group (behind the torso, first in the group) curving out to one side.
- Limbs: thin dark lines (#222, width 5.5-6), hand circles and oval feet in the fur colour with a dark outline.
- Optional small costume piece that fits the role (scarf, vest, hat) but the animal must stay clearly recognisable.
- Bold saturated colours, dark outlines #222 width 2.5-4, clean shapes.''', [('ORANGE CAT', CAT_SVG)]),
}


def style_brief(style):
    """Short English line telling the story writer how characters of this style should be described."""
    return {
        'flat': 'realistic flat-vector PEOPLE (state skin tone, hairstyle and modern clothing)',
        'doodle': 'black-ink hand-drawn doodle characters (describe the costume by shapes and patterns, no colours)',
        'animal': 'cartoon ANIMAL mascots standing on two legs (every character is an animal: state the species, fur colour and markings)',
    }.get(style, '')


def character(d, key):
    c = d.get('character') or {}
    desc = (c.get('description') or '').strip()
    if not desc:
        return {'error': 'ตัวละครยังไม่มีคำอธิบาย'}, 400
    feedback = (d.get('feedback') or '').strip()
    style = d.get('style') if d.get('style') in CHAR_STYLES else 'stick'
    _, style_txt, refs = CHAR_STYLES[style]
    kind = c.get('kind') if c.get('kind') in CHAR_KINDS else guess_kind(c)
    if style == 'stick' and kind in ('female', 'girl'):
        refs = [('LADY (female: copy this hair construction)', LADY_SVG), refs[0]]
    elif kind == 'animal' and style != 'animal':
        refs = [('ORANGE CAT (animal standing on two legs: copy this head/face construction and quality)', CAT_SVG), refs[0]]
        if style == 'stick':  # the stick spec is about a white human head in costume; use the mascot body rules instead
            spec = f'{CHAR_STYLES["animal"][1]}\n\n{COMMON_RULES}\n\n{SKELETON_ONLY}'
    elif kind == 'animal4':
        refs = [('FOUR-LEGGED CAT (quadruped skeleton: copy this structure and quality)', QUAD_SVG)]
        look = style_txt.split('\n')[0] if style_txt else 'STYLE: bold cartoon look with dark outlines #222, flat colours with 1-2 tone shading.'
        spec = f'{look}\n\n{QUAD_SPEC}'
    spec = SKELETON_SPEC if style_txt is None else f'{style_txt}\n\n{COMMON_RULES}\n\n{SKELETON_ONLY}'
    ref_txt = '\n'.join(f'=== {name} ===\n{svg}' for name, svg in refs)
    prompt = f'''You are a senior vector illustrator for a 2D cartoon animation channel. Write the SVG code for ONE character.
Character name: {c.get('name', '')}   Role: {c.get('role', '')}
Look / costume: {desc}
{kind_rules(kind)}
{('This character comes from the existing story "' + str(d.get('source_work'))[:120] + '". Make the costume, colours, hair and signature accessories closely resemble how this character is classically depicted in that story, while keeping the target art style below.') if d.get('source_work') else ''}
{('Revision request from the user (must apply): ' + feedback) if feedback else ''}

{spec}

Reference character{'s' if len(refs) > 1 else ''} in the exact target style and skeleton (study the structure, shading, proportions and layering,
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
            out = gemini_json(key, p, None, temperature=0.7, max_tokens=24000, raw=True)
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
        want = 'q' if kind == 'animal4' else '2'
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
        out = gemini_json(key, prompt, None, temperature=0.8, timeout=180, thinking=2048, raw=True)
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
    style = (d.get('art_style') or '').strip()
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
