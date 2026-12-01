(() => {
  const SEASONS = ["spring", "summer", "monsoon", "autumn"];

  // All progressions use 4-bar cycles, 16 sixteenth-note steps per bar.
  // Melodies are composed [stepIdx, freq, durBeats] tuples — zero random semitone clashes.
  const SEASON_AUDIO = {
    spring: {
      voice: "chime", bpm: 74, swing: 0,
      pad: [146.83, 220.00, 293.66],
      chords: [
        { pad: [146.83, 220.00, 293.66], bass: 73.42, arp: [293.66, 369.99, 440.00, 554.37, 440.00, 369.99] },
        { pad: [196.00, 293.66, 392.00], bass: 98.00, arp: [293.66, 392.00, 493.88, 587.33, 493.88, 392.00] },
        { pad: [164.81, 246.94, 329.63], bass: 82.41, arp: [329.63, 392.00, 493.88, 659.25, 493.88, 392.00] },
        { pad: [110.00, 164.81, 220.00], bass: 110.00, arp: [277.18, 329.63, 440.00, 554.37, 440.00, 329.63] },
      ],
      filterType: "lowpass", cutoff: 340, q: 0.5, airGain: 0.012, padGain: 0.015,
      delaySubdiv: 0.75, delayFeedback: 0.22, reverbMix: 0.30, surfGain: 0,
    },
    summer: {
      voice: "chime", bpm: 80, swing: 0,
      pad: [130.81, 196.00, 261.63],
      chords: [
        { pad: [130.81, 196.00, 261.63], bass: 65.41, arp: [261.63, 329.63, 392.00, 493.88, 392.00, 329.63] },
        { pad: [174.61, 261.63, 349.23], bass: 87.31, arp: [261.63, 349.23, 440.00, 523.25, 440.00, 349.23] },
        { pad: [146.83, 220.00, 293.66], bass: 73.42, arp: [293.66, 349.23, 440.00, 523.25, 440.00, 349.23] },
        { pad: [196.00, 293.66, 392.00], bass: 98.00, arp: [293.66, 392.00, 493.88, 587.33, 493.88, 392.00] },
      ],
      filterType: "lowpass", cutoff: 430, q: 0.55, airGain: 0.016, padGain: 0.016,
      delaySubdiv: 0.75, delayFeedback: 0.20, reverbMix: 0.28, surfGain: 0,
    },
    monsoon: {
      voice: "chime", bpm: 68, swing: 0,
      pad: [110.00, 164.81, 220.00],
      chords: [
        { pad: [110.00, 164.81, 220.00], bass: 55.00, arp: [220.00, 261.63, 329.63, 392.00, 329.63, 261.63] },
        { pad: [146.83, 220.00, 293.66], bass: 73.42, arp: [261.63, 293.66, 349.23, 440.00, 349.23, 293.66] },
        { pad: [130.81, 196.00, 261.63], bass: 65.41, arp: [246.94, 293.66, 392.00, 440.00, 392.00, 293.66] },
        { pad: [164.81, 246.94, 329.63], bass: 82.41, arp: [246.94, 329.63, 392.00, 493.88, 392.00, 329.63] },
      ],
      filterType: "bandpass", cutoff: 720, q: 0.6, airGain: 0.056, padGain: 0.014,
      delaySubdiv: 0.75, delayFeedback: 0.24, reverbMix: 0.34, surfGain: 0,
    },
    autumn: {
      voice: "chime", bpm: 66, swing: 0,
      pad: [174.61, 261.63, 349.23],
      chords: [
        { pad: [174.61, 261.63, 349.23], bass: 87.31, arp: [261.63, 349.23, 440.00, 523.25, 440.00, 349.23] },
        { pad: [146.83, 220.00, 293.66], bass: 73.42, arp: [261.63, 329.63, 392.00, 440.00, 392.00, 329.63] },
        { pad: [130.81, 196.00, 261.63], bass: 65.41, arp: [246.94, 293.66, 392.00, 523.25, 392.00, 293.66] },
        { pad: [164.81, 246.94, 329.63], bass: 82.41, arp: [246.94, 329.63, 392.00, 493.88, 392.00, 329.63] },
      ],
      filterType: "bandpass", cutoff: 500, q: 0.95, airGain: 0.022, padGain: 0.015,
      delaySubdiv: 0.75, delayFeedback: 0.22, reverbMix: 0.32, surfGain: 0,
    },
  };

  const BIOME_AUDIO = {
    nyc: {
      // Late-night Blue Note Quartet: Dm9 -> G13 -> Cmaj9 -> A7alt @ 106 BPM w/ swing
      voice: "rhodes", bpm: 106, swing: 0.24,
      pad: [146.83, 220.00, 293.66],
      chords: [
        {
          pad: [146.83, 220.00, 293.66],
          chord: [261.63, 329.63, 349.23, 440.00], // Dm9
          walk: [73.42, 87.31, 110.00, 123.47],
          mel: [[2, 587.33, 0.82], [6, 659.25, 0.82], [10, 698.46, 0.82], [14, 659.25, 0.42]],
        },
        {
          pad: [98.00, 196.00, 293.66],
          chord: [246.94, 329.63, 349.23, 440.00], // G13
          walk: [98.00, 123.47, 146.83, 103.83],
          mel: [[0, 587.33, 1.25], [6, 523.25, 0.82], [10, 493.88, 0.82], [14, 440.00, 0.42]],
        },
        {
          pad: [130.81, 196.00, 261.63],
          chord: [246.94, 293.66, 329.63, 392.00], // Cmaj9
          walk: [65.41, 82.41, 98.00, 110.00],
          mel: [[2, 493.88, 0.82], [6, 587.33, 0.82], [10, 659.25, 1.32]],
        },
        {
          pad: [110.00, 164.81, 220.00],
          chord: [233.08, 277.18, 329.63, 392.00], // A7alt (G-C#-E-Bb)
          walk: [110.00, 98.00, 82.41, 69.30],
          mel: [[2, 659.25, 0.82], [6, 554.37, 0.82], [10, 587.33, 1.22]],
        },
      ],
      filterType: "lowpass", cutoff: 250, q: 0.5, airGain: 0.008, padGain: 0.008,
      delaySubdiv: 0.5, delayFeedback: 0.12, reverbMix: 0.24, surfGain: 0,
    },
    moon: {
      // Zero-G Apollo Odyssey: F#maj9 -> D#m11 -> Bmaj7#11 -> C#6sus4 @ 64 BPM
      voice: "cosmos", bpm: 64, swing: 0,
      pad: [92.50, 138.59, 185.00],
      chords: [
        {
          pad: [92.50, 138.59, 277.18], bass: 46.25,
          arp: [[0, 369.99, 0.78], [4, 554.37, 0.78], [8, 830.61, 0.78], [12, 932.33, 0.78]],
        },
        {
          pad: [77.78, 116.54, 233.08], bass: 77.78,
          arp: [[0, 311.13, 0.78], [4, 466.16, 0.78], [8, 698.46, 0.78], [12, 739.99, 0.78]],
        },
        {
          pad: [123.47, 185.00, 246.94], bass: 61.74,
          arp: [[0, 493.88, 0.78], [4, 698.46, 0.78], [8, 932.33, 0.78], [12, 739.99, 0.78]],
        },
        {
          pad: [69.30, 138.59, 207.65], bass: 69.30,
          arp: [[0, 415.30, 0.78], [4, 554.37, 0.78], [8, 739.99, 0.78], [12, 622.25, 0.72]],
        },
      ],
      filterType: "lowpass", cutoff: 140, q: 0.4, airGain: 0.0003, padGain: 0.022,
      delaySubdiv: 0.5, delayFeedback: 0.16, reverbMix: 0.44, surfGain: 0,
    },
    mariana: {
      // Hadal Trench Abyss: E minor / tritone tension, cavernous sonar, whale groan, hull creak @ 58 BPM
      voice: "sonar", bpm: 58, swing: 0,
      pad: [41.20, 61.74, 82.41],
      chords: [
        { pad: [41.20, 61.74, 82.41], bass: 41.20, sonar: 987.77, creak: true, tones: [659.25, 622.25] },
        { pad: [41.20, 61.74, 82.41], groan: [116.54, 103.83], bell: 622.25 },
        { pad: [43.65, 65.41, 87.31], bass: 43.65, sonar: 698.46, tones: [587.33, 554.37] },
        { pad: [41.20, 61.74, 82.41], groan: [103.83, 92.50], bell: 739.99 },
      ],
      filterType: "lowpass", cutoff: 130, q: 0.5, airGain: 0.015, padGain: 0.020,
      delaySubdiv: 0.5, delayFeedback: 0.18, reverbMix: 0.46, surfGain: 0.010,
    },
    delhi: {
      // Evening Raag Yaman Acoustic Fusion @ 88 BPM: Tanpura + Teentaal Tabla + Composed Sitar Bandish
      voice: "sitar", bpm: 88, swing: 0,
      pad: [146.83, 220.00, 293.66],
      chords: [
        {
          pad: [146.83, 220.00, 293.66],
          tanpura: [220.00, 293.66, 293.66, 146.83],
          sitar: [[2, [277.18, 329.63], 1.25], [8, [329.63, 369.99], 0.82], [12, [369.99, 415.30], 1.15]],
        },
        {
          pad: [146.83, 220.00, 293.66],
          tanpura: [220.00, 293.66, 293.66, 146.83],
          sitar: [[2, [415.30, 440.00], 1.45], [10, [440.00, 493.88], 1.35]],
        },
        {
          pad: [146.83, 220.00, 369.99],
          tanpura: [220.00, 293.66, 293.66, 146.83],
          sitar: [[2, [493.88, 554.37], 1.25], [8, [554.37, 587.33], 1.20], [14, [587.33, 554.37], 0.72]],
        },
        {
          pad: [146.83, 220.00, 293.66],
          tanpura: [220.00, 293.66, 293.66, 146.83],
          sitar: [[2, [493.88, 440.00], 1.25], [8, [415.30, 369.99], 0.82], [12, [329.63, 293.66], 1.15]],
        },
      ],
      filterType: "lowpass", cutoff: 320, q: 0.5, airGain: 0.011, padGain: 0.012,
      delaySubdiv: 0.5, delayFeedback: 0.14, reverbMix: 0.28, surfGain: 0,
    },
    himalayas: {
      // Alpine Monastery & Bansuri Flute @ 68 BPM: Am9 -> G6 -> Fmaj7 -> Em7
      voice: "bowl", bpm: 68, swing: 0,
      pad: [110.00, 164.81, 220.00],
      chords: [
        { pad: [110.00, 164.81, 220.00], bowl: 220.00, flute: [[4, 440.00, 1.30], [10, 523.25, 1.25]] },
        { pad: [98.00, 146.83, 196.00], bowl: null, flute: [[2, 587.33, 1.25], [8, 659.25, 1.05], [13, 587.33, 0.62]] },
        { pad: [87.31, 130.81, 174.61], bowl: 261.63, flute: [[4, 523.25, 1.30], [10, 659.25, 1.25]] },
        { pad: [82.41, 123.47, 164.81], bowl: null, flute: [[2, 493.88, 1.30], [8, 440.00, 1.65]] },
      ],
      filterType: "bandpass", cutoff: 620, q: 0.85, airGain: 0.036, padGain: 0.016,
      delaySubdiv: 0.75, delayFeedback: 0.18, reverbMix: 0.40, surfGain: 0.012,
    },
    coast: {
      // Konkan Sunlit Marimba & Surf @ 98 BPM: Fmaj9 -> Dm9 -> Bbmaj7 -> C6/9
      voice: "marimba", bpm: 98, swing: 0.10,
      pad: [87.31, 130.81, 174.61],
      chords: [
        { pad: [87.31, 130.81, 174.61], bass: [87.31, 130.81], marimba: [[0, 349.23], [3, 440.00], [6, 523.25], [8, 659.25], [11, 523.25], [14, 440.00]] },
        { pad: [73.42, 110.00, 146.83], bass: [73.42, 110.00], marimba: [[0, 293.66], [3, 349.23], [6, 440.00], [8, 587.33], [11, 440.00], [14, 349.23]] },
        { pad: [116.54, 174.61, 233.08], bass: [58.27, 87.31], marimba: [[0, 233.08], [3, 293.66], [6, 349.23], [8, 440.00], [11, 349.23], [14, 293.66]] },
        { pad: [130.81, 196.00, 261.63], bass: [65.41, 98.00], marimba: [[0, 261.63], [3, 329.63], [6, 392.00], [8, 440.00], [11, 392.00], [14, 329.63]] },
      ],
      filterType: "lowpass", cutoff: 420, q: 0.45, airGain: 0.036, padGain: 0.013,
      delaySubdiv: 0.5, delayFeedback: 0.14, reverbMix: 0.28, surfGain: 0.030,
    },
    tokyo: {
      // Rainy Midnight Shibuya Lo-Fi / City Pop @ 86 BPM: Em9 -> A13 -> Dmaj9 -> B7alt
      voice: "koto", bpm: 86, swing: 0.15,
      pad: [82.41, 123.47, 164.81],
      chords: [
        {
          pad: [82.41, 123.47, 164.81], bass: [82.41, 123.47],
          chord: [246.94, 293.66, 369.99, 493.88], // Em9
          koto: [[6, 587.33, 0.25], [8, 659.25, 0.44], [14, 739.99, 0.26]],
        },
        {
          pad: [110.00, 164.81, 220.00], bass: [55.00, 82.41],
          chord: [246.94, 277.18, 329.63, 392.00], // A13
          koto: [[2, 739.99, 0.42], [6, 659.25, 0.42], [10, 587.33, 0.42], [14, 554.37, 0.26]],
        },
        {
          pad: [73.42, 110.00, 146.83], bass: [73.42, 110.00],
          chord: [277.18, 329.63, 369.99, 440.00], // Dmaj9
          koto: [[6, 587.33, 0.42], [10, 659.25, 0.42], [14, 880.00, 0.26]],
        },
        {
          pad: [61.74, 123.47, 185.00], bass: [61.74, 92.50],
          chord: [246.94, 311.13, 349.23, 440.00], // B7alt
          koto: [[2, 739.99, 0.42], [6, 659.25, 0.42], [10, 622.25, 0.42], [14, 493.88, 0.26]],
        },
      ],
      filterType: "bandpass", cutoff: 760, q: 0.65, airGain: 0.032, padGain: 0.012,
      delaySubdiv: 0.75, delayFeedback: 0.14, reverbMix: 0.34, surfGain: 0,
    },
    thar: {
      // Sam Dunes Twilight Hijaz @ 92 BPM: D - Eb - F# - G - A - Bb - C - D'
      voice: "desert", bpm: 92, swing: 0,
      pad: [146.83, 220.00, 293.66],
      chords: [
        { pad: [146.83, 220.00, 293.66], bass: 73.42, oud: [[0, 293.66], [3, 311.13], [6, 369.99], [8, 392.00], [11, 440.00]] },
        { pad: [155.56, 233.08, 311.13], bass: 77.78, oud: [[0, 466.16], [3, 440.00], [6, 392.00], [10, 369.99], [14, 311.13]] },
        { pad: [130.81, 196.00, 261.63], bass: 65.41, oud: [[0, 392.00], [3, 369.99], [6, 311.13], [8, 293.66], [12, 369.99]] },
        { pad: [146.83, 220.00, 293.66], bass: 73.42, oud: [[0, 440.00], [4, 369.99], [8, 311.13], [12, 293.66]] },
      ],
      filterType: "bandpass", cutoff: 480, q: 1.0, airGain: 0.028, padGain: 0.016,
      delaySubdiv: 0.75, delayFeedback: 0.16, reverbMix: 0.34, surfGain: 0.014,
    },
  };

  const WEATHER_MOOD = {
    spring: { cutoffScale: 1.04, revAdd: 0.02 },
    sakura: { cutoffScale: 1.06, revAdd: 0.04 },
    breeze: { cutoffScale: 1.05, airScale: 1.12 },
    clear: {},
    summer: { cutoffScale: 1.24, bpmScale: 1.04, airScale: 1.15 },
    sun: { cutoffScale: 1.24, bpmScale: 1.04, airScale: 1.15 },
    mirage: { cutoffScale: 1.28, airScale: 1.10, padScale: 1.06 },
    monsoon: { filterType: "bandpass", cutoff: 720, q: 0.6, airAdd: 0.032, revAdd: 0.06, bpmScale: 0.94 },
    rain: { filterType: "bandpass", cutoff: 720, q: 0.6, airAdd: 0.026, revAdd: 0.06, bpmScale: 0.94 },
    autumn: { cutoffScale: 0.88, revAdd: 0.04, bpmScale: 0.95 },
    mist: { cutoffScale: 0.76, airScale: 1.45, revAdd: 0.08, bpmScale: 0.94 },
    snow: { cutoffScale: 0.70, airScale: 0.55, revAdd: 0.10, bpmScale: 0.92 },
    dust: { filterType: "bandpass", cutoff: 520, q: 1.05, airScale: 1.55, surfMin: 0.020, bpmScale: 0.96 },
    "night-wind": { filterType: "bandpass", cutoff: 460, q: 0.95, airScale: 1.35, surfMin: 0.018, bpmScale: 0.92 },
    earthshine: {},
    solar: { cutoffScale: 1.30, padScale: 1.08 },
    eclipse: { cutoffScale: 0.72, revAdd: 0.08, padScale: 1.15, bpmScale: 0.92 },
    night: { cutoffScale: 0.78, revAdd: 0.06, bpmScale: 0.94 },
    abyss: {},
    vents: { cutoffScale: 1.32, surfMin: 0.020, airScale: 1.25 },
    biolum: { revAdd: 0.08, delayAdd: 0.06 },
    current: { surfMin: 0.028, airScale: 1.45 },
  };

  let currentSeason = document.documentElement.getAttribute("data-season") || "spring";
  let currentBiome = document.documentElement.getAttribute("data-world");
  if (currentBiome && !BIOME_AUDIO[currentBiome]) currentBiome = null;

  let soundOn = false;
  try { soundOn = localStorage.getItem("sound") === "on"; } catch (_) {}

  let audioCtx = null, masterGain = null, airFilter = null, airGain = null, surfLfoGain = null;
  let padOscA = null, padOscB = null, padOscC = null, padFilter = null, padGain = null;
  let noiseBuffer = null, revHP = null, reverbNode = null, reverbReturn = null;
  let voiceBus = null, voiceRevBus = null, voiceDelayIn = null, voiceDelayNode = null, voiceDelayFB = null, voiceDelayWet = null;
  let stepTimer = null, introTimer = null, suspendTimer = null;
  let lastTickAt = 0, lastHopAt = 0, lastLandAt = 0, lastRippleAt = 0, lastSpeedNorm = 0;
  let stepIdx = 0, seqGen = 0, nextNoteTime = 0;

  const btn = document.getElementById("sound-toggle");

  function activeProfile() {
    if (currentBiome && BIOME_AUDIO[currentBiome]) {
      const base = BIOME_AUDIO[currentBiome];
      const mood = WEATHER_MOOD[currentSeason];
      if (!mood) return base;
      const isMoon = currentBiome === "moon";
      return Object.assign({}, base, {
        bpm: Math.round((base.bpm || 72) * (mood.bpmScale || 1)),
        filterType: mood.filterType || base.filterType,
        cutoff: mood.cutoff !== undefined ? mood.cutoff : Math.round(base.cutoff * (mood.cutoffScale || 1)),
        q: mood.q !== undefined ? mood.q : base.q,
        airGain: isMoon ? base.airGain : Math.min(0.06, Math.max(0.0002, base.airGain * (mood.airScale || 1) + (mood.airAdd || 0))),
        padGain: Math.min(0.03, base.padGain * (mood.padScale || 1)),
        reverbMix: Math.min(0.55, (base.reverbMix || 0.30) + (mood.revAdd || 0)),
        surfGain: isMoon ? 0 : (mood.surfMin !== undefined ? Math.max(base.surfGain || 0, mood.surfMin) : (base.surfGain || 0)),
        delayFeedback: Math.min(0.28, (base.delayFeedback || 0.16) + (mood.delayAdd || 0)),
      });
    }
    return SEASON_AUDIO[currentSeason] || SEASON_AUDIO.spring;
  }

  function clearSequencer() {
    seqGen += 1;
    clearTimeout(stepTimer);
    clearTimeout(introTimer);
    stepTimer = null;
    introTimer = null;
    nextNoteTime = 0;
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
    const dur = 1.55;
    const len = Math.floor(ctx.sampleRate * dur);
    const buf = ctx.createBuffer(2, len, ctx.sampleRate);
    const preDelay = Math.floor(ctx.sampleRate * 0.016);
    for (let ch = 0; ch < 2; ch++) {
      const data = buf.getChannelData(ch);
      for (let i = preDelay; i < len; i++) {
        const t = (i - preDelay) / (len - preDelay);
        const fade = Math.min(1, (i - preDelay) / (ctx.sampleRate * 0.014));
        data[i] = (Math.random() * 2 - 1) * Math.pow(1 - t, 3.3) * fade;
      }
    }
    return buf;
  }

  // Every biome/session gets its own dry + reverb-send + tempo-synced delay inside voiceBus.
  // Rotating the bus fades out & disconnects ALL old notes, echoes, and reverb feeds cleanly -> ZERO overlap.
  function rotateVoiceBus(fadeOld) {
    if (!audioCtx || !masterGain) return;
    const now = audioCtx.currentTime;
    const oldDry = voiceBus;
    const oldRev = voiceRevBus;
    const oldDelayIn = voiceDelayIn;
    if (fadeOld && oldDry) {
      oldDry.gain.setTargetAtTime(0.0001, now, 0.025);
      if (oldRev) oldRev.gain.setTargetAtTime(0.0001, now, 0.025);
      if (oldDelayIn) oldDelayIn.gain.setTargetAtTime(0.0001, now, 0.02);
      setTimeout(() => {
        try { oldDry.disconnect(); } catch (_) {}
        try { if (oldRev) oldRev.disconnect(); } catch (_) {}
        try { if (oldDelayIn) oldDelayIn.disconnect(); } catch (_) {}
      }, 160);
    }

    const cfg = activeProfile();
    const beatSec = 60 / (cfg.bpm || 72);
    const dTime = Math.min(1.2, Math.max(0.14, beatSec * (cfg.delaySubdiv || 0.75)));

    const nextDry = audioCtx.createGain();
    nextDry.gain.setValueAtTime(fadeOld ? 0.0001 : 1, now);
    if (fadeOld) nextDry.gain.setTargetAtTime(1, now + 0.015, 0.03);
    nextDry.connect(masterGain);

    const nextRev = audioCtx.createGain();
    nextRev.gain.setValueAtTime(fadeOld ? 0.0001 : 1, now);
    if (fadeOld) nextRev.gain.setTargetAtTime(1, now + 0.015, 0.03);
    if (revHP) nextRev.connect(revHP);

    const nextDelayIn = audioCtx.createGain();
    nextDelayIn.gain.value = 1;
    const dNode = audioCtx.createDelay(1.5);
    dNode.delayTime.value = dTime;
    const dLP = audioCtx.createBiquadFilter();
    dLP.type = "lowpass";
    dLP.frequency.value = 1350;
    const dFB = audioCtx.createGain();
    dFB.gain.value = Math.min(0.32, cfg.delayFeedback || 0.22);
    const dWet = audioCtx.createGain();
    dWet.gain.value = 0.24;

    nextDelayIn.connect(dNode);
    dNode.connect(dLP);
    dLP.connect(dFB);
    dFB.connect(dNode);
    dLP.connect(dWet);
    dWet.connect(nextDry);
    dWet.connect(nextRev);

    voiceBus = nextDry;
    voiceRevBus = nextRev;
    voiceDelayIn = nextDelayIn;
    voiceDelayNode = dNode;
    voiceDelayFB = dFB;
    voiceDelayWet = dWet;
  }

  function connectPan(node, panVal, wetSend, delaySend) {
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
      if (voiceDelayIn && delaySend > 0) {
        const dg = audioCtx.createGain();
        dg.gain.value = delaySend;
        p.connect(dg);
        dg.connect(voiceDelayIn);
      }
    } else {
      node.connect(dryDest);
      if (revDest && wetSend > 0) {
        const wg = audioCtx.createGain();
        wg.gain.value = wetSend;
        node.connect(wg);
        wg.connect(revDest);
      }
      if (voiceDelayIn && delaySend > 0) {
        const dg = audioCtx.createGain();
        dg.gain.value = delaySend;
        node.connect(dg);
        dg.connect(voiceDelayIn);
      }
    }
  }

  function ensureAudio() {
    if (audioCtx) return audioCtx;
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    audioCtx = new Ctx();
    noiseBuffer = makePinkNoise(audioCtx);

    const dcHP = audioCtx.createBiquadFilter();
    dcHP.type = "highpass";
    dcHP.frequency.value = 32;

    const warmShelf = audioCtx.createBiquadFilter();
    warmShelf.type = "lowshelf";
    warmShelf.frequency.value = 175;
    warmShelf.gain.value = 2.0;

    const airLP = audioCtx.createBiquadFilter();
    airLP.type = "lowpass";
    airLP.frequency.value = 5400;
    airLP.Q.value = 0.55;

    const comp = audioCtx.createDynamicsCompressor();
    comp.threshold.value = -16;
    comp.knee.value = 20;
    comp.ratio.value = 2.5;
    comp.attack.value = 0.008;
    comp.release.value = 0.16;

    dcHP.connect(warmShelf);
    warmShelf.connect(airLP);
    airLP.connect(comp);
    comp.connect(audioCtx.destination);

    masterGain = audioCtx.createGain();
    masterGain.gain.value = 0.0001;
    masterGain.connect(dcHP);

    revHP = audioCtx.createBiquadFilter();
    revHP.type = "highpass";
    revHP.frequency.value = 240;
    reverbNode = audioCtx.createConvolver();
    reverbNode.buffer = makeReverbIR(audioCtx);
    const revLP = audioCtx.createBiquadFilter();
    revLP.type = "lowpass";
    revLP.frequency.value = 2100;
    reverbReturn = audioCtx.createGain();
    reverbReturn.gain.value = 0.30;
    revHP.connect(reverbNode);
    reverbNode.connect(revLP);
    revLP.connect(reverbReturn);
    reverbReturn.connect(masterGain);

    rotateVoiceBus(false);

    const noiseSrc = audioCtx.createBufferSource();
    noiseSrc.buffer = noiseBuffer;
    noiseSrc.loop = true;
    airFilter = audioCtx.createBiquadFilter();
    airGain = audioCtx.createGain();
    airGain.gain.value = 0.015;
    noiseSrc.connect(airFilter);
    airFilter.connect(airGain);
    airGain.connect(masterGain);
    noiseSrc.start();

    const surfLfo = audioCtx.createOscillator();
    surfLfo.frequency.value = 0.14;
    surfLfoGain = audioCtx.createGain();
    surfLfoGain.gain.value = 0;
    surfLfo.connect(surfLfoGain);
    surfLfoGain.connect(airGain.gain);
    surfLfo.start();

    padFilter = audioCtx.createBiquadFilter();
    padFilter.type = "lowpass";
    padFilter.frequency.value = 380;
    const padLfo = audioCtx.createOscillator();
    padLfo.frequency.value = 0.09;
    const padLfoGain = audioCtx.createGain();
    padLfoGain.gain.value = 85;
    padLfo.connect(padLfoGain);
    padLfoGain.connect(padFilter.frequency);
    padLfo.start();

    padGain = audioCtx.createGain();
    padGain.gain.value = 0.016;
    padOscA = audioCtx.createOscillator();
    padOscB = audioCtx.createOscillator();
    padOscC = audioCtx.createOscillator();
    padOscA.type = "sine";
    padOscB.type = "triangle";
    padOscC.type = "sine";
    const oscBGain = audioCtx.createGain();
    oscBGain.gain.value = 0.28;
    const oscCGain = audioCtx.createGain();
    oscCGain.gain.value = 0.22;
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

  function cancelAt(param, t) {
    if (!param) return;
    if (param.cancelAndHoldAtTime) { try { param.cancelAndHoldAtTime(t); return; } catch (_) {} }
    param.cancelScheduledValues(t);
  }

  function applyPadChord(freqs, immediate) {
    if (!audioCtx || !freqs || !freqs.length) return;
    const now = audioCtx.currentTime;
    const tc = immediate ? 0.018 : 0.085;
    cancelAt(padOscA.frequency, now);
    cancelAt(padOscB.frequency, now);
    cancelAt(padOscC.frequency, now);
    padOscA.frequency.setTargetAtTime(freqs[0], now, tc);
    padOscB.frequency.setTargetAtTime(freqs[1] || freqs[0] * 1.5, now, tc);
    padOscC.frequency.setTargetAtTime(freqs[2] || freqs[0] * 2.0, now, tc);
  }

  function syncSoundProfile(immediate) {
    if (!audioCtx) return;
    const cfg = activeProfile();
    const now = audioCtx.currentTime;
    const tc = immediate ? 0.02 : 0.22;
    const airScale = currentBiome === "moon" ? 0.001 : currentBiome === "coast" ? 0.032 : 0.020;
    airFilter.type = cfg.filterType;
    cancelAt(airFilter.frequency, now);
    cancelAt(airFilter.Q, now);
    cancelAt(airGain.gain, now);
    cancelAt(surfLfoGain.gain, now);
    airFilter.frequency.setTargetAtTime(cfg.cutoff + lastSpeedNorm * 160, now, tc);
    airFilter.Q.setTargetAtTime(cfg.q, now, tc);
    airGain.gain.setTargetAtTime(cfg.airGain + lastSpeedNorm * airScale, now, tc);
    surfLfoGain.gain.setTargetAtTime(cfg.surfGain || 0, now, tc);

    const ch = cfg.chords && cfg.chords[0];
    cancelAt(padGain.gain, now);
    if (immediate) {
      padGain.gain.setValueAtTime(0.0001, now);
      applyPadChord((ch && ch.pad) || cfg.pad, true);
      padGain.gain.setTargetAtTime(cfg.padGain, now + 0.035, 0.14);
    } else {
      applyPadChord((ch && ch.pad) || cfg.pad, false);
      padGain.gain.setTargetAtTime(cfg.padGain, now, tc);
    }
    cancelAt(padFilter.frequency, now);
    padFilter.frequency.setTargetAtTime(cfg.voice === "sonar" ? 190 : cfg.voice === "cosmos" ? 500 : 380, now, tc);
    if (reverbReturn) {
      cancelAt(reverbReturn.gain, now);
      reverbReturn.gain.setTargetAtTime(cfg.reverbMix || 0.30, now, tc);
    }
    if (voiceDelayNode && voiceDelayFB) {
      const beatSec = 60 / (cfg.bpm || 72);
      voiceDelayNode.delayTime.setTargetAtTime(Math.min(1.2, Math.max(0.14, beatSec * (cfg.delaySubdiv || 0.75))), now, tc);
      voiceDelayFB.gain.setTargetAtTime(Math.min(0.28, cfg.delayFeedback || 0.16), now, tc);
    }
  }

  function setSpeed(speedNorm) {
    if (!audioCtx || !soundOn) return;
    if (Math.abs(speedNorm - lastSpeedNorm) < 0.03 && speedNorm !== 0) return;
    lastSpeedNorm = speedNorm;
    const cfg = activeProfile();
    const now = audioCtx.currentTime;
    const airScale = currentBiome === "moon" ? 0.001 : currentBiome === "coast" ? 0.032 : 0.020;
    cancelAt(airFilter.frequency, now);
    cancelAt(airGain.gain, now);
    airFilter.frequency.setTargetAtTime(cfg.cutoff + speedNorm * 165, now, 0.18);
    airGain.gain.setTargetAtTime(cfg.airGain + speedNorm * airScale, now, 0.18);
  }

  // --- Expressive Instrument Primitives (scheduled at exact AudioContext timestamps t0) ---

  function playRhodesChord(t0, freqs, dur, amp, pan) {
    if (!audioCtx || !soundOn || !freqs) return;
    freqs.forEach((f, idx) => {
      const ts = t0 + idx * 0.012;
      const osc = audioCtx.createOscillator();
      const body2 = audioCtx.createOscillator();
      const tine = audioCtx.createOscillator();
      const b2g = audioCtx.createGain();
      const tg = audioCtx.createGain();
      const g = audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(f, ts);
      body2.type = "triangle";
      body2.frequency.setValueAtTime(f * 1.0012, ts);
      b2g.gain.value = 0.24;
      tine.type = "sine";
      tine.frequency.setValueAtTime(f * 4, ts);
      tg.gain.setValueAtTime(0.0001, ts);
      tg.gain.linearRampToValueAtTime(0.14, ts + 0.004);
      tg.gain.exponentialRampToValueAtTime(0.0001, ts + 0.055);
      g.gain.setValueAtTime(0.0001, ts);
      g.gain.linearRampToValueAtTime(amp, ts + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, ts + dur);
      osc.connect(g);
      body2.connect(b2g); b2g.connect(g);
      tine.connect(tg); tg.connect(g);
      connectPan(g, pan + (idx - 1.5) * 0.12, 0.24, 0);
      osc.start(ts); body2.start(ts); tine.start(ts);
      osc.stop(ts + dur + 0.04); body2.stop(ts + dur + 0.04); tine.stop(ts + dur + 0.04);
    });
  }

  function playUprightBass(t0, freq, dur, amp) {
    if (!audioCtx || !soundOn) return;
    const osc = audioCtx.createOscillator();
    const sub = audioCtx.createOscillator();
    const filter = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(freq * 1.012, t0);
    osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.02);
    sub.type = "sine";
    sub.frequency.setValueAtTime(freq, t0);
    filter.type = "lowpass";
    filter.frequency.setValueAtTime(420, t0);
    filter.frequency.exponentialRampToValueAtTime(140, t0 + dur * 0.78);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(amp, t0 + 0.009);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(filter); sub.connect(filter);
    filter.connect(g);
    connectPan(g, -0.06, 0.05, 0);
    osc.start(t0); sub.start(t0);
    osc.stop(t0 + dur + 0.03); sub.stop(t0 + dur + 0.03);
  }

  function playBrushTick(t0, accent, pan) {
    if (!audioCtx || !soundOn || !noiseBuffer) return;
    const src = audioCtx.createBufferSource();
    src.buffer = noiseBuffer;
    const hp = audioCtx.createBiquadFilter();
    hp.type = "bandpass";
    hp.frequency.value = accent ? 5400 : 4100;
    hp.Q.value = accent ? 1.4 : 0.9;
    const g = audioCtx.createGain();
    const peak = accent ? 0.020 : 0.011;
    const len = accent ? 0.085 : 0.042;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(peak, t0 + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + len);
    src.connect(hp); hp.connect(g);
    connectPan(g, pan, 0.09, 0);
    src.start(t0, Math.random() * 1.5, len + 0.02);
  }

  function playLoFiPerc(t0, kind) {
    if (!audioCtx || !soundOn) return;
    if (kind === "kick") {
      const osc = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(118, t0);
      osc.frequency.exponentialRampToValueAtTime(46, t0 + 0.10);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(0.052, t0 + 0.005);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.14);
      osc.connect(g);
      connectPan(g, 0, 0.04, 0);
      osc.start(t0); osc.stop(t0 + 0.16);
    } else if (noiseBuffer) {
      const src = audioCtx.createBufferSource();
      src.buffer = noiseBuffer;
      const bp = audioCtx.createBiquadFilter();
      bp.type = "bandpass";
      bp.frequency.value = 1850;
      bp.Q.value = 1.8;
      const g = audioCtx.createGain();
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(0.024, t0 + 0.004);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.075);
      src.connect(bp); bp.connect(g);
      connectPan(g, 0.18, 0.16, 0.08);
      src.start(t0, Math.random() * 1.5, 0.09);
    }
  }

  function playJazzLead(t0, freq, dur, pan) {
    if (!audioCtx || !soundOn) return;
    const osc = audioCtx.createOscillator();
    const sub = audioCtx.createOscillator();
    const sg = audioCtx.createGain();
    const lfo = audioCtx.createOscillator();
    const lfoG = audioCtx.createGain();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "sawtooth";
    osc.frequency.setValueAtTime(freq * 0.97, t0);
    osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.045);
    sub.type = "triangle";
    sub.frequency.setValueAtTime(freq, t0);
    sg.gain.value = 0.65;
    lfo.frequency.value = 5.4;
    lfoG.gain.value = 2.8;
    lfo.connect(lfoG); lfoG.connect(osc.frequency);
    flt.type = "lowpass";
    flt.frequency.setValueAtTime(750, t0);
    flt.frequency.linearRampToValueAtTime(1180, t0 + 0.09);
    flt.frequency.exponentialRampToValueAtTime(520, t0 + dur);
    flt.Q.value = 1.4;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.020, t0 + 0.032);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(flt); sub.connect(sg); sg.connect(flt); flt.connect(g);
    connectPan(g, pan, 0.28, 0.04);
    osc.start(t0); sub.start(t0); lfo.start(t0);
    osc.stop(t0 + dur + 0.04); sub.stop(t0 + dur + 0.04); lfo.stop(t0 + dur + 0.04);
  }

  function playCosmosBell(t0, freq, dur, pan, amp) {
    if (!audioCtx || !soundOn) return;
    const carrier = audioCtx.createOscillator();
    const mod = audioCtx.createOscillator();
    const modG = audioCtx.createGain();
    const g = audioCtx.createGain();
    carrier.type = "sine";
    carrier.frequency.setValueAtTime(freq, t0);
    mod.type = "sine";
    mod.frequency.setValueAtTime(freq * 2.0, t0);
    modG.gain.setValueAtTime(freq * 0.18, t0);
    modG.gain.exponentialRampToValueAtTime(0.5, t0 + Math.min(0.55, dur * 0.45));
    mod.connect(modG); modG.connect(carrier.frequency);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(amp || 0.022, t0 + 0.06);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    carrier.connect(g);
    connectPan(g, pan, 0.44, 0.10);
    carrier.start(t0); mod.start(t0);
    carrier.stop(t0 + dur + 0.06); mod.stop(t0 + dur + 0.06);
  }

  function playQuindar(t0, pan) {
    if (!audioCtx || !soundOn) return;
    const osc = audioCtx.createOscillator();
    const g = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(2524, t0);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.007, t0 + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.15);
    osc.connect(g);
    connectPan(g, pan, 0.36, 0.22);
    osc.start(t0); osc.stop(t0 + 0.17);
  }

  function playAbyssalSonar(t0, freq, pan) {
    if (!audioCtx || !soundOn) return;
    const osc = audioCtx.createOscillator();
    const sub = audioCtx.createOscillator();
    const sg = audioCtx.createGain();
    const g = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(freq, t0);
    osc.frequency.exponentialRampToValueAtTime(freq * 0.985, t0 + 1.5);
    sub.type = "sine";
    sub.frequency.setValueAtTime(freq * 0.5, t0);
    sg.gain.value = 0.20;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.028, t0 + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 1.55);
    osc.connect(g); sub.connect(sg); sg.connect(g);
    connectPan(g, pan, 0.50, 0.30);
    osc.start(t0); sub.start(t0);
    osc.stop(t0 + 1.62); sub.stop(t0 + 1.62);
  }

  function playHullCreak(t0, pan) {
    if (!audioCtx || !soundOn) return;
    const car = audioCtx.createOscillator();
    const mod = audioCtx.createOscillator();
    const modG = audioCtx.createGain();
    const bp = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    car.type = "sawtooth";
    car.frequency.setValueAtTime(148, t0);
    car.frequency.exponentialRampToValueAtTime(92, t0 + 1.25);
    mod.type = "sine";
    mod.frequency.setValueAtTime(49, t0);
    mod.frequency.linearRampToValueAtTime(29, t0 + 1.25);
    modG.gain.value = 76;
    mod.connect(modG); modG.connect(car.frequency);
    bp.type = "bandpass";
    bp.frequency.setValueAtTime(410, t0);
    bp.frequency.exponentialRampToValueAtTime(190, t0 + 1.25);
    bp.Q.value = 5.2;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.026, t0 + 0.22);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 1.35);
    car.connect(bp); bp.connect(g);
    connectPan(g, pan, 0.44, 0.18);
    car.start(t0); mod.start(t0);
    car.stop(t0 + 1.42); mod.stop(t0 + 1.42);
  }

  function playAbyssGroan(t0, fStart, fEnd, pan) {
    if (!audioCtx || !soundOn) return;
    const o1 = audioCtx.createOscillator();
    const o2 = audioCtx.createOscillator();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    o1.type = "sawtooth";
    o2.type = "sine";
    o1.frequency.setValueAtTime(fStart, t0);
    o1.frequency.exponentialRampToValueAtTime(fEnd, t0 + 2.2);
    o2.frequency.setValueAtTime(fStart * 1.414, t0);
    o2.frequency.exponentialRampToValueAtTime(fEnd * 1.414, t0 + 2.2);
    flt.type = "lowpass";
    flt.frequency.setValueAtTime(340, t0);
    flt.frequency.linearRampToValueAtTime(145, t0 + 2.2);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.024, t0 + 0.45);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 2.4);
    o1.connect(flt); o2.connect(flt); flt.connect(g);
    connectPan(g, pan, 0.44, 0.16);
    o1.start(t0); o2.start(t0);
    o1.stop(t0 + 2.48); o2.stop(t0 + 2.48);
  }

  function playTanpuraPluck(t0, freq, pan) {
    if (!audioCtx || !soundOn) return;
    const osc = audioCtx.createOscillator();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "sawtooth";
    osc.frequency.setValueAtTime(freq, t0);
    flt.type = "lowpass";
    flt.frequency.setValueAtTime(1180, t0);
    flt.frequency.exponentialRampToValueAtTime(280, t0 + 0.48);
    flt.Q.value = 1.2;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.017, t0 + 0.018);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.52);
    osc.connect(flt); flt.connect(g);
    connectPan(g, pan, 0.22, 0.06);
    osc.start(t0); osc.stop(t0 + 0.56);
  }

  function playSitarMeend(t0, fFrom, fTo, dur, pan) {
    if (!audioCtx || !soundOn) return;
    const d = dur || 0.85;
    const osc = audioCtx.createOscillator();
    const sym = audioCtx.createOscillator();
    const sg = audioCtx.createGain();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "sawtooth";
    osc.frequency.setValueAtTime(fFrom, t0);
    osc.frequency.exponentialRampToValueAtTime(fTo, t0 + 0.14);
    sym.type = "sine";
    sym.frequency.setValueAtTime(fTo * 2, t0);
    sg.gain.value = 0.18;
    flt.type = "bandpass";
    flt.frequency.setValueAtTime(1480, t0);
    flt.frequency.exponentialRampToValueAtTime(540, t0 + d * 0.82);
    flt.Q.value = 1.25;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.028, t0 + 0.014);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + d);
    osc.connect(flt); sym.connect(sg); sg.connect(flt);
    flt.connect(g);
    connectPan(g, pan, 0.28, 0.05);
    osc.start(t0); sym.start(t0);
    osc.stop(t0 + d + 0.04); sym.stop(t0 + d + 0.04);
  }

  function playHandDrum(t0, isLow, pan) {
    if (!audioCtx || !soundOn) return;
    const osc = audioCtx.createOscillator();
    const g = audioCtx.createGain();
    osc.type = "sine";
    if (isLow) {
      osc.frequency.setValueAtTime(138, t0);
      osc.frequency.exponentialRampToValueAtTime(60, t0 + 0.12);
    } else {
      osc.frequency.setValueAtTime(355, t0);
      osc.frequency.exponentialRampToValueAtTime(245, t0 + 0.05);
    }
    const peak = isLow ? 0.042 : 0.022;
    const dur = isLow ? 0.19 : 0.09;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(peak, t0 + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(g);
    connectPan(g, pan, 0.09, 0);
    osc.start(t0); osc.stop(t0 + dur + 0.02);
  }

  function playBowl(t0, freq, pan) {
    if (!audioCtx || !soundOn) return;
    [[1, 0.026, 2.4], [2.756, 0.008, 1.5]].forEach(([ratio, amp, dur]) => {
      const osc = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(freq * ratio, t0);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(amp, t0 + 0.05);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(g);
      connectPan(g, pan, 0.40, 0.12);
      osc.start(t0); osc.stop(t0 + dur + 0.05);
    });
  }

  function playFlute(t0, freq, dur, pan) {
    if (!audioCtx || !soundOn) return;
    const osc = audioCtx.createOscillator();
    const lfo = audioCtx.createOscillator();
    const lfoG = audioCtx.createGain();
    const g = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(freq * 0.95, t0);
    osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.11);
    lfo.frequency.value = 4.8;
    lfoG.gain.value = 2.8;
    lfo.connect(lfoG); lfoG.connect(osc.frequency);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.020, t0 + 0.14);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(g);
    connectPan(g, pan, 0.40, 0.10);
    if (noiseBuffer) {
      const puff = audioCtx.createBufferSource();
      puff.buffer = noiseBuffer;
      const bp = audioCtx.createBiquadFilter();
      bp.type = "bandpass";
      bp.frequency.value = freq * 1.4;
      bp.Q.value = 2.5;
      const pg = audioCtx.createGain();
      pg.gain.setValueAtTime(0.0001, t0);
      pg.gain.linearRampToValueAtTime(0.008, t0 + 0.05);
      pg.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.22);
      puff.connect(bp); bp.connect(pg);
      connectPan(pg, pan, 0.25, 0);
      puff.start(t0, Math.random(), 0.24);
    }
    osc.start(t0); lfo.start(t0);
    osc.stop(t0 + dur + 0.05); lfo.stop(t0 + dur + 0.05);
  }

  function playMarimba(t0, freq, pan, amp) {
    if (!audioCtx || !soundOn) return;
    const osc = audioCtx.createOscillator();
    const over = audioCtx.createOscillator();
    const og = audioCtx.createGain();
    const g = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(freq, t0);
    over.type = "triangle";
    over.frequency.setValueAtTime(freq * 4, t0);
    og.gain.setValueAtTime(0.16, t0);
    og.gain.exponentialRampToValueAtTime(0.001, t0 + 0.042);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(amp || 0.030, t0 + 0.005);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.26);
    osc.connect(g); over.connect(og); og.connect(g);
    connectPan(g, pan, 0.22, 0.06);
    osc.start(t0); over.start(t0);
    osc.stop(t0 + 0.29); over.stop(t0 + 0.29);
  }

  function playKotoPluck(t0, freq, dur, pan, amp) {
    if (!audioCtx || !soundOn) return;
    const d = dur || 0.34;
    const osc = audioCtx.createOscillator();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "sawtooth";
    osc.frequency.setValueAtTime(freq * 0.992, t0);
    osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.022);
    flt.type = "lowpass";
    flt.frequency.setValueAtTime(2200, t0);
    flt.frequency.exponentialRampToValueAtTime(420, t0 + d * 0.75);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(amp || 0.024, t0 + 0.005);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + d);
    osc.connect(flt); flt.connect(g);
    connectPan(g, pan, 0.28, 0.06);
    osc.start(t0); osc.stop(t0 + d + 0.04);
  }

  function playOudPluck(t0, freq, pan) {
    if (!audioCtx || !soundOn) return;
    const osc = audioCtx.createOscillator();
    const over = audioCtx.createOscillator();
    const og = audioCtx.createGain();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(freq * 0.98, t0);
    osc.frequency.exponentialRampToValueAtTime(freq, t0 + 0.032);
    over.type = "sawtooth";
    over.frequency.setValueAtTime(freq * 2, t0);
    og.gain.value = 0.16;
    flt.type = "bandpass";
    flt.frequency.setValueAtTime(freq * 2.2, t0);
    flt.Q.value = 1.0;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(0.028, t0 + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.27);
    osc.connect(flt); over.connect(og); og.connect(flt);
    flt.connect(g);
    connectPan(g, pan, 0.26, 0.06);
    osc.start(t0); over.start(t0);
    osc.stop(t0 + 0.30); over.stop(t0 + 0.30);
  }

  function playFeltNote(t0, freq, dur, pan, amp) {
    if (!audioCtx || !soundOn) return;
    const osc = audioCtx.createOscillator();
    const harm = audioCtx.createOscillator();
    const hg = audioCtx.createGain();
    const flt = audioCtx.createBiquadFilter();
    const g = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(freq, t0);
    harm.type = "triangle";
    harm.frequency.setValueAtTime(freq * 2, t0);
    hg.gain.value = 0.18;
    flt.type = "lowpass";
    flt.frequency.setValueAtTime(980, t0);
    flt.frequency.exponentialRampToValueAtTime(420, t0 + dur);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.linearRampToValueAtTime(amp || 0.021, t0 + 0.016);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(flt); harm.connect(hg); hg.connect(flt); flt.connect(g);
    connectPan(g, pan, 0.28, 0.06);
    osc.start(t0); harm.start(t0);
    osc.stop(t0 + dur + 0.04); harm.stop(t0 + dur + 0.04);
  }

  // --- Sample-Accurate 16-Step/Bar Lookahead Scheduler (Zero timer jitter & zero overlap) ---

  function stepDeltaSec(cfg, idx) {
    const q = 60 / (cfg.bpm || 72);
    const sw = cfg.swing || 0;
    const sub = idx % 4;
    if (!sw) return q * 0.25;
    if (sub === 0) return q * 0.25 * (1 + sw);
    if (sub === 1) return q * 0.25 * (1 + sw);
    if (sub === 2) return q * 0.25 * (1 - sw);
    return q * 0.25 * (1 - sw);
  }

  function triggerNoteAt(t0, sIdx) {
    const cfg = activeProfile();
    const chords = cfg.chords;
    const bar = Math.floor(sIdx / 16) % chords.length;
    const beatStep = sIdx % 16;
    const ch = chords[bar];
    const beatSec = 60 / (cfg.bpm || 72);

    if (beatStep === 0 && ch && ch.pad) {
      applyPadChord(ch.pad, false);
    }

    const v = cfg.voice;
    if (v === "rhodes") {
      // NYC JAZZ (106 BPM, 16-step): crisp walking bass (< 1 beat), Charleston Rhodes, ride spang-a-lang, composed horn line
      if ((beatStep % 4) === 0 && ch.walk) {
        playUprightBass(t0, ch.walk[beatStep >> 2], beatSec * 0.72, 0.052);
      }
      if ((bar % 2 === 0 && (beatStep === 0 || beatStep === 6)) || (bar % 2 === 1 && (beatStep === 2 || beatStep === 10))) {
        playRhodesChord(t0, ch.chord, beatSec * 0.85, 0.018, beatStep < 6 ? -0.16 : 0.16);
      }
      if (beatStep === 0 || beatStep === 4 || beatStep === 6 || beatStep === 8 || beatStep === 12 || beatStep === 14) {
        playBrushTick(t0, beatStep === 4 || beatStep === 12, 0.30);
      }
      if (ch.mel) {
        for (let i = 0; i < ch.mel.length; i++) {
          if (ch.mel[i][0] === beatStep) {
            playJazzLead(t0, ch.mel[i][1], beatSec * ch.mel[i][2], bar % 2 === 0 ? -0.14 : 0.18);
          }
        }
      }
    } else if (v === "cosmos") {
      // MOON (64 BPM): weightless crystalline space arpeggio + sub pulse + rare Apollo Quindar
      if (beatStep === 0 && ch.bass) {
        playUprightBass(t0, ch.bass, beatSec * 1.4, 0.020);
      }
      if (ch.arp) {
        for (let i = 0; i < ch.arp.length; i++) {
          if (ch.arp[i][0] === beatStep) {
            playCosmosBell(t0, ch.arp[i][1], beatSec * ch.arp[i][2], (i % 2 === 0 ? -0.38 : 0.38), 0.020);
          }
        }
      }
      if (bar === 3 && beatStep === 14) {
        playQuindar(t0, 0.40);
      }
    } else if (v === "sonar") {
      // MARIANA (58 BPM): sparse sonar pings, creaks & trench whale groan — zero overlapping sub mud
      if (beatStep === 0 && ch.bass) playUprightBass(t0, ch.bass, beatSec * 1.5, 0.040);
      if (beatStep === 0 && ch.sonar) playAbyssalSonar(t0, ch.sonar, bar === 0 ? -0.32 : 0.32);
      if (beatStep === 8 && ch.creak) playHullCreak(t0, 0.42);
      if (beatStep === 2 && ch.groan) playAbyssGroan(t0, ch.groan[0], ch.groan[1], bar === 1 ? -0.25 : 0.25);
      if (beatStep === 12 && ch.bell) playCosmosBell(t0, ch.bell, beatSec * 0.72, 0.35, 0.014);
    } else if (v === "sitar") {
      // DELHI RAAG YAMAN (88 BPM): tight tanpura cycle + Teentaal tabla + composed sitar bandish
      if ((beatStep % 4) === 0 && ch.tanpura) {
        playTanpuraPluck(t0, ch.tanpura[beatStep >> 2], -0.22);
      }
      if (beatStep === 0 || beatStep === 4 || beatStep === 8) playHandDrum(t0, true, 0.14);
      else if (beatStep === 2 || beatStep === 6 || beatStep === 10 || beatStep === 12 || beatStep === 14) playHandDrum(t0, false, 0.24);
      if (ch.sitar) {
        for (let i = 0; i < ch.sitar.length; i++) {
          if (ch.sitar[i][0] === beatStep) {
            const pair = ch.sitar[i][1];
            playSitarMeend(t0, pair[0], pair[1], beatSec * ch.sitar[i][2], 0.20);
          }
        }
      }
    } else if (v === "bowl") {
      // HIMALAYAS (68 BPM): resonant singing bowl every 2 bars + composed breathy bansuri phrases
      if (beatStep === 0 && ch.bowl) playBowl(t0, ch.bowl, bar === 0 ? -0.30 : 0.30);
      if (ch.flute) {
        for (let i = 0; i < ch.flute.length; i++) {
          if (ch.flute[i][0] === beatStep) {
            playFlute(t0, ch.flute[i][1], beatSec * ch.flute[i][2], 0.16);
          }
        }
      }
    } else if (v === "marimba") {
      // COAST (98 BPM): bouncy coastal bass + syncopated wooden marimba ostinato + brushed shaker
      if (ch.bass && (beatStep === 0 || beatStep === 8)) {
        playUprightBass(t0, ch.bass[beatStep === 0 ? 0 : 1], beatSec * 0.85, 0.034);
      }
      if (ch.marimba) {
        for (let i = 0; i < ch.marimba.length; i++) {
          if (ch.marimba[i][0] === beatStep) {
            playMarimba(t0, ch.marimba[i][1], (i - 2.5) * 0.12, i === 0 ? 0.030 : 0.022);
          }
        }
      }
      if (beatStep === 2 || beatStep === 6 || beatStep === 10 || beatStep === 14) {
        playBrushTick(t0, false, -0.28);
      }
    } else if (v === "koto") {
      // TOKYO (86 BPM): lo-fi city-pop groove (Em9->A13->Dmaj9->B7alt) + koto counter-melody
      if (ch.bass && (beatStep === 0 || beatStep === 8)) {
        playUprightBass(t0, ch.bass[beatStep === 0 ? 0 : 1], beatSec * 0.88, 0.036);
      }
      if (beatStep === 0 || beatStep === 6) {
        playRhodesChord(t0, ch.chord, beatSec * 0.82, 0.015, -0.16);
      }
      if (beatStep === 0 || beatStep === 7 || beatStep === 10) playLoFiPerc(t0, "kick");
      else if (beatStep === 4 || beatStep === 12) playLoFiPerc(t0, "rim");
      if (ch.koto) {
        for (let i = 0; i < ch.koto.length; i++) {
          if (ch.koto[i][0] === beatStep) {
            playKotoPluck(t0, ch.koto[i][1], ch.koto[i][2], 0.24, 0.022);
          }
        }
      }
    } else if (v === "desert") {
      // THAR (92 BPM): Hijaz oud melodic phrase + duff frame-drum groove
      if (beatStep === 0 && ch.bass) playUprightBass(t0, ch.bass, beatSec * 0.90, 0.032);
      if (beatStep === 0 || beatStep === 6 || beatStep === 8) playHandDrum(t0, true, -0.18);
      else if (beatStep === 2 || beatStep === 4 || beatStep === 10 || beatStep === 12 || beatStep === 14) playHandDrum(t0, false, 0.22);
      if (ch.oud) {
        for (let i = 0; i < ch.oud.length; i++) {
          if (ch.oud[i][0] === beatStep) {
            playOudPluck(t0, ch.oud[i][1], 0.18);
          }
        }
      }
    } else {
      // Home seasons: delicate felt-piano arpeggio motif + warm root bass
      if (beatStep === 0 && ch.bass) playUprightBass(t0, ch.bass, beatSec * 1.4, 0.020);
      const arpSteps = [2, 4, 6, 10, 12, 14];
      const idx = arpSteps.indexOf(beatStep);
      if (idx >= 0 && ch.arp && ch.arp[idx]) {
        playFeltNote(t0, ch.arp[idx], beatSec * (idx === 5 ? 0.40 : 0.48), (idx - 2.5) * 0.14, 0.019);
      }
    }
  }

  function runScheduler(gen) {
    if (gen !== seqGen || !audioCtx || !soundOn || document.hidden) return;
    const cfg = activeProfile();
    const now = audioCtx.currentTime;
    if (!nextNoteTime || nextNoteTime < now - 0.025) {
      nextNoteTime = now + 0.015;
    }
    let scheduled = 0;
    while (nextNoteTime < now + 0.10 && scheduled < 6) {
      triggerNoteAt(nextNoteTime, stepIdx);
      nextNoteTime += stepDeltaSec(cfg, stepIdx);
      stepIdx = (stepIdx + 1) % (cfg.chords.length * 16);
      scheduled += 1;
    }
    stepTimer = setTimeout(() => runScheduler(gen), 25);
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
    syncSoundProfile(isFresh);
    cancelAt(masterGain.gain, ctx.currentTime);
    masterGain.gain.setTargetAtTime(1.18, ctx.currentTime, 0.24);
    if (playImmediate) {
      stepIdx = 0;
      introTimer = setTimeout(() => {
        if (gen !== seqGen || !soundOn || document.hidden) return;
        nextNoteTime = audioCtx.currentTime + 0.02;
        runScheduler(gen);
      }, 65);
    } else {
      nextNoteTime = ctx.currentTime + 0.04;
      runScheduler(gen);
    }
    return true;
  }

  function stopPlayback() {
    clearSequencer();
    if (audioCtx && masterGain) {
      cancelAt(masterGain.gain, audioCtx.currentTime);
      masterGain.gain.setTargetAtTime(0.0001, audioCtx.currentTime, 0.10);
      suspendTimer = setTimeout(() => {
        if (!soundOn && audioCtx && audioCtx.state === "running") audioCtx.suspend().catch(() => {});
      }, 380);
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
      g.gain.linearRampToValueAtTime(idx === 0 ? 0.024 : 0.009, now + 0.006);
      g.gain.exponentialRampToValueAtTime(0.0001, now + (idx === 0 ? 0.50 : 0.26));
      osc.connect(g); g.connect(masterGain);
      osc.start(now); osc.stop(now + 0.55);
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
    osc.frequency.exponentialRampToValueAtTime(f1, now + 0.085);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(0.024, now + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.11);
    osc.connect(g); g.connect(masterGain);
    osc.start(now); osc.stop(now + 0.13);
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
    osc.frequency.exponentialRampToValueAtTime(42, now + 0.085);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(0.030 * scale, now + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.10);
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
      g.gain.linearRampToValueAtTime(0.026, t0 + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.36);
      osc.connect(g);
      connectPan(g, idx === 0 ? -0.15 : 0.15, 0.20, 0.10);
      osc.start(t0); osc.stop(t0 + 0.40);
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
    hp.frequency.value = 1550;
    const g = audioCtx.createGain();
    g.gain.setValueAtTime(0.022, now);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.020);
    src.connect(hp); hp.connect(g); g.connect(masterGain);
    src.start(now, Math.random() * 1.5, 0.024);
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
    osc.frequency.exponentialRampToValueAtTime(810, now + 0.06);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(0.018, now + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.085);
    osc.connect(g); g.connect(masterGain);
    osc.start(now); osc.stop(now + 0.095);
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
    g.gain.linearRampToValueAtTime(0.040, now + 0.015);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.10);
    src.connect(bp); bp.connect(g); g.connect(masterGain);
    src.start(now, Math.random() * 1.5, 0.11);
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
    if (!name || typeof name !== "string") return;
    if (!currentBiome && !SEASONS.includes(name)) return;
    if (currentSeason === name) return;
    currentSeason = name;
    syncSoundProfile(false);
  }

  function setBiome(name) {
    if (!BIOME_AUDIO[name]) {
      if (currentBiome === null) return;
      currentBiome = null;
      syncSoundProfile(false);
      return;
    }
    if (currentBiome === name) return;
    currentBiome = name;
    stepIdx = 0;
    if (waitingForGesture && !audioCtx) return;
    clearSequencer();
    if (audioCtx) rotateVoiceBus(true);
    syncSoundProfile(true);
    if (soundOn) {
      if (!audioCtx) {
        startPlayback(true);
      } else {
        const gen = seqGen;
        if (audioCtx.state !== "running") audioCtx.resume().catch(() => {});
        introTimer = setTimeout(() => {
          if (gen !== seqGen || !soundOn || document.hidden) return;
          nextNoteTime = audioCtx.currentTime + 0.02;
          runScheduler(gen);
        }, 70);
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
      const gen = seqGen;
      if (audioCtx.state !== "running") audioCtx.resume().catch(() => {});
      nextNoteTime = audioCtx.currentTime + 0.03;
      runScheduler(gen);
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
    getSeason: () => currentSeason,
    getVoice: () => activeProfile().voice || "chime",
    getBpm: () => activeProfile().bpm || 72,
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
