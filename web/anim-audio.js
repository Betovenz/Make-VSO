/* Make VSO — procedural sound for the Animation Studio.
 * Sound effects and background music are synthesised with Web Audio, so they work the same in live preview
 * (AudioContext) and in MP4 export (OfflineAudioContext). No sound files are needed.
 *   AnimAudio.scheduleSfx(ctx, dest, events, when0, from)   events: [{t, type, vol}] in timeline seconds
 *   AnimAudio.scheduleMusic(ctx, dest, style, from, to, when0)
 */
(() => {
  'use strict';
  const noiseCache = new WeakMap();
  function noise(ctx) {
    let b = noiseCache.get(ctx);
    if (!b) {
      b = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
      const d = b.getChannelData(0);
      let seed = 12345;
      for (let i = 0; i < d.length; i++) { seed = (seed * 1103515245 + 12345) & 0x7fffffff; d[i] = seed / 0x3fffffff - 1; }
      noiseCache.set(ctx, b);
    }
    return b;
  }
  const env = (ctx, g, at, peak, attack, decay) => {
    g.gain.setValueAtTime(0.0001, at);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0002, peak), at + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, at + attack + decay);
  };
  function tone(ctx, dest, at, { type = 'sine', f0 = 440, f1 = null, dur = 0.2, vol = 0.3, attack = 0.005 }) {
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type; o.frequency.setValueAtTime(f0, at);
    if (f1) o.frequency.exponentialRampToValueAtTime(f1, at + dur);
    env(ctx, g, at, vol, attack, dur);
    o.connect(g).connect(dest); o.start(at); o.stop(at + attack + dur + 0.05);
  }
  function hiss(ctx, dest, at, { dur = 0.2, vol = 0.2, type = 'bandpass', f0 = 1000, f1 = null, q = 1, attack = 0.005 }) {
    const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = noise(ctx); f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f0, at);
    if (f1) f.frequency.exponentialRampToValueAtTime(f1, at + dur);
    env(ctx, g, at, vol, attack, dur);
    s.connect(f).connect(g).connect(dest); s.start(at, Math.random() * 0.5); s.stop(at + attack + dur + 0.05);
  }
  const SFX = {
    hammer(ctx, d, at, v) { [[820, 0.5], [1240, 0.35], [2130, 0.22], [3150, 0.12]].forEach(([f, a]) => tone(ctx, d, at, { f0: f, dur: 0.35, vol: a * v, attack: 0.002 })); hiss(ctx, d, at, { dur: 0.05, vol: 0.5 * v, f0: 3000, q: 0.7 }); },
    step(ctx, d, at, v) { hiss(ctx, d, at, { dur: 0.06, vol: 0.18 * v, type: 'lowpass', f0: 500 }); },
    whoosh(ctx, d, at, v) { hiss(ctx, d, at, { dur: 0.32, vol: 0.32 * v, f0: 400, f1: 2400, q: 1.2, attack: 0.08 }); },
    thud(ctx, d, at, v) { tone(ctx, d, at, { f0: 140, f1: 55, dur: 0.18, vol: 0.6 * v }); hiss(ctx, d, at, { dur: 0.08, vol: 0.25 * v, type: 'lowpass', f0: 900 }); },
    pop(ctx, d, at, v) { tone(ctx, d, at, { f0: 520, f1: 1250, dur: 0.08, vol: 0.35 * v }); },
    ding(ctx, d, at, v) { tone(ctx, d, at, { f0: 1320, dur: 0.45, vol: 0.25 * v }); tone(ctx, d, at, { f0: 1980, dur: 0.3, vol: 0.12 * v }); },
    bling(ctx, d, at, v) { [1046, 1318, 1568, 2093].forEach((f, i) => tone(ctx, d, at + i * 0.06, { f0: f, dur: 0.25, vol: 0.18 * v })); },
    boing(ctx, d, at, v) { const o = ctx.createOscillator(), g = ctx.createGain(), l = ctx.createOscillator(), lg = ctx.createGain(); o.frequency.setValueAtTime(180, at); o.frequency.exponentialRampToValueAtTime(520, at + 0.35); l.frequency.value = 18; lg.gain.value = 40; l.connect(lg).connect(o.frequency); env(ctx, g, at, 0.3 * v, 0.01, 0.4); o.connect(g).connect(d); o.start(at); l.start(at); o.stop(at + 0.5); l.stop(at + 0.5); },
    drip(ctx, d, at, v) { tone(ctx, d, at, { f0: 1400, f1: 380, dur: 0.12, vol: 0.3 * v }); },
    grr(ctx, d, at, v) { const o = ctx.createOscillator(), g = ctx.createGain(), f = ctx.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.value = 85; f.type = 'lowpass'; f.frequency.value = 600; env(ctx, g, at, 0.18 * v, 0.03, 0.45); o.connect(f).connect(g).connect(d); o.start(at); o.stop(at + 0.55); },
    chime(ctx, d, at, v) { [[1568, 0], [2093, 0.12]].forEach(([f, o]) => tone(ctx, d, at + o, { f0: f, dur: 0.6, vol: 0.18 * v })); },
    crunch(ctx, d, at, v) { for (let i = 0; i < 3; i++) hiss(ctx, d, at + i * 0.13, { dur: 0.07, vol: 0.3 * v, f0: 2500, q: 0.8 }); },
    coin(ctx, d, at, v) { tone(ctx, d, at, { type: 'square', f0: 988, dur: 0.07, vol: 0.12 * v }); tone(ctx, d, at + 0.08, { type: 'square', f0: 1319, dur: 0.25, vol: 0.12 * v }); },
    zzz(ctx, d, at, v) { tone(ctx, d, at, { type: 'triangle', f0: 220, f1: 180, dur: 0.6, vol: 0.12 * v, attack: 0.15 }); },
    swoosh_soft(ctx, d, at, v) { hiss(ctx, d, at, { dur: 0.35, vol: 0.14 * v, f0: 2600, f1: 500, q: 0.9, attack: 0.1 }); },
    slam(ctx, d, at, v) { tone(ctx, d, at, { f0: 90, f1: 40, dur: 0.4, vol: 0.7 * v }); hiss(ctx, d, at, { dur: 0.25, vol: 0.35 * v, type: 'lowpass', f0: 1500 }); },
    // electric crackle: a few short bright noise bursts
    zap(ctx, d, at, v) { [0, 0.05, 0.11, 0.16].forEach((o, i) => hiss(ctx, d, at + o, { dur: 0.04, vol: (0.32 - i * 0.05) * v, f0: 3200 + i * 700, q: 2 })); tone(ctx, d, at, { type: 'square', f0: 120, f1: 60, dur: 0.12, vol: 0.08 * v }); },
    // thunder: sharp crack, then a long low rumble
    thunder(ctx, d, at, v) { hiss(ctx, d, at, { dur: 0.12, vol: 0.55 * v, f0: 2500, q: 0.7 }); hiss(ctx, d, at + 0.05, { dur: 1.6, vol: 0.4 * v, type: 'lowpass', f0: 380, f1: 120, attack: 0.08 }); tone(ctx, d, at + 0.04, { f0: 70, f1: 38, dur: 1.2, vol: 0.45 * v }); },
    hum(ctx, d, at, v) { tone(ctx, d, at, { type: 'sawtooth', f0: 110, dur: 0.9, vol: 0.06 * v, attack: 0.15 }); tone(ctx, d, at, { f0: 220, dur: 0.9, vol: 0.05 * v, attack: 0.15 }); }
  };

  function scheduleSfx(ctx, dest, events, when0, from = 0) {
    for (const e of events) {
      if (e.t < from - 0.01 || !SFX[e.type]) continue;
      try { SFX[e.type](ctx, dest, when0 + (e.t - from), e.vol ?? 1); } catch {}
    }
  }

  // ---------------------------------------------------------------- music
  const NOTE = n => 440 * Math.pow(2, (n - 69) / 12);
  const CHORDS = { C: [60, 64, 67], G: [55, 59, 62], Am: [57, 60, 64], F: [53, 57, 60], Dm: [50, 53, 57], E: [52, 56, 59], Bb: [58, 62, 65], Em: [52, 55, 59] };
  const STYLES = {
    fun: { bpm: 112, prog: ['C', 'G', 'Am', 'F'], pluck: 'triangle', drums: true, vol: 1 },
    mystery: { bpm: 80, prog: ['Am', 'F', 'Dm', 'E'], pluck: 'sine', drums: false, vol: 0.9 },
    epic: { bpm: 96, prog: ['Dm', 'Bb', 'F', 'C'], pluck: 'sawtooth', drums: true, vol: 0.9 },
    calm: { bpm: 72, prog: ['C', 'Am', 'F', 'G'], pluck: 'sine', drums: false, vol: 0.8 }
  };
  function scheduleMusic(ctx, dest, style, from, to, when0, padPartial = true) {
    const st = STYLES[style];
    if (!st || to <= from) return;
    const beat = 60 / st.bpm, bar = beat * 4;
    const bus = ctx.createGain(); bus.gain.value = 0.11 * st.vol; bus.connect(dest);
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 2600; lp.connect(bus);
    const at = t => when0 + (t - from);
    for (let b = Math.floor(from / bar); b * bar < to; b++) {
      const t0 = b * bar, chord = CHORDS[st.prog[b % st.prog.length]];
      // pad
      if (t0 + bar > from && (padPartial || t0 >= from)) for (const n of chord) {
        const s = Math.max(t0, from);
        const o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'triangle'; o.frequency.value = NOTE(n);
        g.gain.setValueAtTime(0.0001, at(s)); g.gain.linearRampToValueAtTime(0.16, at(s) + 0.3); g.gain.setValueAtTime(0.16, at(t0 + bar) - 0.15); g.gain.linearRampToValueAtTime(0.0001, at(t0 + bar));
        o.connect(g).connect(lp); o.start(at(s)); o.stop(at(t0 + bar) + 0.05);
      }
      // bass on beats 1 and 3
      for (const k of [0, 2]) { const t = t0 + k * beat; if (t >= from && t < to) tone(ctx, lp, at(t), { f0: NOTE(chord[0] - 24), dur: beat * 1.6, vol: 0.32, attack: 0.01 }); }
      // pluck arpeggio in eighths
      for (let k = 0; k < 8; k++) {
        const t = t0 + k * beat / 2; if (t < from || t >= to) continue;
        const n = chord[[0, 1, 2, 1, 0, 2, 1, 2][k]] + 12;
        tone(ctx, lp, at(t), { type: st.pluck, f0: NOTE(n), dur: beat * 0.45, vol: st.pluck === 'sawtooth' ? 0.07 : 0.14, attack: 0.004 });
      }
      if (st.drums) for (let k = 0; k < 4; k++) {
        const t = t0 + k * beat; if (t < from || t >= to) continue;
        if (k % 2 === 0) tone(ctx, bus, at(t), { f0: 120, f1: 45, dur: 0.16, vol: 0.5 });
        hiss(ctx, bus, at(t + beat / 2), { dur: 0.04, vol: 0.12, type: 'highpass', f0: 7000 });
      }
    }
  }
  const styleForMood = mood => /ลึกลับ|ระทึก|ผี|สยอง/.test(mood || '') ? 'mystery' : /ประวัติ|มหากาพย์|ยิ่งใหญ่/.test(mood || '') ? 'epic' : /ซึ้ง|สาระ|ความรู้/.test(mood || '') ? 'calm' : 'fun';

  window.AnimAudio = { scheduleSfx, scheduleMusic, styleForMood, STYLES: Object.keys(STYLES), SFX: Object.keys(SFX) };
})();
