"""A small, self-contained local server for Make VSO with CodeVDO Video Studio support."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs, quote, unquote
import base64, json, os, re, threading, webbrowser, uuid, time, hashlib, subprocess, tempfile, io, wave
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import imageio_ffmpeg, sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT = Path(__file__).resolve().parent
if getattr(sys, 'frozen', False):
    BUNDLE_DIR = Path(getattr(sys, '_MEIPASS', ROOT)).resolve()
    APP_DIR = Path(sys.executable).resolve().parent
else:
    BUNDLE_DIR = ROOT
    APP_DIR = ROOT

ENV_FILE = APP_DIR / '.env'
SCRIPTS_FILE = APP_DIR / 'scripts.json'

if (APP_DIR / 'web').is_dir() and (APP_DIR / 'web' / 'index.html').is_file():
    WEB = APP_DIR / 'web'
else:
    WEB = BUNDLE_DIR / 'web'

MEDIA_CACHE = WEB / 'pixabay-media'
ANIM_PROJECTS = APP_DIR / 'anim_projects'
ANIM_ASSETS = ANIM_PROJECTS / 'assets'
import anim_studio, anim_export, anim_library, openrouter_api, gemini_bridge
ANIM_EXPORTS = APP_DIR / 'anim_exports'
ANIM_LIBRARY = APP_DIR / 'anim_library'
for d in (ANIM_PROJECTS, ANIM_ASSETS, ANIM_EXPORTS, ANIM_LIBRARY):
    try:
        d.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass
LOCK = threading.Lock()
PIXABAY_CACHE = {}
VOICE_TASK_PROGRESS = {}
VOICE_TASK_PROGRESS_LOCK = threading.Lock()
MP4_TASKS = {}
MP4_TASKS_LOCK = threading.Lock()
MP4_CANCEL_REQUESTS = {}

def get_ffmpeg_binary():
    """Return path to ffmpeg executable, preferring bundled imageio_ffmpeg binary."""
    try:
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.isfile(exe):
            return exe
    except Exception:
        pass
    try:
        if subprocess.run(['ffmpeg', '-version'], capture_output=True).returncode == 0:
            return 'ffmpeg'
    except Exception:
        pass
    for p in [
        os.path.expandvars(r'%LOCALAPPDATA%\agy\bin\ffmpeg.exe'),
        r'C:\Users\Betovenz\Downloads\Rerun_shopee-main\node_modules\ffmpeg-static\ffmpeg.exe',
        r'C:\Users\Betovenz\Downloads\01\ffmpeg.exe'
    ]:
        if os.path.isfile(p):
            return p
    return 'ffmpeg'

def set_voice_task_progress(task_id, message, state="running"):
    if not task_id:
        return
    now = time.time()
    with VOICE_TASK_PROGRESS_LOCK:
        for key, value in list(VOICE_TASK_PROGRESS.items()):
            if now - value.get("updated_at", now) > 600:
                VOICE_TASK_PROGRESS.pop(key, None)
        VOICE_TASK_PROGRESS[str(task_id)[:80]] = {"state": state, "message": message, "updated_at": now}


GEMINI_VOICES = {"Aoede", "Kore", "Puck", "Fenrir", "Charon"}

VOICE_MAP = {
    "Orus": "th-TH-NiwatNeural",
    "Leda": "th-TH-PremwadeeNeural",
    "Zephyr": "th-TH-PremwadeeNeural",
    "Niwat": "th-TH-NiwatNeural",
    "Premwadee": "th-TH-PremwadeeNeural",
    "th-TH-NiwatNeural": "th-TH-NiwatNeural",
    "th-TH-PremwadeeNeural": "th-TH-PremwadeeNeural",
    "Andrew": "en-US-AndrewMultilingualNeural",
    "en-US-AndrewMultilingualNeural": "en-US-AndrewMultilingualNeural",
    "Brian": "en-US-BrianMultilingualNeural",
    "en-US-BrianMultilingualNeural": "en-US-BrianMultilingualNeural",
    "William": "en-AU-WilliamMultilingualNeural",
    "en-AU-WilliamMultilingualNeural": "en-AU-WilliamMultilingualNeural",
    "Ava": "en-US-AvaMultilingualNeural",
    "en-US-AvaMultilingualNeural": "en-US-AvaMultilingualNeural",
    "Emma": "en-US-EmmaMultilingualNeural",
    "en-US-EmmaMultilingualNeural": "en-US-EmmaMultilingualNeural",
    "Vivienne": "fr-FR-VivienneMultilingualNeural",
    "fr-FR-VivienneMultilingualNeural": "fr-FR-VivienneMultilingualNeural",
    "Jenny": "en-US-JennyNeural",
    "Guy": "en-US-GuyNeural",
    "en-US-JennyNeural": "en-US-JennyNeural",
    "en-US-GuyNeural": "en-US-GuyNeural",
}

TONE_STYLE_PROMPTS = {
    "fast_crisp": {
        "gemini": "พูดด้วยน้ำเสียงกระฉับกระเฉง พูดเร็ว คล่องแคล่ว ฉะฉาน มีพลัง ชัดถ้อยชัดคำ สไตล์ครีเอเตอร์คลิปสั้น TikTok/Reels ห้ามยานคาง ห้ามพูดช้าเด็ดขาด",
        "edge_rate": "+25%",
        "label": "พูดเร็ว ฉะฉาน กระฉับกระเฉง"
    },
    "fun_story": {
        "gemini": "พูดด้วยน้ำเสียงเล่าเรื่องสนุกสนาน มีชีวิตชีวา สดใส ชวนติดตาม เพลิดเพลิน จังหวะกระฉับกระเฉง น่าตื่นเต้นตลอดทั้งเรื่อง",
        "edge_rate": "+20%",
        "label": "เล่าเรื่องสนุกๆ ชวนติดตาม เพลินๆ"
    },
    "informative": {
        "gemini": "พูดด้วยน้ำเสียงเล่าเรื่องแบบมีสาระ น่าเชื่อถือ ชัดเจน ได้ข้อคิดและความรู้ ฟังง่าย เพลินแต่ได้ประโยชน์",
        "edge_rate": "+12%",
        "label": "เล่าเรื่องแบบมีสาระ ได้ข้อคิด ให้ความรู้"
    },
    "deep_dive": {
        "gemini": "พูดด้วยน้ำเสียงเจาะลึก ฉะฉาน หนักแน่น มั่นใจ วิเคราะห์ประเด็นเข้มข้น ชัดถ้อยชัดคำ ข้อมูลแน่น",
        "edge_rate": "+15%",
        "label": "เจาะลึก วิเคราะห์เข้มข้น ฉะฉาน"
    },
    "movie_recap": {
        "gemini": "พูดด้วยน้ำเสียงสปอยล์หนัง เล่าเรื่องเร็ว ชวนลุ้น ตื่นเต้น น่าติดตาม ขยี้ปมเรื่องราวให้คนฟังอยากดูต่อ",
        "edge_rate": "+20%",
        "label": "สปอยหนัง เล่าเร็ว ชวนลุ้น"
    },
    "comedy": {
        "gemini": "พูดด้วยน้ำเสียงตลก เฮฮา กวนๆ สนุกสนาน มีชีวิตชีวา สดใส ชวนหัวเราะ",
        "edge_rate": "+20%",
        "label": "ตลก เฮฮา กวนๆ มีม"
    },
    "horror": {
        "gemini": "พูดด้วยน้ำเสียงลึกลับ ตื่นเต้น น่ากลัว ระทึกขวัญ บรรยากาศเรื่องลี้ลับ",
        "edge_rate": "+0%",
        "label": "เรื่องสยองขวัญ / เรื่องผี"
    },
    "storyteller": {
        "gemini": "พูดด้วยน้ำเสียงเล่าเรื่องที่มีเสน่ห์ น่าตื่นเต้น น่าติดตาม สนุกสนาน",
        "edge_rate": "+15%",
        "label": "เล่าเรื่อง เพลิน น่าติดตาม"
    },
    "calm_expert": {
        "gemini": "พูดด้วยน้ำเสียงผู้เชี่ยวชาญ สุขุม ชัดเจน น่าเชื่อถือ ให้ความรู้",
        "edge_rate": "+10%",
        "label": "ผู้เชี่ยวชาญ สุขุม ให้ความรู้"
    },
    "articulate": {
        "gemini": "พูดด้วยน้ำเสียงผู้เชี่ยวชาญ สุขุม ชัดเจน ฉะฉาน น่าเชื่อถือ ให้ความรู้",
        "edge_rate": "+15%",
        "label": "ผู้เชี่ยวชาญ ฉะฉาน น่าเชื่อถือ"
    },
    "calm": {
        "gemini": "พูดด้วยน้ำเสียงสุขุม นุ่มลึก มีสาระ สารคดี",
        "edge_rate": "+5%",
        "label": "สุขุม นุ่มลึก สารคดี"
    },
    "friendly": {
        "gemini": "พูดด้วยน้ำเสียงสดใส เป็นกันเอง สนุกสนาน",
        "edge_rate": "+15%",
        "label": "สดใส เป็นกันเอง สนุกสนาน"
    }
}

VOICE_EMOTION_PROMPTS = {
    "natural": ("Speak naturally and clearly, with balanced emotion.", "+0Hz"),
    "warm": ("Speak warmly and kindly, as if talking to a close friend.", "-2Hz"),
    "energetic": ("Speak with bright, energetic enthusiasm while staying clear.", "+3Hz"),
    "serious": ("Speak steadily and seriously, with calm confidence.", "-2Hz"),
    "playful": ("Speak playfully and cheerfully, with lively expression.", "+2Hz"),
}

_PROXY_ALLOWED_HOSTS = (
    "pixabay.com", "cdn.pixabay.com",
    "images.pexels.com", "videos.pexels.com", "player.vimeo.com", "vimeocdn.com", "vimeo.com", "vod-progressive.akamaized.net", "akamaized.net",
    "upload.wikimedia.org", "thumb.wikimedia.org", "commons.wikimedia.org", "wikimedia.org",
)

def read_settings():
    values = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding='utf-8').splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                k, v = line.split('=', 1)
                values[k.strip()] = v.strip().strip('"').strip("'")
    return {k: values.get(k, '') for k in SETTINGS_KEYS}

# Plain (non-secret) settings: shown back to the UI as values, not as "is set" flags.
# AI_API_TASKS = tasks the Gemini API keeps doing (subtitle, script, draw; '' = all, 'none' = only voice/image).
# EXTENSION_ENABLED = '1' sends the other tasks to the Make VSO Chrome extension (Gemini web).
PLAIN_SETTINGS = ('AI_API_TASKS', 'EXTENSION_ENABLED', 'GEMINI_WEB_MODEL', 'OPENROUTER_MODEL', 'AI_PROVIDER')
# GEMINI_WEB_MODEL = model for Gemini web jobs: '' (account default), 'pro', or a 16-hex model id
SETTINGS_KEYS = ('GEMINI_API_KEY','OPENROUTER_API_KEY','PEXELS_API_KEY','PIXABAY_API_KEY','YOUTUBE_API_KEY','FB_PAGE_ID','FB_PAGE_ACCESS_TOKEN') + PLAIN_SETTINGS

def ai_generate_json(prompt, schema=None, temperature=0.8, timeout=90, task='script', keys=None):
    """Generate JSON from Gemini or OpenRouter free models according to AI_PROVIDER setting with automatic fallback."""
    cfg = keys or read_settings()
    gkey = (cfg.get('GEMINI_API_KEY') or '').strip()
    orkey = (cfg.get('OPENROUTER_API_KEY') or '').strip()
    ormodel = (cfg.get('OPENROUTER_MODEL') or 'openrouter/free').strip()
    provider = (cfg.get('AI_PROVIDER') or 'auto').strip()

    parsed = ext_json(task, prompt, schema, gkey or orkey)
    if parsed is not None:
        return parsed

    def call_gemini():
        if not gkey:
            raise RuntimeError('ยังไม่ได้ตั้งค่า Google Gemini API key')
        gen_cfg = {'responseMimeType': 'application/json', 'temperature': temperature}
        if schema:
            gen_cfg['responseSchema'] = schema
        last_err = None
        for model in ('gemini-3.8-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite'):
            try:
                out = remote_json(
                    f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gkey}',
                    payload={'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': gen_cfg}
                )
                text = out.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', '')
                if not text:
                    raise ValueError('Google AI returned no text.')
                return json.loads(text)
            except Exception as ex:
                last_err = ex
                print(f'[Make VSO] Gemini ({task}/{model}) notice: {ex}')
        raise last_err

    def call_openrouter():
        return openrouter_api.openrouter_chat(orkey, ormodel, prompt, schema=schema, temperature=temperature, timeout=timeout)

    if provider == 'openrouter_only':
        return call_openrouter()
    if provider == 'gemini_only':
        return call_gemini()
    if provider == 'openrouter_first' or (not gkey and orkey):
        try:
            return call_openrouter()
        except Exception as ex:
            if gkey:
                print(f'[Make VSO] OpenRouter notice ({task}): {ex} — falling back to Gemini')
                return call_gemini()
            raise

    # Default 'auto' / 'gemini_then_openrouter': try Gemini first, fallback to OpenRouter free models
    try:
        return call_gemini()
    except Exception as ex:
        if orkey:
            print(f'[Make VSO] Gemini notice ({task}): {ex} — falling back to OpenRouter ({ormodel})')
            return call_openrouter()
        raise

def ext_json(task, prompt, schema, key):
    """Run a JSON text job through the Chrome extension when Settings route `task` there.
    Returns None when the caller should use the API (not routed, or the extension failed and an API key exists)."""
    if not gemini_bridge.wants(task):
        return None
    try:
        return gemini_bridge.call(task, prompt, schema)
    except Exception as ex:
        if not key:
            raise
        print(f'[Make VSO] Gemini web notice ({task}): {ex} — using the API instead')
        return None

def save_settings(data):
    allowed = SETTINGS_KEYS
    existing = read_settings()
    lines = ['# Local credentials for Make VSO. Keep this file private.']
    for key in allowed:
        value = str(data.get(key) if data.get(key) is not None else existing.get(key, '')).replace('\r','').replace('\n','')
        lines.append(f'{key}="{value}"')
    with LOCK:
        ENV_FILE.write_text('\n'.join(lines)+'\n', encoding='utf-8')


SCRIPTS_FILE = APP_DIR / 'scripts.json'

DEFAULT_SAMPLE_SCRIPTS = [
    {
        "id": "sample-fermi-paradox",
        "title": "ปริศนาดาวเงียบ",
        "short_headline": "ปริศนาดาวเงียบ",
        "topic": "ปริศนา \"ดาวเงียบ\" ในจักรวาลกว้าง: มนุษย์ต่างดาวหายไปไหน? ไข 5 ข้ออ้างสุดปัง ทำไมเรายังหา \"เพื่อนต่างดาว\" ไม่เจอ!",
        "body": "จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงดูเหมือนจะมีสูงมาก แต่ทำไมจนถึงทุกวันนี้ เราถึงยังไม่เคยได้รับการติดต่อใดๆ เลย? นี่คือสิ่งที่นักวิทยาศาสตร์เรียกว่า Fermi Paradox หรือ ปริศนาดาวเงียบ...",
        "content": "จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง โอกาสที่สิ่งมีชีวิตจะถือกำเนิดขึ้นนอกโลกจึงดูเหมือนจะมีสูงมาก แต่ทำไมจนถึงทุกวันนี้ เราถึงยังไม่เคยได้รับการติดต่อใดๆ เลย? นี่คือสิ่งที่นักวิทยาศาสตร์เรียกว่า Fermi Paradox หรือ ปริศนาดาวเงียบ...",
        "mood": "เล่าเรื่องให้ความรู้",
        "story": "วิเคราะห์วิทยาศาสตร์",
        "duration": 30,
        "type": "ร่าง",
        "scenes": [
            {"narration": "จักรวาลกว้างใหญ่ไพศาลราวกับมหาสมุทรอันไร้ที่สิ้นสุด เต็มไปด้วยดวงดาวนับพันล้านล้านดวง", "visual": "deep space galaxy universe stars"},
            {"narration": "แต่ทำไมจนถึงทุกวันนี้ เราถึงยังไม่เคยพบเจอร่องรอยของสิ่งมีชีวิตต่างดาวเลยแม้แต่น้อย?", "visual": "telescope observatory astronomy"},
            {"narration": "นักวิทยาศาสตร์ตั้งทฤษฎี Fermi Paradox ไขคำตอบว่าพวกเขากำลังซ่อนตัว หรือเรายังหาไม่ถูกวิธีกันแน่", "visual": "alien planet extraterrestrial cosmos"}
        ],
        "createdAt": "2026-11-07T10:00:00.000Z",
        "updatedAt": "2026-11-07T10:00:00.000Z"
    },
    {
        "id": "sample-moon-lost",
        "title": "โลกไร้เงาจันทร์",
        "short_headline": "โลกไร้เงาจันทร์",
        "topic": "โลกไร้เงาจันทร์: เมื่อเพื่อนซี้ \"โลก-ดวงจันทร์\" เลิกคบ ชีวิตเราจะป่วนแค่ไหน? เตรียมรับมือหายนะสุดกาว!",
        "body": "ลองจินตนาการดูสิครับ ถ้าวันดีคืนดี \"ดวงจันทร์\" เพื่อนซี้ตลอดกาลของโลก เกิดอันตรธานหายไปเฉยๆ ชีวิตบนโลกของเราจะเป็นอย่างไร? ไม่ใช่แค่กลางคืนจะมืดสนิท แต่น้ำขึ้นน้ำลงจะหยุดชะงัก แกนโลกจะแกว่งจนสภาพอากาศแปรปรวนสุดขั้ว!",
        "content": "ลองจินตนาการดูสิครับ ถ้าวันดีคืนดี \"ดวงจันทร์\" เพื่อนซี้ตลอดกาลของโลก เกิดอันตรธานหายไปเฉยๆ ชีวิตบนโลกของเราจะเป็นอย่างไร? ไม่ใช่แค่กลางคืนจะมืดสนิท แต่น้ำขึ้นน้ำลงจะหยุดชะงัก แกนโลกจะแกว่งจนสภาพอากาศแปรปรวนสุดขั้ว!",
        "mood": "สนุกสนาน ตื่นเต้น",
        "story": "สมมติเหตุการณ์ (What-if)",
        "duration": 30,
        "type": "ร่าง",
        "scenes": [
            {"narration": "ลองจินตนาการดูสิครับ ถ้าวันดีคืนดี ดวงจันทร์เพื่อนซี้ตลอดกาลของโลก เกิดอันตรธานหายไปเฉยๆ", "visual": "full moon night sky glowing"},
            {"narration": "ไม่ใช่แค่ท้องฟ้ายามค่ำคืนจะมืดมิด แต่น้ำขึ้นน้ำลงของมหาสมุทรจะลดฮวบลงอย่างรุนแรง", "visual": "ocean wave tides dark night"},
            {"narration": "แกนหมุนของโลกจะสูญเสียเสถียรภาพ ส่งผลให้สภาพอากาศทั่วโลกปั่นป่วนแบบคาดเดาไม่ได้", "visual": "storm extreme weather earth"}
        ],
        "createdAt": "2026-11-07T10:00:00.000Z",
        "updatedAt": "2026-11-07T10:00:00.000Z"
    },
    {
        "id": "sample-solar-aliens",
        "title": "เอเลี่ยนใกล้ตัวเรา",
        "short_headline": "เอเลี่ยนใกล้ตัวเรา",
        "topic": "เอเลี่ยนอาจจะอยู่ใกล้กว่าที่คิด! 4 ดาวเคราะห์ในระบบสุริยะที่เราอาจมองข้ามการมีอยู่ของสิ่งมีชีวิตต่างดาว",
        "body": "ท่ามกลางการค้นหาสิ่งมีชีวิตต่างดาวในกาแล็กซีอันไกลโพ้น เราอาจลืมสำรวจเพื่อนบ้านใกล้เคียงในระบบสุริยะของเราเอง เช่น ดวงจันทร์ยูโรปาของดาวพฤหัส หรือเอนเซลาดัสของดาวเสาร์ ที่ซ่อนมหาสมุทรน้ำอุ่นไว้ใต้ผิวน้ำแข็งหนา!",
        "content": "ท่ามกลางการค้นหาสิ่งมีชีวิตต่างดาวในกาแล็กซีอันไกลโพ้น เราอาจลืมสำรวจเพื่อนบ้านใกล้เคียงในระบบสุริยะของเราเอง เช่น ดวงจันทร์ยูโรปาของดาวพฤหัส หรือเอนเซลาดัสของดาวเสาร์ ที่ซ่อนมหาสมุทรน้ำอุ่นไว้ใต้ผิวน้ำแข็งหนา!",
        "mood": "น่าค้นหา ลึกลับ",
        "story": "สำรวจวิทยาศาสตร์",
        "duration": 30,
        "type": "ร่าง",
        "scenes": [
            {"narration": "เอเลี่ยนอาจจะอยู่ใกล้กว่าที่เราคิด ท่ามกลางเพื่อนบ้านในระบบสุริยะของเราเอง", "visual": "solar system planets orbit space"},
            {"narration": "ดวงจันทร์ยูโรปาของดาวพฤหัส ซ่อนมหาสมุทรน้ำเหลวขนาดใหญ่ไว้ใต้เปลือกน้ำแข็งหนา", "visual": "jupiter europa icy moon ocean"},
            {"narration": "และใต้พวยน้ำแข็งของดวงจันทร์เอนเซลาดัส อาจมีสภาพแวดล้อมที่เหมาะสมต่อสิ่งมีชีวิตจุลินทรีย์", "visual": "saturn enceladus geyser ice"}
        ],
        "createdAt": "2026-11-07T10:00:00.000Z",
        "updatedAt": "2026-11-07T10:00:00.000Z"
    }
]

def load_saved_scripts():
    if SCRIPTS_FILE.exists():
        try:
            with open(SCRIPTS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception as e:
            print('[Make VSO] Failed to read scripts.json:', e)
    save_saved_scripts(DEFAULT_SAMPLE_SCRIPTS)
    return DEFAULT_SAMPLE_SCRIPTS

def save_saved_scripts(data):
    try:
        with open(SCRIPTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print('[Make VSO] Failed to write scripts.json:', e)

def remote_json(url, headers=None, payload=None):
    raw = json.dumps(payload).encode() if payload is not None else None
    req = Request(url, data=raw, headers={'User-Agent':'MakeVSO/1.0 (local content studio)', 'Accept':'application/json', **(headers or {}), **({'Content-Type':'application/json'} if raw else {})})
    with urlopen(req, timeout=90) as response:
        return json.loads(response.read().decode())

def clean_spoken_subtitles(text: str) -> str:
    if not text:
        return ""
    cleaned = str(text)
    cleaned = re.sub(r"\{(?:#[0-9a-fA-F]{3,8}|[a-zA-Z]+):([^}]+)\}", r"\1", cleaned)
    for _ in range(5):
        prev = cleaned
        cleaned = re.sub(r"(?i)^read the following.*?:\s*", "", cleaned)
        cleaned = re.sub(r"(?i)^จงอ่านออกเสียงข้อความต่อไปนี้.*?:\s*", "", cleaned)
        cleaned = re.sub(r"(?i)^อ่านออกเสียง.*?:\s*", "", cleaned)
        cleaned = re.sub(r"(?i)^นี่คือบทพูด.*?:\s*", "", cleaned)
        cleaned = re.sub(r"(?i)^target duration.*?:", "", cleaned)
        cleaned = re.sub(r"(?i)^(?:scene|ฉาก(?:ที่)?)\s*\d+\s*[:\-.]\s*", "", cleaned)
        cleaned = re.sub(r"(?i)^(?:subtitle|caption|บทพูด|บทพากย์)\s*[:\-.]\s*", "", cleaned)
        if prev == cleaned:
            break
    cleaned = re.sub(r"[\(\[\{][^\)\]\}]*[\)\]\}]", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned

THAI_TYPO_MAP = {
    r'\bดวงจัน\b': 'ดวงจันทร์',
    r'ดวงจัน\b': 'ดวงจันทร์',
    r'เพื่อนซี๊': 'เพื่อนซี้',
    r'อันตธาน': 'อันตรธาน',
    r'น้ำขึน': 'น้ำขึ้น',
    r'สังเกตุ': 'สังเกต',
    r'อนุญาติ': 'อนุญาต',
    r'โอกาศ': 'โอกาส',
    r'กระเพรา': 'กะเพรา',
    r'ปรกติ': 'ปกติ',
    r'มุขตลก': 'มุกตลก',
    r'คลิ๊ป': 'คลิป',
    r'โพสท์': 'โพสต์',
    r'เวป': 'เว็บ',
    r'อัพเดท': 'อัปเดต',
    r'อัพเดต': 'อัปเดต'
}

def clean_thai_typos(text: str) -> str:
    for pattern, repl in THAI_TYPO_MAP.items():
        text = re.sub(pattern, repl, text)
    return text

def split_verbatim_two_lines(p: str):
    p = p.replace("\r", "").strip()
    if not p:
        return "", ""
    if "\n" in p:
        lines = [l.strip() for l in p.split("\n") if l.strip()]
        if len(lines) >= 2:
            return lines[0].replace("\n", " ").strip(), " ".join(lines[1:]).replace("\n", " ").strip()
    split_keywords = [
        'เต็มไปด้วย', 'ราวกับ', 'ดั่ง', 'เหมือน', 'ตลอดกาล', 'จนถึง', 'ของเรา', 'ของพวกเรา',
        'เพื่อความ', 'เพื่อ', 'และ', 'หรือ', 'แต่', 'ถ้า', 'เมื่อ', 'เพราะ', 'ที่', 'จะ',
        'โดย', 'เกิด', 'เป็น', 'มี', 'ไม่', 'ได้', 'ให้', 'ใน', 'กับ', 'จาก', 'ซึ่ง', 'จน', 'ว่า',
        'สู่', 'แห่ง', 'ต่อ', 'ยัง', 'ตาม', 'รอบ', 'ผ่าน', 'ข้าม', 'ของ', 'ด้วย', 'บน', 'ใต้', ' '
    ]
    mid = len(p) // 2
    best_idx = -1
    best_dist = 999
    for c in split_keywords:
        idx = p.find(c, max(3, mid - 18))
        if idx != -1:
            d_before = abs(idx - mid)
            d_after = abs((idx + len(c)) - mid)
            if d_before < best_dist and idx >= 4:
                best_dist = d_before
                best_idx = idx
            if d_after < best_dist and (idx + len(c)) <= len(p) - 4:
                best_dist = d_after
                best_idx = idx + len(c)
    if best_idx != -1:
        return p[:best_idx].strip(), p[best_idx:].strip()
    words = p.split(' ')
    if len(words) >= 2:
        wmid = len(words) // 2
        return " ".join(words[:wmid]).strip(), " ".join(words[wmid:]).strip()
    combining = set('\u0e31\u0e34\u0e35\u0e36\u0e37\u0e38\u0e39\u0e3a\u0e47\u0e48\u0e49\u0e4a\u0e4b\u0e4c\u0e4d\u0e4e')
    safe_mid = mid
    while safe_mid < len(p) and p[safe_mid] in combining:
        safe_mid += 1
    return p[:safe_mid].strip(), p[safe_mid:].strip()

def smart_split_two_line_scenes(text: str, target_sec: int = 20):
    cleaned = clean_thai_typos(text)
    target_scenes = max(3, min(36, int(round(target_sec / 5.5))))
    parts = [p.strip() for p in re.split(r'[\r\n\?\!\u2022]+|(?<=\s)[\u2022\-]\s+', cleaned) if len(p.strip()) > 3]
    if not parts:
        parts = [cleaned]

    if len(parts) < target_scenes:
        expanded_parts = []
        for p in parts:
            subs = [s.strip() for s in re.split(r'[,;]+|(?<=[^\s])\s{2,}', p) if len(s.strip()) > 6]
            if len(subs) > 1:
                expanded_parts.extend(subs)
            else:
                expanded_parts.append(p)
        parts = expanded_parts

    scenes = []
    for p in parts[:target_scenes]:
        top, bottom = split_verbatim_two_lines(p)
        scenes.append({
            'line_top': top or p,
            'line_bottom': bottom or p,
            'full_narration': p
        })
    return scenes

def old_smart_split_unused(text: str):
    cleaned = clean_thai_typos(text)
    parts = [cleaned]
    conjunctions = [' แต่']
    for p in parts[:6]:
        top, bottom = "", ""
        if "\n" in p:
            subparts = p.split("\n", 1)
            top, bottom = subparts[0].strip(), subparts[1].strip()
        else:
            mid = len(p) // 2
            best_idx = -1
            best_dist = 999
            for c in conjunctions:
                idx = p.find(c, max(4, mid - 15))
                if idx != -1 and abs(idx - mid) < best_dist:
                    best_dist = abs(idx - mid)
                    best_idx = idx
            if best_idx != -1:
                top = p[:best_idx].strip()
                bottom = p[best_idx:].strip()
            else:
                words = p.split(' ')
                if len(words) >= 2:
                    wmid = len(words) // 2
                    top = " ".join(words[:wmid]).strip()
                    bottom = " ".join(words[wmid:]).strip()
                else:
                    top = p[:mid].strip()
                    bottom = p[mid:].strip()
        scenes.append({
            'line_top': top or p,
            'line_bottom': bottom or p,
            'full_narration': p
        })
    return scenes

def extract_short_headline(text: str = "", title: str = "", topic: str = "") -> str:
    """Extract or format a punchy 2-5 word Header (Hook Headline) for TikTok / Reels."""
    candidate = (title or topic or "").strip()
    if not candidate:
        candidate = (text or "").strip()
    if not candidate:
        return "สรุปประเด็นสำคัญ"

    q_match = re.search(r'["\']([^"\']{2,20})["\']', candidate)
    if q_match:
        return q_match.group(1).strip()

    delims = re.split(r'[:\?\!\—\–\|]', candidate)
    if delims and len(delims[0].strip()) >= 3 and len(delims[0].strip()) <= 24:
        first = delims[0].strip()
        cleaned_first = re.sub(r'^(เรื่องเล่า|เรื่อง|สปอยหนังเรื่อง|สปอยหนัง|สปอย|วิเคราะห์|สรุป|เจาะลึก|ทำความเข้าใจ|ความลับของ)\s*', '', first).strip()
        return cleaned_first if len(cleaned_first) >= 3 else first

    cleaned = re.sub(r'^(เริ่มต้นการเดินทางสู่|เริ่มต้นการเดินทาง|เริ่มต้น|เรื่องราวของ|เจาะลึก|ทำความเข้าใจ|สปอยหนังเรื่อง|ความลับของ|ยินดีต้อนรับสู่)\s*', '', candidate).strip()
    if cleaned and len(cleaned) <= 20:
        return cleaned

    words = [w.strip() for w in re.split(r'[\s,\.!\?]+', cleaned if cleaned else candidate) if w.strip()]
    if len(words) > 1:
        acc = ""
        for w in words:
            if len(acc) + len(w) > 18:
                break
            acc += (" " if acc else "") + w
        if acc:
            return acc

    target_str = cleaned if (cleaned and len(cleaned) >= 4) else candidate
    if len(target_str) <= 18:
        return target_str

    safe_end = 16
    vowels_tones = '\u0E30\u0E31\u0E32\u0E33\u0E34\u0E35\u0E36\u0E37\u0E38\u0E39\u0E47\u0E48\u0E49\u0E4A\u0E4B\u0E4C\u0E4D\u0E4E'
    while safe_end > 8 and target_str[safe_end-1] in vowels_tones:
        safe_end -= 1
    return target_str[:safe_end]

EDGE_TTS_TIMEOUT = 45  # seconds per Edge request; a stalled websocket must not freeze a whole batch


def _edge_reset_clock():
    """edge_tts keeps a process-wide clock correction that grows with every 403 it gets. After Microsoft
    rejects a voice a few times the correction is wrong and *every* later request fails until the server
    restarts. Start each request from zero; edge_tts still re-syncs on its own if the PC clock is really off."""
    try:
        from edge_tts.drm import DRM
        DRM.clock_skew_seconds = 0.0
    except Exception:
        pass


def synthesize_edge_tts(text: str, voice_name: str = "th-TH-NiwatNeural", rate: str = "+15%", pitch: str = "+0Hz", strict_voice: bool = False):
    import asyncio, edge_tts
    
    # 1. Language validation: if text contains Thai and voice is English, fallback to Thai voice
    has_thai = any('\u0e00' <= ch <= '\u0e7f' for ch in text)
    target_voice = voice_name
    if has_thai and target_voice.startswith('en-US-') and 'Multilingual' not in target_voice:
        target_voice = 'th-TH-PremwadeeNeural' if 'Jenny' in target_voice else 'th-TH-NiwatNeural'

    # 2. Cascading retry attempts to guarantee 100% audio generation
    attempts = [
        {'voice': target_voice, 'rate': rate, 'pitch': pitch},
        {'voice': target_voice, 'rate': '+0%', 'pitch': '+0Hz'},
        {'voice': target_voice, 'rate': None, 'pitch': None},
        {'voice': 'th-TH-NiwatNeural', 'rate': '+0%', 'pitch': '+0Hz'},
        {'voice': 'th-TH-NiwatNeural', 'rate': None, 'pitch': None}
    ]
    if strict_voice:  # never swap to another voice (a story must not change narrator half way)
        attempts = [a for a in attempts if a['voice'] == target_voice]

    async def _fetch(v, r, p):
        kwargs = {}
        if r: kwargs['rate'] = r
        if p: kwargs['pitch'] = p
        comm = edge_tts.Communicate(text, v, **kwargs)
        buf = bytearray()
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                buf.extend(chunk["data"])
        return bytes(buf)

    loop = asyncio.new_event_loop()
    try:
        for att in attempts:
            try:
                _edge_reset_clock()
                data = loop.run_until_complete(asyncio.wait_for(_fetch(att['voice'], att['rate'], att['pitch']), EDGE_TTS_TIMEOUT))
                if data and len(data) > 0:
                    return data, att['voice']
            except Exception:
                continue
    finally:
        loop.close()
    return None, None

def synthesize_edge_tts_words(text: str, voice_name: str, rate: str = "+15%", pitch: str = "+0Hz"):
    """Edge neural TTS that also returns word timings [{t, d, text}] in seconds (used for exact subtitles)."""
    import asyncio, edge_tts

    async def _run():
        comm = edge_tts.Communicate(text, voice_name, rate=rate, pitch=pitch, boundary='WordBoundary')
        buf, words = bytearray(), []
        async for ch in comm.stream():
            if ch['type'] == 'audio':
                buf.extend(ch['data'])
            elif ch['type'] == 'WordBoundary':
                words.append({'t': round(ch['offset'] / 1e7, 3), 'd': round(ch['duration'] / 1e7, 3), 'text': ch.get('text', '')})
        return bytes(buf), words

    loop = asyncio.new_event_loop()
    try:
        _edge_reset_clock()
        return loop.run_until_complete(asyncio.wait_for(_run(), EDGE_TTS_TIMEOUT))
    finally:
        loop.close()


def synthesize_google_gtts(text: str, lang: str = "th"):
    import io
    from gtts import gTTS
    clean = text.strip()
    if not clean:
        raise ValueError('Empty text for gTTS')
    tts = gTTS(text=clean, lang=lang, slow=False)
    fp = io.BytesIO()
    tts.write_to_fp(fp)
    return fp.getvalue(), 'Google Thai Voice'

def split_text_for_gemini_tts(text: str, max_chars: int = 350) -> list:
    text = text.strip()
    if len(text) <= max_chars:
        return [text]
    raw_sentences = re.split(r'([\.\!\?\n]+)', text)
    sentences = []
    for i in range(0, len(raw_sentences), 2):
        s = raw_sentences[i].strip()
        punct = raw_sentences[i+1] if i+1 < len(raw_sentences) else ''
        if s:
            sentences.append((s + punct).strip())

    chunks = []
    curr = ""
    for s in sentences:
        if len(curr) + len(s) + 1 <= max_chars:
            curr = (curr + " " + s).strip()
        else:
            if curr: chunks.append(curr)
            if len(s) > max_chars:
                words = s.split(' ')
                sub = ""
                for w in words:
                    if len(sub) + len(w) + 1 <= max_chars:
                        sub = (sub + " " + w).strip()
                    else:
                        if sub: chunks.append(sub)
                        sub = w
                if sub: chunks.append(sub)
                curr = ""
            else:
                curr = s
    if curr: chunks.append(curr)
    return chunks

def synthesize_gemini_live_audio(text: str, voice_name: str = 'Puck', api_key: str = None):
    """
    Synthesize high-quality Thai speech using Google Gemini Live Audio API (matching TestVoice standard).
    Model: gemini-3.1-flash-live-preview via google.genai Live API
    """
    import asyncio, io, wave
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        raise RuntimeError("google-genai SDK not installed")

    selected_voice = voice_name if voice_name in GEMINI_VOICES else 'Puck'
    candidate_keys = [k for k in [api_key, "AIzaSyDrMlxwnTcjZ6Fdv6YN9jBkYpibfh2ATGM"] if k]

    for c_key in candidate_keys:
        try:
            client = genai.Client(api_key=c_key)
            model = "gemini-3.1-flash-live-preview"
            config = types.LiveConnectConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=selected_voice)
                    ),
                    language_code="th-TH",
                ),
                system_instruction=types.Content(
                    role="user", parts=[types.Part(text="คุณคือผู้พากย์เสียงมืออาชีพ หน้าที่ของคุณคืออ่านออกเสียงข้อความภาษาไทยที่ได้รับอย่างชัดเจน ถูกต้อง และเป็นธรรมชาติ ห้ามตอบโต้หรือพูดสิ่งอื่นนอกเหนือจากข้อความที่ให้อ่าน")]
                )
            )

            async def _run():
                pcm_data = bytearray()
                async with client.aio.live.connect(model=model, config=config) as session:
                    prompt = f"อ่านออกเสียงคำพากย์ต่อไปนี้:\n{text.strip()}"
                    await session.send_realtime_input(text=prompt)
                    async for response in session.receive():
                        sc = response.server_content
                        if sc and sc.model_turn:
                            for part in sc.model_turn.parts:
                                if part.inline_data and part.inline_data.data:
                                    pcm_data.extend(part.inline_data.data)
                        if sc and sc.turn_complete:
                            break
                return bytes(pcm_data)

            pcm_bytes = asyncio.run(_run())
            if pcm_bytes and len(pcm_bytes) > 100:
                wav_io = io.BytesIO()
                with wave.open(wav_io, 'wb') as wav_file:
                    wav_file.setnchannels(1)
                    wav_file.setsampwidth(2)
                    wav_file.setframerate(24000)
                    wav_file.writeframes(pcm_bytes)
                print(f"[Make VSO] Gemini Live Audio (TestVoice Standard) synthesized {len(pcm_bytes)} bytes successfully via gemini-3.1-flash-live-preview ({selected_voice})")
                return wav_io.getvalue(), selected_voice, "gemini-3.1-flash-live-preview"
        except Exception as ex:
            print(f"[Make VSO] Gemini Live Audio attempt notice: {ex}")
            continue

    raise RuntimeError("Gemini Live Audio failed on all candidate keys")

def synthesize_gemini_tts(text: str, voice_name: str = 'Puck', api_key: str = None, strict_voice: bool = False):
    """
    Synthesize high-quality Thai speech using Google Gemini Live Audio API (TestVoice standard) with REST multi-model fallback.
    """
    import base64, struct, io, wave, re
    from urllib.request import Request, urlopen
    from urllib.error import HTTPError

    clean_text = text.strip()
    if not clean_text:
        raise ValueError('Empty text for TTS')

    selected_voice = voice_name if voice_name in GEMINI_VOICES else 'Puck'

    # 1. Primary: Use Gemini Live Audio API (TestVoice standard: gemini-3.1-flash-live-preview)
    try:
        wav_bytes, actual_v, model_v = synthesize_gemini_live_audio(clean_text, voice_name=selected_voice, api_key=api_key)
        if wav_bytes and len(wav_bytes) > 100:
            return wav_bytes, actual_v, model_v
    except Exception as live_err:
        print(f"[Make VSO] Gemini Live Audio notice: {live_err}, attempting REST models fallback...")

    # 2. Secondary fallback: REST candidate models
    candidate_keys = [k for k in [api_key, "AIzaSyDrMlxwnTcjZ6Fdv6YN9jBkYpibfh2ATGM"] if k]
    tts_models = [
        "gemini-3.8-flash-lite-tts",
        "gemini-3.1-flash-tts-preview"
    ]

    # Split text into chunks <= 450 chars
    parts = re.split(r'([\.\!\?\n]+)', clean_text)
    chunks = []
    cur = ""
    for i in range(0, len(parts), 2):
        s = parts[i].strip()
        p = parts[i+1] if i+1 < len(parts) else " "
        piece = s + p
        if len(cur) + len(piece) > 450 and cur:
            chunks.append(cur.strip())
            cur = piece
        else:
            cur += (" " if cur else "") + piece
    if cur.strip():
        chunks.append(cur.strip())

    print(f"[Make VSO] Synthesizing {len(chunks)} chunk(s) with Google AI Voice '{selected_voice}' (AIPostFB REST Standard)...")
    all_pcm = []
    sample_rate = 24000
    used_model = tts_models[0]

    for chunk in chunks:
        chunk_success = False
        for c_key in candidate_keys:
            for model_name in tts_models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={c_key}"
                payload = {
                    "contents": [{"parts": [{"text": chunk}]}],
                    "generationConfig": {
                        "responseModalities": ["AUDIO"],
                        "speechConfig": {
                            "voiceConfig": {
                                "prebuiltVoiceConfig": {
                                    "voiceName": selected_voice
                                }
                            },
                            "languageCode": "th-TH"
                        }
                    }
                }
                req_data = json.dumps(payload).encode('utf-8')
                req = Request(url, data=req_data, headers={"Content-Type": "application/json"}, method="POST")
                try:
                    with urlopen(req, timeout=12) as resp:
                        if resp.status == 200:
                            data = json.loads(resp.read().decode('utf-8'))
                            parts_out = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                            for pt in parts_out:
                                inline = pt.get("inlineData")
                                if inline and inline.get("data"):
                                    raw_audio = base64.b64decode(inline["data"])
                                    pcm_bytes = raw_audio

                                    if len(raw_audio) > 44 and raw_audio[:4] == b"RIFF" and raw_audio[8:12] == b"WAVE":
                                        pos = 12
                                        while pos + 8 <= len(raw_audio):
                                            chunk_id = raw_audio[pos:pos + 4]
                                            chunk_size = struct.unpack("<I", raw_audio[pos + 4:pos + 8])[0]
                                            chunk_data_start = pos + 8
                                            if chunk_id == b"fmt " and chunk_size >= 16:
                                                sample_rate = struct.unpack("<I", raw_audio[chunk_data_start + 4:chunk_data_start + 8])[0]
                                            elif chunk_id == b"data":
                                                pcm_bytes = raw_audio[chunk_data_start:min(len(raw_audio), chunk_data_start + chunk_size)]
                                                break
                                            pos = chunk_data_start + chunk_size + (chunk_size % 2)
                                    else:
                                        mime = inline.get("mimeType", "audio/L16;rate=24000")
                                        rm = re.search(r"rate=(\d+)", mime)
                                        if rm:
                                            sample_rate = int(rm.group(1))

                                    all_pcm.append(pcm_bytes)
                                    used_model = model_name
                                    chunk_success = True
                                    break
                    if chunk_success:
                        break
                except Exception as ex:
                    next_model_idx = tts_models.index(model_name) + 1
                    if next_model_idx < len(tts_models):
                        print(f"[Make VSO] TTS model '{model_name}' unavailable ({ex}), switching to '{tts_models[next_model_idx]}'...")
                    else:
                        print(f"[Make VSO] TTS model '{model_name}' unavailable ({ex})")
                    continue
            if chunk_success:
                break
        if not chunk_success:
            print(f"[Make VSO] Both TTS models (gemini-3.8-flash-lite-tts & gemini-3.1-flash-tts-preview) unavailable for voice '{selected_voice}'")
            break

    if all_pcm and len(all_pcm) == len(chunks):
        full_pcm = b"".join(all_pcm)
        wav_io = io.BytesIO()
        with wave.open(wav_io, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(full_pcm)
        return wav_io.getvalue(), selected_voice, used_model

    if strict_voice:
        raise Exception(f"BOTH_MODELS_UNAVAILABLE:{selected_voice}:gemini-3.8-flash-lite-tts and gemini-3.1-flash-tts-preview not responding or quota exhausted")

    # If Google AI models completely fail, fallback to Microsoft Edge Neural (natural voice) instead of robotic gTTS
    print(f"[Make VSO] Google AI REST models failed, falling back to Microsoft Edge Neural...")
    fallback_voice = "th-TH-PremwadeeNeural" if selected_voice in ("Aoede", "Kore") else "th-TH-NiwatNeural"
    edge_bytes, actual_v = synthesize_edge_tts(clean_text, voice_name=fallback_voice)
    if edge_bytes:
        return edge_bytes, actual_v, "edge-neural-fallback"

    mp3_bytes, actual_voice = synthesize_google_gtts(clean_text)
    return mp3_bytes, actual_voice, "google-tts-fallback"

def get_audio_duration_seconds(audio_bytes: bytes, mime_type: str = 'audio/wav') -> float:
    if not audio_bytes:
        return 0.0
    try:
        import io, wave
        if 'wav' in mime_type:
            with wave.open(io.BytesIO(audio_bytes), 'rb') as w:
                frames = w.getnframes()
                rate = w.getframerate()
                if rate > 0:
                    return round(frames / float(rate), 2)
    except Exception:
        pass
    try:
        import subprocess, tempfile, os, re
        ext = '.mp3' if 'mpeg' in mime_type else '.wav'
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tf:
            tf.write(audio_bytes)
            tf_path = tf.name
        try:
            res = subprocess.run([get_ffmpeg_binary(), '-i', tf_path], capture_output=True, text=True, timeout=2)
            m = re.search(r'Duration:\s*(\d+):(\d+):(\d+\.\d+)', res.stderr)
            if m:
                hrs, mins, secs = float(m.group(1)), float(m.group(2)), float(m.group(3))
                return round(hrs * 3600 + mins * 60 + secs, 2)
        finally:
            try: os.unlink(tf_path)
            except: pass
    except Exception:
        pass
    return 0.0

def split_compound_hashtag(tag: str) -> list:
    """Split camelCase, PascalCase, hyphenated or compound hashtag into atomic single words."""
    if not tag:
        return []
    clean = str(tag).strip().lstrip('#')
    if not clean:
        return []
    if re.search(r'[\u0E00-\u0E7F]', clean):
        parts = [p.strip() for p in re.split(r'[\s_\-]+', clean) if p.strip()]
        return parts if parts else [clean]
    sub_parts = [p.strip() for p in re.split(r'[\s_\-]+', clean) if p.strip()]
    words = []
    for part in sub_parts:
        tokens = re.findall(r'[A-Z]+(?=[A-Z][a-z]|\d|\b)|[A-Z]?[a-z]+|\d+', part)
        if not tokens:
            tokens = [part]
        i = 0
        while i < len(tokens):
            if tokens[i].lower() == 'sci' and i + 1 < len(tokens) and tokens[i+1].lower() == 'fi':
                words.append('SciFi')
                i += 2
            else:
                words.append(tokens[i])
                i += 1
    return words if words else [clean]

def format_single_hashtag(word: str) -> str:
    clean = re.sub(r'[^A-Za-z0-9_]', '', str(word)).strip()
    if not clean:
        return ''
    if clean.lower() == 'scifi':
        return '#SciFi'
    if clean.isupper() and len(clean) <= 4:
        return '#' + clean
    return '#' + clean[0].upper() + clean[1:]

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB), **kwargs)

    def log_message(self, fmt, *args):
        print('[Make VSO] ' + fmt % args)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Range')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        n = int(self.headers.get('Content-Length', '0'))
        return json.loads(self.rfile.read(n) or b'{}')

    def end_headers(self):
        buffer_str = b"".join(getattr(self, '_headers_buffer', []))
        if b'Cache-Control:' not in buffer_str:
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Expires', '0')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Range')
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        route = parsed.path

        if route == '/api/video/voice-progress':
            task_id = parse_qs(parsed.query).get('task_id', [''])[0][:80]
            with VOICE_TASK_PROGRESS_LOCK:
                progress = VOICE_TASK_PROGRESS.get(task_id)
            return self.send_json(progress or {"state": "running", "message": "กำลังเริ่มงาน..."})

        if route == '/api/scripts':
            return self.send_json(load_saved_scripts())

        if route == '/api/settings':
            data = read_settings()
            return self.send_json({k: (v if k in PLAIN_SETTINGS else bool(v)) for k, v in data.items()})

        if route == '/api/openrouter/free-models':
            force = parse_qs(parsed.query).get('refresh', ['0'])[0] == '1'
            models = openrouter_api.fetch_free_models(force=force)
            return self.send_json({'models': models, 'count': len(models)})

        if route == '/api/ext/status':
            return self.send_json(gemini_bridge.status())

        if route == '/api/ext/debug':
            return self.send_json(gemini_bridge.debug_log())

        if route == '/api/ext/poll':
            if self.headers.get(gemini_bridge.EXT_HEADER) != '1':
                return self.send_json({'error': 'extension only'}, 403)
            try:
                wait = int(parse_qs(parsed.query).get('wait', ['20'])[0])
            except ValueError:
                wait = 20
            return self.send_json(gemini_bridge.poll(wait))

        if route == '/api/config':
            keys = read_settings()
            return self.send_json({
                "gemini_api_key": keys.get("GEMINI_API_KEY", ""),
                "pexels_api_key": keys.get("PEXELS_API_KEY", ""),
                "pixabay_api_key": keys.get("PIXABAY_API_KEY", ""),
                "youtube_api_key": keys.get("YOUTUBE_API_KEY", ""),
                "fb_page_id": keys.get("FB_PAGE_ID", ""),
                "fb_page_access_token": keys.get("FB_PAGE_ACCESS_TOKEN", "")
            })

        if route == '/api/anim/library':
            obj, status = anim_library.library(ANIM_LIBRARY)
            return self.send_json(obj, status)
        if route == '/api/anim/status':
            obj, status = anim_studio.status(read_settings().get('GEMINI_API_KEY', ''))
            return self.send_json(obj, status)

        if route == '/api/anim/projects':
            obj, status = anim_studio.list_projects(ANIM_PROJECTS)
            return self.send_json(obj, status)

        if route == '/api/anim/project':
            obj, status = anim_studio.load_project(parse_qs(parsed.query).get('id', [''])[0], ANIM_PROJECTS)
            return self.send_json(obj, status)

        if route == '/api/anim/export/file':
            f = anim_export.file_for(parse_qs(parsed.query).get('job', [''])[0])
            if not f:
                return self.send_json({'error': 'not found'}, 404)
            size = f.stat().st_size
            self.send_response(200)
            self.send_header('Content-Type', 'video/mp4')
            self.send_header('Content-Length', str(size))
            self.send_header('Content-Disposition', "attachment; filename=\"animation.mp4\"; filename*=UTF-8''" + quote(f.name))
            self.end_headers()
            with open(f, 'rb') as fh:
                while True:
                    chunk = fh.read(1024 * 1024)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
            return

        if route == '/api/anim/asset':
            p = anim_studio.asset_path(parse_qs(parsed.query).get('name', [''])[0], ANIM_ASSETS)
            if not p:
                return self.send_json({'error': 'not found'}, 404)
            data = p.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', {'.jpg': 'image/jpeg', '.webp': 'image/webp'}.get(p.suffix, 'image/png'))
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'max-age=31536000, immutable')
            self.end_headers()
            self.wfile.write(data)
            return

        if route == '/api/media/proxy':
            qs = parse_qs(parsed.query)
            target_url = qs.get('url', [''])[0]
            if not target_url:
                return self.send_json({'error': 'Missing url parameter'}, 400)
            target_p = urlparse(target_url)
            host = (target_p.hostname or "").lower()
            if target_p.scheme not in ('http', 'https') or not any(host == h or host.endswith('.' + h) for h in _PROXY_ALLOWED_HOSTS):
                return self.send_json({'error': f'Host not allowed: {host}'}, 400)

            fwd_headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
            if 'range' in self.headers:
                fwd_headers['Range'] = self.headers['range']

            try:
                proxy_req = Request(target_url, headers=fwd_headers)
                with urlopen(proxy_req, timeout=30) as upstream:
                    status = getattr(upstream, 'status', 200)
                    content_type = upstream.headers.get('Content-Type') or 'application/octet-stream'
                    self.send_response(status)
                    self.send_header('Content-Type', content_type)
                    self.send_header('Access-Control-Allow-Origin', '*')
                    for h in ('Content-Length', 'Content-Range', 'Accept-Ranges'):
                        val = upstream.headers.get(h)
                        if val:
                            self.send_header(h, val)
                    self.end_headers()
                    while True:
                        chunk = upstream.read(64 * 1024)
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                return
            except Exception as e:
                return self.send_json({'error': f'Proxy failed: {e}'}, 502)

        if self.path == '/':
            self.path = '/index.html'
        return super().do_GET()

    def do_POST(self):
        parsed_post = urlparse(self.path)
        if parsed_post.path == '/api/anim/export/frames':
            # raw concatenated JPEG frames, streamed straight into ffmpeg
            qs = parse_qs(parsed_post.query)
            raw = self.rfile.read(int(self.headers.get('Content-Length', '0')))
            obj, status = anim_export.frames(qs.get('job', [''])[0], raw, int(qs.get('count', ['0'])[0] or 0))
            return self.send_json(obj, status)
        try:
            data = self.body()
            route = urlparse(self.path).path
            keys = read_settings()

            if route == '/api/scripts':
                scripts_list = data if isinstance(data, list) else data.get('scripts', [])
                save_saved_scripts(scripts_list)
                return self.send_json({'ok': True, 'count': len(scripts_list)})

            if route == '/api/settings':
                save_settings(data)
                saved = read_settings()
                anim_studio.sync_key(saved.get('GEMINI_API_KEY', ''))
                anim_studio.sync_openrouter(saved.get('OPENROUTER_API_KEY', ''), saved.get('OPENROUTER_MODEL', ''), saved.get('AI_PROVIDER', ''))
                gemini_bridge.configure(saved)
                return self.send_json({'ok': True})

            if route in ('/api/ext/hello', '/api/ext/result'):
                if self.headers.get(gemini_bridge.EXT_HEADER) != '1':
                    return self.send_json({'error': 'extension only'}, 403)
                return self.send_json(gemini_bridge.hello(data) if route == '/api/ext/hello' else gemini_bridge.result(data))

            if route == '/api/script':
                return self.script(data, keys)
            if route == '/api/voice':
                return self.voice(data, keys)
            if route == '/api/media':
                return self.media(data, keys)
            if route == '/api/media/download':
                return self.download_media(data, keys)

            # CodeVDO Video Studio endpoints
            if route == '/api/video/script':
                return self.video_script(data, keys)
            if route == '/api/video/tts':
                return self.video_tts(data, keys)
            if route == '/api/video/generate-voice-subtitles':
                return self.video_generate_voice_and_subtitles(data, keys)
            if route == '/api/video/stock-media':
                return self.video_stock_media(data, keys)
            if route == '/api/video/convert-mp4':
                return self.video_convert_mp4(data, keys)
            if route == '/api/video/cancel-convert':
                return self.video_cancel_convert(data)
            if route == '/api/content/balance-hashtags':
                return self.balance_hashtags(data, keys)
            if route == '/api/dropclip/remix-plan':
                return self.dropclip_remix_plan(data, keys)

            # Animation Studio (vector stick-figure animation)
            if route == '/api/anim/export/start':
                obj, status = anim_export.start(data, get_ffmpeg_binary(), ANIM_EXPORTS)
                return self.send_json(obj, status)
            if route == '/api/anim/export/finish':
                obj, status = anim_export.finish(str(data.get('job', '')))
                return self.send_json(obj, status)
            if route == '/api/anim/export/cancel':
                obj, status = anim_export.cancel(str(data.get('job', '')))
                return self.send_json(obj, status)
            if route == '/api/anim/library/save':
                obj, status = anim_library.save_item(data, ANIM_LIBRARY)
                return self.send_json(obj, status)
            if route == '/api/anim/library/delete':
                obj, status = anim_library.delete_item(data, ANIM_LIBRARY)
                return self.send_json(obj, status)
            if route == '/api/anim/caption':
                obj, status = anim_library.caption(data, keys.get('GEMINI_API_KEY'), anim_studio.gemini_json)
                return self.send_json(obj, status)
            if route == '/api/anim/export/extra':
                obj, status = anim_library.save_extra(data, ANIM_EXPORTS)
                return self.send_json(obj, status)
            if route == '/api/anim/tts':
                return self.anim_tts(data, keys)
            if route == '/api/anim/project/delete':
                obj, status = anim_studio.delete_project(data, ANIM_PROJECTS)
                return self.send_json(obj, status)
            if route == '/api/anim/project/save':
                obj, status = anim_studio.save_project(data, ANIM_PROJECTS)
                return self.send_json(obj, status)
            if route in ('/api/anim/story', '/api/anim/character', '/api/anim/beats', '/api/anim/background', '/api/anim/story_props', '/api/anim/prop', '/api/anim/item'):
                gkey = keys.get('GEMINI_API_KEY')
                task = 'draw' if route in ('/api/anim/character', '/api/anim/background', '/api/anim/prop', '/api/anim/item') else 'script'
                if not gkey and not gemini_bridge.wants(task):
                    return self.send_json({'error': 'ใส่ Gemini API key ที่ Settings หรือเปิดใช้ Extension ก่อนครับ'}, 400)
                if route == '/api/anim/story':
                    obj, status = anim_studio.story(data, gkey)
                elif route == '/api/anim/character':
                    obj, status = anim_studio.character(data, gkey)
                elif route == '/api/anim/story_props':
                    obj, status = anim_studio.story_props(data, gkey)
                elif route == '/api/anim/prop':
                    obj, status = anim_studio.prop_svg(data, gkey)
                elif route == '/api/anim/item':
                    obj, status = anim_studio.item_svg(data, gkey)
                elif route == '/api/anim/beats':
                    obj, status = anim_studio.beats(data, gkey)
                else:
                    obj, status = anim_studio.background(data, gkey, ANIM_ASSETS)
                return self.send_json(obj, status)

            self.send_json({'error': f'Unknown endpoint: {route}'}, 404)
        except HTTPError as e:
            try:
                detail = e.read().decode('utf-8', errors='replace')
            except Exception:
                detail = str(e)
            self.send_json({'error': f'Provider returned {e.code}: {detail[:1200]}'}, 502)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def script(self, d, k):
        key = k['GEMINI_API_KEY']
        if not key and not k.get('OPENROUTER_API_KEY') and not gemini_bridge.wants('script'):
            return self.send_json({'error': 'ใส่ Gemini API key หรือ OpenRouter API key ที่ Settings ก่อนครับ'}, 400)
        dur = d.get('duration')
        if dur:
            dur_instruction = f"ความยาวเสียงเป้าหมาย: {dur} วินาที. เขียนข้อความพากย์ให้พูดได้ใกล้เคียงเวลานี้ (ภาษาไทยประมาณ 2.3-2.8 พยางค์/วินาที)"
        else:
            dur_instruction = "เขียนเนื้อหาให้ครบถ้วน น่าติดตาม เนื้อหาเป็นธรรมชาติ ไม่จำกัดเวลาตายตัว (จะนำไปจัดแต่งจังหวะการพูดในขั้นตอนถัดไป)"
        
        extra_notes = (d.get('extra_notes') or d.get('notes') or '').strip()
        extra_clause = f"ข้อมูลเพิ่มเติมหรือคำสั่งพิเศษจากผู้ใช้ที่ต้องใส่ใจเป็นพิเศษ: {extra_notes}" if extra_notes else ""

        mood = d.get('mood', 'อบอุ่น เป็นกันเอง')
        story = d.get('story', 'เล่าเรื่องส่วนตัว')

        story_guide = ""
        if "เจาะลึก" in story:
            story_guide = "แนวทางการเขียนแบบ [เจาะลึก]: ให้ข้อมูลเชิงลึก วิเคราะห์เหตุและผลอย่างละเอียด รอบด้าน ชี้จุดเด่นประเด็นสำคัญที่น่าทึ่ง ข้อมูลแน่นและน่าเชื่อถือ"
        elif "สปอยหนัง" in story or "สปอย" in story:
            story_guide = "แนวทางการเขียนแบบ [สปอยหนัง]: เปิดเรื่องด้วยฮุกชวนลุ้น เล่าเรื่องย่อ ปมขัดแย้ง เหตุการณ์สำคัญ จุดพลิกผัน (Plot Twist) และบทสรุปอย่างกระชับ น่าติดตาม ดึงดูดผู้ฟังตั้งแต่ต้นจนจบ"
        elif "เรื่องผี" in story or "สยองขวัญ" in story:
            story_guide = "แนวทางการเขียนแบบ [เล่าเรื่องผี]: สร้างบรรยากาศลึกลับ วังเวง ชวนขนหัวลุก บรรยายฉากและเสียงที่ทำให้เกิดความกลัว ค่อยๆ ไต่ระดับความหลอนและจบด้วยความระทึก"
        elif "เรื่องสนุก" in story or "สนุกๆ" in story:
            story_guide = "แนวทางการเขียนแบบ [เล่าเรื่องสนุกๆ]: ลีลาการเล่าเรื่องต้องสนุกสนาน เพลิดเพลิน จังหวะการพูดกระฉับกระเฉง ชวนติดตามตลอดเวลา น่าตื่นเต้น ไม่น่าเบื่อ"
        elif "มีสาระ" in story or "สาระ" in story:
            story_guide = "แนวทางการเขียนแบบ [เล่าเรื่องแบบมีสาระ]: เล่าเรื่องราวที่น่าสนใจพร้อมสอดแทรกความรู้ ข้อคิด หรือสาระประโยชน์ที่นำไปใช้ได้จริง เข้าใจง่าย ชัดเจนและมีคุณค่า"

        prompt = f'''เขียนบทเนื้อหาคอนเทนต์ภาษาไทยระดับมืออาชีพตามข้อมูลนี้ ตอบเป็น JSON object เท่านั้น รูปแบบ {{"title":"...","short_headline":"หัวข้อสั้น 2-5 คำ ไม่เกิน 18 ตัวอักษร","scenes":[{{"narration":"เนื้อหาเล่าเรื่องที่ชัดเจน น่าสนใจ เป็นธรรมชาติ สอดคล้องกับอารมณ์และรูปแบบที่กำหนดอย่างเต็มที่","visual":"คำค้นภาพสต็อกภาษาอังกฤษ 2-5 คำ"}}],"hashtags_en":["#Space","#Robot","#Adventure"],"hashtags_th":["#โดเรมอน","#อวกาศ"]}}. ห้ามมี markdown.
ข้อกำหนดสำคัญ:
1. short_headline: หัวข้อคลิปสั้นกระชับ ดึงดูดสายตา (Hook Headline) สำหรับแสดงบนแถบการ์ด Header ด้านบนของวิดีโอ ความยาว 2-5 คำ หรือไม่เกิน 18 ตัวอักษร เช่น "ความลับห้วงอวกาศ", "ปริศนาดาวเงียบ", "เปิดโลกอวกาศ" (กฎเหล็ก: ต้องเป็นชื่อหัวข้อคลิปที่คมกระชับ ห้ามนำประโยคแรกของคำบรรยายมาตัดคำเด็ดขาด)
2. hashtags_en: ต้องเป็นคำค้นหาภาพภาษาอังกฤษ 3-5 คำ (คำเดี่ยวๆ สั้นๆ ชัดเจน เช่น "#Doraemon", "#Space", "#SciFi", "#Adventure", "#Robot", "#Galaxy"). ห้ามรวมคำหรือต่อคำเข้าด้วยกันโดยเด็ดขาด ห้ามทำ CamelCase เช่น ห้ามเขียน #DoraemonSpace (ต้องแยกเป็น #Doraemon #Space), ห้ามเขียน #SciFiAdventure (ต้องแยกเป็น #SciFi #Adventure), ห้ามเขียน #AnimeExploration เพราะจะนำไปค้นหารูปสต็อกไม่พบ!
3. hashtags_th: เป็นคำค้นหาหรือแฮชแท็กภาษาไทย 2-3 คำสั้นๆ กระชับ ห้ามเขียนคำยาวติดกัน เช่น ["#โดเรมอน", "#อวกาศ"].
ห้ามซ้ำและต้องสัมพันธ์กับหัวข้อ. หัวข้อ: {d.get('topic','')}. อารมณ์ของเรื่อง: {mood}. รูปแบบการเล่าเรื่อง: {story}. {story_guide}. {dur_instruction}. {extra_clause} แบ่งเป็น 6-12 ฉาก. visual ต้องเป็นวลีค้นหาภาพสต็อกภาษาอังกฤษ ไม่ใช่คำสั่งสร้างภาพ.'''
        schema = {'type':'object','properties':{'title':{'type':'string'},'short_headline':{'type':'string'},'scenes':{'type':'array','items':{'type':'object','properties':{'narration':{'type':'string'},'visual':{'type':'string'}},'required':['narration','visual']}},'hashtags_en':{'type':'array','items':{'type':'string'},'minItems':3,'maxItems':6},'hashtags_th':{'type':'array','items':{'type':'string'},'minItems':2,'maxItems':4}},'required':['title','short_headline','scenes','hashtags_en','hashtags_th']}
        parsed = ai_generate_json(prompt, schema=schema, temperature=0.8, task='script', keys=k)

        # Clean and enforce high-quality short_headline
        short_head = (parsed.get('short_headline') or '').strip()
        if not short_head or len(short_head) > 22 or any(p in short_head for p in ['เริ่มต้นการ', 'สวัสดีครับ', 'วันนี้เรา']):
            short_head = extract_short_headline(title=parsed.get('title', ''), topic=d.get('topic', ''))
        parsed['short_headline'] = short_head
        # Keep exact hashtag counts and a convenient combined field for the UI/library.
        raw_english = parsed.get('hashtags_en', [])
        raw_thai = parsed.get('hashtags_th', [])
        if not isinstance(raw_english, list):
            raw_english = []
        if not isinstance(raw_thai, list):
            raw_thai = []
        english = []
        for tag in raw_english:
            for word in split_compound_hashtag(tag):
                formatted = format_single_hashtag(word)
                if formatted and len(formatted) >= 3 and formatted.lower() not in [x.lower() for x in english]:
                    english.append(formatted)
        thai = []
        for tag in raw_thai:
            for word in split_compound_hashtag(tag):
                slug = re.sub(r'[^A-Za-z0-9\u0E00-\u0E7F_]', '', str(word).strip().lstrip('#'))
                if re.search(r'[\u0E00-\u0E7F]', slug):
                    formatted = '#' + slug
                    if formatted not in thai:
                        thai.append(formatted)
        if len(english) < 3:
            visual_words = re.findall(r'[A-Za-z]{3,}', ' '.join(str(scene.get('visual', '')) for scene in parsed.get('scenes', []) if isinstance(scene, dict)))
            excluded = {'the', 'and', 'for', 'with', 'from', 'that', 'this', 'your', 'about', 'into', 'over', 'under', 'beautiful', 'amazing', 'cinematic', 'story', 'visual'}
            for word in visual_words:
                if word.lower() in excluded or any(tag.lower() == ('#' + word).lower() for tag in english):
                    continue
                tag_fmt = format_single_hashtag(word)
                if tag_fmt and tag_fmt.lower() not in [x.lower() for x in english]:
                    english.append(tag_fmt)
                if len(english) >= 4:
                    break
        for fallback in ('#Space', '#Nature', '#Technology', '#Story'):
            if len(english) >= 3:
                break
            if fallback.lower() not in {tag.lower() for tag in english}:
                english.append(fallback)
        while len(thai) < 2:
            fallback_th = ['#สาระน่ารู้', '#เรื่องน่าสนใจ'][len(thai)]
            if fallback_th not in thai:
                thai.append(fallback_th)
        english = english[:5]
        thai = thai[:3]
        parsed['hashtags_en'] = english
        parsed['hashtags_th'] = thai
        parsed['hashtags'] = ' '.join(english + thai)
        self.send_json(parsed)

    def voice(self, d, k):
        key = k['GEMINI_API_KEY']
        if not key:
            return self.send_json({'error': 'ใส่ Gemini API key ที่ Settings ก่อนครับ'}, 400)
        text = clean_spoken_subtitles(d.get('text', ''))
        # Edge TTS as fast primary or fallback
        try:
            audio_bytes = synthesize_edge_tts(text, voice_name="th-TH-NiwatNeural", rate="+15%")
            if audio_bytes and len(audio_bytes) > 0:
                b64 = base64.b64encode(audio_bytes).decode('utf-8')
                return self.send_json({'audio': b64, 'mimeType': 'audio/mpeg'})
        except Exception:
            pass
        # Fallback to Gemini TTS
        body = {'model':'gemini-3.8-flash-tts','input':[{'type':'user_input','content':[{'type':'text','text':text,'annotations':[{'type':'speech_metadata','style':d.get('style','natural, expressive Thai narration')}]}]}],'response_format':{'type':'audio','mime_type':'audio/wav'},'generation_config':{'speech_config':[{'voice':d.get('voice','Kore')}]}}
        out = remote_json('https://generativelanguage.googleapis.com/v1beta/interactions', headers={'x-goog-api-key':key}, payload=body)
        data = out.get('output_audio', {}).get('data')
        if not data:
            raise ValueError('Google AI did not return audio data.')
        self.send_json({'audio': data, 'mimeType': 'audio/wav'})

    def media(self, d, k):
        q = str(d.get('query', '')).strip().lstrip('#')
        if not q:
            return self.send_json({'items': []})
        split_words = split_compound_hashtag(q)
        q_search = ' '.join(split_words) if split_words else q
        items = []
        if d.get('source') in ('pixabay', 'all'):
            if not k['PIXABAY_API_KEY']:
                return self.send_json({'error': 'เพิ่ม PIXABAY_API_KEY ใน Settings เพื่อค้นหารูปและวิดีโอ'}, 400)
            kind = d.get('mediaType', 'image')
            endpoint = 'https://pixabay.com/api/videos/' if kind == 'video' else 'https://pixabay.com/api/'
            count = max(3, min(200, int(d.get('count', 12))))
            cache_id = hashlib.sha256((k['PIXABAY_API_KEY'] + '|' + kind + '|' + q_search + '|' + str(count)).encode()).hexdigest()
            with LOCK:
                cached = PIXABAY_CACHE.get(cache_id)
            if cached and cached[0] > time.time():
                data = cached[1]
            else:
                data = remote_json(endpoint + '?key=' + k['PIXABAY_API_KEY'] + '&q=' + quote(q_search) + '&per_page=' + str(count) + '&safesearch=true' + ('&video_type=all' if kind == 'video' else '&image_type=photo'))
                if not data.get('hits') and len(split_words) > 1:
                    for fallback_w in split_words:
                        fallback_data = remote_json(endpoint + '?key=' + k['PIXABAY_API_KEY'] + '&q=' + quote(fallback_w) + '&per_page=' + str(count) + '&safesearch=true' + ('&video_type=all' if kind == 'video' else '&image_type=photo'))
                        if fallback_data.get('hits'):
                            data = fallback_data
                            break
                with LOCK:
                    PIXABAY_CACHE[cache_id] = (time.time() + 86400, data)
            if kind == 'video':
                items = [{'id': x.get('id'), 'source': 'Pixabay', 'type': 'video', 'title': x.get('tags', 'Stock video'), 'image': x['videos']['medium'].get('thumbnail', ''), 'preview': x['videos']['medium']['url'], 'link': x['pageURL'], 'duration': x.get('duration', 0), 'user': x.get('user', 'Pixabay')} for x in data.get('hits', []) if x.get('videos', {}).get('medium', {}).get('url')]
            else:
                items = [{'id': x.get('id'), 'source': 'Pixabay', 'type': 'image', 'title': x.get('tags', 'Stock photo'), 'image': x['webformatURL'], 'preview': x['largeImageURL'], 'download': x['largeImageURL'], 'link': x['pageURL'], 'user': x.get('user', 'Pixabay')} for x in data.get('hits', [])]
        if d.get('source') in ('pexels', 'all') and k['PEXELS_API_KEY']:
            try:
                data = remote_json('https://api.pexels.com/v1/search?query=' + quote(q_search) + '&per_page=8', headers={'Authorization': k['PEXELS_API_KEY']})
                items += [{'source': 'Pexels', 'title': x.get('alt') or 'Stock photo', 'image': x['src']['large'], 'preview': x['src']['large'], 'link': x['url']} for x in data.get('photos', [])]
            except Exception:
                pass
        self.send_json({'items': items, 'configured': {x: bool(k[y]) for x, y in [('Pixabay', 'PIXABAY_API_KEY'), ('Pexels', 'PEXELS_API_KEY'), ('YouTube', 'YOUTUBE_API_KEY')]}})

    def download_media(self, d, k):
        if not k['PIXABAY_API_KEY']:
            return self.send_json({'error': 'เพิ่ม PIXABAY_API_KEY ใน Settings ก่อนนำเข้าสื่อ'}, 400)
        url = str(d.get('url', ''))
        kind = d.get('mediaType', 'image')
        parsed = urlparse(url)
        valid_host = parsed.hostname == 'cdn.pixabay.com' or (parsed.hostname == 'pixabay.com' and parsed.path.startswith('/get/'))
        if parsed.scheme != 'https' or not valid_host:
            return self.send_json({'error': 'อนุญาตให้นำเข้าสื่อจาก Pixabay เท่านั้น'}, 400)
        ext = '.mp4' if kind == 'video' else '.jpg'
        req = Request(url, headers={'User-Agent': 'MakeVSO/1.0'})
        with urlopen(req, timeout=90) as response:
            content = response.read(120 * 1024 * 1024 + 1)
        if len(content) > 120 * 1024 * 1024:
            return self.send_json({'error': 'ไฟล์เกินขนาดที่รองรับ (120 MB)'}, 413)
        MEDIA_CACHE.mkdir(parents=True, exist_ok=True)
        name = 'pixabay-' + uuid.uuid4().hex + ext
        (MEDIA_CACHE / name).write_bytes(content)
        self.send_json({'url': '/pixabay-media/' + name, 'bytes': len(content)})

    def video_script(self, d, k):
        key = k['GEMINI_API_KEY']
        topic = (d.get('topic') or '').strip()
        content = (d.get('content') or '').strip()
        scene_count = max(3, min(20, int(d.get('scene_count', 5))))
        target_dur = int(d.get('target_duration', scene_count * 5))
        tone = d.get('tone', 'fast_crisp')

        if not key and not k.get('OPENROUTER_API_KEY') and not gemini_bridge.wants('script'):
            # Fallback if no Gemini key: split sentences
            lines = [s.strip() for s in re.split(r'[\n\.\!\?]+', content or topic) if len(s.strip()) > 3]
            if not lines:
                lines = [topic or "ยินดีต้อนรับสู่วิดีโอ"]
            scenes = [{'narration': l, 'visual': 'nature cinematic background'} for l in lines[:scene_count]]
            return self.send_json({'status': 'ok', 'title': topic or 'วิดีโอ', 'scenes': scenes, 'keywords': ['nature', 'cinematic']})

        prompt = f'''เขียนบทวิดีโอสั้น {scene_count} ฉากสำหรับ TikTok/Reels ความยาวรวมประมาณ {target_dur} วินาที
หัวข้อ: {topic}
เนื้อหาต้นฉบับ: {content}
โทน: {tone}
คำสั่งสำคัญ:
1. ตอบเป็น JSON object เท่านั้น
2. แต่ละฉาก narration ต้องกระชับ น่าสนใจ ไม่มีคำว่า "ครับ/ค่ะ"
3. visual ต้องเป็นคำค้นภาพสต็อกภาษาอังกฤษ 2-4 คำ เช่น "city sunset timelapse", "person thinking modern office"
'''
        schema = {
            'type': 'OBJECT',
            'properties': {
                'title': {'type': 'STRING'},
                'scenes': {
                    'type': 'ARRAY',
                    'items': {
                        'type': 'OBJECT',
                        'properties': {
                            'narration': {'type': 'STRING'},
                            'visual': {'type': 'STRING'}
                        },
                        'required': ['narration', 'visual']
                    }
                },
                'keywords': {'type': 'ARRAY', 'items': {'type': 'STRING'}}
            },
            'required': ['title', 'scenes']
        }
        try:
            parsed = ai_generate_json(prompt, schema=schema, temperature=0.7, task='script', keys=k)
            parsed['status'] = 'ok'
            return self.send_json(parsed)
        except Exception as e:
            # Smart fallback
            lines = [s.strip() for s in re.split(r'[\n\.\!\?]+', content or topic) if len(s.strip()) > 3]
            scenes = [{'narration': l, 'visual': 'nature landscape'} for l in (lines[:scene_count] or [topic])]
            return self.send_json({'status': 'ok', 'title': topic or 'Video Script', 'scenes': scenes, 'keywords': ['nature', 'lifestyle']})

    def video_tts(self, d, k):
        text = clean_spoken_subtitles(d.get('text', ''))
        if not text:
            return self.send_json({'error': 'ข้อความสำหรับพากย์เสียงว่างเปล่า'}, 400)

        raw_voice = (d.get('voice_name') or 'Puck').strip()
        enable_google = d.get('enable_google_ai', True)
        if isinstance(enable_google, str):
            enable_google = enable_google.lower() in ('true', '1', 'yes')

        tone_style = (d.get('tone_style') or 'fast_crisp').strip()
        tone_cfg = TONE_STYLE_PROMPTS.get(tone_style, TONE_STYLE_PROMPTS['fast_crisp'])
        speed_rate = (d.get('speed_rate') or '1.15x').strip()

        is_gemini_voice = raw_voice in GEMINI_VOICES
        key = k.get('GEMINI_API_KEY')

        # 0. Google Text-to-Speech (Google Thai Voice - 100% Free, No Quota Limit)
        if raw_voice == 'Google-Thai':
            try:
                mp3_bytes, actual_voice = synthesize_google_gtts(text)
                b64 = base64.b64encode(mp3_bytes).decode('utf-8')
                return self.send_json({
                    'status': 'ok',
                    'engine': 'Google Thai Voice (Google TTS • ไร้โควตา 100%)',
                    'voice_name': 'Google-Thai',
                    'tone_style': tone_style,
                    'speed_rate': speed_rate,
                    'audio_base64': b64,
                    'mime_type': 'audio/mpeg',
                    'is_pcm16': False,
                    'sample_rate': 24000
                })
            except Exception as ge:
                print('[Make VSO] gTTS error in video_tts:', ge)

        # 1. Primary path for Google AI Live Voice: when Gemini voice selected or Google AI explicitly requested with Gemini voice
        if (is_gemini_voice or (enable_google and raw_voice in GEMINI_VOICES)) and key:
            try:
                wav_bytes, actual_voice, model_used = synthesize_gemini_tts(text, voice_name=raw_voice, api_key=key)
                b64 = base64.b64encode(wav_bytes).decode('utf-8')
                return self.send_json({
                    'status': 'ok',
                    'engine': f'Google AI Live Voice ({actual_voice})',
                    'voice_name': actual_voice,
                    'model': model_used,
                    'tone_style': tone_style,
                    'speed_rate': speed_rate,
                    'audio_base64': b64,
                    'mime_type': 'audio/wav',
                    'is_pcm16': False,
                    'sample_rate': 24000
                })
            except Exception as ge:
                print('[Make VSO] Google Gemini TTS error, falling back:', ge)
                # If Gemini fails with 429 quota, fallback to Google Thai Voice so user still gets a Google voice!
                try:
                    mp3_bytes, actual_voice = synthesize_google_gtts(text)
                    b64 = base64.b64encode(mp3_bytes).decode('utf-8')
                    return self.send_json({
                        'status': 'ok',
                        'engine': 'Google Thai Voice [สลับจาก Google AI โควตาฟรี 10 ครั้ง/วันเต็ม]',
                        'voice_name': 'Google-Thai',
                        'fallback_notice': 'โควตาฟรี Google AI Studio (10 ครั้ง/วัน) เต็มแล้ว ระบบจึงสลับมาใช้ Google Thai Voice แทนอัตโนมัติ เพื่อให้ได้เสียง Google ตามที่เลือก',
                        'tone_style': tone_style,
                        'speed_rate': speed_rate,
                        'audio_base64': b64,
                        'mime_type': 'audio/mpeg',
                        'is_pcm16': False,
                        'sample_rate': 24000
                    })
                except Exception as gte:
                    print('[Make VSO] gTTS fallback error, proceeding to Edge:', gte)

        # 2. Microsoft Edge Neural TTS (for Edge voices or fallback)
        edge_voice = VOICE_MAP.get(raw_voice, raw_voice)
        if edge_voice in GEMINI_VOICES:
            edge_voice = "th-TH-PremwadeeNeural" if raw_voice in ("Aoede", "Kore") else "th-TH-NiwatNeural"

        # Calculate rate
        rate = tone_cfg.get('edge_rate', '+15%')
        if '1.25' in speed_rate:
            rate = '+25%'
        elif '1.35' in speed_rate or '1.5' in speed_rate:
            rate = '+35%'
        elif '1.0' in speed_rate:
            rate = '+0%'

        emotion = (d.get('emotion') or 'natural').strip().lower()
        pitch = VOICE_EMOTION_PROMPTS.get(emotion, VOICE_EMOTION_PROMPTS['natural'])[1]

        try:
            mp3_bytes, actual_voice = synthesize_edge_tts(text, voice_name=edge_voice, rate=rate, pitch=pitch)
            if mp3_bytes and len(mp3_bytes) > 0:
                b64 = base64.b64encode(mp3_bytes).decode('utf-8')
                engine_label = f'Microsoft Edge Neural ({actual_voice or edge_voice} • {tone_cfg["label"]})'
                if is_gemini_voice:
                    engine_label += ' [Fallback ชั่วคราวจาก Google AI]'
                switched = actual_voice and actual_voice != edge_voice
                return self.send_json({
                    **({'fallback_notice': f'เสียง {edge_voice.replace("th-TH-", "").replace("Neural", "")} ของ Microsoft ไม่ตอบในตอนนี้ ระบบจึงใช้เสียง {actual_voice.replace("th-TH-", "").replace("Neural", "")} แทนชั่วคราว (ลองสร้างเสียงฉากนั้นใหม่ภายหลังได้)'} if switched else {}),
                    'status': 'ok',
                    'engine': engine_label,
                    'voice_name': actual_voice or edge_voice,
                    'tone_style': tone_style,
                    'speed_rate': speed_rate,
                    'audio_base64': b64,
                    'mime_type': 'audio/mpeg',
                    'is_pcm16': False,
                    'sample_rate': 24000
                })
        except Exception as e:
            print('[Make VSO] Edge TTS warning:', e)

        return self.send_json({'error': 'Failed to synthesize voice with Google AI and Edge TTS'}, 500)

    def anim_tts(self, d, k):
        """Voice for one animation scene. Edge voices also return word timings; other voices fall back to video_tts."""
        text = clean_spoken_subtitles(d.get('text', ''))
        raw_voice = (d.get('voice_name') or '').strip()
        edge_voice = VOICE_MAP.get(raw_voice, raw_voice)
        if text and edge_voice.endswith('Neural') and raw_voice not in GEMINI_VOICES:
            tone_cfg = TONE_STYLE_PROMPTS.get((d.get('tone_style') or 'storyteller').strip(), TONE_STYLE_PROMPTS['storyteller'])
            rate = tone_cfg.get('edge_rate', '+15%')
            pitch = VOICE_EMOTION_PROMPTS.get((d.get('emotion') or 'natural').strip().lower(), VOICE_EMOTION_PROMPTS['natural'])[1]
            for r, pch in ((rate, pitch), ('+0%', '+0Hz')):
                try:
                    audio, words = synthesize_edge_tts_words(text, edge_voice, rate=r, pitch=pch)
                    if audio:
                        return self.send_json({'status': 'ok', 'engine': f'Microsoft Edge Neural ({edge_voice})', 'voice_name': edge_voice,
                                               'audio_base64': base64.b64encode(audio).decode('utf-8'), 'mime_type': 'audio/mpeg', 'words': words})
                except Exception as e:
                    print('[Make VSO] anim tts word timing notice:', e)
            # same voice without word timings (subtitles are then timed by text length)
            audio, actual = synthesize_edge_tts(text, voice_name=edge_voice, rate=rate, pitch=pitch, strict_voice=True)
            if audio:
                return self.send_json({'status': 'ok', 'engine': f'Microsoft Edge Neural ({edge_voice})', 'voice_name': edge_voice,
                                       'audio_base64': base64.b64encode(audio).decode('utf-8'), 'mime_type': 'audio/mpeg', 'words': []})
            short = edge_voice.replace('th-TH-', '').replace('Neural', '')
            return self.send_json({'error': f'VOICE_DOWN: เสียง {short} ของ Microsoft ไม่ส่งเสียงกลับมาในตอนนี้ (ปัญหาฝั่ง Microsoft) '
                                            f'— ลองใหม่ภายหลัง หรือเปลี่ยนเสียงพากย์ แล้วกดสร้างเสียงอีกครั้ง'}, 503)
        return self.video_tts(d, k)

    def video_generate_voice_and_subtitles(self, d, k):
        topic = (d.get('topic') or d.get('title') or '').strip()
        raw_text = clean_spoken_subtitles(d.get('text', ''))
        if not raw_text:
            return self.send_json({'error': 'ข้อความสำหรับสร้างเสียงและซับไตเติลว่างเปล่า'}, 400)

        task_id = str(d.get('task_id') or '')[:80]
        set_voice_task_progress(task_id, 'กำลังสร้างบทและซับไตเติล...')
        target_sec = int(d.get('target_duration') or d.get('duration') or 20)
        target_scenes = max(3, min(36, int(round(target_sec / 5.5))))
        target_words = int(target_sec * 2.6)
        target_chars = int(target_sec * 12.5)
        min_chars = int(target_chars * 0.82)

        raw_voice = (d.get('voice_name') or 'Puck').strip()
        enable_google = d.get('enable_google_ai', True)
        if isinstance(enable_google, str):
            enable_google = enable_google.lower() in ('true', '1', 'yes')

        tone_style = (d.get('tone_style') or 'fast_crisp').strip()
        speed_rate = (d.get('speed_rate') or '1.15x').strip()
        strict_voice = d.get('strict_voice', False)
        if isinstance(strict_voice, str):
            strict_voice = strict_voice.lower() in ('true', '1', 'yes')
        require_rewrite = d.get('require_rewrite', False)
        if isinstance(require_rewrite, str):
            require_rewrite = require_rewrite.lower() in ('true', '1', 'yes')
        key = k.get('GEMINI_API_KEY')
        if require_rewrite and not key and not k.get('OPENROUTER_API_KEY') and not gemini_bridge.wants('subtitle'):
            message = 'ต้องตั้งค่า Gemini API key หรือ OpenRouter API key เพื่อให้ AI เขียนบทพากย์ใหม่ก่อนสร้างเสียง'
            set_voice_task_progress(task_id, message, state='error')
            return self.send_json({'error': message}, 400)

        # 1. Proofreading & 2-Line Subtitle extraction via Google AI / OpenRouter
        scenes = []
        spoken_script = ""
        short_headline = ""
        typo_fixed = False
        gemini_model_used = None

        if key or k.get('OPENROUTER_API_KEY') or gemini_bridge.wants('subtitle'):
            context_topic = f"\nหัวข้อเรื่องเดิม:\n{topic}\n" if topic else ""
            if target_sec > 180:
                # Hierarchical Chapter-based long-form generator (5m, 10m, 30m, 60m / 1 hr)
                num_chapters = 3 if target_sec <= 300 else (4 if target_sec <= 600 else 6)
                ch_sec = target_sec // num_chapters
                prompt_text = f"""คุณคือ AI ผู้กำกับและคนเขียนบทพากย์วิดีโอ/สารคดี/พอดแคสต์ระดับมืออาชีพ
หน้าที่สำคัญของคุณ: วางโครงเรื่องและเขียนบทพากย์สารคดีขนาดยาว {target_sec // 60} นาทีเต็ม ({target_sec} วินาที)
หัวข้อ: {topic or 'เรื่องน่ารู้'}

กฎสำคัญสำหรับบทความขนาดยาว {target_sec // 60} นาที:
1. แบ่งเรื่องราวออกเป็น {num_chapters} ตอนย่อย (Chapters) ต่อเนื่องกันตั้งแต่ต้นจนจบอย่างเข้มข้นน่าติดตาม
2. แต่ละตอนย่อย (Chapter) ให้สร้างฉากบรรยายพากย์ (Scenes) ละเอียดเจาะลึก 5-8 ฉาก
3. "short_headline": หัวข้อสั้นกระชับ 3-6 คำ ไม่เกิน 25 ตัวอักษร
4. ทุกฉากคำพูดพากย์ full_narration และซับไตเติล 2 ชั้น line_top + line_bottom ต้องตรงกันเป๊ะตามคำพูดจริง 100%

บทความ/แนวคิดต้นฉบับ:
{raw_text}

ตอบกลับเป็น JSON เท่านั้น โครงสร้าง:
{{
  "short_headline": "หัวข้อสั้นกระชับ 3-6 คำ ไม่เกิน 25 ตัวอักษร",
  "spoken_script": "บทพูดพากย์รวมทั้งหมดที่เรียบเรียงใหม่แล้วสำหรับ {target_sec // 60} นาที",
  "chapters": [
    {{
      "chapter_number": 1,
      "chapter_title": "ชื่อตอนย่อย",
      "scenes": [
        {{
          "line_top": "ซับไตเติลชั้นบน",
          "line_bottom": "ซับไตเติลชั้นล่าง",
          "full_narration": "คำพูดพากย์เสียงอ่านเต็มประโยค"
        }}
      ]
    }}
  ]
}}"""
            else:
                prompt_text = f"""คุณคือ AI ผู้กำกับและคนเขียนบทพากย์วิดีโอสั้นระดับมืออาชีพ (TikTok / Reels / YouTube Shorts)
หน้าที่สำคัญของคุณ: นำ "บทความต้นฉบับ" ด้านล่างนี้ ไปดัดแปลงและเรียบเรียงใหม่ทั้งหมดให้กลายเป็น "บทพูดพากย์วิดีโอ (Spoken Narration Script)" ที่มีความยาวและจังหวะการเล่าเรื่องพอดีกับเวลา {target_sec} วินาทีเป๊ะๆ!

กฎสำคัญมากเรื่องความยาวและรูปแบบบทพูด:
1. ห้ามเขียนสั้นเด็ดขาด! หากบทความต้นฉบับสั้น คุณต้อง "ขยายความ เล่าเจาะลึก อธิบายรายละเอียด ยกตัวอย่าง สอดแทรกข้อคิด และบรรยายให้เห็นภาพชัดเจนอย่างลึกซึ้ง" เพื่อให้ได้เนื้อหาที่ยาวพอสำหรับการพูดพากย์ {target_sec} วินาทีเต็ม (ประมาณ {target_sec // 60} นาที {target_sec % 60} วินาที)
2. ปริมาณเนื้อหาเป้าหมาย: ความยาวของบทพูดรวม (spoken_script) ต้องยาวประมาณ {target_chars} ตัวอักษร (ห้ามต่ำกว่า {min_chars} ตัวอักษรเด็ดขาด!) เพื่อให้เสียงพากย์มีความยาวครบเวลาตามที่ผู้ใช้กำหนดเป๊ะๆ
3. ตรวจสอบการสะกดคำและไวยากรณ์ภาษาไทยให้ถูกต้อง 100% แก้ไขคำพิมพ์ผิด
4. "short_headline": สร้างหัวข้อคลิปหลักให้ 'สั้น กระชับ ดึงดูดสายตา' ความยาว 3-6 คำ หรือไม่เกิน 25 ตัวอักษร สำหรับแสดงบนหน้าจอพรีวิว (เช่น "ปริศนาดาวเงียบ" หรือ "มนุษย์ต่างดาวหายไปไหน?" หรือ "โลกไร้เงาจันทร์")
5. แบ่งบทพูดออกเป็น {target_scenes} ฉาก (Scenes) ต่อเนื่องกัน โดยคำพูดพากย์และซับไตเติลต้อง "ตรงกันเป๊ะตามคำพูดจริง 100% (ห้ามสรุปย่อ ห้ามตัดทอนคำพูดเด็ดขาด)":
   - "full_narration": ประโยคบทพูดสำหรับเสียงพากย์ AI อ่านในฉากนี้ (เป็นภาษาพูด เล่าเรื่องต่อเนื่อง)
   - "line_top": ซับไตเติลชั้นบน กระชับ 1 แถว (สั้นกระชับไม่เกิน 12-16 ตัวอักษร ห้ามมีขึ้นบรรทัดใหม่ ห้ามยาวล้นจอ)
   - "line_bottom": ซับไตเติลชั้นล่าง กระชับ 1 แถว (สั้นกระชับไม่เกิน 12-16 ตัวอักษร ห้ามมีขึ้นบรรทัดใหม่ ห้ามยาวล้นจอ รวมทั้ง 2 บรรทัดต้องได้คำพูดตรงกับ full_narration เป๊ะๆ 100%)

หัวข้อเรื่อง:
{topic or 'เรื่องน่ารู้'}

ความยาวเป้าหมาย:
{target_sec} วินาที (ประมาณ {target_scenes} ฉาก, {target_words} คำ)

บทความต้นฉบับที่ต้องนำมาแปลงเป็นบทพูด:
{raw_text}

ตอบกลับเป็น JSON เท่านั้น โครงสร้าง:
{{
  "short_headline": "หัวข้อสั้นกระชับ 3-6 คำ ไม่เกิน 25 ตัวอักษร",
  "spoken_script": "บทพูดพากย์รวมทั้งหมดที่เรียบเรียงใหม่แล้วสำหรับ {target_sec} วินาที",
  "scenes": [
    {{
      "line_top": "...",
      "line_bottom": "...",
      "full_narration": "..."
    }}
  ]
}}"""
            orkey = (k.get('OPENROUTER_API_KEY') or '').strip()
            ormodel = (k.get('OPENROUTER_MODEL') or 'openrouter/free').strip()
            provider = (k.get('AI_PROVIDER') or 'auto').strip()

            candidate_models = []
            if gemini_bridge.wants('subtitle'):
                candidate_models.append('gemini-web')
            if provider == 'openrouter_only':
                if orkey:
                    candidate_models.append('openrouter')
            elif provider == 'openrouter_first':
                if orkey:
                    candidate_models.append('openrouter')
                if key:
                    candidate_models.extend(['gemini-3.8-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite'])
            elif provider == 'gemini_only':
                if key:
                    candidate_models.extend(['gemini-3.8-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite'])
            else:
                if key:
                    candidate_models.extend(['gemini-3.8-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite'])
                if orkey:
                    candidate_models.append('openrouter')

            for m in candidate_models:
                try:
                    if m == 'gemini-web':
                        parsed = gemini_bridge.call('subtitle', prompt_text)
                    elif m == 'openrouter':
                        parsed = openrouter_api.openrouter_chat(orkey, ormodel, prompt_text, timeout=45 if target_sec > 180 else 25)
                    else:
                        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
                        payload = {
                            "contents": [{"parts": [{"text": prompt_text}]}],
                            "generationConfig": {"responseMimeType": "application/json"}
                        }
                        req = Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='POST')
                        with urlopen(req, timeout=35 if target_sec > 180 else 12) as r:
                            res = json.loads(r.read().decode('utf-8'))
                        parsed = json.loads(res['candidates'][0]['content']['parts'][0]['text'])
                    if target_sec > 180 and parsed.get('chapters'):
                        scenes = []
                        for ch in parsed.get('chapters', []):
                            ch_title = ch.get('chapter_title', '')
                            for s in ch.get('scenes', []):
                                if ch_title and not s.get('chapter_title'):
                                    s['chapter_title'] = ch_title
                                scenes.append(s)
                    else:
                        scenes = parsed.get('scenes', [])
                    spoken_script = (parsed.get('spoken_script') or '').strip()
                    sh = (parsed.get('short_headline') or '').strip()
                    if sh:
                        short_headline = sh
                    if scenes and len(scenes) > 0:
                        gemini_model_used = m
                        typo_fixed = True
                        break
                except Exception as ex:
                    print(f"[Make VSO] Gemini narration script ({m}) notice:", ex)

        set_voice_task_progress(task_id, 'กำลังจัดบทและเตรียมซับไตเติล...')

        # If model returned script text or scenes, use them.
        # If Gemini formatting timed out or errored, gracefully fallback to smart segmentation on source article text
        if not scenes:
            if require_rewrite:
                message = 'AI ยังเขียนบทพากย์ใหม่ไม่สำเร็จ จึงไม่ได้ใช้บทความเดิมไปสร้างเสียง กรุณาลองใหม่อีกครั้ง'
                set_voice_task_progress(task_id, message, state='error')
                return self.send_json({'error': message, 'rewrite_failed': True}, 502)
            if spoken_script:
                scenes = smart_split_two_line_scenes(spoken_script, target_sec=target_sec)
            elif raw_text:
                print(f"[Make VSO] Google AI narration notice, using smart segmentation on source text ({len(raw_text)} chars)")
                scenes = smart_split_two_line_scenes(raw_text, target_sec=target_sec)
                spoken_script = raw_text

        if not scenes:
            if not key and not raw_text:
                message = 'ยังไม่ได้ตั้งค่า Gemini API key จึงสร้างบทพูดด้วย Google AI ไม่ได้ กรุณาตั้งค่าใน Settings'
                set_voice_task_progress(task_id, message, state='error')
                return self.send_json({'error': message}, 400)
            message = 'ระบบยังไม่สามารถแปลงข้อความเป็นบทพูดได้ กรุณาตรวจสอบเนื้อหาข้อความ'
            set_voice_task_progress(task_id, message, state='error')
            return self.send_json({'error': message}, 502)
        existing_headline = (d.get('short_headline') or '').strip()
        title_in = (d.get('title') or '').strip()
        if not short_headline or any(p in short_headline for p in ['เริ่มต้นการ', 'สวัสดีครับ', 'วันนี้เรา']):
            if existing_headline and not any(p in existing_headline for p in ['เริ่มต้นการ', 'สวัสดีครับ', 'วันนี้เรา']):
                short_headline = existing_headline
            else:
                short_headline = extract_short_headline(text=spoken_script or raw_text, title=title_in, topic=topic)

        # Enforce that subtitles are 100% verbatim from the actual spoken narration words
        for s in scenes:
            narr = (s.get('full_narration') or s.get('narration') or '').strip()
            if not narr:
                narr = (s.get('line_top', '') + ' ' + s.get('line_bottom', '')).strip()
            top, bottom = split_verbatim_two_lines(narr)
            s['line_top'] = top
            s['line_bottom'] = bottom
            s['full_narration'] = narr

        # 2. Synthesize audio
        set_voice_task_progress(task_id, 'กำลังสร้างเสียงพากย์...')
        combined_text = " ".join([s.get('full_narration', '').strip() for s in scenes if s.get('full_narration')])
        if not combined_text:
            combined_text = raw_text
        # Return exactly the narration sent to TTS so subtitle segmentation uses the same words.
        spoken_script = combined_text

        is_gemini_voice = raw_voice in GEMINI_VOICES
        audio_b64 = None
        mime_type = 'audio/wav'
        engine_label = None
        fallback_notice = None
        google_failed = False
        google_err_msg = ""

        if raw_voice == 'Google-Thai':
            try:
                mp3_bytes, actual_voice = synthesize_google_gtts(combined_text)
                audio_b64 = base64.b64encode(mp3_bytes).decode('utf-8')
                mime_type = 'audio/mpeg'
                engine_label = 'Google Thai Voice (Google TTS • ไร้โควตา 100%)'
            except Exception as gte:
                print('[Make VSO] gTTS error in generate:', gte)

        if not audio_b64 and (is_gemini_voice or (enable_google and raw_voice in GEMINI_VOICES)) and key:
            try:
                wav_bytes, actual_voice, model_used = synthesize_gemini_tts(combined_text, voice_name=raw_voice, api_key=key, strict_voice=strict_voice)
                audio_b64 = base64.b64encode(wav_bytes).decode('utf-8')
                mime_type = 'audio/wav'
                engine_label = f'Google AI Live Voice ({actual_voice})'
            except Exception as ge:
                google_failed = True
                google_err_msg = str(ge)
                print('[Make VSO] Google Gemini TTS error in combined route:', str(ge).encode('ascii', errors='replace').decode('ascii'))
                if strict_voice:
                    return self.send_json({
                        'error': f'เสียง {raw_voice} ไม่ตอบสนองทั้งคู่ (ทั้ง gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview ไม่ตอบสนองหรือหมดโควตา)',
                        'quota_exhausted': True,
                        'both_models_failed': True,
                        'voice_name': raw_voice
                    }, 429)
                # Try Google Thai Voice first so user still gets a Google voice!
                try:
                    mp3_bytes, actual_voice = synthesize_google_gtts(combined_text)
                    audio_b64 = base64.b64encode(mp3_bytes).decode('utf-8')
                    mime_type = 'audio/mpeg'
                    fallback_notice = 'โมเดลพากย์เสียงทั้งคู่ (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview) ไม่ตอบสนอง ระบบจึงสลับใช้เสียง Google Thai Voice แทนอัตโนมัติ'
                    engine_label = 'Google Thai Voice [สลับจาก Google AI ทั้งคู่ไม่ตอบสนอง]'
                except Exception as gte:
                    print('[Make VSO] gTTS fallback in generate error:', gte)

        if not audio_b64:
            edge_voice = VOICE_MAP.get(raw_voice, raw_voice)
            if edge_voice in GEMINI_VOICES:
                edge_voice = "th-TH-PremwadeeNeural" if raw_voice in ("Aoede", "Kore") else "th-TH-NiwatNeural"
            tone_cfg = TONE_STYLE_PROMPTS.get(tone_style, TONE_STYLE_PROMPTS['fast_crisp'])
            rate = tone_cfg.get('edge_rate', '+15%')
            if '1.25' in speed_rate: rate = '+25%'
            elif '1.35' in speed_rate: rate = '+35%'
            elif '1.0' in speed_rate: rate = '+0%'
            mp3_bytes, actual_voice = synthesize_edge_tts(combined_text, voice_name=edge_voice, rate=rate)
            if mp3_bytes:
                audio_b64 = base64.b64encode(mp3_bytes).decode('utf-8')
                mime_type = 'audio/mpeg'
                if google_failed:
                    if 'BOTH_MODELS_UNAVAILABLE' in google_err_msg or '429' in google_err_msg or 'quota' in google_err_msg.lower() or 'RESOURCE_EXHAUSTED' in google_err_msg:
                        fallback_notice = 'โมเดลพากย์เสียงทั้งคู่ (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview) ไม่ตอบสนอง ระบบจึงสลับใช้เสียง Microsoft Edge Neural แทนอัตโนมัติ'
                        engine_label = f'Microsoft Edge Neural ({actual_voice or edge_voice}) [Google AI ทั้งคู่ไม่ตอบสนอง]'
                    else:
                        fallback_notice = f'โมเดล Google AI Voice ไม่ตอบสนอง ({google_err_msg[:40]}) สลับใช้ Microsoft Edge Neural ชั่วคราว'
                        engine_label = f'Microsoft Edge Neural ({actual_voice or edge_voice}) [Google AI ขัดข้อง]'
                else:
                    engine_label = f'Microsoft Edge Neural ({actual_voice or edge_voice})'

        if not audio_b64:
            return self.send_json({'error': 'ไม่สามารถสร้างเสียงพากย์ได้'}, 500)

        actual_dur = get_audio_duration_seconds(base64.b64decode(audio_b64), mime_type)
        spoken_script = spoken_script or combined_text
        set_voice_task_progress(task_id, 'สร้างบท เสียงพากย์ และซับไตเติลเสร็จแล้ว', state='done')
        return self.send_json({
            'status': 'ok',
            'engine': engine_label or 'AI Voice Studio',
            'fallback_notice': fallback_notice,
            'voice_name': raw_voice,
            'audio_base64': audio_b64,
            'mime_type': mime_type,
            'audio_duration': actual_dur,
            'target_duration': target_sec,
            'spoken_script': spoken_script or combined_text,
            'short_headline': short_headline,
            'scenes': scenes,
            'typo_fixed': typo_fixed,
            'gemini_model': gemini_model_used,
            'total_scenes': len(scenes)
        })

    def video_stock_media(self, d, k):
        raw_keywords = d.get('keywords') or []
        if isinstance(raw_keywords, str):
            raw_keywords = [k.strip() for k in raw_keywords.split(',') if k.strip()]
        
        keywords = []
        for kw in raw_keywords:
            for sub_w in split_compound_hashtag(kw):
                cleaned = re.sub(r'[^a-zA-Z0-9]', '', sub_w).strip()
                if cleaned and len(cleaned) >= 2 and cleaned.lower() not in [x.lower() for x in keywords]:
                    keywords.append(cleaned)

        topic = (d.get('topic') or '').strip()
        if not keywords and topic:
            # extract basic words
            en_words = re.findall(r'[a-zA-Z]{3,}', topic)
            keywords = en_words if en_words else ['nature', 'lifestyle']

        req_images = int(d.get('image_count', 4))
        req_videos = int(d.get('video_count', 2))
        pix_key = d.get('pixabay_api_key') or k.get('PIXABAY_API_KEY')
        pex_key = d.get('pexels_api_key') or k.get('PEXELS_API_KEY')

        collected = []
        seen_urls = set()

        for q in keywords[:6]:
            q_clean = re.sub(r'[^a-zA-Z0-9\s]', ' ', q).strip()
            if not q_clean:
                continue

            # Pixabay photos
            if pix_key and len(collected) < (req_images + req_videos):
                try:
                    url = f'https://pixabay.com/api/?key={pix_key}&q={quote(q_clean)}&per_page=6&image_type=photo&safesearch=true'
                    req = Request(url, headers={'User-Agent': 'MakeVSO/1.0'})
                    with urlopen(req, timeout=10) as resp:
                        p_data = json.loads(resp.read().decode())
                        for h in p_data.get('hits', []):
                            img_url = h.get('largeImageURL') or h.get('webformatURL')
                            if img_url and img_url not in seen_urls:
                                seen_urls.add(img_url)
                                proxy_url = f'/api/media/proxy?url={quote(img_url, safe="")}'
                                collected.append({
                                    'id': f'pixabay-{h.get("id")}',
                                    'name': f'Pixabay: {h.get("tags","photo")[:25]}',
                                    'type': 'image',
                                    'url': proxy_url,
                                    'source': 'Pixabay',
                                    'width': h.get('imageWidth', 1080),
                                    'height': h.get('imageHeight', 1920)
                                })
                except Exception as pe:
                    print('[Make VSO] Pixabay search notice:', pe)

            # Pixabay videos
            if pix_key and req_videos > 0 and len([x for x in collected if x['type'] == 'video']) < req_videos:
                try:
                    url = f'https://pixabay.com/api/videos/?key={pix_key}&q={quote(q_clean)}&per_page=4&safesearch=true'
                    req = Request(url, headers={'User-Agent': 'MakeVSO/1.0'})
                    with urlopen(req, timeout=10) as resp:
                        v_data = json.loads(resp.read().decode())
                        for h in v_data.get('hits', []):
                            med = h.get('videos', {}).get('medium', {})
                            vid_url = med.get('url')
                            if vid_url and vid_url not in seen_urls:
                                seen_urls.add(vid_url)
                                proxy_url = f'/api/media/proxy?url={quote(vid_url, safe="")}'
                                collected.append({
                                    'id': f'pixabay-vid-{h.get("id")}',
                                    'name': f'Pixabay: {h.get("tags","video")[:25]}',
                                    'type': 'video',
                                    'url': proxy_url,
                                    'source': 'Pixabay',
                                    'width': med.get('width', 1080),
                                    'height': med.get('height', 1920)
                                })
                except Exception as pve:
                    print('[Make VSO] Pixabay video notice:', pve)

            # Pexels photos
            if pex_key and len(collected) < (req_images + req_videos):
                try:
                    p_url = f'https://api.pexels.com/v1/search?query={quote(q_clean)}&per_page=4'
                    req = Request(p_url, headers={'Authorization': pex_key, 'User-Agent': 'MakeVSO/1.0'})
                    with urlopen(req, timeout=10) as resp:
                        px_data = json.loads(resp.read().decode())
                        for photo in px_data.get('photos', []):
                            src = photo.get('src', {}).get('large')
                            if src and src not in seen_urls:
                                seen_urls.add(src)
                                proxy_url = f'/api/media/proxy?url={quote(src, safe="")}'
                                collected.append({
                                    'id': f'pexels-{photo.get("id")}',
                                    'name': f'Pexels: {photo.get("alt","photo")[:25]}',
                                    'type': 'image',
                                    'url': proxy_url,
                                    'source': 'Pexels',
                                    'width': photo.get('width', 1080),
                                    'height': photo.get('height', 1920)
                                })
                except Exception as pxe:
                    print('[Make VSO] Pexels notice:', pxe)

        # Enforce the configured per-type quantities even when a provider returns a full page.
        image_limit = max(0, req_images)
        video_limit = max(0, req_videos)
        images = [x for x in collected if x['type'] == 'image'][:image_limit]
        videos = [x for x in collected if x['type'] == 'video'][:video_limit]
        collected = images + videos
        img_count = len(images)
        vid_count = len(videos)
        return self.send_json({
            'status': 'ok',
            'image_count': img_count,
            'video_count': vid_count,
            'count': len(collected),
            'items': collected
        })

    def video_convert_mp4(self, d, k):
        data_url = d.get('video_data_url', '')
        if not data_url:
            return self.send_json({'error': 'No video_data_url provided'}, 400)
        try:
            header, encoded = data_url.rsplit(',', 1)
            video_bytes = base64.b64decode(encoded)
        except Exception as e:
            return self.send_json({'error': f'Invalid data URL: {e}'}, 400)

        fps = 60 if str(d.get('fps', 30)) == '60' else 30
        task_id = str(d.get('task_id', '')).strip()[:80]
        with tempfile.TemporaryDirectory(prefix='vso_mp4_') as tmpdir:
            in_file = os.path.join(tmpdir, 'input.webm')
            out_file = os.path.join(tmpdir, 'output.mp4')
            with open(in_file, 'wb') as f:
                f.write(video_bytes)

            ffmpeg_bin = get_ffmpeg_binary()

            # Command matching convert_webm_to_mp4.bat
            cmd = [
                ffmpeg_bin, '-y', '-i', in_file,
                '-c:v', 'libx264', '-crf', '20', '-preset', 'fast',
                '-fps_mode', 'cfr', '-r', str(fps), '-c:a', 'aac', '-b:a', '192k',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out_file
            ]
            with MP4_TASKS_LOCK:
                now = time.time()
                for pending_id, requested_at in list(MP4_CANCEL_REQUESTS.items()):
                    if now - requested_at > 600:
                        MP4_CANCEL_REQUESTS.pop(pending_id, None)
                if task_id and task_id in MP4_CANCEL_REQUESTS:
                    MP4_CANCEL_REQUESTS.pop(task_id, None)
                    return self.send_json({'error': 'MP4 conversion cancelled'}, 409)
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                if task_id:
                    MP4_TASKS[task_id] = proc
            try:
                stdout, stderr = proc.communicate(timeout=600)
            except subprocess.TimeoutExpired:
                proc.kill()
                stdout, stderr = proc.communicate()
                return self.send_json({'error': 'FFmpeg conversion timed out'}, 504)
            finally:
                if task_id:
                    with MP4_TASKS_LOCK:
                        if MP4_TASKS.get(task_id) is proc:
                            MP4_TASKS.pop(task_id, None)
            if proc.returncode != 0 or not os.path.exists(out_file) or os.path.getsize(out_file) == 0:
                err_msg = stderr.decode('utf-8', errors='replace')[-500:]
                return self.send_json({'error': f'FFmpeg conversion failed: {err_msg}'}, 500)

            with open(out_file, 'rb') as f:
                mp4_bytes = f.read()

        self.send_response(200)
        self.send_header('Content-Type', 'video/mp4')
        self.send_header('Content-Disposition', 'attachment; filename="codevdo-export.mp4"')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Length', str(len(mp4_bytes)))
        self.end_headers()
        self.wfile.write(mp4_bytes)

    def video_cancel_convert(self, d):
        task_id = str(d.get('task_id', '')).strip()[:80]
        with MP4_TASKS_LOCK:
            proc = MP4_TASKS.get(task_id)
            if not proc and task_id:
                MP4_CANCEL_REQUESTS[task_id] = time.time()
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                proc.kill()
        return self.send_json({'cancelled': bool(proc)})

    def balance_hashtags(self, d, k):
        content = (d.get('content') or '').strip()
        topic = (d.get('topic') or '').strip()
        existing_tags = re.findall(r'#([^\s#]+)', content)

        en_tags = []
        th_tags = []
        for t in existing_tags:
            if re.search(r'[a-zA-Z]', t) and not re.search(r'[\u0E00-\u0E7F]', t):
                for part in split_compound_hashtag(t):
                    clean_part = re.sub(r'[^A-Za-z0-9_]', '', part).strip()
                    if clean_part and len(clean_part) >= 2:
                        formatted = format_single_hashtag(clean_part).lstrip('#')
                        if formatted.lower() not in [x.lower() for x in en_tags]:
                            en_tags.append(formatted)
            else:
                for part in split_compound_hashtag(t):
                    clean_th = re.sub(r'[^A-Za-z0-9\u0E00-\u0E7F_]', '', part)
                    if clean_th and clean_th not in th_tags:
                        th_tags.append(clean_th)

        # Ensure default tags
        default_en = ['Shorts', 'Video', 'Trending', 'Viral', 'Space', 'Story']
        default_th = ['คลิปสั้น', 'สาระน่ารู้', 'วิดีโอ', 'คอนเทนต์']
        for tag in default_en:
            if len(en_tags) >= 4:
                break
            if tag.lower() not in [x.lower() for x in en_tags]:
                en_tags.append(tag)
        for tag in default_th:
            if len(th_tags) >= 2:
                break
            if tag not in th_tags:
                th_tags.append(tag)

        en_tags = en_tags[:5]
        th_tags = th_tags[:3]
        all_tags = [f'#{t}' for t in (en_tags + th_tags)]

        return self.send_json({
            'content': content,
            'english_keywords': en_tags,
            'hashtags': all_tags,
            'en_tags': en_tags,
            'th_tags': th_tags
        })

    def dropclip_remix_plan(self, d, k):
        key = k.get('GEMINI_API_KEY', '')
        clip_count = max(1, min(10, int(d.get('clip_count', 6))))
        target_dur = max(5, min(180, int(d.get('target_duration', 20))))
        video_dur = max(3.0, float(d.get('video_duration', 30.0)))
        keywords = (d.get('keywords') or d.get('topic') or '').strip()
        tone = d.get('tone', 'fast_crisp')
        voices_pool = d.get('voices') or ['Puck', 'Charon', 'Aoede', 'Kore', 'Fenrir', 'th-TH-PremwadeeNeural', 'th-TH-NiwatNeural']
        templates_pool = d.get('templates') or [
            'frameless-impact-yellow', 'frameless-pure-white', 'frameless-fire-gradient',
            'frameless-neon-cyan', 'frameless-tiktok-duo', 'frameless-flame-line',
            'frameless-hot-pink', 'frameless-lime-flash', 'frameless-luxury-gold', 'frameless-breaking-red',
            'bold-gold-banner', 'neon-cyber-glow', 'comic-pop-black',
            'minimal-accent-underline', 'glass-frost-luxury',
            'gradient-fire-badge', 'duo-capsule-tag', 'breaking-broadcast-line'
        ]
        transitions_pool = d.get('transitions') or [
            'cross-zoom', 'whip-slide', 'circle-iris', 'diagonal-wipe',
            'card-flip-3d', 'flash-pop', 'shutter-slices', 'glitch-cut'
        ]

        if not keywords:
            keywords = "สินค้าคุณภาพดี โปรโมชั่นลดราคาพิเศษ ร้อนไว ใช้งานง่าย การันตีความคุ้มค่า"

        variations = []
        if key or k.get('OPENROUTER_API_KEY') or gemini_bridge.wants('script'):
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
                parsed_remix = ai_generate_json(prompt, schema=schema, temperature=0.8, task='script', keys=k)
                raw_vars = parsed_remix.get('variations', [])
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

if __name__ == '__main__':
    os.chdir(ROOT)
    _init_cfg = read_settings()
    gemini_bridge.configure(_init_cfg)
    anim_studio.sync_openrouter(_init_cfg.get('OPENROUTER_API_KEY', ''), _init_cfg.get('OPENROUTER_MODEL', ''), _init_cfg.get('AI_PROVIDER', ''))
    gemini_bridge.DEBUG_FILE = str(APP_DIR / 'gemini-web-debug.json')

    port = 8765
    server = None
    for p in range(8765, 8780):
        try:
            server = ThreadingHTTPServer(('127.0.0.1', p), Handler)
            server.daemon_threads = True
            port = p
            break
        except OSError:
            continue
    if not server:
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        server.daemon_threads = True
        port = server.server_address[1]

    url = f"http://127.0.0.1:{port}"
    print("=" * 62)
    print("  Make VSO - Video Script Optimizer (Portable)")
    print("=" * 62)
    print(f"  [✓] ระบบพร้อมทำงานที่: {url}")
    print("  [✓] กำลังเปิดเว็บเบราว์เซอร์อัตโนมัติ...")
    print("")
    print("  [!] หน้าต่างนี้กำลังรันระบบ: หน้าต่างไม่ต้องปิดขณะใช้งาน")
    print("  [X] หากต้องการปิดโปรแกรม Make VSO ให้กดกากบาทปิดหน้าต่างนี้ทันที")
    print("=" * 62)

    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except (KeyboardInterrupt, SystemExit):
        pass
    except Exception as exc:
        print("\n[!] เซิร์ฟเวอร์หยุดทำงาน:", exc)
        try:
            input("\nกด Enter เพื่อปิด...")
        except Exception:
            pass
