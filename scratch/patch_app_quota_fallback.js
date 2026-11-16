const fs = require('fs');

let js = fs.readFileSync('web/app.js', 'utf8').replace(/\r\n/g, '\n');

const startCreationIdx = js.indexOf('async function startDropClipCreation()');

const oldStage2 = `    // 2. PROCESS EACH VARIATION
    for (let i = 0; i < variations.length; i++) {
      const v = variations[i];
      const stepPct = Math.round(15 + (i / variations.length) * 80);

      // Stage 2: Voice & Subtitles
      setDropClipStage(2, stepPct, \`[\${v.version_name}] กำลังสังเคราะห์เสียงพากย์ (\${v.voice_name}) และซับไตเติล...\`);

      const ttsRes = await fetch('/api/video/generate-voice-subtitles', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text: v.script_text,
          topic: v.header_top,
          duration: targetDuration,
          voice_name: v.voice_name,
          tone_style: voiceTone,
          speed_rate: voiceSpeed,
          narration_mode: 'continuous',
          language: 'th'
        })
      });

      if (!ttsRes.ok) {
        const tErr = await ttsRes.json().catch(() => ({}));
        throw new Error(tErr.error || \`Voice synthesis failed for \${v.version_name}\`);
      }

      const ttsData = await ttsRes.json();`;

const newStage2 = `    // Multi-voice quota exhaustion tracker
    const exhaustedVoices = new Set();

    // 2. PROCESS EACH VARIATION
    for (let i = 0; i < variations.length; i++) {
      const v = variations[i];
      const stepPct = Math.round(15 + (i / variations.length) * 80);

      // Stage 2: Voice & Subtitles with multi-voice quota fallback
      let availableVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
      if (!availableVoices.length) {
        // All selected voices have run out of quota!
        const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียงภาษาไทยอื่น)\`;
        alert(alertMsg);
        toast(\`⚠️ เสียงพากย์ทั้งหมดหมดโควตาแล้ว\`);
        throw new Error('QUOTA_ALL_EXHAUSTED');
      }

      // Determine starting candidate voice from available selected voices
      let targetVoice = v.voice_name;
      if (!targetVoice || exhaustedVoices.has(targetVoice) || !availableVoices.includes(targetVoice)) {
        targetVoice = availableVoices[i % availableVoices.length];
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

        if (exhaustedVoices.has(targetVoice) || !availableVoices.includes(targetVoice)) {
          targetVoice = availableVoices[0];
        }

        setDropClipStage(2, stepPct, \`[\${v.version_name}] กำลังสังเคราะห์เสียงพากย์ (\${targetVoice}) และซับไตเติล...\`);

        try {
          const ttsRes = await fetch('/api/video/generate-voice-subtitles', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              text: v.script_text,
              topic: v.header_top,
              duration: targetDuration,
              voice_name: targetVoice,
              tone_style: voiceTone,
              speed_rate: voiceSpeed,
              narration_mode: 'continuous',
              language: 'th',
              strict_voice: true
            })
          });

          if (!ttsRes.ok) {
            const errJson = await ttsRes.json().catch(() => ({}));
            const isQuota = (ttsRes.status === 429) || errJson.quota_exhausted || 
                            (errJson.error && (errJson.error.includes('QUOTA') || errJson.error.includes('429') || errJson.error.toLowerCase().includes('quota') || errJson.error.includes('ResourceExhausted')));
            if (isQuota) {
              console.warn(\`[DropClip] Voice '\${targetVoice}' quota exhausted, marking as exhausted.\`);
              exhaustedVoices.add(targetVoice);
              const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
              if (nextVoices.length > 0) {
                toast(\`⚠️ เสียง \${targetVoice} หมดโควตา สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
                targetVoice = nextVoices[0];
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
            exhaustedVoices.add(targetVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(\`⚠️ เสียง \${targetVoice} หมดโควตา สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
              targetVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) หมดโควตาแล้วครับ\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์\`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }

          synthesizeSuccess = true;
          v.voice_name = targetVoice; // Update variation with actual successful voice
        } catch (callErr) {
          if (callErr.message === 'QUOTA_ALL_EXHAUSTED') {
            throw callErr;
          }
          const isQuota = callErr.message && (callErr.message.includes('QUOTA') || callErr.message.includes('429') || callErr.message.toLowerCase().includes('quota') || callErr.message.includes('ResourceExhausted'));
          if (isQuota) {
            exhaustedVoices.add(targetVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(\`⚠️ เสียง \${targetVoice} หมดโควตา สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
              targetVoice = nextVoices[0];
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

if (!js.includes(oldStage2)) {
  console.error('Could not find oldStage2 in web/app.js');
  process.exit(1);
}

js = js.replace(oldStage2, newStage2);

// Update catch block
const oldCatch = `  } catch (err) {
    console.error('Drop clip error:', err);
    toast(\`เกิดข้อผิดพลาด: \${err.message}\`);
    if (statusBadge) {
      statusBadge.textContent = 'เกิดข้อผิดพลาด';
      statusBadge.className = 'batch-summary-badge';
    }
  }`;

const newCatch = `  } catch (err) {
    console.error('Drop clip error:', err);
    if (err.message === 'QUOTA_ALL_EXHAUSTED') {
      toast('⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกหมดโควตาแล้ว');
      if (statusBadge) {
        statusBadge.textContent = 'เสียงพากย์หมดโควตา';
        statusBadge.className = 'batch-summary-badge';
      }
    } else {
      toast(\`เกิดข้อผิดพลาด: \${err.message}\`);
      if (statusBadge) {
        statusBadge.textContent = 'เกิดข้อผิดพลาด';
        statusBadge.className = 'batch-summary-badge';
      }
    }
  }`;

if (js.includes(oldCatch)) {
  js = js.replace(oldCatch, newCatch);
}

fs.writeFileSync('web/app.js', js, 'utf8');
console.log('Successfully updated web/app.js with multi-voice quota fallback handling!');
