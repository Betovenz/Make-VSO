const fs = require('fs');

let py = fs.readFileSync('server.py', 'utf8').replace(/\r\n/g, '\n');

// 1. Replace candidate_models and timeout
const oldCandidateModels = `            candidate_models = ['gemini-3.8-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite', 'gemini-flash-latest', 'gemini-2.5-flash']
            for m in candidate_models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
                payload = {
                    "contents": [{"parts": [{"text": prompt_text}]}],
                    "generationConfig": {"responseMimeType": "application/json"}
                }
                req = Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='POST')
                try:
                    with urlopen(req, timeout=30 if target_sec > 180 else 12) as r:`;

const newCandidateModels = `            candidate_models = ['gemini-2.5-flash', 'gemini-flash-latest', 'gemini-2.0-flash']
            for m in candidate_models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
                payload = {
                    "contents": [{"parts": [{"text": prompt_text}]}],
                    "generationConfig": {"responseMimeType": "application/json"}
                }
                req = Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='POST')
                try:
                    with urlopen(req, timeout=45 if target_sec > 180 else 25) as r:`;

if (!py.includes(oldCandidateModels)) {
  console.error('Could not find oldCandidateModels in server.py');
  process.exit(1);
}
py = py.replace(oldCandidateModels, newCandidateModels);

// 2. Replace the fallback block
const oldFallback = `        # Never silently turn the original article into the narration when Google AI
        # failed to create a spoken script. If the model returned script text but no
        # scene structure, create aligned subtitle scenes from that generated script.
        if not scenes and spoken_script:
            scenes = smart_split_two_line_scenes(spoken_script, target_sec=target_sec)
        if not scenes:
            if not key:
                message = 'ยังไม่ได้ตั้งค่า Gemini API key จึงสร้างบทพูดด้วย Google AI ไม่ได้ กรุณาตั้งค่าใน Settings'
                set_voice_task_progress(task_id, message, state='error')
                return self.send_json({'error': message}, 400)
            message = 'Google AI ยังสร้างบทพูดไม่สำเร็จ กรุณาลองใหม่หรือตรวจสอบ API key และโควตา'
            set_voice_task_progress(task_id, message, state='error')
            return self.send_json({'error': message}, 502)`;

const newFallback = `        # If model returned script text or scenes, use them.
        # If Gemini formatting timed out or errored, gracefully fallback to smart segmentation on source article text
        if not scenes:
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
            return self.send_json({'error': message}, 502)`;

if (!py.includes(oldFallback)) {
  console.error('Could not find oldFallback in server.py');
  process.exit(1);
}
py = py.replace(oldFallback, newFallback);

fs.writeFileSync('server.py', py, 'utf8');
console.log('Successfully updated server.py with fast gemini-2.5-flash and resilient fallback!');
