(() => {
  const SEASONS = ["spring", "summer", "monsoon", "autumn"];
  const SEASON_AUDIO = {
    spring: {
      pad: [146.83, 220.00], notes: [293.66, 329.63, 369.99, 440.00, 493.88, 587.33],
      filterType: "lowpass", cutoff: 340, q: 0.5, airGain: 0.022, padGain: 0.022,
      chimeMin: 2400, chimeMax: 4600, delayTime: 0.38, delayFeedback: 0.28, chimeDecay: 2.8, oscType: "triangle", surfGain: 0,
    },
    summer: {
      pad: [130.81, 196.00], notes: [261.63, 329.63, 392.00, 493.88, 587.33],
      filterType: "lowpass", cutoff: 480, q: 0.6, airGain: 0.032, padGain: 0.024,
      chimeMin: 2900, chimeMax: 5400, delayTime: 0.38, delayFeedback: 0.28, chimeDecay: 2.8, oscType: "triangle", surfGain: 0,
    },
    monsoon: {
      pad: [110.00, 164.81], notes: [220.00, 261.63, 293.66, 329.63, 392.00, 440.00],
      filterType: "bandpass", cutoff: 760, q: 0.65, airGain: 0.088, padGain: 0.020,
      chimeMin: 2100, chimeMax: 4200, delayTime: 0.42, delayFeedback: 0.30, chimeDecay: 2.9, oscType: "triangle", surfGain: 0,
    },
    autumn: {
      pad: [174.61, 261.63], notes: [349.23, 392.00, 440.00, 523.25, 587.33],
      filterType: "bandpass", cutoff: 520, q: 1.05, airGain: 0.044, padGain: 0.022,
      chimeMin: 2700, chimeMax: 5000, delayTime: 0.38, delayFeedback: 0.28, chimeDecay: 2.8, oscType: "triangle", surfGain: 0,
    },
  };

  const BIOME_AUDIO = {
    delhi: {
      voice: "sitar", pad: [146.83, 220.00], notes: [293.66, 329.63, 369.99, 440.00, 493.88, 554.37, 587.33],
      motif: [0, 2, 3], filterType: "lowpass", cutoff: 340, q: 0.5, airGain: 0.020, padGain: 0.022,
      chimeMin: 1900, chimeMax: 3400, delayTime: 0.36, delayFeedback: 0.30, chimeDecay: 2.6, surfGain: 0,
    },
    himalayas: {
      voice: "bowl", pad: [110.00, 164.81], notes: [220.00, 261.63, 293.66, 329.63, 392.00, 440.00, 523.25],
      motif: [0, 3, 4], filterType: "bandpass", cutoff: 660, q: 0.95, airGain: 0.052, padGain: 0.024,
      chimeMin: 2100, chimeMax: 3800, delayTime: 0.54, delayFeedback: 0.44, chimeDecay: 4.1, surfGain: 0.015,
    },
    coast: {
      voice: "marimba", pad: [87.31, 130.81], notes: [261.63, 293.66, 349.23, 392.00, 440.00, 523.25, 587.33],
      motif: [0, 2, 4], filterType: "lowpass", cutoff: 430, q: 0.45, airGain: 0.054, padGain: 0.020,
      chimeMin: 1600, chimeMax: 2900, delayTime: 0.32, delayFeedback: 0.25, chimeDecay: 1.7, surfGain: 0.042,
    },
    nyc: {
      voice: "rhodes", pad: [130.81, 155.56], notes: [261.63, 311.13, 392.00, 466.16, 587.33, 622.25],
      motif: [0, 2, 3], filterType: "lowpass", cutoff: 270, q: 0.7, airGain: 0.022, padGain: 0.025,
      chimeMin: 1800, chimeMax: 3200, delayTime: 0.30, delayFeedback: 0.26, chimeDecay: 2.3, surfGain: 0,
    },
    moon: {
      voice: "cosmos", pad: [55.00, 82.41], notes: [440.00, 659.25, 830.61, 987.77, 1318.51],
      motif: [0, 1, 2], filterType: "lowpass", cutoff: 140, q: 0.35, airGain: 0.0006, padGain: 0.024,
      chimeMin: 2200, chimeMax: 4100, delayTime: 0.66, delayFeedback: 0.50, chimeDecay: 4.4, surfGain: 0,
    },
    tokyo: {
      voice: "koto", pad: [146.83, 220.00], notes: [293.66, 311.13, 392.00, 440.00, 466.16, 587.33, 622.25],
      motif: [4, 3, 0], filterType: "bandpass", cutoff: 700, q: 0.75, airGain: 0.028, padGain: 0.019,
      chimeMin: 1300, chimeMax: 2300, delayTime: 0.28, delayFeedback: 0.34, chimeDecay: 1.8, surfGain: 0,
    },
    thar: {
      voice: "desert", pad: [110.00, 164.81], notes: [220.00, 233.08, 277.18, 293.66, 329.63, 349.23, 440.00],
      motif: [2, 1, 0], filterType: "bandpass", cutoff: 520, q: 1.15, airGain: 0.044, padGain: 0.024,
      chimeMin: 1650, chimeMax: 3000, delayTime: 0.44, delayFeedback: 0.33, chimeDecay: 2.4, surfGain: 0.016,
    },
    mariana: {
      voice: "sonar", pad: [49.00, 73.42], notes: [523.25, 783.99, 1046.50, 1318.51],
      motif: [2, 0], filterType: "lowpass", cutoff: 150, q: 0.4, airGain: 0.018, padGain: 0.030,
      chimeMin: 2400, chimeMax: 4400, delayTime: 0.60, delayFeedback: 0.48, chimeDecay: 4.5, surfGain: 0.018,
    },
  };

  let currentSeason = document.documentElement.getAttribute("data-season");
  if (!SEASONS.includes(currentSeason)) currentSeason = "spring";
  let currentBiome = null;

  let soundOn = false;
  try { soundOn = localStorage.getItem("sound") === "on"; } catch (_) {}

  let audioCtx = null, masterGain = null, airFilter = null, airGain = null, surfLfoGain = null;
  let padOscA = null, padOscB = null, padGain = null, noiseBuffer = null, chimeDelay = null, delayFeedback = null;
  let chimeTimer = null, introChimeTimer = null, suspendTimer = null, lastTickAt = 0, lastSpeedNorm = 0;

  const btn = document.getElementById("sound-toggle");

  function activeProfile() {
    if (currentBiome && BIOME_AUDIO[currentBiome]) return BIOME_AUDIO[currentBiome];
    return SEASON_AUDIO[currentSeason] || SEASON_AUDIO.spring;
  }

  function makePinkNoise(ctx) {
    const len = ctx.sampleRate * 3;
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const out = buf.getChannelData(0);
    let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
    for (let i = 0; i < len; i++) {
      const w = Math.random() * 2 - 1;
      b0 = 0.99886 * b0 + w * 0.0555179;
      b1 = 0.99332 * b1 + w * 0.0750759;
      b2 = 0.96900 * b2 + w * 0.1538520;
      b3 = 0.86650 * b3 + w * 0.3104856;
      b4 = 0.55000 * b4 + w * 0.5329522;
      b5 = -0.7616 * b5 - w * 0.0168980;
      out[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.045;
      b6 = w * 0.115926;
    }
    return buf;
  }

  function ensureAudio() {
    if (audioCtx) return audioCtx;
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    audioCtx = new Ctx();
    noiseBuffer = makePinkNoise(audioCtx);

    const comp = audioCtx.createDynamicsCompressor();
    comp.threshold.value = -10;
    comp.ratio.value = 3;
    comp.connect(audioCtx.destination);

    masterGain = audioCtx.createGain();
    masterGain.gain.value = 0.0001;
    masterGain.connect(comp);

    chimeDelay = audioCtx.createDelay(1.0);
    chimeDelay.delayTime.value = 0.38;
    const delayFilter = audioCtx.createBiquadFilter();
    delayFilter.type = "lowpass";
    delayFilter.frequency.value = 1080;
    delayFeedback = audioCtx.createGain();
    delayFeedback.gain.value = 0.28;
    const delayWet = audioCtx.createGain();
    delayWet.gain.value = 0.38;
    chimeDelay.connect(delayFilter);
    delayFilter.connect(delayFeedback);
    delayFeedback.connect(chimeDelay);
    delayFilter.connect(delayWet);
    delayWet.connect(masterGain);

    const noiseSrc = audioCtx.createBufferSource();
    noiseSrc.buffer = noiseBuffer;
    noiseSrc.loop = true;
    airFilter = audioCtx.createBiquadFilter();
    airGain = audioCtx.createGain();
    airGain.gain.value = 0.02;
    noiseSrc.connect(airFilter);
    airFilter.connect(airGain);
    airGain.connect(masterGain);
    noiseSrc.start();

    const surfLfo = audioCtx.createOscillator();
    surfLfo.frequency.value = 0.11;
    surfLfoGain = audioCtx.createGain();
    surfLfoGain.gain.value = 0;
    surfLfo.connect(surfLfoGain);
    surfLfoGain.connect(airGain.gain);
    surfLfo.start();

    const padFilter = audioCtx.createBiquadFilter();
    padFilter.type = "lowpass";
    padFilter.frequency.value = 380;
    padGain = audioCtx.createGain();
    padGain.gain.value = 0.02;
    padOscA = audioCtx.createOscillator();
    padOscB = audioCtx.createOscillator();
    padOscA.type = "sine";
    padOscB.type = "triangle";
    const oscBGain = audioCtx.createGain();
    oscBGain.gain.value = 0.32;
    padOscA.connect(padFilter);
    padOscB.connect(oscBGain);
    oscBGain.connect(padFilter);
    padFilter.connect(padGain);
    padGain.connect(masterGain);
    padOscA.start();
    padOscB.start();

    syncSoundProfile(true);
    return audioCtx;
  }

  function syncSoundProfile(immediate) {
    if (!audioCtx) return;
    const cfg = activeProfile();
    const now = audioCtx.currentTime;
    const tc = immediate ? 0.02 : 0.45;
    const airScale = currentBiome === "moon" ? 0.004 : 0.026;
    airFilter.type = cfg.filterType;
    airFilter.frequency.setTargetAtTime(cfg.cutoff + lastSpeedNorm * 160, now, tc);
    airFilter.Q.setTargetAtTime(cfg.q, now, tc);
    airGain.gain.setTargetAtTime(cfg.airGain + lastSpeedNorm * airScale, now, tc);
    surfLfoGain.gain.setTargetAtTime(cfg.surfGain || 0, now, tc);
    padOscA.frequency.setTargetAtTime(cfg.pad[0], now, tc);
    padOscB.frequency.setTargetAtTime(cfg.pad[1], now, tc);
    padGain.gain.setTargetAtTime(cfg.padGain, now, tc);
    if (chimeDelay && delayFeedback) {
      chimeDelay.delayTime.setTargetAtTime(cfg.delayTime || 0.38, now, tc);
      delayFeedback.gain.setTargetAtTime(cfg.delayFeedback || 0.28, now, tc);
    }
  }

  function setSpeed(speedNorm) {
    if (!audioCtx || !soundOn) return;
    if (Math.abs(speedNorm - lastSpeedNorm) < 0.03 && speedNorm !== 0) return;
    lastSpeedNorm = speedNorm;
    const cfg = activeProfile();
    const now = audioCtx.currentTime;
    const airScale = currentBiome === "moon" ? 0.004 : 0.026;
    airFilter.frequency.setTargetAtTime(cfg.cutoff + speedNorm * 160, now, 0.18);
    airGain.gain.setTargetAtTime(cfg.airGain + speedNorm * airScale, now, 0.18);
  }

  function playVoiceNote(freq, delayOffset, cfg, peak) {
    if (!audioCtx || !soundOn) return;
    const voice = cfg.voice || "chime";
    const t0 = audioCtx.currentTime + (delayOffset || 0);
    const decay = cfg.chimeDecay || 2.8;
    const osc = audioCtx.createOscillator();
    const overtone = audioCtx.createOscillator();
    const filter = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    const og = audioCtx.createGain();

    if (voice === "koto") {
      osc.type = "triangle";
      overtone.type = "sawtooth";
      overtone.frequency.setValueAtTime(freq * 2, t0);
      og.gain.value = 0.16;
      filter.type = "lowpass";
      filter.frequency.setValueAtTime(2400, t0);
      filter.frequency.exponentialRampToValueAtTime(420, t0 + 0.35);
      osc.frequency.setValueAtTime(freq * 0.992, t0);
      osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.035);
    } else if (voice === "desert") {
      osc.type = "triangle";
      overtone.type = "sine";
      overtone.frequency.setValueAtTime(freq * 1.5, t0);
      og.gain.value = 0.18;
      filter.type = "bandpass";
      filter.frequency.setValueAtTime(freq * 2.1, t0);
      filter.Q.value = 1.4;
      osc.frequency.setValueAtTime(freq * 0.975, t0);
      osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.06);
    } else if (voice === "cosmos") {
      osc.type = "sine";
      overtone.type = "sine";
      overtone.frequency.setValueAtTime(freq * 3, t0);
      og.gain.value = 0.14;
      filter.type = "lowpass";
      filter.frequency.setValueAtTime(3200, t0);
      osc.frequency.setValueAtTime(freq, t0);
    } else if (voice === "sonar") {
      osc.type = "sine";
      overtone.type = "sine";
      overtone.frequency.setValueAtTime(freq * 0.5, t0);
      og.gain.value = 0.20;
      filter.type = "lowpass";
      filter.frequency.setValueAtTime(1750, t0);
      osc.frequency.setValueAtTime(freq, t0);
    } else if (voice === "bowl") {
      osc.type = "sine";
      overtone.type = "sine";
      overtone.frequency.setValueAtTime(freq * 2.756, t0);
      og.gain.value = 0.18;
      filter.type = "lowpass";
      filter.frequency.setValueAtTime(1600, t0);
      osc.frequency.setValueAtTime(freq, t0);
    } else if (voice === "marimba") {
      osc.type = "sine";
      overtone.type = "triangle";
      overtone.frequency.setValueAtTime(freq * 4, t0);
      og.gain.value = 0.12;
      filter.type = "lowpass";
      filter.frequency.setValueAtTime(1650, t0);
      filter.frequency.exponentialRampToValueAtTime(380, t0 + 0.18);
      osc.frequency.setValueAtTime(freq, t0);
    } else if (voice === "rhodes") {
      osc.type = "sine";
      overtone.type = "triangle";
      overtone.frequency.setValueAtTime(freq * 1.498, t0);
      og.gain.value = 0.28;
      filter.type = "lowpass";
      filter.frequency.setValueAtTime(1350, t0);
      osc.frequency.setValueAtTime(freq, t0);
    } else {
      osc.type = cfg.oscType || "triangle";
      overtone.type = "sine";
      overtone.frequency.setValueAtTime(freq * 2, t0);
      og.gain.value = voice === "sitar" ? 0.30 : 0.22;
      filter.type = "lowpass";
      filter.frequency.setValueAtTime(voice === "sitar" ? 1900 : 1450, t0);
      filter.frequency.exponentialRampToValueAtTime(420, t0 + 0.55);
      osc.frequency.setValueAtTime(freq, t0);
    }

    const atk = voice === "bowl" ? 0.065 : (voice === "koto" || voice === "marimba") ? 0.008 : 0.024;
    const amp = peak || (voice === "sonar" ? 0.038 : 0.034);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(amp, t0 + atk);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + decay);

    osc.connect(filter);
    overtone.connect(og);
    og.connect(filter);
    filter.connect(g);
    g.connect(masterGain);
    if (chimeDelay) g.connect(chimeDelay);
    osc.start(t0);
    overtone.start(t0);
    osc.stop(t0 + decay + 0.12);
    overtone.stop(t0 + decay + 0.12);
  }

  function triggerChime() {
    if (!audioCtx || !soundOn || document.hidden) return;
    const cfg = activeProfile();
    const notes = cfg.notes;
    const idx = Math.floor(Math.random() * notes.length);
    playVoiceNote(notes[idx], 0, cfg, 0.034);
    if (cfg.voice === "koto" || cfg.voice === "desert" || cfg.voice === "marimba") {
      const nextIdx = (idx + (Math.random() < 0.5 ? 1 : -1) + notes.length) % notes.length;
      playVoiceNote(notes[nextIdx], cfg.voice === "koto" ? 0.14 : 0.20, cfg, 0.025);
    } else if (cfg.voice === "cosmos" && Math.random() < 0.65) {
      const fifthIdx = (idx + 1) % notes.length;
      playVoiceNote(notes[fifthIdx], 0.24, cfg, 0.024);
    }
  }

  function playBiomeSignature(cfg) {
    if (!audioCtx || !soundOn || document.hidden || !cfg || !cfg.motif) return;
    cfg.motif.forEach((nIdx, step) => {
      const freq = cfg.notes[nIdx % cfg.notes.length];
      playVoiceNote(freq, 0.04 + step * 0.15, cfg, 0.036);
    });
  }

  function scheduleChime() {
    clearTimeout(chimeTimer);
    if (!soundOn) return;
    const cfg = activeProfile();
    const wait = cfg.chimeMin + Math.random() * (cfg.chimeMax - cfg.chimeMin);
    chimeTimer = setTimeout(() => { triggerChime(); scheduleChime(); }, wait);
  }

  function startPlayback(playImmediateChime) {
    clearTimeout(suspendTimer);
    const ctx = ensureAudio();
    if (!ctx) { soundOn = false; syncSoundBtn(); return false; }
    if (ctx.state === "suspended") ctx.resume().catch(() => {});
    syncSoundProfile(false);
    masterGain.gain.setTargetAtTime(0.88, ctx.currentTime, 0.35);
    scheduleChime();
    if (playImmediateChime) {
      clearTimeout(introChimeTimer);
      introChimeTimer = setTimeout(() => {
        const cfg = activeProfile();
        if (cfg.motif) playBiomeSignature(cfg);
        else triggerChime();
      }, 280);
    }
    return true;
  }

  function stopPlayback() {
    clearTimeout(chimeTimer);
    clearTimeout(introChimeTimer);
    if (audioCtx && masterGain) {
      masterGain.gain.setTargetAtTime(0.0001, audioCtx.currentTime, 0.12);
      suspendTimer = setTimeout(() => {
        if (!soundOn && audioCtx && audioCtx.state === "running") audioCtx.suspend().catch(() => {});
      }, 450);
    }
  }

  function playBell() {
    if (!audioCtx || !soundOn) return;
    const now = audioCtx.currentTime;
    const freqs = currentBiome === "moon" ? [880.0, 1318.5] : [1174.66, 2349.32];
    freqs.forEach((freq, idx) => {
      const osc = audioCtx.createOscillator(), g = audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(freq, now);
      g.gain.setValueAtTime(0.0001, now);
      g.gain.linearRampToValueAtTime(idx === 0 ? 0.026 : 0.01, now + 0.006);
      g.gain.exponentialRampToValueAtTime(0.0001, now + (idx === 0 ? 0.55 : 0.3));
      osc.connect(g); g.connect(masterGain);
      osc.start(now); osc.stop(now + 0.6);
    });
  }

  function playHop(biome) {
    if (!audioCtx || !soundOn) return;
    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator(), g = audioCtx.createGain();
    const f0 = biome === "mariana" ? 130 : biome === "moon" ? 210 : 190;
    const f1 = biome === "mariana" ? 240 : biome === "moon" ? 390 : 350;
    osc.type = "sine";
    osc.frequency.setValueAtTime(f0, now);
    osc.frequency.exponentialRampToValueAtTime(f1, now + 0.09);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(0.025, now + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.12);
    osc.connect(g); g.connect(masterGain);
    osc.start(now); osc.stop(now + 0.14);
  }

  function playLand(impactVel, biome) {
    if (!audioCtx || !soundOn) return;
    const scale = Math.min(1, Math.max(0.22, Math.abs(impactVel || 150) / 240));
    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator(), g = audioCtx.createGain();
    const startF = biome === "moon" || biome === "mariana" ? 88 : 132;
    osc.type = "sine";
    osc.frequency.setValueAtTime(startF, now);
    osc.frequency.exponentialRampToValueAtTime(42, now + 0.09);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(0.032 * scale, now + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.11);
    osc.connect(g); g.connect(masterGain);
    osc.start(now); osc.stop(now + 0.12);
  }

  function playMilestone(biome) {
    if (!audioCtx || !soundOn) return;
    const now = audioCtx.currentTime;
    const notes = biome === "mariana" ? [523.25, 783.99] : biome === "moon" ? [659.25, 987.77] : [587.33, 880.0];
    notes.forEach((f, idx) => {
      const osc = audioCtx.createOscillator(), g = audioCtx.createGain();
      const t0 = now + idx * 0.07;
      osc.type = "triangle";
      osc.frequency.setValueAtTime(f, t0);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(0.03, t0 + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.42);
      osc.connect(g); g.connect(masterGain);
      if (chimeDelay) g.connect(chimeDelay);
      osc.start(t0); osc.stop(t0 + 0.45);
    });
  }

  function playSpokeTick() {
    if (!audioCtx || !soundOn || !noiseBuffer) return;
    const nowMs = performance.now();
    if (nowMs - lastTickAt < 45) return;
    lastTickAt = nowMs;
    const now = audioCtx.currentTime;
    const src = audioCtx.createBufferSource();
    src.buffer = noiseBuffer;
    const hp = audioCtx.createBiquadFilter();
    hp.type = "highpass";
    hp.frequency.value = 1500;
    const g = audioCtx.createGain();
    g.gain.setValueAtTime(0.03, now);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.022);
    src.connect(hp); hp.connect(g); g.connect(masterGain);
    src.start(now, Math.random() * 1.5, 0.025);
  }

  function playRipple() {
    if (!audioCtx || !soundOn) return;
    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator(), g = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(460, now);
    osc.frequency.exponentialRampToValueAtTime(810, now + 0.065);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(0.02, now + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.09);
    osc.connect(g); g.connect(masterGain);
    osc.start(now); osc.stop(now + 0.1);
  }

  function playKiteFlutter() {
    if (!audioCtx || !soundOn || !noiseBuffer) return;
    const now = audioCtx.currentTime;
    const src = audioCtx.createBufferSource();
    src.buffer = noiseBuffer;
    const bp = audioCtx.createBiquadFilter();
    bp.type = "bandpass";
    bp.frequency.value = 1150;
    bp.Q.value = 1.6;
    const g = audioCtx.createGain();
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(0.045, now + 0.015);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.11);
    src.connect(bp); bp.connect(g); g.connect(masterGain);
    src.start(now, Math.random() * 1.5, 0.12);
  }

  function syncSoundBtn() {
    if (!btn) return;
    btn.classList.toggle("is-on", soundOn);
    btn.setAttribute("aria-pressed", soundOn ? "true" : "false");
    btn.title = soundOn ? "Mute soundscape (M)" : "Play soundscape (M)";
  }

  function persistSound() {
    try { localStorage.setItem("sound", soundOn ? "on" : "off"); } catch (_) {}
  }

  let waitingForGesture = false;
  function clearGestureArm() {
    if (!waitingForGesture) return;
    waitingForGesture = false;
    window.removeEventListener("pointerdown", onFirstGesture, true);
    window.removeEventListener("keydown", onFirstGesture, true);
  }
  function onFirstGesture(e) {
    clearGestureArm();
    if (!soundOn) return;
    if (btn && btn.contains(e.target)) return;
    if (e.type === "keydown" && (e.key === "m" || e.key === "M")) return;
    startPlayback(false);
  }

  function toggle() {
    clearGestureArm();
    soundOn = !soundOn;
    persistSound();
    if (soundOn) startPlayback(true);
    else stopPlayback();
    syncSoundBtn();
  }

  function setSeason(name) {
    if (!SEASONS.includes(name)) return;
    currentSeason = name;
    if (!currentBiome) syncSoundProfile(false);
  }

  function setBiome(name) {
    if (!BIOME_AUDIO[name]) { currentBiome = null; syncSoundProfile(false); return; }
    if (currentBiome === name) return;
    currentBiome = name;
    syncSoundProfile(false);
    if (soundOn) {
      if (!audioCtx) {
        startPlayback(true);
      } else {
        if (audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
        clearTimeout(introChimeTimer);
        introChimeTimer = setTimeout(() => {
          const cfg = activeProfile();
          if (cfg.motif) playBiomeSignature(cfg);
          else triggerChime();
        }, 160);
        scheduleChime();
      }
    }
  }

  syncSoundBtn();
  if (soundOn) {
    waitingForGesture = true;
    window.addEventListener("pointerdown", onFirstGesture, true);
    window.addEventListener("keydown", onFirstGesture, true);
  }
  if (btn) {
    btn.addEventListener("click", (e) => { e.stopPropagation(); toggle(); });
  }
  document.addEventListener("visibilitychange", () => {
    if (!audioCtx || !soundOn) return;
    if (document.hidden) {
      clearTimeout(chimeTimer);
      if (audioCtx.state === "running") audioCtx.suspend().catch(() => {});
    } else {
      if (audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
      scheduleChime();
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA" || e.target.isContentEditable)) return;
    if (e.key === "m" || e.key === "M") toggle();
  });

  window.SiteSound = {
    toggle,
    isOn: () => soundOn,
    getBiome: () => currentBiome,
    getVoice: () => activeProfile().voice || "chime",
    setSeason,
    setBiome,
    setSpeed,
    playBell,
    playHop,
    playLand,
    playMilestone,
    playSpokeTick,
    playRipple,
    playKiteFlutter,
  };
})();
