const fs = require('fs');

let code = fs.readFileSync('web/app.js', 'utf8');

// Update Menu 4 block
const oldMenu4Block = `          if (!ttsRes.ok) {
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
          }`;

const newMenu4Block = `          if (!ttsRes.ok) {
            const errJson = await ttsRes.json().catch(() => ({}));
            const isQuota = (ttsRes.status === 429) || errJson.quota_exhausted || errJson.both_models_failed ||
                            (errJson.error && (errJson.error.includes('QUOTA') || errJson.error.includes('429') || errJson.error.includes('ไม่ตอบสนอง') || errJson.error.toLowerCase().includes('quota') || errJson.error.includes('ResourceExhausted')));
            if (isQuota) {
              console.warn(\`[Batch] Voice '\${activeVoice}' not responding or quota exhausted, marking as exhausted.\`);
              exhaustedVoices.add(activeVoice);
              const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
              if (nextVoices.length > 0) {
                toast(\`⚠️ เสียง \${activeVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
                activeVoice = nextVoices[0];
                continue;
              } else {
                const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียง Microsoft Edge)\`;
                alert(alertMsg);
                throw new Error('QUOTA_ALL_EXHAUSTED');
              }
            }
            throw new Error(errJson.error || \`Voice synthesis failed (\${ttsRes.status})\`);
          }

          ttsData = await ttsRes.json();
          if (ttsData.quota_exhausted || ttsData.both_models_failed) {
            exhaustedVoices.add(activeVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(\`⚠️ เสียง \${activeVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
              activeVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์\`;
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
          const isQuota = callErr.message && (callErr.message.includes('QUOTA') || callErr.message.includes('429') || callErr.message.includes('ไม่ตอบสนอง') || callErr.message.toLowerCase().includes('quota') || callErr.message.includes('ResourceExhausted'));
          if (isQuota) {
            exhaustedVoices.add(activeVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(\`⚠️ เสียง \${activeVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
              activeVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์\`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }`;

// Update Menu 5 block
const oldMenu5Block = `          if (!ttsRes.ok) {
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
          }`;

const newMenu5Block = `          if (!ttsRes.ok) {
            const errJson = await ttsRes.json().catch(() => ({}));
            const isQuota = (ttsRes.status === 429) || errJson.quota_exhausted || errJson.both_models_failed ||
                            (errJson.error && (errJson.error.includes('QUOTA') || errJson.error.includes('429') || errJson.error.includes('ไม่ตอบสนอง') || errJson.error.toLowerCase().includes('quota') || errJson.error.includes('ResourceExhausted')));
            if (isQuota) {
              console.warn(\`[DropClip] Voice '\${targetVoice}' not responding or quota exhausted, marking as exhausted.\`);
              exhaustedVoices.add(targetVoice);
              const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
              if (nextVoices.length > 0) {
                toast(\`⚠️ เสียง \${targetVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
                targetVoice = nextVoices[0];
                continue;
              } else {
                const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์ (เช่น Google Thai Voice หรือเสียง Microsoft Edge)\`;
                alert(alertMsg);
                throw new Error('QUOTA_ALL_EXHAUSTED');
              }
            }
            throw new Error(errJson.error || \`Voice synthesis failed (\${ttsRes.status})\`);
          }

          ttsData = await ttsRes.json();
          if (ttsData.quota_exhausted || ttsData.both_models_failed) {
            exhaustedVoices.add(targetVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(\`⚠️ เสียง \${targetVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
              targetVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์\`;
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
          const isQuota = callErr.message && (callErr.message.includes('QUOTA') || callErr.message.includes('429') || callErr.message.includes('ไม่ตอบสนอง') || callErr.message.toLowerCase().includes('quota') || callErr.message.includes('ResourceExhausted'));
          if (isQuota) {
            exhaustedVoices.add(targetVoice);
            const nextVoices = checkedVoices.filter(vc => !exhaustedVoices.has(vc));
            if (nextVoices.length > 0) {
              toast(\`⚠️ เสียง \${targetVoice} ไม่ตอบสนองทั้งคู่ สลับไปใช้เสียง \${nextVoices[0]} ที่เลือกไว้แทน...\`);
              targetVoice = nextVoices[0];
              continue;
            } else {
              const alertMsg = \`⚠️ เสียงพากย์ทั้งหมดที่คุณเลือกไว้ (\${checkedVoices.join(', ')}) ไม่ตอบสนองทั้ง 2 โมเดล (gemini-3.8-flash-lite-tts และ gemini-3.1-flash-tts-preview หรือหมดโควตา)\\n\\nกรุณารอสักครู่ หรือเลือกเสียงอื่นเพิ่มเติมในตัวเลือกเสียงพากย์\`;
              alert(alertMsg);
              throw new Error('QUOTA_ALL_EXHAUSTED');
            }
          }`;

let normalized = code.replace(/\r\n/g, '\n');
if (!normalized.includes(oldMenu4Block)) {
  console.error('Could not find oldMenu4Block');
  process.exit(1);
}
normalized = normalized.replace(oldMenu4Block, newMenu4Block);

if (!normalized.includes(oldMenu5Block)) {
  console.error('Could not find oldMenu5Block');
  process.exit(1);
}
normalized = normalized.replace(oldMenu5Block, newMenu5Block);

fs.writeFileSync('web/app.js', normalized, 'utf8');
console.log('Successfully updated web/app.js with exact two-model alert and fallback logic!');
