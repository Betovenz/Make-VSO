const fs = require('fs');

let js = fs.readFileSync('web/app.js', 'utf8').replace(/\r\n/g, '\n');

const startBatchIdx = js.indexOf('async function startBatchClipCreation()');

// 1. Add exhaustedVoices tracker before loop
const oldBeforeLoop = `  const completedClips = [];

  try {
    for (let i = 0; i < selectedItems.length; i++) {`;

const newBeforeLoop = `  const completedClips = [];
  // Multi-voice quota exhaustion tracker for Menu 4 Batch
  const exhaustedVoices = new Set();

  try {
    for (let i = 0; i < selectedItems.length; i++) {`;

if (!js.includes(oldBeforeLoop)) {
  console.error('Could not find oldBeforeLoop in web/app.js');
  process.exit(1);
}
js = js.replace(oldBeforeLoop, newBeforeLoop);

// 2. Replace Stage 3 & 4 voice synthesis in startBatchClipCreation
const oldStageVoice = `      // STAGE 3 & 4: SCRIPT & VOICE
      setBatchItemStage(i, 'script', \`กำลังเรียบเรียงบทพากย์วิดีโอ (\${options.duration} วินาที)...\`);
      await new Promise(r => setTimeout(r, 150));

      setBatchItemStage(i, 'voice', \`กำลังสร้างเสียงพากย์ (\${curVoice}) และซับไตเติล 2 ชั้น...\`);
      const ttsRes = await fetch('/api/video/generate-voice-subtitles', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text: item.content || item.topic,
          topic: item.topic,
          duration: options.duration,
          voice_name: curVoice,
          tone_style: options.voiceTone,
          emotion: options.emotion,
          speed_rate: options.voiceSpeed,
          narration_mode: options.narrationMode,
          language: options.language
        })
      });

      if (!ttsRes.ok) {
        const tErr = await ttsRes.json().catch(() => ({}));
        throw new Error(tErr.error || \`Voice synthesis failed (\${ttsRes.status})\`);
      }

      const ttsData = await ttsRes.json();`;

const newStageVoice = `      // STAGE 3 & 4: SCRIPT & VOICE with multi-voice quota fallback
      setBatchItemStage(i, 'script', \`กำลังเรียบเรียงบทพากย์วิดีโอ (\${options.duration} วินาที)...\`);
      await new Promise(r => setTimeout(r, 150));

      let availableVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
      if (!availableVoices.length) {
        const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียงภาษาไทยอื่น)\`;
        alert(alertMsg);
        toast(\`⚠️ เสียงพากย์ทั้งหมดหมดโควตาแล้ว\`);
        throw new Error('QUOTA_ALL_EXHAUSTED');
      }

      let activeVoice = curVoice;
      if (!activeVoice || exhaustedVoices.has(activeVoice) || !availableVoices.includes(activeVoice)) {
        activeVoice = availableVoices[i % availableVoices.length];
      }

      let ttsData = null;
      let synthesizeSuccess = false;

      while (!synthesizeSuccess) {
        availableVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
        if (!availableVoices.length) {
          const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียงภาษาไทยอื่น)\`;
          alert(alertMsg);
          toast(\`⚠️ เสียงพากย์ทั้งหมดหมดโควตาแล้ว\`);
          throw new Error('QUOTA_ALL_EXHAUSTED');
        }

        if (exhaustedVoices.has(activeVoice) || !availableVoices.includes(activeVoice)) {
          activeVoice = availableVoices[0];
        }

        setBatchItemStage(i, 'voice', \`กำลังสร้างเสียงพากย์ (\${activeVoice}) และซับไตเติล 2 ชั้น...\`);

        try {
          const ttsRes = await fetch('/api/video/generate-voice-subtitles', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              text: item.content || item.topic,
              topic: item.topic,
              duration: options.duration,
              voice_name: activeVoice,
              tone_style: options.voiceTone,
              emotion: options.emotion,
              speed_rate: options.voiceSpeed,
              narration_mode: options.narrationMode,
              language: options.language,
              strict_voice: true
            })
          });

          if (!ttsRes.ok) {
            const errJson = await ttsRes.json().catch(() => ({}));
            const isQuota = (ttsRes.status === 429) || errJson.quota_exhausted || 
                            (errJson.error && (errJson.error.includes('QUOTA') || errJson.error.includes('429') || errJson.error.toLowerCase().includes('quota') || errJson.error.includes('ResourceExhausted')));
            if (isQuota) {
              console.warn(\`[Batch] Voice '\${activeVoice}' quota exhausted, marking as exhausted.\`);
              exhaustedVoices.add(activeVoice);
              const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
              if (nextVoices.length > 0) {
                toast(\`⚠️ เสียง \${activeVoice} หมดโควตา สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
                activeVoice = nextVoices[0];
                continue;
              } else {
                const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์\`;
                alert(alertMsg);
                throw new Error('QUOTA_ALL_EXHAUSTED');
              }
            }
            throw new Error(errJson.error || \`Voice synthesis failed (\${ttsRes.status})\`);
          }

          ttsData = await ttsRes.json();
          if (ttsData.quota_exhausted) {
            exhaustedVoices.add(activeVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(\`⚠️ เสียง \${activeVoice} หมดโควตา สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
              activeVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์\`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }

          synthesizeSuccess = true;
          item.voice = activeVoice;
          curVoice = activeVoice;
        } catch (callErr) {
          if (callErr.message === 'QUOTA_ALL_EXHAUSTED') {
            throw callErr;
          }
          const isQuota = callErr.message && (callErr.message.includes('QUOTA') || callErr.message.includes('429') || callErr.message.toLowerCase().includes('quota') || callErr.message.includes('ResourceExhausted'));
          if (isQuota) {
            exhaustedVoices.add(activeVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(\`⚠️ เสียง \${activeVoice} หมดโควตา สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
              activeVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์\`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }
          throw callErr;
        }
      }`;

if (!js.includes(oldStageVoice)) {
  console.error('Could not find oldStageVoice in web/app.js');
  process.exit(1);
}
js = js.replace(oldStageVoice, newStageVoice);

// 3. Update catch block in startBatchClipCreation
const oldBatchCatch = `  } catch (err) {
    console.error('Batch creation error:', err);
    toast(\`เกิดข้อผิดพลาดในการสร้างวิดีโอชุด: \${err.message}\`);
    const activeIdx = batchDashboardItems.findIndex(x => x.status === 'active');
    if (activeIdx >= 0) {
      batchDashboardItems[activeIdx].status = 'failed';
      batchDashboardItems[activeIdx].error = err.message;
      renderBatchDashboard();
    }
  }`;

const newBatchCatch = `  } catch (err) {
    console.error('Batch creation error:', err);
    if (err.message === 'QUOTA_ALL_EXHAUSTED') {
      toast('⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกหมดโควตาแล้ว');
    } else {
      toast(\`เกิดข้อผิดพลาดในการสร้างวิดีโอชุด: \${err.message}\`);
    }
    const activeIdx = batchDashboardItems.findIndex(x => x.status === 'active');
    if (activeIdx >= 0) {
      batchDashboardItems[activeIdx].status = 'failed';
      batchDashboardItems[activeIdx].error = (err.message === 'QUOTA_ALL_EXHAUSTED') ? 'เสียงพากย์ทั้งหมดหมดโควตา' : err.message;
      renderBatchDashboard();
    }
  }`;

if (!js.includes(oldBatchCatch)) {
  console.error('Could not find oldBatchCatch in web/app.js');
  process.exit(1);
}
js = js.replace(oldBatchCatch, newBatchCatch);

fs.writeFileSync('web/app.js', js, 'utf8');
console.log('Successfully updated Menu 4 Batch in web/app.js with multi-voice quota fallback!');
