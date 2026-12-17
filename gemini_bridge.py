"""Gemini web bridge for Make VSO.

Text jobs can be sent through the Make VSO Chrome extension instead of the Gemini API: the extension
long-polls this server, sends the prompt from the user's signed-in gemini.google.com tab and posts the
answer back. Settings decide which tasks the API keeps doing:

  voice    - text-to-speech                         (always API: Gemini web cannot return audio)
  image    - painted backgrounds                    (always API)
  subtitle - rewrite the narration into subtitle lines
  script   - stories, scripts, motion plans, captions, hashtags
  draw     - SVG drawing of characters, props and backgrounds

A task that is not in AI_API_TASKS goes to the extension when EXTENSION_ENABLED is on. If the extension
fails and an API key is set, callers fall back to the API.
"""
import json, re, threading, time, uuid

ROUTABLE_TASKS = ('subtitle', 'script', 'draw')
POLL_WAIT = 20          # seconds one long-poll waits for a job
ONLINE_SECONDS = 45     # extension counts as connected if it polled this recently
JOB_TIMEOUT = 600       # queue wait + Gemini answer
MAX_CONTINUE = 2        # follow-up prompts when Gemini web cuts a long answer (~8,000 characters)
EXT_ATTEMPTS = 3        # tries through the extension before the caller may fall back to the API
RETRY_DELAY = 3         # seconds, grows per attempt
OFFLINE_GRACE = 35      # seconds to wait for a sleeping extension before giving up on it
EXT_HEADER = 'X-MakeVSO-Ext'  # custom header: web pages cannot send it to us without a CORS preflight, which we refuse

_cond = threading.Condition()
_queue = []
_jobs = {}
_ext = {'last_seen': 0.0, 'version': '', 'gemini': {}}
_cfg = {'extension': False, 'api_tasks': set(ROUTABLE_TASKS), 'model': ''}
_debug = []             # last replies, for /api/ext/debug and DEBUG_FILE
DEBUG_FILE = None       # set by server.py: APP_DIR / 'gemini-web-debug.json'


# ---------------------------------------------------------------- settings
def parse_api_tasks(raw):
    """'' (never saved) = API does everything; 'none' = API does only voice/image."""
    raw = (raw or '').strip().lower()
    if not raw:
        return set(ROUTABLE_TASKS)
    return {t for t in re.split(r'[\s,]+', raw) if t in ROUTABLE_TASKS}


def configure(settings):
    _cfg['extension'] = str(settings.get('EXTENSION_ENABLED', '')).strip().lower() in ('1', 'true', 'yes', 'on')
    _cfg['api_tasks'] = parse_api_tasks(settings.get('AI_API_TASKS', ''))
    _cfg['model'] = model_id(settings.get('GEMINI_WEB_MODEL', ''))


# Gemini web picks the model from index 4 of the x-goog-ext-525001261-jspb header (null = the account default).
# Ids read from the page's own requests after switching models (HAR, 2026-11-17). Google may change them.
KNOWN_MODELS = {'pro': 'e6fa609c3fa255c0'}


def model_id(value):
    """'' = default model; 'pro' or a raw 16-hex id from a HAR."""
    v = str(value or '').strip().lower()
    v = KNOWN_MODELS.get(v, v)
    return v if re.fullmatch(r'[0-9a-f]{8,32}', v) else ''


def wants(task):
    """True when this task should go through the extension."""
    return _cfg['extension'] and task in ROUTABLE_TASKS and task not in _cfg['api_tasks']


def online():
    return time.time() - _ext['last_seen'] < ONLINE_SECONDS


def status():
    with _cond:
        running = sum(1 for j in _jobs.values() if j['state'] == 'running')
        queued = len(_queue)
    ago = time.time() - _ext['last_seen'] if _ext['last_seen'] else None
    return {
        'enabled': _cfg['extension'],
        'api_tasks': sorted(_cfg['api_tasks']),
        'model': _cfg['model'],
        'online': online(),
        'last_seen_ago': int(ago) if ago is not None else None,
        'version': _ext['version'],
        'gemini': _ext['gemini'],
        'queued': queued,
        'running': running,
    }


# ---------------------------------------------------------------- extension endpoints
def hello(data):
    _ext['last_seen'] = time.time()
    _ext['version'] = str(data.get('version') or _ext['version'])[:20]
    g = data.get('gemini')
    if isinstance(g, dict):
        _ext['gemini'] = {k: g.get(k) for k in ('tabReady', 'signedIn', 'limited', 'limitResetAt', 'model', 'reason')}
    return {'app': 'makevso', 'enabled': _cfg['extension']}


def poll(wait=POLL_WAIT):
    """Called by the extension; returns the next job or {} after `wait` seconds."""
    _ext['last_seen'] = time.time()
    deadline = time.time() + max(1, min(30, wait))
    with _cond:
        while not _queue:
            left = deadline - time.time()
            if left <= 0:
                _ext['last_seen'] = time.time()
                return {'enabled': _cfg['extension']}
            _cond.wait(left)
        jid = _queue.pop(0)
        job = _jobs[jid]
        job['state'] = 'running'
        job['picked'] = time.time()
    _ext['last_seen'] = time.time()
    return {'id': jid, 'prompt': job['prompt'], 'cid': job['conv'].get('cid', ''),
            'rid': job['conv'].get('rid', ''), 'rcid': job['conv'].get('rcid', ''), 'model': _cfg['model']}


def result(data):
    _ext['last_seen'] = time.time()
    jid = str(data.get('id') or '')
    snapshot = None
    with _cond:
        job = _jobs.get(jid)
        if not job or job['state'] == 'done':
            return {'ok': False}
        job.update(state='done', text=data.get('text') or '', error=data.get('error') or '', code=data.get('code') or '',
                   conv={k: data.get(k) or '' for k in ('cid', 'rid', 'rcid')})
        snapshot = _log_reply(job, data)
        if job['code'] == 'GEMINI_LIMITED':
            _ext['gemini'] = {**_ext['gemini'], 'limited': True}
        elif job['code'] == 'GEMINI_SIGNED_OUT':
            _ext['gemini'] = {**_ext['gemini'], 'signedIn': False}
    job['event'].set()
    if snapshot is not None:
        _write_debug_file(snapshot)
    return {'ok': True}


def _log_reply(job, data):
    text = str(data.get('text') or '')
    entry = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'prompt_head': job['prompt'][:300], 'prompt_tail': job['prompt'][-200:],
             'text_len': len(text), 'text_head': text[:1500], 'text_tail': text[-800:],
             'error': data.get('error') or '', 'code': data.get('code') or '', 'debug': data.get('debug')}
    _debug.append(entry)
    del _debug[:-15]
    return list(_debug) if DEBUG_FILE else None


def _write_debug_file(snapshot):
    if not DEBUG_FILE:
        return
    try:
        with open(DEBUG_FILE, 'w', encoding='utf-8') as f:
            json.dump(snapshot, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


def debug_log():
    return list(_debug)


# ---------------------------------------------------------------- asking Gemini
class BridgeFatal(RuntimeError):
    """Retrying will not help (extension offline, Gemini signed out or out of quota)."""


FATAL_CODES = ('GEMINI_LIMITED', 'GEMINI_SIGNED_OUT')
BUSY_DELAY = 15         # seconds to back off after BardErrorInfo 1095 (too many / too frequent requests)


class BridgeBusy(RuntimeError):
    """Gemini web refused because requests came too fast; wait longer before retrying."""


def _wait_online(seconds=OFFLINE_GRACE):
    """The extension's service worker may be asleep for a moment; give it a chance to poll again."""
    if not _ext['last_seen']:
        return False  # never connected since Make VSO started: don't make every job wait
    end = time.time() + seconds
    while not online() and time.time() < end:
        time.sleep(1)
    return online()


def _ask_once(prompt, conv=None, timeout=JOB_TIMEOUT):
    if not online() and not _wait_online():
        raise BridgeFatal('Extension Make VSO ยังไม่เชื่อมต่อ — ติดตั้ง extension และเปิด Chrome ไว้')
    jid = uuid.uuid4().hex[:12]
    job = {'prompt': prompt, 'state': 'queued', 'event': threading.Event(), 'conv': dict(conv or {}),
           'text': '', 'error': '', 'code': '', 'created': time.time()}
    with _cond:
        _jobs[jid] = job
        _queue.append(jid)
        _cond.notify_all()
    try:
        if not job['event'].wait(timeout):
            with _cond:
                if jid in _queue:
                    _queue.remove(jid)
            raise RuntimeError('Gemini เว็บตอบไม่ทันเวลา' + (' (ยังรอคิวอยู่)' if job['state'] == 'queued' else ''))
        if job['error']:
            if job['code'] in FATAL_CODES:
                raise BridgeFatal('Gemini เว็บ: ' + job['error'])
            if job['code'] == 'GEMINI_BARD_1095':
                raise BridgeBusy('Gemini เว็บ: ' + job['error'])
            raise RuntimeError('Gemini เว็บ: ' + job['error'])
        if not job['text']:
            raise RuntimeError('Gemini เว็บไม่ส่งข้อความกลับมา')
        return job['text'], job['conv']
    finally:
        with _cond:
            _jobs.pop(jid, None)


def _strip_fence_start(text):
    return re.sub(r'^\s*```[a-zA-Z]*\s*\n?', '', text)


def ask(prompt, complete=None, timeout=JOB_TIMEOUT):
    """Send a prompt; if `complete(text)` says the answer was cut, ask Gemini to continue in the same chat."""
    text, conv = _ask_once(prompt, timeout=timeout)
    for _ in range(MAX_CONTINUE):
        if complete is None or complete(text):
            break
        more, conv = _ask_once('คำตอบก่อนหน้าถูกตัดกลางทาง ส่งต่อจากตัวอักษรสุดท้ายทันที ห้ามเริ่มใหม่ ห้ามส่งส่วนที่ส่งไปแล้วซ้ำ '
                               'ห้ามมีคำอธิบาย ไม่ต้องเปิดบล็อกโค้ดใหม่', conv, timeout)
        text = re.sub(r'\s*```\s*$', '', text) + _strip_fence_start(more)
    return text


def schema_hint(s, depth=0):
    """Turn a Gemini responseSchema into a compact JSON-like template for a plain-text prompt."""
    if not isinstance(s, dict):
        return 'any'
    t = str(s.get('type', '')).upper()
    if t == 'OBJECT':
        props = s.get('properties') or {}
        req = set(s.get('required') or [])
        inner = ', '.join(f'"{k}"{"" if k in req else "?"}: {schema_hint(v, depth + 1)}' for k, v in props.items())
        return '{' + inner + '}'
    if t == 'ARRAY':
        n_min, n_max = s.get('minItems'), s.get('maxItems')
        note = ''
        if n_min is not None and n_min == n_max:
            note = f' /* exactly {n_min} items */'
        elif n_min is not None or n_max is not None:
            note = f' /* {n_min or 0}-{n_max or "n"} items */'
        return '[' + schema_hint(s.get('items') or {}, depth + 1) + ']' + note
    if s.get('enum'):
        return '|'.join(f'"{e}"' for e in s['enum'])
    return {'STRING': 'string', 'NUMBER': 'number', 'INTEGER': 'integer', 'BOOLEAN': 'boolean'}.get(t, 'any')


def _json_candidates(text):
    """Top-level balanced {...} / [...] blocks, ignoring brackets inside strings.
    Only blocks that start at depth 0 count, so a cut-off answer never yields one of its inner lists."""
    out = []
    depth, in_str, esc, start = 0, False, False, None
    for i, ch in enumerate(text):
        if depth and in_str:
            if esc:
                esc = False
            elif ch == '\\':
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if depth and ch == '"':
            in_str = True
        elif ch in '{[':
            if depth == 0:
                start = i
            depth += 1
        elif ch in '}]' and depth:
            depth -= 1
            if depth == 0:
                out.append(text[start:i + 1])
                if len(out) >= 6:
                    break
    return out


def extract_json(text, want=None):
    """Parse the answer's JSON. want=dict/list rejects a value of the other kind."""
    text = str(text or '')
    fenced = re.findall(r'```(?:json)?\s*\n?([\s\S]*?)```', text)
    for src in fenced + [text]:
        for cand in [src.strip()] + _json_candidates(src):
            for variant in (cand, cand.replace('\\_', '_')):  # Gemini web escapes markdown underscores outside code blocks
                try:
                    val = json.loads(variant)
                except Exception:
                    continue
                if want is None or isinstance(val, want):
                    return val
    raise ValueError('Gemini เว็บตอบกลับมาไม่ใช่ JSON ที่อ่านได้')


def ask_json(prompt, schema=None, timeout=JOB_TIMEOUT):
    tail = '\n\nตอบในแชทนี้โดยตรง ห้ามเปิด Canvas ห้ามสร้างไฟล์ ตอบเป็น JSON ในบล็อกโค้ด ```json เดียวเท่านั้น ห้ามมีข้อความอื่น ห้าม markdown นอกบล็อกโค้ด'
    if schema:
        tail += ' ตามโครงสร้างนี้ (ฟิลด์ที่มี ? ไม่บังคับ):\n' + schema_hint(schema)
    kind = str((schema or {}).get('type', 'OBJECT')).upper()
    want = list if kind == 'ARRAY' else dict

    def complete(text):
        try:
            extract_json(text, want)
            return True
        except Exception:
            return False
    return extract_json(ask(prompt + tail, complete, timeout), want)


def ask_svg(prompt, timeout=JOB_TIMEOUT):
    tail = '\n\nตอบในแชทนี้โดยตรง ห้ามเปิด Canvas ห้ามสร้างไฟล์ ห้ามแสดงตัวอย่างภาพ ตอบเป็นโค้ด SVG ดิบในบล็อกโค้ด ```svg เดียวเท่านั้น ห้ามมีคำอธิบาย'
    return ask(prompt + tail, lambda t: '<svg' not in t or '</svg>' in t, timeout)


def _call_once(task, prompt, schema, raw, timeout):
    if not raw:
        return ask_json(prompt, schema, timeout)
    if task != 'draw':
        return {'text': ask(prompt, None, timeout)}
    text = ask_svg(prompt, timeout)
    if not re.search(r'<svg[\s>][\s\S]*</svg>', text, re.I):
        raise RuntimeError('Gemini เว็บตอบกลับมาแต่ไม่มีโค้ด SVG')
    return {'text': text}


def call(task, prompt, schema=None, raw=False, timeout=JOB_TIMEOUT):
    """Run one job through the extension. raw=True returns {'text': ...} like anim_studio.gemini_json.
    The extension has priority over the API: network hiccups, empty replies and replies without usable
    code are retried (a fresh Gemini chat each time) before the caller is allowed to fall back to the API."""
    last = None
    for attempt in range(1, EXT_ATTEMPTS + 1):
        try:
            return _call_once(task, prompt, schema, raw, timeout)
        except BridgeFatal:
            raise
        except Exception as ex:
            last = ex
            print(f'[Make VSO] Gemini web attempt {attempt}/{EXT_ATTEMPTS} ({task}) failed: {ex}')
            if attempt < EXT_ATTEMPTS:
                time.sleep((BUSY_DELAY if isinstance(ex, BridgeBusy) else RETRY_DELAY) * attempt)
    raise RuntimeError(f'Gemini เว็บลอง {EXT_ATTEMPTS} ครั้งไม่สำเร็จ: {last}')
