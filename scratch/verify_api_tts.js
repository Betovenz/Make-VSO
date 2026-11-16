const http = require('http');

async function testVoice(voiceName) {
  const payload = JSON.stringify({
    text: "สวัสดีครับ นี่คือการทดสอบเสียงพากย์ " + voiceName + " ใน Make VSO ครับผม",
    voice_name: voiceName,
    tone_style: "fast_crisp",
    speed_rate: "1.15x"
  });

  return new Promise((resolve, reject) => {
    const req = http.request({
      hostname: '127.0.0.1',
      port: 8765,
      path: '/api/video/tts',
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Content-Length': Buffer.byteLength(payload)
      }
    }, res => {
      let body = '';
      res.on('data', c => body += c);
      res.on('end', () => {
        try {
          const json = JSON.parse(body);
          resolve(json);
        } catch (e) {
          reject(new Error(body));
        }
      });
    });
    req.on('error', reject);
    req.write(payload);
    req.end();
  });
}

(async () => {
  for (const v of ['Puck', 'Aoede', 'Kore', 'Fenrir', 'Charon']) {
    try {
      const res = await testVoice(v);
      console.log(`Voice [${v}]: engine="${res.engine}", voice_name="${res.voice_name}", audio_len=${res.audio_base64 ? res.audio_base64.length : 0}`);
    } catch (e) {
      console.error(`Voice [${v}] failed:`, e.message);
    }
  }
})();
