// CodeQuest Procedural Web Audio Synthesizer (Zero external MP3 bloat, instant tactile feedback)
(function () {
  let ctx = null;
  let muted = false;

  function ensureCtx() {
    if (muted) return null;
    if (!ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return null;
      ctx = new AudioCtx();
    }
    if (ctx.state === "suspended") ctx.resume().catch(() => {});
    return ctx;
  }

  function tone(freq, dur, type, vol, slideTo) {
    const c = ensureCtx();
    if (!c) return;
    const osc = c.createOscillator();
    const gain = c.createGain();
    osc.type = type || "sine";
    osc.frequency.setValueAtTime(freq, c.currentTime);
    if (slideTo) {
      osc.frequency.exponentialRampToValueAtTime(slideTo, c.currentTime + dur);
    }
    gain.gain.setValueAtTime(vol || 0.08, c.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.0001, c.currentTime + dur);
    osc.connect(gain);
    gain.connect(c.destination);
    osc.start();
    osc.stop(c.currentTime + dur);
  }

  window.CQSound = {
    isMuted: () => muted,
    toggleMute: () => { muted = !muted; return muted; },
    key: () => tone(520 + Math.random() * 90, 0.035, "triangle", 0.045),
    step: () => tone(310, 0.08, "sine", 0.06, 440),
    laser: () => tone(780, 0.11, "sawtooth", 0.045, 220),
    error: () => tone(175, 0.18, "sawtooth", 0.065, 110),
    beacon: () => {
      tone(523.25, 0.12, "sine", 0.08);
      setTimeout(() => tone(659.25, 0.14, "sine", 0.08), 80);
      setTimeout(() => tone(783.99, 0.22, "sine", 0.09), 160);
    },
    win: () => {
      [523.25, 659.25, 783.99, 1046.5].forEach((f, idx) => {
        setTimeout(() => tone(f, 0.24, "triangle", 0.09), idx * 95);
      });
    },
  };
})();
