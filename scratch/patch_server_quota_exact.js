const fs = require('fs');

let py = fs.readFileSync('server.py', 'utf8').replace(/\r\n/g, '\n');

// 1. In synthesize_gemini_tts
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
// Add strict_voice reading near speed_rate
const oldSpeedRate = `speed_rate = (d.get('speed_rate') or '1.15x').strip()
        key = k.get('GEMINI_API_KEY')`;
const newSpeedRate = `speed_rate = (d.get('speed_rate') or '1.15x').strip()
        strict_voice = d.get('strict_voice', False)
        if isinstance(strict_voice, str):
            strict_voice = strict_voice.lower() in ('true', '1', 'yes')
        key = k.get('GEMINI_API_KEY')`;

if (py.includes(oldSpeedRate)) {
  py = py.replace(oldSpeedRate, newSpeedRate);
}

// Pass strict_voice to synthesize_gemini_tts
const oldCall = `wav_bytes, actual_voice, model_used = synthesize_gemini_tts(combined_text, voice_name=raw_voice, api_key=key)`;
const newCall = `wav_bytes, actual_voice, model_used = synthesize_gemini_tts(combined_text, voice_name=raw_voice, api_key=key, strict_voice=strict_voice)`;

if (py.includes(oldCall)) {
  py = py.replace(oldCall, newCall);
}

// In except Exception as ge: add strict_voice return
const oldGe = `            except Exception as ge:
                google_failed = True
                google_err_msg = str(ge)
                print('[Make VSO] Google Gemini TTS error in combined route, falling back:', ge)
                # Try Google Thai Voice first so user still gets a Google voice!`;

const newGe = `            except Exception as ge:
                google_failed = True
                google_err_msg = str(ge)
                print('[Make VSO] Google Gemini TTS error in combined route:', ge)
                if strict_voice:
                    return self.send_json({
                        'error': f'เสียง {raw_voice} หมดโควตา (Google AI Quota Exceeded)',
                        'quota_exhausted': True,
                        'voice_name': raw_voice
                    }, 429)
                # Try Google Thai Voice first so user still gets a Google voice!`;

if (py.includes(oldGe)) {
  py = py.replace(oldGe, newGe);
}

fs.writeFileSync('server.py', py, 'utf8');
console.log('Successfully patched server.py with strict_voice handling!');
