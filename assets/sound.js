(() => {
  const SEASONS = ["spring", "summer", "monsoon", "autumn"];
  const SEASON_AUDIO = {
    spring: {
      voice: "chime", bpm: 64, swing: 0,
      pad: [146.83, 220.00, 293.66],
      chords: [
        { pad: [146.83, 220.00, 329.63], bass: 73.42, tones: [293.66, 369.99, 440.00, 587.33] },
        { pad: [196.00, 246.94, 329.63], bass: 98.00, tones: [329.63, 392.00, 493.88, 587.33] },
        { pad: [164.81, 246.94, 369.99], bass: 82.41, tones: [329.63, 392.00, 493.88, 659.25] },
        { pad: [110.00, 164.81, 277.18], bass: 110.00, tones: [293.66, 329.63, 440.00, 554.37] },
      ],
      filterType: "lowpass", cutoff: 340, q: 0.5, airGain: 0.016, padGain: 0.022,
      delayTime: 0.40, delayFeedback: 0.30, reverbMix: 0.34, surfGain: 0,
    },
    summer: {
      voice: "chime", bpm: 68, swing: 0,
      pad: [130.81, 196.00, 293.66],
      chords: [
        { pad: [130.81, 196.00, 293.66], bass: 65.41, tones: [261.63, 329.63, 392.00, 523.25] },
        { pad: [174.61, 261.63, 329.63], bass: 87.31, tones: [261.63, 329.63, 440.00, 587.33] },
        { pad: [146.83, 220.00, 329.63], bass: 73.42, tones: [293.66, 349.23, 440.00, 523.25] },
        { pad: [196.00, 246.94, 349.23], bass: 98.00, tones: [293.66, 392.00, 493.88, 587.33] },
      ],
      filterType: "lowpass", cutoff: 460, q: 0.6, airGain: 0.022, padGain: 0.024,
      delayTime: 0.38, delayFeedback: 0.28, reverbMix: 0.32, surfGain: 0,
    },
    monsoon: {
      voice: "chime", bpm: 62, swing: 0,
      pad: [110.00, 164.81, 261.63],
      chords: [
        { pad: [110.00, 164.81, 261.63], bass: 55.00, tones: [220.00, 261.63, 329.63, 392.00] },
        { pad: [146.83, 220.00, 329.63], bass: 73.42, tones: [261.63, 293.66, 392.00, 440.00] },
        { pad: [130.81, 196.00, 293.66], bass: 65.41, tones: [220.00, 261.63, 329.63, 440.00] },
        { pad: [164.81, 246.94, 293.66], bass: 82.41, tones: [246.94, 293.66, 392.00, 493.88] },
      ],
      filterType: "bandpass", cutoff: 760, q: 0.65, airGain: 0.072, padGain: 0.020,
      delayTime: 0.44, delayFeedback: 0.34, reverbMix: 0.38, surfGain: 0,
    },
    autumn: {
      voice: "chime", bpm: 60, swing: 0,
      pad: [174.61, 261.63, 329.63],
      chords: [
        { pad: [174.61, 261.63, 329.63], bass: 87.31, tones: [349.23, 440.00, 523.25, 659.25] },
        { pad: [146.83, 220.00, 329.63], bass: 73.42, tones: [329.63, 392.00, 440.00, 587.33] },
        { pad: [130.81, 196.00, 293.66], bass: 65.41, tones: [293.66, 392.00, 440.00, 523.25] },
        { pad: [164.81, 246.94, 349.23], bass: 82.41, tones: [293.66, 349.23, 440.00, 587.33] },
      ],
      filterType: "bandpass", cutoff: 520, q: 1.05, airGain: 0.032, padGain: 0.022,
      delayTime: 0.40, delayFeedback: 0.30, reverbMix: 0.34, surfGain: 0,
    },
  };

  // Keep exact expected getVoice() tokens while delivering deeply distinct musical engines
  const BIOME_AUDIO = {
    nyc: {
      // Late-night smoky Manhattan jazz: Dm9 -> G13 -> Cmaj9 -> A7alt, walking upright bass, brushed swing ride
      voice: "rhodes", bpm: 94, swing: 0.24,
      pad: [146.83, 220.00, 261.63],
      chords: [
        { pad: [146.83, 220.00, 261.63], chord: [261.63, 329.63, 349.23, 440.00], walk: [73.42, 87.31, 110.00, 123.47], tones: [293.66, 349.23, 415.30, 440.00, 523.25, 587.33] },
        { pad: [123.47, 174.61, 220.00], chord: [246.94, 329.63, 349.23, 440.00], walk: [98.00, 123.47, 146.83, 87.31], tones: [293.66, 349.23, 392.00, 493.88, 587.33, 659.25] },
        { pad: [130.81, 196.00, 246.94], chord: [246.94, 293.66, 329.63, 392.00], walk: [65.41, 82.41, 98.00, 110.00], tones: [293.66, 329.63, 392.00, 493.88, 523.25, 659.25] },
        { pad: [110.00, 196.00, 261.63], chord: [233.08, 277.18, 329.63, 392.00], walk: [110.00, 82.41, 98.00, 69.30], tones: [261.63, 311.13, 349.23, 440.00, 523.25, 622.25] },
      ],
      filterType: "lowpass", cutoff: 260, q: 0.6, airGain: 0.012, padGain: 0.016,
      delayTime: 0.26, delayFeedback: 0.20, reverbMix: 0.28, surfGain: 0,
    },
    moon: {
      // Expansive Zero-G Lunar cosmos: F#m11 -> Dmaj7#11 -> Aadd9 -> E6sus4, floating Lydian shimmer & Apollo telemetry
      voice: "cosmos", bpm: 60, swing: 0,
      pad: [92.50, 185.00, 277.18],
      chords: [
        { pad: [92.50, 185.00, 277.18], chord: [277.18, 369.99, 493.88, 659.25], bass: 46.25, tones: [440.00, 554.37, 659.25, 830.61, 987.77, 1318.51] },
        { pad: [73.42, 146.83, 277.18], chord: [277.18, 369.99, 440.00, 622.25], bass: 73.42, tones: [440.00, 622.25, 659.25, 830.61, 1108.73, 1318.51] },
        { pad: [110.00, 164.81, 246.94], chord: [246.94, 329.63, 440.00, 554.37], bass: 55.00, tones: [493.88, 554.37, 659.25, 880.00, 1108.73, 1318.51] },
        { pad: [82.41, 164.81, 246.94], chord: [277.18, 329.63, 440.00, 659.25], bass: 41.20, tones: [440.00, 554.37, 739.99, 830.61, 987.77, 1244.51] },
      ],
      filterType: "lowpass", cutoff: 145, q: 0.4, airGain: 0.0004, padGain: 0.032,
      delayTime: 0.62, delayFeedback: 0.46, reverbMix: 0.56, surfGain: 0,
    },
    mariana: {
      // Creepy Hadal Abyss: tritone/minor-2nd pressure drones, hull creaks, bowed whale moans, cavernous sonar
      voice: "sonar", bpm: 54, swing: 0,
      pad: [41.20, 61.74, 87.31],
      chords: [
        { pad: [41.20, 58.27, 87.31], bass: 41.20, groan: [116.54, 110.00], tones: [349.23, 369.99, 523.25, 739.99] },
        { pad: [43.65, 61.74, 92.50], bass: 43.65, groan: [123.47, 116.54], tones: [329.63, 349.23, 493.88, 698.46] },
        { pad: [38.89, 55.00, 82.41], bass: 38.89, groan: [110.00, 103.83], tones: [311.13, 329.63, 466.16, 659.25] },
        { pad: [41.20, 55.00, 87.31], bass: 41.20, groan: [103.83, 98.00], tones: [369.99, 392.00, 554.37, 783.99] },
      ],
      filterType: "lowpass", cutoff: 130, q: 0.5, airGain: 0.018, padGain: 0.036,
      delayTime: 0.58, delayFeedback: 0.50, reverbMix: 0.60, surfGain: 0.012,
    },
    delhi: {
      // Dusk Raag Yaman: Tanpura 4-string cycle (Pa-Sa'-Sa'-Sa), sitar meend slides, soft tabla pulse
      voice: "sitar", bpm: 80, swing: 0,
      pad: [146.83, 220.00, 293.66],
      chords: [
        { pad: [146.83, 220.00, 293.66], tanpura: [220.00, 293.66, 293.66, 146.83], tones: [293.66, 329.63, 369.99, 415.30, 440.00, 493.88, 554.37, 587.33] },
        { pad: [146.83, 220.00, 369.99], tanpura: [220.00, 293.66, 293.66, 146.83], tones: [329.63, 369.99, 415.30, 440.00, 493.88, 554.37, 587.33, 659.25] },
      ],
      filterType: "lowpass", cutoff: 340, q: 0.5, airGain: 0.014, padGain: 0.020,
      delayTime: 0.36, delayFeedback: 0.28, reverbMix: 0.36, surfGain: 0,
    },
    himalayas: {
      // Ladakhi Monastery & Alpine Pass: monk drone, singing bowls, sparse mountain bansuri flute
      voice: "bowl", bpm: 58, swing: 0,
      pad: [110.00, 164.81, 220.00],
      chords: [
        { pad: [110.00, 164.81, 261.63], bass: 55.00, tones: [220.00, 261.63, 293.66, 329.63, 392.00, 440.00, 523.25] },
        { pad: [146.83, 220.00, 293.66], bass: 73.42, tones: [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33] },
        { pad: [130.81, 196.00, 261.63], bass: 65.41, tones: [220.00, 261.63, 329.63, 392.00, 440.00, 523.25, 659.25] },
        { pad: [110.00, 164.81, 293.66], bass: 55.00, tones: [220.00, 261.63, 293.66, 329.63, 392.00, 440.00] },
      ],
      filterType: "bandpass", cutoff: 640, q: 0.9, airGain: 0.044, padGain: 0.024,
      delayTime: 0.52, delayFeedback: 0.42, reverbMix: 0.50, surfGain: 0.014,
    },
    coast: {
      // Konkan Sea Headlands: rhythmic ocean surf swell + warm marimba ostinato & Fmaj7->Dm9->Bbmaj7->C6 chords
      voice: "marimba", bpm: 88, swing: 0.06,
      pad: [87.31, 130.81, 220.00],
      chords: [
        { pad: [87.31, 174.61, 220.00], chord: [261.63, 329.63, 349.23, 440.00], bass: 87.31, tones: [261.63, 329.63, 349.23, 440.00, 523.25, 587.33] },
        { pad: [73.42, 146.83, 220.00], chord: [261.63, 329.63, 349.23, 440.00], bass: 73.42, tones: [293.66, 349.23, 440.00, 523.25, 587.33, 659.25] },
        { pad: [116.54, 174.61, 261.63], chord: [233.08, 293.66, 349.23, 440.00], bass: 58.27, tones: [233.08, 293.66, 349.23, 440.00, 523.25, 587.33] },
        { pad: [130.81, 196.00, 261.63], chord: [261.63, 329.63, 392.00, 440.00], bass: 65.41, tones: [261.63, 293.66, 329.63, 392.00, 440.00, 523.25] },
      ],
      filterType: "lowpass", cutoff: 430, q: 0.45, airGain: 0.042, padGain: 0.020,
      delayTime: 0.34, delayFeedback: 0.26, reverbMix: 0.35, surfGain: 0.034,
    },
    tokyo: {
      // Midnight Rainy Tokyo: Hirajoshi scale koto cascades, warm lo-fi neon Rhodes/pad, rain hiss & rim groove
      voice: "koto", bpm: 78, swing: 0.08,
      pad: [164.81, 246.94, 293.66],
      chords: [
        { pad: [164.81, 246.94, 293.66], chord: [246.94, 293.66, 329.63, 392.00], bass: 82.41, tones: [329.63, 349.23, 440.00, 493.88, 523.25, 659.25] },
        { pad: [130.81, 196.00, 246.94], chord: [246.94, 329.63, 392.00, 493.88], bass: 65.41, tones: [329.63, 392.00, 440.00, 493.88, 523.25, 659.25] },
        { pad: [110.00, 196.00, 261.63], chord: [246.94, 261.63, 329.63, 392.00], bass: 55.00, tones: [261.63, 329.63, 349.23, 440.00, 523.25, 659.25] },
        { pad: [123.47, 164.81, 246.94], chord: [220.00, 246.94, 329.63, 369.99], bass: 61.74, tones: [293.66, 329.63, 349.23, 440.00, 493.88, 659.25] },
      ],
      filterType: "bandpass", cutoff: 780, q: 0.70, airGain: 0.036, padGain: 0.020,
      delayTime: 0.30, delayFeedback: 0.34, reverbMix: 0.40, surfGain: 0,
    },
    thar: {
      // Sam Dunes Twilight: Phrygian Dominant / Hijaz (A-Bb-C#-D-E-F-G), Oud double-plucks & duff frame-drum
      voice: "desert", bpm: 84, swing: 0,
      pad: [110.00, 164.81, 220.00],
      chords: [
        { pad: [110.00, 164.81, 277.18], bass: 55.00, tones: [220.00, 233.08, 277.18, 293.66, 329.63, 349.23, 392.00, 440.00] },
        { pad: [116.54, 174.61, 293.66], bass: 58.27, tones: [233.08, 277.18, 293.66, 349.23, 392.00, 440.00, 466.16] },
        { pad: [98.00, 146.83, 233.08], bass: 49.00, tones: [220.00, 233.08, 293.66, 329.63, 349.23, 392.00, 440.00] },
        { pad: [110.00, 164.81, 277.18], bass: 55.00, tones: [220.00, 233.08, 277.18, 293.66, 329.63, 349.23, 440.00] },
      ],
      filterType: "bandpass", cutoff: 500, q: 1.1, airGain: 0.034, padGain: 0.024,
      delayTime: 0.44, delayFeedback: 0.34, reverbMix: 0.42, surfGain: 0.015,
    },
  };

  let currentSeason = document.documentElement.getAttribute("data-season");
  if (!SEASONS.includes(currentSeason)) currentSeason = "spring";
  let currentBiome = null;

  let soundOn = false;
  try { soundOn = localStorage.getItem("sound") === "on"; } catch (_) {}

  let audioCtx = null, masterGain = null, airFilter = null, airGain = null, surfLfoGain = null;
  let padOscA = null, padOscB = null, padOscC = null, padFilter = null, padGain = null;
  let noiseBuffer = null, revHP = null, reverbNode = null, reverbReturn = null;
  let chimeDelay = null, delayFeedback = null, delayWetNode = null;
  let voiceBus = null, voiceRevBus = null;
  let stepTimer = null, introTimer = null, suspendTimer = null, delayRestoreTimer = null;
  let lastTickAt = 0, lastHopAt = 0, lastLandAt = 0, lastRippleAt = 0, lastSpeedNorm = 0;
  let stepIdx = 0, seqGen = 0;

  const btn = document.getElementById("sound-toggle");

  function activeProfile() {
    if (currentBiome && BIOME_AUDIO[currentBiome]) return BIOME_AUDIO[currentBiome];
    return SEASON_AUDIO[currentSeason] || SEASON_AUDIO.spring;
  }

  function clearSequencer() {
    seqGen += 1;
    clearTimeout(stepTimer);
    clearTimeout(introTimer);
    stepTimer = null;
    introTimer = null;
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

  function makeReverbIR(ctx) {
    const dur = 1.9;
    const len = Math.floor(ctx.sampleRate * dur);
    const buf = ctx.createBuffer(2, len, ctx.sampleRate);
    for (let ch = 0; ch < 2; ch++) {
      const data = buf.getChannelData(ch);
      for (let i = 0; i < len; i++) {
        const t = i / len;
        const fade = Math.min(1, i / (ctx.sampleRate * 0.018));
        data[i] = (Math.random() * 2 - 1) * Math.pow(1 - t, 3.0) * fade;
      }
    }
    return buf;
  }

  function rotateVoiceBus(fadeOld) {
    if (!audioCtx || !masterGain) return;
    const now = audioCtx.currentTime;
    const oldDry = voiceBus;
    const oldRev = voiceRevBus;
    if (fadeOld && oldDry) {
      oldDry.gain.setTargetAtTime(0.0001, now, 0.035);
      if (oldRev) oldRev.gain.setTargetAtTime(0.0001, now, 0.035);
      setTimeout(() => {
        try { oldDry.disconnect(); } catch (_) {}
        try { if (oldRev) oldRev.disconnect(); } catch (_) {}
      }, 220);
      if (delayWetNode && delayFeedback) {
        clearTimeout(delayRestoreTimer);
        delayWetNode.gain.setTargetAtTime(0.0001, now, 0.02);
        delayFeedback.gain.setTargetAtTime(0.0001, now, 0.02);
        const cfg = activeProfile();
        delayRestoreTimer = setTimeout(() => {
          if (!audioCtx) return;
          const t = audioCtx.currentTime;
          delayFeedback.gain.setTargetAtTime(cfg.delayFeedback || 0.24, t, 0.08);
          delayWetNode.gain.setTargetAtTime(0.24, t, 0.08);
        }, 260);
      }
    }
    const nextDry = audioCtx.createGain();
    nextDry.gain.setValueAtTime(fadeOld ? 0.0001 : 1, now);
    if (fadeOld) nextDry.gain.setTargetAtTime(1, now + 0.02, 0.04);
    nextDry.connect(masterGain);

    const nextRev = audioCtx.createGain();
    nextRev.gain.setValueAtTime(fadeOld ? 0.0001 : 1, now);
    if (fadeOld) nextRev.gain.setTargetAtTime(1, now + 0.02, 0.04);
    if (revHP) nextRev.connect(revHP);

    voiceBus = nextDry;
    voiceRevBus = nextRev;
  }

  function connectPan(node, panVal, dryGain, wetSend) {
    const dryDest = voiceBus || masterGain;
    const revDest = voiceRevBus || revHP || reverbNode;
    if (audioCtx.createStereoPanner && Math.abs(panVal) > 0.01) {
      const p = audioCtx.createStereoPanner();
      p.pan.value = Math.max(-0.85, Math.min(0.85, panVal));
      node.connect(p);
      p.connect(dryDest);
      if (revDest && wetSend > 0) {
        const wg = audioCtx.createGain();
        wg.gain.value = wetSend;
        p.connect(wg);
        wg.connect(revDest);
      }
    } else {
      node.connect(dryDest);
      if (revDest && wetSend > 0) {
        const wg = audioCtx.createGain();
        wg.gain.value = wetSend;
        node.connect(wg);
        wg.connect(revDest);
      }
    }
    if (dryGain !== undefined) { /* kept simple via caller gain */ }
  }

  function ensureAudio() {
    if (audioCtx) return audioCtx;
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    audioCtx = new Ctx();
    noiseBuffer = makePinkNoise(audioCtx);

    const comp = audioCtx.createDynamicsCompressor();
    comp.threshold.value = -14;
    comp.knee.value = 18;
    comp.ratio.value = 3.5;
    comp.connect(audioCtx.destination);

    masterGain = audioCtx.createGain();
    masterGain.gain.value = 0.0001;
    masterGain.connect(comp);

    revHP = audioCtx.createBiquadFilter();
    revHP.type = "highpass";
    revHP.frequency.value = 190;
    reverbNode = audioCtx.createConvolver();
    reverbNode.buffer = makeReverbIR(audioCtx);
    const revLP = audioCtx.createBiquadFilter();
    revLP.type = "lowpass";
    revLP.frequency.value = 2500;
    reverbReturn = audioCtx.createGain();
    reverbReturn.gain.value = 0.34;
    revHP.connect(reverbNode);
    reverbNode.connect(revLP);
    revLP.connect(reverbReturn);
    reverbReturn.connect(masterGain);

    rotateVoiceBus(false);

    chimeDelay = audioCtx.createDelay(1.0);
    chimeDelay.delayTime.value = 0.38;
    const delayFilter = audioCtx.createBiquadFilter();
    delayFilter.type = "lowpass";
    delayFilter.frequency.value = 1200;
    delayFeedback = audioCtx.createGain();
    delayFeedback.gain.value = 0.24;
    delayWetNode = audioCtx.createGain();
    delayWetNode.gain.value = 0.24;
    chimeDelay.connect(delayFilter);
    delayFilter.connect(delayFeedback);
    delayFeedback.connect(chimeDelay);
    delayFilter.connect(delayWetNode);
    delayWetNode.connect(masterGain);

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
    surfLfo.frequency.value = 0.13;
    surfLfoGain = audioCtx.createGain();
    surfLfoGain.gain.value = 0;
    surfLfo.connect(surfLfoGain);
    surfLfoGain.connect(airGain.gain);
    surfLfo.start();

    padFilter = audioCtx.createBiquadFilter();
    padFilter.type = "lowpass";
    padFilter.frequency.value = 420;
    const padLfo = audioCtx.createOscillator();
    padLfo.frequency.value = 0.085;
    const padLfoGain = audioCtx.createGain();
    padLfoGain.gain.value = 110;
    padLfo.connect(padLfoGain);
    padLfoGain.connect(padFilter.frequency);
    padLfo.start();

    padGain = audioCtx.createGain();
    padGain.gain.value = 0.022;
    padOscA = audioCtx.createOscillator();
    padOscB = audioCtx.createOscillator();
    padOscC = audioCtx.createOscillator();
    padOscA.type = "sine";
    padOscB.type = "triangle";
    padOscC.type = "sine";
    const oscBGain = audioCtx.createGain();
    oscBGain.gain.value = 0.35;
    const oscCGain = audioCtx.createGain();
    oscCGain.gain.value = 0.26;
    padOscA.connect(padFilter);
    padOscB.connect(oscBGain);
    oscBGain.connect(padFilter);
    padOscC.connect(oscCGain);
    oscCGain.connect(padFilter);
    padFilter.connect(padGain);
    padGain.connect(masterGain);
    padOscA.start();
    padOscB.start();
    padOscC.start();

    syncSoundProfile(true);
    if (audioCtx.addEventListener) {
      audioCtx.addEventListener("statechange", () => {
        if (!soundOn || !audioCtx) return;
        if (audioCtx.state === "running") clearResumeArm();
        else if (!document.hidden && !waitingForGesture) armResumeFallback();
      });
    }
    return audioCtx;
  }

  function applyPadChord(freqs, immediate) {
    if (!audioCtx || !freqs || !freqs.length) return;
    const now = audioCtx.currentTime;
    const tc = immediate ? 0.03 : 0.65;
    padOscA.frequency.setTargetAtTime(freqs[0], now, tc);
    padOscB.frequency.setTargetAtTime(freqs[1] || freqs[0] * 1.5, now, tc);
    padOscC.frequency.setTargetAtTime(freqs[2] || freqs[0] * 2.0, now, tc);
  }

  function syncSoundProfile(immediate) {
    if (!audioCtx) return;
    const cfg = activeProfile();
    const now = audioCtx.currentTime;
    const tc = immediate ? 0.02 : 0.45;
    const airScale = currentBiome === "moon" ? 0.002 : currentBiome === "coast" ? 0.035 : 0.024;
    airFilter.type = cfg.filterType;
    airFilter.frequency.setTargetAtTime(cfg.cutoff + lastSpeedNorm * 160, now, tc);
    airFilter.Q.setTargetAtTime(cfg.q, now, tc);
    airGain.gain.setTargetAtTime(cfg.airGain + lastSpeedNorm * airScale, now, tc);
    surfLfoGain.gain.setTargetAtTime(cfg.surfGain || 0, now, tc);
    const ch = cfg.chords && cfg.chords[0];
    applyPadChord((ch && ch.pad) || cfg.pad, immediate);
    padGain.gain.setTargetAtTime(cfg.padGain, now, tc);
    padFilter.frequency.setTargetAtTime(cfg.voice === "sonar" ? 210 : cfg.voice === "cosmos" ? 560 : 420, now, tc);
    if (reverbReturn) reverbReturn.gain.setTargetAtTime(cfg.reverbMix || 0.32, now, tc);
    if (chimeDelay && delayFeedback) {
      chimeDelay.delayTime.setTargetAtTime(cfg.delayTime || 0.36, now, tc);
      delayFeedback.gain.setTargetAtTime(Math.min(0.38, cfg.delayFeedback || 0.24), now, tc);
    }
  }

  function setSpeed(speedNorm) {
    if (!audioCtx || !soundOn) return;
    if (Math.abs(speedNorm - lastSpeedNorm) < 0.03 && speedNorm !== 0) return;
    lastSpeedNorm = speedNorm;
    const cfg = activeProfile();
    const now = audioCtx.currentTime;
    const airScale = currentBiome === "moon" ? 0.002 : currentBiome === "coast" ? 0.035 : 0.024;
    airFilter.frequency.setTargetAtTime(cfg.cutoff + speedNorm * 170, now, 0.18);
    airGain.gain.setTargetAtTime(cfg.airGain + speedNorm * airScale, now, 0.18);
  }

  // --- Instrument Synthesis Primitives ---

  function playRhodesChord(freqs, dur, amp, pan) {
    if (!audioCtx || !soundOn || !freqs) return;
    const now = audioCtx.currentTime;
    freqs.forEach((f, idx) => {
      const t0 = now + idx * 0.016;
      const osc = audioCtx.createOscillator();
      const tine = audioCtx.createOscillator();
      const tg = audioCtx.createGain();
      const g = audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(f * (idx % 2 === 0 ? 1.001 : 0.999), t0);
      tine.type = "sine";
      tine.frequency.setValueAtTime(f * 3, t0);
      tg.gain.setValueAtTime(0.0001, t0);
      tg.gain.linearRampToValueAtTime(0.20, t0 + 0.004);
      tg.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.14);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(amp, t0 + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(g);
      tine.connect(tg);
      tg.connect(g);
      connectPan(g, pan + (idx - 1.5) * 0.14, amp, 0.28);
      osc.start(t0); tine.start(t0);
      osc.stop(t0 + dur + 0.05); tine.stop(t0 + dur + 0.05);
    });
  }

  function playUprightBass(freq, dur, amp) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const sub = audioCtx.createOscillator();
    const filter = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(freq * 1.015, t0);
    osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.024);
    sub.type = "sine";
    sub.frequency.setValueAtTime(freq, t0);
    filter.type = "lowpass";
    filter.frequency.setValueAtTime(400, t0);
    filter.frequency.exponentialRampToValueAtTime(135, t0 + dur * 0.8);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(amp, t0 + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(filter); sub.connect(filter);
    filter.connect(g);
    connectPan(g, -0.08, amp, 0.06);
    osc.start(t0); sub.start(t0);
    osc.stop(t0 + dur + 0.04); sub.stop(t0 + dur + 0.04);
  }

  function playBrushTick(accent, pan) {
    if (!audioCtx || !soundOn || !noiseBuffer) return;
    const t0 = audioCtx.currentTime;
    const src = audioCtx.createBufferSource();
    src.buffer = noiseBuffer;
    const hp = audioCtx.createBiquadFilter();
    hp.type = "bandpass";
    hp.frequency.value = accent ? 4800 : 3900;
    hp.Q.value = 1.1;
    const g = audioCtx.createGain();
    const peak = accent ? 0.024 : 0.013;
    const len = accent ? 0.09 : 0.05;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(peak, t0 + 0.005);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + len);
    src.connect(hp); hp.connect(g);
    connectPan(g, pan, peak, 0.10);
    src.start(t0, Math.random() * 1.5, len + 0.02);
  }

  function playJazzLead(freq, dur, pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const lfo = audioCtx.createOscillator();
    const lfoG = audioCtx.createGain();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(freq * 0.96, t0);
    osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.055);
    lfo.frequency.value = 5.2;
    lfoG.gain.value = 3.0;
    lfo.connect(lfoG); lfoG.connect(osc.frequency);
    flt.type = "lowpass";
    flt.frequency.setValueAtTime(1150, t0);
    flt.frequency.exponentialRampToValueAtTime(600, t0 + dur);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.026, t0 + 0.04);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(flt); flt.connect(g);
    connectPan(g, pan, 0.026, 0.32);
    osc.start(t0); lfo.start(t0);
    osc.stop(t0 + dur + 0.05); lfo.stop(t0 + dur + 0.05);
  }

  function playCosmosBell(freq, dur, pan, amp) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const carrier = audioCtx.createOscillator();
    const mod = audioCtx.createOscillator();
    const modG = audioCtx.createGain();
    const g = audioCtx.createGain();
    carrier.type = "sine";
    carrier.frequency.setValueAtTime(freq, t0);
    mod.type = "sine";
    mod.frequency.setValueAtTime(freq * 3.01, t0);
    modG.gain.setValueAtTime(freq * 0.36, t0);
    modG.gain.exponentialRampToValueAtTime(1, t0 + Math.min(0.75, dur * 0.5));
    mod.connect(modG); modG.connect(carrier.frequency);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(amp || 0.026, t0 + 0.07);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    carrier.connect(g);
    connectPan(g, pan, amp, 0.48);
    if (chimeDelay) g.connect(chimeDelay);
    carrier.start(t0); mod.start(t0);
    carrier.stop(t0 + dur + 0.08); mod.stop(t0 + dur + 0.08);
  }

  function playQuindar(pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const g = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(2524, t0);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.008, t0 + 0.015);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.16);
    osc.connect(g);
    connectPan(g, pan, 0.008, 0.40);
    if (chimeDelay) g.connect(chimeDelay);
    osc.start(t0); osc.stop(t0 + 0.18);
  }

  function playAbyssalSonar(freq, pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const sub = audioCtx.createOscillator();
    const sg = audioCtx.createGain();
    const g = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(freq, t0);
    osc.frequency.exponentialRampToValueAtTime(freq * 0.985, t0 + 1.65);
    sub.type = "sine";
    sub.frequency.setValueAtTime(freq * 0.5, t0);
    sg.gain.value = 0.22;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.032, t0 + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 1.75);
    osc.connect(g); sub.connect(sg); sg.connect(g);
    connectPan(g, pan, 0.032, 0.52);
    if (chimeDelay) g.connect(chimeDelay);
    osc.start(t0); sub.start(t0);
    osc.stop(t0 + 1.85); sub.stop(t0 + 1.85);
  }

  function playHullCreak(pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const car = audioCtx.createOscillator();
    const mod = audioCtx.createOscillator();
    const modG = audioCtx.createGain();
    const bp = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    car.type = "sawtooth";
    car.frequency.setValueAtTime(145, t0);
    car.frequency.exponentialRampToValueAtTime(92, t0 + 1.4);
    mod.type = "sine";
    mod.frequency.setValueAtTime(53, t0);
    mod.frequency.linearRampToValueAtTime(31, t0 + 1.4);
    modG.gain.value = 82;
    mod.connect(modG); modG.connect(car.frequency);
    bp.type = "bandpass";
    bp.frequency.setValueAtTime(420, t0);
    bp.frequency.exponentialRampToValueAtTime(195, t0 + 1.4);
    bp.Q.value = 5.5;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.028, t0 + 0.28);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 1.55);
    car.connect(bp); bp.connect(g);
    connectPan(g, pan, 0.028, 0.48);
    car.start(t0); mod.start(t0);
    car.stop(t0 + 1.62); mod.stop(t0 + 1.62);
  }

  function playAbyssGroan(fStart, fEnd, pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const o1 = audioCtx.createOscillator();
    const o2 = audioCtx.createOscillator();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    o1.type = "sawtooth";
    o2.type = "sine";
    o1.frequency.setValueAtTime(fStart, t0);
    o1.frequency.exponentialRampToValueAtTime(fEnd, t0 + 1.75);
    o2.frequency.setValueAtTime(fStart * 1.414, t0); // tritone partial
    o2.frequency.exponentialRampToValueAtTime(fEnd * 1.414, t0 + 1.75);
    flt.type = "lowpass";
    flt.frequency.setValueAtTime(330, t0);
    flt.frequency.linearRampToValueAtTime(140, t0 + 1.75);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.026, t0 + 0.42);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 1.85);
    o1.connect(flt); o2.connect(flt); flt.connect(g);
    connectPan(g, pan, 0.026, 0.46);
    o1.start(t0); o2.start(t0);
    o1.stop(t0 + 1.92); o2.stop(t0 + 1.92);
  }

  function playTanpuraPluck(freq, pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "sawtooth";
    osc.frequency.setValueAtTime(freq, t0);
    flt.type = "lowpass";
    flt.frequency.setValueAtTime(1280, t0);
    flt.frequency.exponentialRampToValueAtTime(320, t0 + 0.9);
    flt.Q.value = 1.4;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.020, t0 + 0.025);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.95);
    osc.connect(flt); flt.connect(g);
    connectPan(g, pan, 0.020, 0.24);
    osc.start(t0); osc.stop(t0 + 1.02);
  }

  function playSitarMeend(fFrom, fTo, dur, pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const d = dur || 1.05;
    const osc = audioCtx.createOscillator();
    const sym = audioCtx.createOscillator();
    const sg = audioCtx.createGain();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "sawtooth";
    osc.frequency.setValueAtTime(fFrom, t0);
    osc.frequency.exponentialRampToValueAtTime(fTo, t0 + 0.16);
    sym.type = "sine";
    sym.frequency.setValueAtTime(fTo * 2, t0);
    sg.gain.value = 0.22;
    flt.type = "bandpass";
    flt.frequency.setValueAtTime(1550, t0);
    flt.frequency.exponentialRampToValueAtTime(560, t0 + d * 0.85);
    flt.Q.value = 1.3;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.032, t0 + 0.015);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + d);
    osc.connect(flt); sym.connect(sg); sg.connect(flt);
    flt.connect(g);
    connectPan(g, pan, 0.032, 0.34);
    osc.start(t0); sym.start(t0);
    osc.stop(t0 + d + 0.06); sym.stop(t0 + d + 0.06);
  }

  function playHandDrum(isLow, pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const g = audioCtx.createGain();
    osc.type = "sine";
    if (isLow) {
      osc.frequency.setValueAtTime(140, t0);
      osc.frequency.exponentialRampToValueAtTime(62, t0 + 0.13);
    } else {
      osc.frequency.setValueAtTime(340, t0);
      osc.frequency.exponentialRampToValueAtTime(240, t0 + 0.055);
    }
    const peak = isLow ? 0.044 : 0.025;
    const dur = isLow ? 0.21 : 0.10;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(peak, t0 + 0.005);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(g);
    connectPan(g, pan, peak, 0.10);
    osc.start(t0); osc.stop(t0 + dur + 0.03);
  }

  function playBowl(freq, pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    [[1, 0.030, 2.6], [2.756, 0.010, 1.8], [5.404, 0.004, 1.1]].forEach(([ratio, amp, dur]) => {
      const osc = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(freq * ratio, t0);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(amp, t0 + 0.055);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(g);
      connectPan(g, pan, amp, 0.44);
      osc.start(t0); osc.stop(t0 + dur + 0.06);
    });
  }

  function playFlute(freq, dur, pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const lfo = audioCtx.createOscillator();
    const lfoG = audioCtx.createGain();
    const g = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(freq * 0.94, t0);
    osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.12);
    lfo.frequency.value = 4.6;
    lfoG.gain.value = 3.2;
    lfo.connect(lfoG); lfoG.connect(osc.frequency);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.022, t0 + 0.16);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(g);
    connectPan(g, pan, 0.022, 0.46);
    if (chimeDelay) g.connect(chimeDelay);
    osc.start(t0); lfo.start(t0);
    osc.stop(t0 + dur + 0.06); lfo.stop(t0 + dur + 0.06);
  }

  function playMarimba(freq, pan, amp) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const over = audioCtx.createOscillator();
    const og = audioCtx.createGain();
    const g = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(freq, t0);
    over.type = "triangle";
    over.frequency.setValueAtTime(freq * 4, t0);
    og.gain.setValueAtTime(0.18, t0);
    og.gain.exponentialRampToValueAtTime(0.001, t0 + 0.06);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(amp || 0.032, t0 + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.48);
    osc.connect(g); over.connect(og); og.connect(g);
    connectPan(g, pan, amp, 0.24);
    osc.start(t0); over.start(t0);
    osc.stop(t0 + 0.52); over.stop(t0 + 0.52);
  }

  function playKotoPluck(freq, delayOff, pan, amp) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime + (delayOff || 0);
    const osc = audioCtx.createOscillator();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "sawtooth";
    osc.frequency.setValueAtTime(freq * 0.99, t0);
    osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.028);
    flt.type = "lowpass";
    flt.frequency.setValueAtTime(2400, t0);
    flt.frequency.exponentialRampToValueAtTime(420, t0 + 0.34);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(amp || 0.028, t0 + 0.005);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.78);
    osc.connect(flt); flt.connect(g);
    connectPan(g, pan, amp, 0.30);
    if (chimeDelay) g.connect(chimeDelay);
    osc.start(t0); osc.stop(t0 + 0.84);
  }

  function playOudPluck(freq, delayOff, pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime + (delayOff || 0);
    const osc = audioCtx.createOscillator();
    const over = audioCtx.createOscillator();
    const og = audioCtx.createGain();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(freq * 0.975, t0);
    osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.042);
    over.type = "sawtooth";
    over.frequency.setValueAtTime(freq * 2, t0);
    og.gain.value = 0.20;
    flt.type = "bandpass";
    flt.frequency.setValueAtTime(freq * 2.4, t0);
    flt.Q.value = 1.1;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.032, t0 + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.80);
    osc.connect(flt); over.connect(og); og.connect(flt);
    flt.connect(g);
    connectPan(g, pan, 0.032, 0.32);
    if (chimeDelay) g.connect(chimeDelay);
    osc.start(t0); over.start(t0);
    osc.stop(t0 + 0.86); over.stop(t0 + 0.86);
  }

  function playGentleChime(freq, pan) {
    if (!audioCtx || !soundOn) return;
    const t0 = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const g = audioCtx.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(freq, t0);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.022, t0 + 0.02);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 1.55);
    osc.connect(g);
    connectPan(g, pan, 0.022, 0.36);
    if (chimeDelay) g.connect(chimeDelay);
    osc.start(t0); osc.stop(t0 + 1.62);
  }

  // --- Musical Sequencer Stepper (8 eighth-note steps per bar, strictly bounded inside each bar) ---
  function runMusicalStep() {
    if (!audioCtx || !soundOn || document.hidden) return;
    const cfg = activeProfile();
    const chords = cfg.chords;
    const bar = Math.floor(stepIdx / 8) % chords.length;
    const beatStep = stepIdx % 8; // 8 eighth-notes per chord bar
    const ch = chords[bar];

    if (beatStep === 0 && ch && ch.pad) {
      applyPadChord(ch.pad, false);
    }

    const v = cfg.voice;
    if (v === "rhodes") {
      // NYC JAZZ: Walking quarter bass (0.38s < 0.64s beat) + crisp Rhodes comp + swing ride + alternating phrase
      if (beatStep % 2 === 0 && ch.walk) {
        playUprightBass(ch.walk[beatStep >> 1], 0.38, 0.056);
      }
      if (beatStep === 0) {
        playRhodesChord(ch.chord, 0.92, 0.024, -0.18);
      } else if (beatStep === 3 && Math.random() < 0.68) {
        playRhodesChord(ch.chord, 0.52, 0.017, 0.16);
      }
      if (beatStep === 0 || beatStep === 2 || beatStep === 3 || beatStep === 4 || beatStep === 6 || beatStep === 7) {
        playBrushTick(beatStep === 2 || beatStep === 6, 0.34);
      }
      if (beatStep === 1 && bar % 2 === 0 && Math.random() < 0.72) {
        const note = ch.tones[Math.floor(Math.random() * ch.tones.length)];
        playJazzLead(note, 0.72, -0.18);
      } else if (beatStep === 5 && bar % 2 === 1 && Math.random() < 0.72) {
        const note = ch.tones[Math.floor(Math.random() * ch.tones.length)];
        playJazzLead(note, 0.68, 0.22);
      }
    } else if (v === "cosmos") {
      // MOON: Weightless floating pad + single spaced FM cosmic shimmer finishing inside bar + rare Quindar
      if (beatStep === 0 && ch.bass) {
        playUprightBass(ch.bass, 1.85, 0.022);
      }
      if (beatStep === 0) {
        const note = ch.tones[(bar * 2) % ch.tones.length];
        playCosmosBell(note, 1.80, -0.42, 0.024);
      } else if (beatStep === 4 && Math.random() < 0.80) {
        const note = ch.tones[(bar * 2 + 3) % ch.tones.length];
        playCosmosBell(note, 1.50, 0.45, 0.020);
      } else if (beatStep === 6 && bar === 3) {
        playQuindar(0.42);
      }
    } else if (v === "sonar") {
      // MARIANA CREEPY ABYSS: Sparse, tense alternating events — never crowded or stacked
      if (beatStep === 0 && ch.bass) {
        playUprightBass(ch.bass, 1.85, 0.046);
      }
      if (beatStep === 0 && bar % 2 === 0) {
        playAbyssalSonar(bar === 0 ? 932.33 : 659.25, bar === 0 ? -0.35 : 0.35);
      }
      if (beatStep === 4 && bar % 2 === 0) {
        playHullCreak((Math.random() - 0.5) * 0.75);
      }
      if (beatStep === 3 && bar % 2 === 1 && ch.groan) {
        playAbyssGroan(ch.groan[0], ch.groan[1], (Math.random() - 0.5) * 0.55);
      }
      if (beatStep === 6 && bar === 1) {
        const n = ch.tones[Math.floor(Math.random() * ch.tones.length)];
        playCosmosBell(n, 0.95, 0.38, 0.015);
      }
    } else if (v === "sitar") {
      // DELHI RAAG YAMAN: Steady clean tanpura pulse + tabla + alternating sitar meend phrasing
      if (beatStep % 2 === 0 && ch.tanpura) {
        playTanpuraPluck(ch.tanpura[beatStep >> 1], -0.22);
      }
      if (beatStep === 0 || beatStep === 4) playHandDrum(true, 0.14);
      else if (beatStep === 2 || beatStep === 6 || beatStep === 7) playHandDrum(false, 0.24);
      if (beatStep === 1) {
        const idx = Math.floor(Math.random() * (ch.tones.length - 1));
        const dir = Math.random() < 0.5 ? 1 : -1;
        const toIdx = Math.max(0, Math.min(ch.tones.length - 1, idx + dir));
        playSitarMeend(ch.tones[idx], ch.tones[toIdx], 1.15, 0.26);
      } else if (beatStep === 5 && bar % 2 === 1 && Math.random() < 0.75) {
        const idx = Math.floor(Math.random() * (ch.tones.length - 1));
        const dir = Math.random() < 0.5 ? 1 : -1;
        const toIdx = Math.max(0, Math.min(ch.tones.length - 1, idx + dir));
        playSitarMeend(ch.tones[idx], ch.tones[toIdx], 0.85, -0.20);
      }
    } else if (v === "bowl") {
      // HIMALAYAS: One resonant singing bowl per bar + mountain bansuri response
      if (beatStep === 0) {
        const n = ch.tones[bar % ch.tones.length];
        playBowl(n, bar % 2 === 0 ? -0.32 : 0.32);
      } else if (beatStep === 4 && Math.random() < 0.78) {
        const fn = ch.tones[(bar + 3) % ch.tones.length] * 1.5;
        playFlute(fn, 1.65, 0.22);
      }
    } else if (v === "marimba") {
      // COAST: Rhythmic marimba groove + warm bass + smooth ocean swell
      if (beatStep === 0 && ch.bass) playUprightBass(ch.bass, 0.90, 0.036);
      if (beatStep === 0 || beatStep === 3 || beatStep === 4 || beatStep === 6) {
        const n = ch.tones[(stepIdx + bar) % ch.tones.length];
        playMarimba(n, (beatStep - 3) * 0.14, beatStep === 0 ? 0.034 : 0.024);
      }
      if (beatStep % 2 === 1) playBrushTick(false, -0.3);
    } else if (v === "koto") {
      // TOKYO: Rainy lo-fi warm chord + clean alternating Hirajoshi koto cascade
      if (beatStep === 0) {
        playRhodesChord(ch.chord, 1.25, 0.018, -0.2);
        playHandDrum(true, 0);
      } else if (beatStep === 4) {
        playBrushTick(true, 0.15);
      }
      if (beatStep === 2 && bar % 2 === 0) {
        const base = Math.floor(Math.random() * (ch.tones.length - 2));
        playKotoPluck(ch.tones[base], 0, 0.25, 0.026);
        playKotoPluck(ch.tones[base + 1], 0.11, 0.34, 0.022);
        playKotoPluck(ch.tones[base + 2], 0.22, 0.42, 0.018);
      } else if (beatStep === 5 && bar % 2 === 1) {
        const base = Math.floor(Math.random() * (ch.tones.length - 1));
        playKotoPluck(ch.tones[base], 0, -0.22, 0.024);
        playKotoPluck(ch.tones[base + 1], 0.11, -0.32, 0.020);
      }
    } else if (v === "desert") {
      // THAR: Hijaz Oud double-plucks + duff groove finishing inside bar
      if (beatStep === 0 && ch.bass) playUprightBass(ch.bass, 0.95, 0.034);
      if (beatStep === 0 || beatStep === 3 || beatStep === 4) playHandDrum(true, -0.18);
      else if (beatStep === 2 || beatStep === 6) playHandDrum(false, 0.22);
      if (beatStep === 1) {
        const idx = Math.floor(Math.random() * (ch.tones.length - 1));
        playOudPluck(ch.tones[idx], 0, 0.20);
        playOudPluck(ch.tones[idx + 1], 0.13, 0.30);
      } else if (beatStep === 5 && bar % 2 === 0) {
        const idx = Math.floor(Math.random() * ch.tones.length);
        playOudPluck(ch.tones[idx], 0, -0.18);
      }
    } else {
      // Home seasons: calm chord bass + single sparse harmonic chime per bar
      if (beatStep === 0 && ch.bass) playUprightBass(ch.bass, 1.4, 0.022);
      if (beatStep === (bar % 2 === 0 ? 2 : 5) && Math.random() < 0.78) {
        const n = ch.tones[Math.floor(Math.random() * ch.tones.length)];
        playGentleChime(n, (Math.random() - 0.5) * 0.6);
      }
    }

    stepIdx = (stepIdx + 1) % (chords.length * 8);
  }

  function scheduleNextStep() {
    clearTimeout(stepTimer);
    if (!soundOn || document.hidden) return;
    const gen = seqGen;
    const cfg = activeProfile();
    const eighthMs = 30000 / (cfg.bpm || 72);
    const swing = cfg.swing || 0;
    const isEven = (stepIdx % 2) === 0;
    const wait = eighthMs * (isEven ? (1 + swing) : (1 - swing));
    stepTimer = setTimeout(() => {
      if (gen !== seqGen || !soundOn || document.hidden) return;
      runMusicalStep();
      scheduleNextStep();
    }, wait);
  }

  function startPlayback(playImmediate) {
    clearTimeout(suspendTimer);
    clearSequencer();
    const gen = seqGen;
    const isFresh = !audioCtx;
    const ctx = ensureAudio();
    if (!ctx) { soundOn = false; syncSoundBtn(); return false; }
    if (!isFresh) rotateVoiceBus(true);
    if (ctx.state !== "running") ctx.resume().catch(() => {});
    syncSoundProfile(false);
    masterGain.gain.setTargetAtTime(1.18, ctx.currentTime, 0.28);
    if (playImmediate) {
      stepIdx = 0;
      introTimer = setTimeout(() => {
        if (gen !== seqGen || !soundOn || document.hidden) return;
        runMusicalStep();
        scheduleNextStep();
      }, 90);
    } else {
      scheduleNextStep();
    }
    return true;
  }

  function stopPlayback() {
    clearSequencer();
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
    const nowMs = performance.now();
    if (nowMs - lastHopAt < 90) return;
    lastHopAt = nowMs;
    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator(), g = audioCtx.createGain();
    const f0 = biome === "mariana" ? 115 : biome === "moon" ? 210 : 190;
    const f1 = biome === "mariana" ? 210 : biome === "moon" ? 390 : 350;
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
    const nowMs = performance.now();
    if (nowMs - lastLandAt < 90) return;
    lastLandAt = nowMs;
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
    const notes = biome === "mariana" ? [523.25, 739.99] : biome === "moon" ? [659.25, 987.77] : [587.33, 880.0];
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
    g.gain.setValueAtTime(0.026, now);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.022);
    src.connect(hp); hp.connect(g); g.connect(masterGain);
    src.start(now, Math.random() * 1.5, 0.025);
  }

  function playRipple() {
    if (!audioCtx || !soundOn) return;
    const nowMs = performance.now();
    if (nowMs - lastRippleAt < 90) return;
    lastRippleAt = nowMs;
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
  let resumeArmed = false;
  function unlockSilent(ctx) {
    try {
      const b = ctx.createBuffer(1, 1, 22050);
      const s = ctx.createBufferSource();
      s.buffer = b;
      s.connect(ctx.destination);
      s.start(0);
    } catch (_) {}
  }
  function onResumeFallback() {
    if (!audioCtx || !soundOn) { clearResumeArm(); return; }
    if (audioCtx.state !== "running") {
      unlockSilent(audioCtx);
      audioCtx.resume().then(() => {
        if (audioCtx && audioCtx.state === "running") clearResumeArm();
      }).catch(() => {});
    } else {
      clearResumeArm();
    }
  }
  function armResumeFallback() {
    if (resumeArmed) return;
    resumeArmed = true;
    window.addEventListener("touchend", onResumeFallback, true);
    window.addEventListener("click", onResumeFallback, true);
    window.addEventListener("keydown", onResumeFallback, true);
  }
  function clearResumeArm() {
    if (!resumeArmed) return;
    resumeArmed = false;
    window.removeEventListener("touchend", onResumeFallback, true);
    window.removeEventListener("click", onResumeFallback, true);
    window.removeEventListener("keydown", onResumeFallback, true);
  }
  function clearGestureArm() {
    if (!waitingForGesture) return;
    waitingForGesture = false;
    window.removeEventListener("pointerdown", onFirstGesture, true);
    window.removeEventListener("touchend", onFirstGesture, true);
    window.removeEventListener("keydown", onFirstGesture, true);
    window.removeEventListener("click", onFirstGesture, true);
  }
  function onFirstGesture(e) {
    clearGestureArm();
    if (!soundOn) return;
    if (btn && btn.contains(e.target)) return;
    if (e.type === "keydown" && (e.key === "m" || e.key === "M")) return;
    startPlayback(true);
    if (audioCtx) {
      unlockSilent(audioCtx);
      if (audioCtx.state !== "running") armResumeFallback();
    }
  }

  function toggle() {
    clearGestureArm();
    soundOn = !soundOn;
    persistSound();
    if (soundOn) {
      startPlayback(true);
      if (audioCtx) {
        unlockSilent(audioCtx);
        if (audioCtx.state !== "running") armResumeFallback();
      }
    } else {
      clearResumeArm();
      stopPlayback();
    }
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
    stepIdx = 0;
    if (waitingForGesture && !audioCtx) return;
    clearSequencer();
    if (audioCtx) rotateVoiceBus(true);
    syncSoundProfile(false);
    if (soundOn) {
      if (!audioCtx) {
        startPlayback(true);
      } else {
        const gen = seqGen;
        if (audioCtx.state !== "running") audioCtx.resume().catch(() => {});
        introTimer = setTimeout(() => {
          if (gen !== seqGen || !soundOn || document.hidden) return;
          runMusicalStep();
          scheduleNextStep();
        }, 120);
      }
    }
  }

  syncSoundBtn();
  if (soundOn) {
    waitingForGesture = true;
    window.addEventListener("pointerdown", onFirstGesture, true);
    window.addEventListener("touchend", onFirstGesture, true);
    window.addEventListener("keydown", onFirstGesture, true);
    window.addEventListener("click", onFirstGesture, true);
  }
  if (btn) {
    btn.addEventListener("click", (e) => { e.stopPropagation(); toggle(); });
  }
  document.addEventListener("visibilitychange", () => {
    if (!audioCtx || !soundOn || waitingForGesture) return;
    clearSequencer();
    if (document.hidden) {
      if (audioCtx.state === "running") audioCtx.suspend().catch(() => {});
    } else {
      if (audioCtx.state !== "running") audioCtx.resume().catch(() => {});
      scheduleNextStep();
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
