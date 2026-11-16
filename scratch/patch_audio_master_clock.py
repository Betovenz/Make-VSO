import sys
import re

sys.stdout.reconfigure(encoding='utf-8')

# 1. Update server.py
print("Updating server.py...")
with open('server.py', 'r', encoding='utf-8') as f:
    srv = f.read()

# Add get_audio_duration_seconds helper if not present
if 'def get_audio_duration_seconds' not in srv:
    dur_helper = """
def get_audio_duration_seconds(audio_bytes: bytes, mime_type: str = 'audio/wav') -> float:
    if not audio_bytes:
        return 0.0
    try:
        if 'wav' in mime_type:
            with wave.open(io.BytesIO(audio_bytes), 'rb') as w:
                frames = w.getnframes()
                rate = w.getframerate()
                if rate > 0:
                    return round(frames / float(rate), 2)
    except Exception:
        pass
    try:
        import subprocess, tempfile, os
        ext = '.mp3' if 'mpeg' in mime_type else '.wav'
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tf:
            tf.write(audio_bytes)
            tf_path = tf.name
        try:
            res = subprocess.run(['ffmpeg', '-i', tf_path], capture_output=True, text=True, timeout=2)
            m = re.search(r'Duration:\\s*(\\d+):(\\d+):(\\d+\\.\\d+)', res.stderr)
            if m:
                hrs, mins, secs = float(m.group(1)), float(m.group(2)), float(m.group(3))
                return round(hrs * 3600 + mins * 60 + secs, 2)
        finally:
            try: os.unlink(tf_path)
            except: pass
    except Exception:
        pass
    return 0.0
"""
    # Insert right before class VideoStudioServer
    srv = srv.replace('class VideoStudioServer(BaseHTTPRequestHandler):', dur_helper + '\nclass VideoStudioServer(BaseHTTPRequestHandler):', 1)

# Include audio_duration in generate-voice-subtitles return
old_ret = """        return self.send_json({
            'status': 'ok',
            'engine': engine_label or 'AI Voice Studio',
            'fallback_notice': fallback_notice,
            'voice_name': raw_voice,
            'audio_base64': audio_b64,
            'mime_type': mime_type,"""

new_ret = """        actual_dur = get_audio_duration_seconds(base64.b64decode(audio_b64), mime_type)
        return self.send_json({
            'status': 'ok',
            'engine': engine_label or 'AI Voice Studio',
            'fallback_notice': fallback_notice,
            'voice_name': raw_voice,
            'audio_base64': audio_b64,
            'mime_type': mime_type,
            'audio_duration': actual_dur,"""

srv = srv.replace(old_ret, new_ret, 1)

with open('server.py', 'w', encoding='utf-8') as f:
    f.write(srv)
print("Updated server.py successfully.")


# 2. Update web/app.js
print("Updating web/app.js...")
with open('web/app.js', 'r', encoding='utf-8') as f:
    app_js = f.read()

# Add getMasterClipDuration before paintLiveClock
master_func = """function getMasterClipDuration() {
  // Master Rule: Audio duration is the absolute truth for clip length
  if (currentTtsAudio && !isNaN(currentTtsAudio.duration) && currentTtsAudio.duration > 0.5) {
    return currentTtsAudio.duration;
  }
  if (state.template?.audioDuration && !isNaN(state.template.audioDuration) && state.template.audioDuration > 0.5) {
    return Number(state.template.audioDuration);
  }
  if (state.script?.audio_duration && !isNaN(state.script.audio_duration) && state.script.audio_duration > 0.5) {
    return Number(state.script.audio_duration);
  }
  const selEl = $('#vdo-story-duration');
  if (selEl && selEl.value !== 'custom') {
    const selSec = Number(selEl.value);
    if (!isNaN(selSec) && selSec > 0) return selSec;
  }
  if (state.template?.storyDuration && !isNaN(state.template.storyDuration) && state.template.storyDuration > 0) {
    return Number(state.template.storyDuration);
  }
  const pacing = state.template?.pacingMode === 'custom' ? (Number(state.template?.pacingSeconds) || 4.5) : 4.5;
  const scenesCount = state.script?.scenes?.length || 4;
  return Math.max(15, scenesCount * pacing);
}

function paintLiveClock() {"""

app_js = app_js.replace('function paintLiveClock() {', master_func, 1)

# In paintLiveClock: replace total calculation with getMasterClipDuration()
old_paint_total = """  const sceneCount = Math.max(captions.length, subtitles.length, mediaList.length, 4);
  const total = Math.max(15, sceneCount * pacing);

  const t = Math.max(0, Math.min(total, Number(state.template.previewTime) || 0));
  const scrub = $('#live-canvas-scrub');
  const time = $('#live-canvas-time');
  const prog = $('#live-canvas-progress-fill');
  const sc = $('#live-canvas-scene');

  if (scrub) {
    scrub.max = total;
    scrub.value = t;
  }
  if (time) time.textContent = `${t.toFixed(1)}s / ${total.toFixed(1)}s`;
  if (prog) prog.style.width = `${(t / total) * 100}%`;

  const scenesList = state.script?.scenes?.length ? state.script.scenes : (state.template?.twoLineSubtitles?.length ? state.template.twoLineSubtitles : []);
  const sceneCountEffective = Math.max(scenesList.length, sceneCount);
  const totalEffective = (currentTtsAudio && !isNaN(currentTtsAudio.duration) && currentTtsAudio.duration > 0)
    ? currentTtsAudio.duration
    : total;
  let sceneIdx = 0;
  if (state.script?.scenes && state.script.scenes.length > 0) {
    sceneIdx = getSceneIndexAtTime(t, state.script.scenes, totalEffective);
  } else {
    sceneIdx = Math.floor(t / pacing) % sceneCountEffective;
  }"""

new_paint_total = """  const sceneCount = Math.max(captions.length, subtitles.length, mediaList.length, 4);
  // ความยาวของคลิปขึ้นอยู่กับความยาวของเสียงเสมอ (Master Audio Duration)
  const total = getMasterClipDuration();

  const curTime = (currentTtsAudio && !currentTtsAudio.paused && !isNaN(currentTtsAudio.currentTime))
    ? currentTtsAudio.currentTime
    : Math.max(0, Math.min(total, Number(state.template.previewTime) || 0));
  state.template.previewTime = curTime;

  const scrub = $('#live-canvas-scrub');
  const time = $('#live-canvas-time');
  const prog = $('#live-canvas-progress-fill');
  const sc = $('#live-canvas-scene');

  if (scrub) {
    scrub.max = total;
    scrub.value = curTime;
  }
  if (time) time.textContent = `${curTime.toFixed(1)}s / ${total.toFixed(1)}s`;
  if (prog) prog.style.width = `${Math.min(100, (curTime / total) * 100)}%`;

  const scenesList = state.script?.scenes?.length ? state.script.scenes : (state.template?.twoLineSubtitles?.length ? state.template.twoLineSubtitles : []);
  const sceneCountEffective = Math.max(scenesList.length, sceneCount);
  let sceneIdx = 0;
  if (state.script?.scenes && state.script.scenes.length > 0) {
    sceneIdx = getSceneIndexAtTime(curTime, state.script.scenes, total);
  } else {
    sceneIdx = Math.floor(curTime / (total / sceneCountEffective)) % sceneCountEffective;
  }"""

app_js = app_js.replace(old_paint_total, new_paint_total, 1)

# In renderLiveCanvas: update total calculation
old_render_total = """  const total = (currentTtsAudio && !isNaN(currentTtsAudio.duration) && currentTtsAudio.duration > 0)
    ? currentTtsAudio.duration
    : Math.max(15, sceneCount * pacing);"""

new_render_total = """  const total = getMasterClipDuration();"""

app_js = app_js.replace(old_render_total, new_render_total, 1)

# In liveCanvasTimer loop: update total calculation
old_timer_total = """    const subtitles = (style.defaultSubtitles && style.defaultSubtitles.length) ? style.defaultSubtitles : ['ซับไตเติลเนื้อหาบรรยายคลิป'];
    const sceneCount = Math.max(captions.length, subtitles.length, mediaList.length, 4);
    const total = Math.max(15, sceneCount * pacing);

    state.template.previewTime = (Number(state.template.previewTime) || 0) + 0.1;
    if (state.template.previewTime >= total) {
      state.template.previewTime = 0;
    }
    paintLiveClock();"""

new_timer_total = """    const total = getMasterClipDuration();
    state.template.previewTime = (Number(state.template.previewTime) || 0) + 0.1;
    if (state.template.previewTime >= total) {
      state.template.previewTime = 0;
      if (currentTtsAudio) {
        try { currentTtsAudio.currentTime = 0; } catch (_) {}
      }
    }
    paintLiveClock();"""

app_js = app_js.replace(old_timer_total, new_timer_total, 1)

# In scrub.oninput: lock to total
old_scrub_input = """    scrub.oninput = e => {
      state.template.previewTime = Number(e.target.value);
      if (currentTtsAudio && !isNaN(currentTtsAudio.duration)) {
        currentTtsAudio.currentTime = Math.min(state.template.previewTime, currentTtsAudio.duration);
      }
      const pacing = state.template.pacingMode === 'custom' ? (Number(state.template.pacingSeconds) || 4.5) : 4.5;
      liveCanvasLastScene = Math.floor(state.template.previewTime / pacing) + 1;
      paintLiveClock();
      renderLiveCanvas();
    };"""

new_scrub_input = """    scrub.oninput = e => {
      const total = getMasterClipDuration();
      state.template.previewTime = Math.max(0, Math.min(total, Number(e.target.value)));
      if (currentTtsAudio && !isNaN(currentTtsAudio.duration)) {
        currentTtsAudio.currentTime = Math.min(state.template.previewTime, currentTtsAudio.duration);
      }
      liveCanvasLastScene = -1;
      paintLiveClock();
      renderLiveCanvas();
    };"""

app_js = app_js.replace(old_scrub_input, new_scrub_input, 1)

# In applyStoryDuration: update total and call paintLiveClock
old_apply_dur = """function applyStoryDuration(seconds) {
  if (state.template) {
    state.template.storyDuration = seconds;
  }
  const scrub = $('#live-canvas-scrub');
  if (scrub) scrub.max = seconds;
  const timeEl = $('#live-canvas-time');
  if (timeEl) timeEl.textContent = `0.0s / ${seconds.toFixed(1)}s`;
}"""

new_apply_dur = """function applyStoryDuration(seconds) {
  if (state.template) {
    state.template.storyDuration = seconds;
  }
  paintLiveClock();
}"""

app_js = app_js.replace(old_apply_dur, new_apply_dur, 1)

# In btn-test-voice response: save audio duration immediately from response and audio element
old_audio_set = """    // Create and store persistent audio
    currentTtsAudio = new Audio(audioUrl);
    state.template.activeAudioUrl = audioUrl;
    state.template.activeAudioEngine = data.engine || voiceName;

    state.template.previewTime = 0;
    state.template.previewPlaying = true;
    const playBtn = $('#live-canvas-play');
    if (playBtn) playBtn.textContent = 'Pause';

    currentTtsAudio.onloadedmetadata = () => {
      const dur = currentTtsAudio.duration || (state.script?.scenes?.length ? state.script.scenes.length * 4.5 : 18);
      state.template.audioDuration = dur;
      const scrub = $('#live-canvas-scrub');
      if (scrub) scrub.max = dur;
      paintLiveClock();
    };"""

new_audio_set = """    // Create and store persistent audio
    currentTtsAudio = new Audio(audioUrl);
    state.template.activeAudioUrl = audioUrl;
    state.template.activeAudioEngine = data.engine || voiceName;

    if (data.audio_duration && Number(data.audio_duration) > 0) {
      state.template.audioDuration = Number(data.audio_duration);
      if (state.script) state.script.audio_duration = Number(data.audio_duration);
      if (state.template.currentDraft) state.template.currentDraft.audio_duration = Number(data.audio_duration);
    }

    state.template.previewTime = 0;
    state.template.previewPlaying = true;
    const playBtn = $('#live-canvas-play');
    if (playBtn) playBtn.textContent = 'Pause';

    currentTtsAudio.onloadedmetadata = () => {
      const dur = currentTtsAudio.duration;
      if (dur && !isNaN(dur) && dur > 0.5) {
        state.template.audioDuration = dur;
        if (state.script) state.script.audio_duration = dur;
        if (state.template.currentDraft) state.template.currentDraft.audio_duration = dur;
      }
      paintLiveClock();
      renderLiveCanvas(false);
    };"""

app_js = app_js.replace(old_audio_set, new_audio_set, 1)

with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(app_js)
print("Updated web/app.js successfully.")
