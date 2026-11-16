"""MP4 export for the Animation Studio.

The browser renders every frame and streams it here in batches:
  - format "h264": frames already encoded by the browser (WebCodecs, Annex B). They are appended to a raw
    .h264 file and muxed with the voice track by ffmpeg when the export finishes (stream copy, fast).
  - format "mjpeg": JPEG frames piped into ffmpeg, which encodes them with libx264 (fallback).
Finished videos are written to APP_DIR/anim_exports.
"""
import base64, re, subprocess, tempfile, threading, time, uuid, shutil
from pathlib import Path

JOBS = {}
JOBS_LOCK = threading.Lock()


def _safe_name(title):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '', str(title or '')).strip().strip('.')[:60]
    return name or 'animation'


def start(d, ffmpeg_bin, exports_dir: Path):
    fps = int(d.get('fps') or 30)
    if fps not in (24, 25, 30, 60):
        fps = 30
    w, h = int(d.get('width') or 1080), int(d.get('height') or 1920)
    if w % 2 or h % 2 or not (240 <= w <= 3840 and 240 <= h <= 3840):
        return {'error': 'ขนาดวิดีโอไม่ถูกต้อง'}, 400
    tmp = Path(tempfile.mkdtemp(prefix='vso_anim_'))
    exports_dir.mkdir(parents=True, exist_ok=True)
    out = exports_dir / f"{_safe_name(d.get('title'))}-{time.strftime('%Y%m%d-%H%M%S')}.mp4"
    wav = None
    if d.get('audio_b64'):
        wav = tmp / 'audio.wav'
        wav.write_bytes(base64.b64decode(d['audio_b64']))
    job = {'fps': fps, 'out': out, 'tmp': tmp, 'wav': wav, 'frames': 0, 'ffmpeg': ffmpeg_bin,
           'h264': d.get('format') == 'h264', 'proc': None, 'raw': None, 'created': time.time()}
    if job['h264']:
        job['raw'] = open(tmp / 'video.h264', 'wb')
    else:
        cmd = [ffmpeg_bin, '-y', '-fflags', '+genpts', '-f', 'image2pipe', '-framerate', str(fps), '-c:v', 'mjpeg', '-i', '-']
        if wav:
            cmd += ['-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
        cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(fps),
                '-movflags', '+faststart', str(out)]
        job['log'] = open(tmp / 'ffmpeg.log', 'wb')
        job['proc'] = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=job['log'])
    jid = uuid.uuid4().hex[:16]
    with JOBS_LOCK:
        JOBS[jid] = job
    return {'job': jid, 'file': out.name}, 200


def _log_tail(j):
    try:
        return (j['tmp'] / 'ffmpeg.log').read_text(encoding='utf-8', errors='replace')[-600:]
    except Exception:
        return ''


def frames(jid, raw: bytes, count: int):
    j = JOBS.get(jid)
    if not j:
        return {'error': 'ไม่พบงาน export'}, 404
    try:
        if j['h264']:
            j['raw'].write(raw)
        else:
            j['proc'].stdin.write(raw)
        j['frames'] += count
    except Exception as ex:
        return {'error': f'เขียนเฟรมไม่สำเร็จ: {ex} {_log_tail(j)}'}, 500
    return {'ok': True, 'frames': j['frames']}, 200


def finish(jid):
    j = JOBS.get(jid)
    if not j:
        return {'error': 'ไม่พบงาน export'}, 404
    out = j['out']
    try:
        if j['h264']:
            j['raw'].close()
            cmd = [j['ffmpeg'], '-y', '-r', str(j['fps']), '-f', 'h264', '-i', str(j['tmp'] / 'video.h264')]
            if j['wav']:
                cmd += ['-i', str(j['wav']), '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
            cmd += ['-c:v', 'copy', '-movflags', '+faststart', str(out)]
            with open(j['tmp'] / 'ffmpeg.log', 'wb') as log:
                rc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=log, timeout=900).returncode
        else:
            j['proc'].stdin.close()
            rc = j['proc'].wait(timeout=900)
            j['log'].close()
    except subprocess.TimeoutExpired:
        return {'error': 'ffmpeg ใช้เวลานานเกินไป'}, 504
    if rc != 0 or not out.is_file() or out.stat().st_size == 0:
        return {'error': 'ffmpeg รวมไฟล์ไม่สำเร็จ: ' + _log_tail(j)}, 500
    shutil.rmtree(j['tmp'], ignore_errors=True)
    return {'ok': True, 'url': f'/api/anim/export/file?job={jid}', 'path': str(out.resolve()), 'name': out.name,
            'size': out.stat().st_size, 'frames': j['frames']}, 200


def cancel(jid):
    j = JOBS.pop(jid, None)
    if j:
        for closer in (lambda: j['raw'] and j['raw'].close(), lambda: j['proc'] and j['proc'].kill(),
                       lambda: j.get('log') and j['log'].close()):
            try:
                closer()
            except Exception:
                pass
        shutil.rmtree(j['tmp'], ignore_errors=True)
        try:
            j['out'].unlink()
        except Exception:
            pass
    return {'ok': True}, 200


def file_for(jid):
    j = JOBS.get(jid)
    return j['out'] if j and j['out'].is_file() else None
