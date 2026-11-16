const fs = require('fs');

let py = fs.readFileSync('server.py', 'utf8').replace(/\r\n/g, '\n');

// 1. Update synthesize_gemini_tts signature and add strict_voice check
const oldSig = `def synthesize_gemini_tts(text: str, voice_name: str = 'Puck', api_key: str = None):`;
const newSig = `def synthesize_gemini_tts(text: str, voice_name: str = 'Puck', api_key: str = None, strict_voice: bool = False):`;

if (py.includes(oldSig)) {
  py = py.replace(oldSig, newSig);
}

const oldFailBlock = `    # If Google AI models completely fail, fallback to Microsoft Edge Neural (natural voice) instead of robotic gTTS
    print(f"[Make VSO] Google AI REST models failed, falling back to Microsoft Edge Neural...")`;

const newFailBlock = `    if strict_voice:
        raise Exception(f"VOICE_QUOTA_EXHAUSTED:{selected_voice}")

    # If Google AI models completely fail, fallback to Microsoft Edge Neural (natural voice) instead of robotic gTTS
    print(f"[Make VSO] Google AI REST models failed, falling back to Microsoft Edge Neural...")`;

if (py.includes(oldFailBlock)) {
  py = py.replace(oldFailBlock, newFailBlock);
}

// 2. In video_generate_voice_and_subtitles
const startFuncIdx = py.indexOf('def video_generate_voice_and_subtitles');
const idxStart = py.indexOf('is_gemini_voice = raw_voice in GEMINI_VOICES', startFuncIdx);
const idxEnd = py.indexOf("engine_label = f'Microsoft Edge Neural ({actual_voice})'", idxStart) + "engine_label = f'Microsoft Edge Neural ({actual_voice})'".length;

console.log('Found video_generate block:', idxStart !== -1, idxEnd > idxStart);

const newAudioSection = `strict_voice = d.get('strict_voice', False)
        if isinstance(strict_voice, str):
            strict_voice = strict_voice.lower() in ('true', '1', 'yes')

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
                if strict_voice:
                    return self.send_json({
                        'error': f'เสียง Google Thai Voice ไม่สามารถสังเคราะห์ได้',
                        'quota_exhausted': True,
                        'voice_name': raw_voice
                    }, 429)

        if not audio_b64 and (is_gemini_voice or (enable_google and raw_voice in GEMINI_VOICES)) and key:
            try:
                wav_bytes, actual_voice, model_used = synthesize_gemini_tts(combined_text, voice_name=raw_voice, api_key=key, strict_voice=strict_voice)
                audio_b64 = base64.b64encode(wav_bytes).decode('utf-8')
                mime_type = 'audio/wav'
                engine_label = f'Google AI Live Voice ({actual_voice})'
            except Exception as ge:
                google_failed = True
                google_err_msg = str(ge)
                print('[Make VSO] Google Gemini TTS error in combined route:', ge)
                if strict_voice:
                    return self.send_json({
                        'error': f'เสียง {raw_voice} หมดโควตา (Google AI Quota Exceeded)',
                        'quota_exhausted': True,
                        'voice_name': raw_voice
                    }, 429)

                # Try Google Thai Voice first so user still gets a Google voice!
                try:
                    mp3_bytes, actual_voice = synthesize_google_gtts(combined_text)
                    audio_b64 = base64.b64encode(mp3_bytes).decode('utf-8')
                    mime_type = 'audio/mpeg'
                    fallback_notice = 'โควตาฟรี Google AI Live Voice (10 ครั้ง/วัน) เต็มแล้ว ระบบจึงสลับใช้เสียง Google Thai Voice แทนอัตโนมัติ เพื่อให้ได้เสียง Google ตามที่เลือก'
                    engine_label = 'Google Thai Voice [สลับจาก Google AI โควตาฟรี 10 ครั้ง/วันเต็ม]'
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
            try:
                mp3_bytes, actual_voice = synthesize_edge_tts(combined_text, voice_name=edge_voice, rate=rate)
                if mp3_bytes:
                    audio_b64 = base64.b64encode(mp3_bytes).decode('utf-8')
                    mime_type = 'audio/mpeg'
                    engine_label = f'Microsoft Edge Neural ({actual_voice})'
            except Exception as ee:
                print('[Make VSO] Edge TTS error in generate:', ee)
                if strict_voice:
                    return self.send_json({
                        'error': f'เสียง {raw_voice} ไม่สามารถสร้างได้',
                        'quota_exhausted': True,
                        'voice_name': raw_voice
                    }, 429)`;

py = py.slice(0, idxStart) + newAudioSection + py.slice(idxEnd);
fs.writeFileSync('server.py', py, 'utf8');
console.log('Successfully updated server.py!');
