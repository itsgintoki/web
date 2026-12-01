(function (root) {
  const SEASONS = ["spring", "summer", "monsoon", "autumn"];
  const SEASON_AUDIO = {
    spring: { voice: "chime", bpm: 74, swing: 0, pad: [146.83, 220, 293.66], filterType: "lowpass", cutoff: 340, q: 0.5, airGain: 0.012, padGain: 0.015, delaySubdiv: 0.75, delayFeedback: 0.22, reverbMix: 0.30, surfGain: 0, chords: [
      { pad: [146.83, 220, 293.66], bass: 73.42, arp: [293.66, 369.99, 440, 554.37, 440, 369.99] },
      { pad: [196, 293.66, 392], bass: 98, arp: [293.66, 392, 493.88, 587.33, 493.88, 392] },
      { pad: [164.81, 246.94, 329.63], bass: 82.41, arp: [329.63, 392, 493.88, 659.25, 493.88, 392] },
      { pad: [110, 164.81, 220], bass: 110, arp: [277.18, 329.63, 440, 554.37, 440, 329.63] },
    ] },
    summer: { voice: "chime", bpm: 80, swing: 0, pad: [130.81, 196, 261.63], filterType: "lowpass", cutoff: 430, q: 0.55, airGain: 0.016, padGain: 0.016, delaySubdiv: 0.75, delayFeedback: 0.20, reverbMix: 0.28, surfGain: 0, chords: [
      { pad: [130.81, 196, 261.63], bass: 65.41, arp: [261.63, 329.63, 392, 493.88, 392, 329.63] },
      { pad: [174.61, 261.63, 349.23], bass: 87.31, arp: [261.63, 349.23, 440, 523.25, 440, 349.23] },
      { pad: [146.83, 220, 293.66], bass: 73.42, arp: [293.66, 349.23, 440, 523.25, 440, 349.23] },
      { pad: [196, 293.66, 392], bass: 98, arp: [293.66, 392, 493.88, 587.33, 493.88, 392] },
    ] },
    monsoon: { voice: "chime", bpm: 68, swing: 0, pad: [110, 164.81, 220], filterType: "bandpass", cutoff: 720, q: 0.6, airGain: 0.056, padGain: 0.014, delaySubdiv: 0.75, delayFeedback: 0.24, reverbMix: 0.34, surfGain: 0, chords: [
      { pad: [110, 164.81, 220], bass: 55, arp: [220, 261.63, 329.63, 392, 329.63, 261.63] },
      { pad: [146.83, 220, 293.66], bass: 73.42, arp: [261.63, 293.66, 349.23, 440, 349.23, 293.66] },
      { pad: [130.81, 196, 261.63], bass: 65.41, arp: [246.94, 293.66, 392, 440, 392, 293.66] },
      { pad: [164.81, 246.94, 329.63], bass: 82.41, arp: [246.94, 329.63, 392, 493.88, 392, 329.63] },
    ] },
    autumn: { voice: "chime", bpm: 66, swing: 0, pad: [174.61, 261.63, 349.23], filterType: "bandpass", cutoff: 500, q: 0.95, airGain: 0.022, padGain: 0.015, delaySubdiv: 0.75, delayFeedback: 0.22, reverbMix: 0.32, surfGain: 0, chords: [
      { pad: [174.61, 261.63, 349.23], bass: 87.31, arp: [261.63, 349.23, 440, 523.25, 440, 349.23] },
      { pad: [146.83, 220, 293.66], bass: 73.42, arp: [261.63, 329.63, 392, 440, 392, 329.63] },
      { pad: [130.81, 196, 261.63], bass: 65.41, arp: [246.94, 293.66, 392, 523.25, 392, 293.66] },
      { pad: [164.81, 246.94, 329.63], bass: 82.41, arp: [246.94, 329.63, 392, 493.88, 392, 329.63] },
    ] },
  };
  const BIOME_AUDIO = {
    nyc: { voice: "rhodes", bpm: 106, swing: 0.24, pad: [146.83, 220, 293.66], filterType: "lowpass", cutoff: 250, q: 0.5, airGain: 0.008, padGain: 0.008, delaySubdiv: 0.5, delayFeedback: 0.12, reverbMix: 0.24, surfGain: 0, chords: [
      { pad: [146.83, 220, 293.66], chord: [261.63, 329.63, 349.23, 440], walk: [73.42, 87.31, 110, 123.47], mel: [[2, 587.33, 0.82], [6, 659.25, 0.82], [10, 698.46, 0.82], [14, 659.25, 0.42]] },
      { pad: [98, 196, 293.66], chord: [246.94, 329.63, 349.23, 440], walk: [98, 123.47, 146.83, 103.83], mel: [[0, 587.33, 1.25], [6, 523.25, 0.82], [10, 493.88, 0.82], [14, 440, 0.42]] },
      { pad: [130.81, 196, 261.63], chord: [246.94, 293.66, 329.63, 392], walk: [65.41, 82.41, 98, 110], mel: [[2, 493.88, 0.82], [6, 587.33, 0.82], [10, 659.25, 1.32]] },
      { pad: [110, 164.81, 220], chord: [233.08, 277.18, 329.63, 392], walk: [110, 98, 82.41, 69.30], mel: [[2, 659.25, 0.82], [6, 554.37, 0.82], [10, 587.33, 1.22]] },
    ] },
    moon: { voice: "cosmos", bpm: 64, swing: 0, pad: [92.5, 138.59, 185], filterType: "lowpass", cutoff: 140, q: 0.4, airGain: 0.0003, padGain: 0.022, delaySubdiv: 0.5, delayFeedback: 0.16, reverbMix: 0.44, surfGain: 0, chords: [
      { pad: [92.5, 138.59, 277.18], bass: 46.25, arp: [[0, 369.99, 0.78], [4, 554.37, 0.78], [8, 830.61, 0.78], [12, 932.33, 0.78]] },
      { pad: [77.78, 116.54, 233.08], bass: 77.78, arp: [[0, 311.13, 0.78], [4, 466.16, 0.78], [8, 698.46, 0.78], [12, 739.99, 0.78]] },
      { pad: [123.47, 185, 246.94], bass: 61.74, arp: [[0, 493.88, 0.78], [4, 698.46, 0.78], [8, 932.33, 0.78], [12, 739.99, 0.78]] },
      { pad: [69.3, 138.59, 207.65], bass: 69.3, arp: [[0, 415.3, 0.78], [4, 554.37, 0.78], [8, 739.99, 0.78], [12, 622.25, 0.72]] },
    ] },
    mariana: { voice: "sonar", bpm: 58, swing: 0, pad: [41.2, 61.74, 82.41], filterType: "lowpass", cutoff: 130, q: 0.5, airGain: 0.015, padGain: 0.020, delaySubdiv: 0.5, delayFeedback: 0.18, reverbMix: 0.46, surfGain: 0.010, chords: [
      { pad: [41.2, 61.74, 82.41], bass: 41.2, sonar: 987.77, creak: true, tones: [659.25, 622.25] },
      { pad: [41.2, 61.74, 82.41], groan: [116.54, 103.83], bell: 622.25 },
      { pad: [43.65, 65.41, 87.31], bass: 43.65, sonar: 698.46, tones: [587.33, 554.37] },
      { pad: [41.2, 61.74, 82.41], groan: [103.83, 92.5], bell: 739.99 },
    ] },
    delhi: { voice: "sitar", bpm: 88, swing: 0, pad: [146.83, 220, 293.66], filterType: "lowpass", cutoff: 320, q: 0.5, airGain: 0.011, padGain: 0.012, delaySubdiv: 0.5, delayFeedback: 0.14, reverbMix: 0.28, surfGain: 0, chords: [
      { pad: [146.83, 220, 293.66], tanpura: [220, 293.66, 293.66, 146.83], sitar: [[2, [277.18, 329.63], 1.25], [8, [329.63, 369.99], 0.82], [12, [369.99, 415.3], 1.15]] },
      { pad: [146.83, 220, 293.66], tanpura: [220, 293.66, 293.66, 146.83], sitar: [[2, [415.3, 440], 1.45], [10, [440, 493.88], 1.35]] },
      { pad: [146.83, 220, 369.99], tanpura: [220, 293.66, 293.66, 146.83], sitar: [[2, [493.88, 554.37], 1.25], [8, [554.37, 587.33], 1.20], [14, [587.33, 554.37], 0.72]] },
      { pad: [146.83, 220, 293.66], tanpura: [220, 293.66, 293.66, 146.83], sitar: [[2, [493.88, 440], 1.25], [8, [415.3, 369.99], 0.82], [12, [329.63, 293.66], 1.15]] },
    ] },
    himalayas: { voice: "bowl", bpm: 68, swing: 0, pad: [110, 164.81, 220], filterType: "bandpass", cutoff: 620, q: 0.85, airGain: 0.036, padGain: 0.016, delaySubdiv: 0.75, delayFeedback: 0.18, reverbMix: 0.40, surfGain: 0.012, chords: [
      { pad: [110, 164.81, 220], bowl: 220, flute: [[4, 440, 1.30], [10, 523.25, 1.25]] },
      { pad: [98, 146.83, 196], bowl: null, flute: [[2, 587.33, 1.25], [8, 659.25, 1.05], [13, 587.33, 0.62]] },
      { pad: [87.31, 130.81, 174.61], bowl: 261.63, flute: [[4, 523.25, 1.30], [10, 659.25, 1.25]] },
      { pad: [82.41, 123.47, 164.81], bowl: null, flute: [[2, 493.88, 1.30], [8, 440, 1.65]] },
    ] },
    coast: { voice: "marimba", bpm: 98, swing: 0.10, pad: [87.31, 130.81, 174.61], filterType: "lowpass", cutoff: 420, q: 0.45, airGain: 0.036, padGain: 0.013, delaySubdiv: 0.5, delayFeedback: 0.14, reverbMix: 0.28, surfGain: 0.030, chords: [
      { pad: [87.31, 130.81, 174.61], bass: [87.31, 130.81], marimba: [[0, 349.23], [3, 440], [6, 523.25], [8, 659.25], [11, 523.25], [14, 440]] },
      { pad: [73.42, 110, 146.83], bass: [73.42, 110], marimba: [[0, 293.66], [3, 349.23], [6, 440], [8, 587.33], [11, 440], [14, 349.23]] },
      { pad: [116.54, 174.61, 233.08], bass: [58.27, 87.31], marimba: [[0, 233.08], [3, 293.66], [6, 349.23], [8, 440], [11, 349.23], [14, 293.66]] },
      { pad: [130.81, 196, 261.63], bass: [65.41, 98], marimba: [[0, 261.63], [3, 329.63], [6, 392], [8, 440], [11, 392], [14, 329.63]] },
    ] },
    tokyo: { voice: "koto", bpm: 86, swing: 0.15, pad: [82.41, 123.47, 164.81], filterType: "bandpass", cutoff: 760, q: 0.65, airGain: 0.032, padGain: 0.012, delaySubdiv: 0.75, delayFeedback: 0.14, reverbMix: 0.34, surfGain: 0, chords: [
      { pad: [82.41, 123.47, 164.81], bass: [82.41, 123.47], chord: [246.94, 293.66, 369.99, 493.88], koto: [[6, 587.33, 0.25], [8, 659.25, 0.44], [14, 739.99, 0.26]] },
      { pad: [110, 164.81, 220], bass: [55, 82.41], chord: [246.94, 277.18, 329.63, 392], koto: [[2, 739.99, 0.42], [6, 659.25, 0.42], [10, 587.33, 0.42], [14, 554.37, 0.26]] },
      { pad: [73.42, 110, 146.83], bass: [73.42, 110], chord: [277.18, 329.63, 369.99, 440], koto: [[6, 587.33, 0.42], [10, 659.25, 0.42], [14, 880, 0.26]] },
      { pad: [61.74, 123.47, 185], bass: [61.74, 92.5], chord: [246.94, 311.13, 349.23, 440], koto: [[2, 739.99, 0.42], [6, 659.25, 0.42], [10, 622.25, 0.42], [14, 493.88, 0.26]] },
    ] },
    thar: { voice: "desert", bpm: 92, swing: 0, pad: [146.83, 220, 293.66], filterType: "bandpass", cutoff: 480, q: 1.0, airGain: 0.028, padGain: 0.016, delaySubdiv: 0.75, delayFeedback: 0.16, reverbMix: 0.34, surfGain: 0.014, chords: [
      { pad: [146.83, 220, 293.66], bass: 73.42, oud: [[0, 293.66], [3, 311.13], [6, 369.99], [8, 392], [11, 440]] },
      { pad: [155.56, 233.08, 311.13], bass: 77.78, oud: [[0, 466.16], [3, 440], [6, 392], [10, 369.99], [14, 311.13]] },
      { pad: [130.81, 196, 261.63], bass: 65.41, oud: [[0, 392], [3, 369.99], [6, 311.13], [8, 293.66], [12, 369.99]] },
      { pad: [146.83, 220, 293.66], bass: 73.42, oud: [[0, 440], [4, 369.99], [8, 311.13], [12, 293.66]] },
    ] },
  };
  const WEATHER_MOOD = {
    spring: { cutoffScale: 1.04, revAdd: 0.02 }, sakura: { cutoffScale: 1.06, revAdd: 0.04 }, breeze: { cutoffScale: 1.05, airScale: 1.12 }, clear: {},
    summer: { cutoffScale: 1.24, bpmScale: 1.04, airScale: 1.15 }, sun: { cutoffScale: 1.24, bpmScale: 1.04, airScale: 1.15 },
    mirage: { cutoffScale: 1.28, airScale: 1.10, padScale: 1.06 },
    monsoon: { filterType: "bandpass", cutoff: 720, q: 0.6, airAdd: 0.032, revAdd: 0.06, bpmScale: 0.94 },
    rain: { filterType: "bandpass", cutoff: 720, q: 0.6, airAdd: 0.026, revAdd: 0.06, bpmScale: 0.94 },
    autumn: { cutoffScale: 0.88, revAdd: 0.04, bpmScale: 0.95 }, mist: { cutoffScale: 0.76, airScale: 1.45, revAdd: 0.08, bpmScale: 0.94 },
    snow: { cutoffScale: 0.70, airScale: 0.55, revAdd: 0.10, bpmScale: 0.92 },
    dust: { filterType: "bandpass", cutoff: 520, q: 1.05, airScale: 1.55, surfMin: 0.020, bpmScale: 0.96 },
    "night-wind": { filterType: "bandpass", cutoff: 460, q: 0.95, airScale: 1.35, surfMin: 0.018, bpmScale: 0.92 },
    earthshine: {}, solar: { cutoffScale: 1.30, padScale: 1.08 }, eclipse: { cutoffScale: 0.72, revAdd: 0.08, padScale: 1.15, bpmScale: 0.92 },
    night: { cutoffScale: 0.78, revAdd: 0.06, bpmScale: 0.94 }, abyss: {},
    vents: { cutoffScale: 1.32, surfMin: 0.020, airScale: 1.25 }, biolum: { revAdd: 0.08, delayAdd: 0.06 }, current: { surfMin: 0.028, airScale: 1.45 },
  };

  function resolveProfile(biome, season) {
    if (!biome || !BIOME_AUDIO[biome]) return SEASON_AUDIO[season] || SEASON_AUDIO.spring;
    const base = BIOME_AUDIO[biome], mood = WEATHER_MOOD[season];
    if (!mood) return base;
    const isMoon = biome === "moon";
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

  function stepDeltaSec(cfg, idx) {
    const q = 60 / Math.max(20, (cfg && cfg.bpm) || 72), sw = Math.max(-0.85, Math.min(0.85, (cfg && cfg.swing) || 0));
    return sw ? q * 0.25 * ((((idx % 4) + 4) % 4) < 2 ? 1 + sw : 1 - sw) : q * 0.25;
  }

  function createEngine(doc, win) {
    let currentSeason = (doc && doc.documentElement.getAttribute("data-season")) || "spring";
    let currentBiome = doc ? doc.documentElement.getAttribute("data-world") : null;
    if (currentBiome && !BIOME_AUDIO[currentBiome]) currentBiome = null;
    let soundOn = false;
    try { soundOn = !!(win && win.localStorage && win.localStorage.getItem("sound") === "on"); } catch (_) {}

    let audioCtx = null, masterGain = null, airFilter = null, airGain = null, surfLfoGain = null;
    let padOscA = null, padOscB = null, padOscC = null, padFilter = null, padGain = null;
    let noiseBuffer = null, revHP = null, reverbNode = null, reverbReturn = null;
    let voiceBus = null, voiceRevBus = null, voiceDelayIn = null, voiceDelayNode = null, voiceDelayFB = null;
    let stepTimer = null, introTimer = null, suspendTimer = null;
    let lastTickAt = 0, lastHopAt = 0, lastLandAt = 0, lastRippleAt = 0, lastSpeedNorm = 0;
    let stepIdx = 0, seqGen = 0, nextNoteTime = 0, waitingForGesture = false, resumeArmed = false;

    const btn = doc ? doc.getElementById("sound-toggle") : null;
    const activeProfile = () => resolveProfile(currentBiome, currentSeason);

    function clearSequencer() {
      seqGen += 1; clearTimeout(stepTimer); clearTimeout(introTimer);
      stepTimer = introTimer = null; nextNoteTime = 0;
    }
    function cancelAt(param, t) {
      if (!param) return;
      if (param.cancelAndHoldAtTime) { try { param.cancelAndHoldAtTime(t); return; } catch (_) {} }
      param.cancelScheduledValues(t);
    }

    function rotateVoiceBus(fadeOld) {
      if (!audioCtx || !masterGain) return;
      const now = audioCtx.currentTime, oD = voiceBus, oR = voiceRevBus, oDel = voiceDelayIn;
      if (fadeOld && oD) {
        oD.gain.setTargetAtTime(0.0001, now, 0.025);
        if (oR) oR.gain.setTargetAtTime(0.0001, now, 0.025);
        if (oDel) oDel.gain.setTargetAtTime(0.0001, now, 0.02);
        setTimeout(() => { [oD, oR, oDel].forEach((n) => { try { if (n) n.disconnect(); } catch (_) {} }); }, 160);
      }
      const cfg = activeProfile(), beatSec = 60 / Math.max(20, cfg.bpm || 72);
      const nD = audioCtx.createGain(), nR = audioCtx.createGain(), nDel = audioCtx.createGain();
      nD.gain.setValueAtTime(fadeOld ? 0.0001 : 1, now); nR.gain.setValueAtTime(fadeOld ? 0.0001 : 1, now);
      if (fadeOld) { nD.gain.setTargetAtTime(1, now + 0.015, 0.03); nR.gain.setTargetAtTime(1, now + 0.015, 0.03); }
      nD.connect(masterGain); if (revHP) nR.connect(revHP);
      nDel.gain.value = 1;
      const dN = audioCtx.createDelay(1.5), dLP = audioCtx.createBiquadFilter(), dFB = audioCtx.createGain(), dWet = audioCtx.createGain();
      dN.delayTime.value = Math.min(1.2, Math.max(0.14, beatSec * (cfg.delaySubdiv || 0.75)));
      dLP.type = "lowpass"; dLP.frequency.value = 1350; dFB.gain.value = Math.min(0.32, cfg.delayFeedback || 0.22); dWet.gain.value = 0.24;
      nDel.connect(dN); dN.connect(dLP); dLP.connect(dFB); dFB.connect(dN); dLP.connect(dWet); dWet.connect(nD); dWet.connect(nR);
      voiceBus = nD; voiceRevBus = nR; voiceDelayIn = nDel; voiceDelayNode = dN; voiceDelayFB = dFB;
    }

    function connectRoute(node, panVal, wet, del, direct) {
      if (direct) { node.connect(masterGain); return; }
      const revDest = voiceRevBus || revHP || reverbNode;
      let out = node;
      if (audioCtx.createStereoPanner && Math.abs(panVal) > 0.01) {
        const p = audioCtx.createStereoPanner(); p.pan.value = Math.max(-0.85, Math.min(0.85, panVal)); node.connect(p); out = p;
      }
      out.connect(voiceBus || masterGain);
      if (revDest && wet > 0) { const wg = audioCtx.createGain(); wg.gain.value = wet; out.connect(wg); wg.connect(revDest); }
      if (voiceDelayIn && del > 0) { const dg = audioCtx.createGain(); dg.gain.value = del; out.connect(dg); dg.connect(voiceDelayIn); }
    }

    function ensureAudio() {
      if (audioCtx) return audioCtx;
      const Ctx = win && (win.AudioContext || win.webkitAudioContext);
      if (!Ctx) return null;
      audioCtx = new Ctx();
      const sr = audioCtx.sampleRate, len = sr * 3, out = (noiseBuffer = audioCtx.createBuffer(1, len, sr)).getChannelData(0);
      let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
      for (let i = 0; i < len; i++) {
        const w = Math.random() * 2 - 1;
        b0 = 0.99886 * b0 + w * 0.0555179; b1 = 0.99332 * b1 + w * 0.0750759; b2 = 0.969 * b2 + w * 0.153852;
        b3 = 0.8665 * b3 + w * 0.3104856; b4 = 0.55 * b4 + w * 0.5329522; b5 = -0.7616 * b5 - w * 0.016898;
        out[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.045; b6 = w * 0.115926;
      }
      const mkF = (t, freq, q) => { const fl = audioCtx.createBiquadFilter(); fl.type = t; fl.frequency.value = freq; if (q) fl.Q.value = q; return fl; };
      const dcHP = mkF("highpass", 32), shelf = mkF("lowshelf", 175), airLP = mkF("lowpass", 5400, 0.55), comp = audioCtx.createDynamicsCompressor();
      shelf.gain.value = 2; comp.threshold.value = -16; comp.knee.value = 20; comp.ratio.value = 2.5; comp.attack.value = 0.008; comp.release.value = 0.16;
      dcHP.connect(shelf); shelf.connect(airLP); airLP.connect(comp); comp.connect(audioCtx.destination);
      masterGain = audioCtx.createGain(); masterGain.gain.value = 0.0001; masterGain.connect(dcHP);
      revHP = mkF("highpass", 240); reverbNode = audioCtx.createConvolver();
      const irLen = Math.floor(sr * 1.55), ir = audioCtx.createBuffer(2, irLen, sr), pre = Math.floor(sr * 0.016);
      for (let ch = 0; ch < 2; ch++) for (let d = ir.getChannelData(ch), i = pre; i < irLen; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - (i - pre) / (irLen - pre), 3.3) * Math.min(1, (i - pre) / (sr * 0.014));
      reverbNode.buffer = ir; reverbReturn = audioCtx.createGain(); reverbReturn.gain.value = 0.30;
      revHP.connect(reverbNode); reverbNode.connect(mkF("lowpass", 2100)).connect(reverbReturn); reverbReturn.connect(masterGain);
      rotateVoiceBus(false);

      const nSrc = audioCtx.createBufferSource(); nSrc.buffer = noiseBuffer; nSrc.loop = true;
      airFilter = audioCtx.createBiquadFilter(); airGain = audioCtx.createGain(); airGain.gain.value = 0.015;
      nSrc.connect(airFilter); airFilter.connect(airGain); airGain.connect(masterGain); nSrc.start();
      const surfLfo = audioCtx.createOscillator(); surfLfo.frequency.value = 0.14; surfLfoGain = audioCtx.createGain(); surfLfoGain.gain.value = 0;
      surfLfo.connect(surfLfoGain); surfLfoGain.connect(airGain.gain); surfLfo.start();

      padFilter = mkF("lowpass", 380);
      const pLfo = audioCtx.createOscillator(), pLfoG = audioCtx.createGain(); pLfo.frequency.value = 0.09; pLfoG.gain.value = 85;
      pLfo.connect(pLfoG); pLfoG.connect(padFilter.frequency); pLfo.start();
      padGain = audioCtx.createGain(); padGain.gain.value = 0.016;
      padOscA = audioCtx.createOscillator(); padOscB = audioCtx.createOscillator(); padOscC = audioCtx.createOscillator();
      padOscA.type = "sine"; padOscB.type = "triangle"; padOscC.type = "sine";
      const oBG = audioCtx.createGain(), oCG = audioCtx.createGain(); oBG.gain.value = 0.28; oCG.gain.value = 0.22;
      padOscA.connect(padFilter); padOscB.connect(oBG); oBG.connect(padFilter); padOscC.connect(oCG); oCG.connect(padFilter);
      padFilter.connect(padGain); padGain.connect(masterGain);
      padOscA.start(); padOscB.start(); padOscC.start();

      syncSoundProfile(true);
      if (audioCtx.addEventListener) audioCtx.addEventListener("statechange", () => {
        if (!soundOn || !audioCtx) return;
        if (audioCtx.state === "running") clearResumeArm();
        else if (doc && !doc.hidden && !waitingForGesture) armResumeFallback();
      });
      return audioCtx;
    }

    function applyPadChord(freqs, immediate) {
      if (!audioCtx || !freqs || !freqs.length || !padOscA) return;
      const now = audioCtx.currentTime, tc = immediate ? 0.018 : 0.085;
      [padOscA, padOscB, padOscC].forEach((o, i) => {
        cancelAt(o.frequency, now);
        o.frequency.setTargetAtTime(freqs[i] || freqs[0] * (i === 1 ? 1.5 : 2), now, tc);
      });
    }

    function syncSoundProfile(immediate) {
      if (!audioCtx) return;
      const cfg = activeProfile(), now = audioCtx.currentTime, tc = immediate ? 0.02 : 0.22;
      const airScale = currentBiome === "moon" ? 0.001 : currentBiome === "coast" ? 0.032 : 0.020;
      airFilter.type = cfg.filterType;
      [airFilter.frequency, airFilter.Q, airGain.gain, surfLfoGain.gain, padGain.gain, padFilter.frequency].forEach((p) => cancelAt(p, now));
      airFilter.frequency.setTargetAtTime(cfg.cutoff + lastSpeedNorm * 160, now, tc);
      airFilter.Q.setTargetAtTime(cfg.q, now, tc);
      airGain.gain.setTargetAtTime(cfg.airGain + lastSpeedNorm * airScale, now, tc);
      surfLfoGain.gain.setTargetAtTime(cfg.surfGain || 0, now, tc);
      const ch = cfg.chords && cfg.chords[0];
      if (immediate) { padGain.gain.setValueAtTime(0.0001, now); applyPadChord((ch && ch.pad) || cfg.pad, true); padGain.gain.setTargetAtTime(cfg.padGain, now + 0.035, 0.14); }
      else { applyPadChord((ch && ch.pad) || cfg.pad, false); padGain.gain.setTargetAtTime(cfg.padGain, now, tc); }
      padFilter.frequency.setTargetAtTime(cfg.voice === "sonar" ? 190 : cfg.voice === "cosmos" ? 500 : 380, now, tc);
      if (reverbReturn) { cancelAt(reverbReturn.gain, now); reverbReturn.gain.setTargetAtTime(cfg.reverbMix || 0.30, now, tc); }
      if (voiceDelayNode && voiceDelayFB) {
        const beatSec = 60 / Math.max(20, cfg.bpm || 72);
        voiceDelayNode.delayTime.setTargetAtTime(Math.min(1.2, Math.max(0.14, beatSec * (cfg.delaySubdiv || 0.75))), now, tc);
        voiceDelayFB.gain.setTargetAtTime(Math.min(0.28, cfg.delayFeedback || 0.16), now, tc);
      }
    }

    function setSpeed(speedNorm) {
      if (!audioCtx || !soundOn || (Math.abs(speedNorm - lastSpeedNorm) < 0.03 && speedNorm !== 0)) return;
      lastSpeedNorm = speedNorm;
      const cfg = activeProfile(), now = audioCtx.currentTime, airScale = currentBiome === "moon" ? 0.001 : currentBiome === "coast" ? 0.032 : 0.020;
      cancelAt(airFilter.frequency, now); cancelAt(airGain.gain, now);
      airFilter.frequency.setTargetAtTime(cfg.cutoff + speedNorm * 165, now, 0.18);
      airGain.gain.setTargetAtTime(cfg.airGain + speedNorm * airScale, now, 0.18);
    }

    function playTone(t0, o) {
      if (!audioCtx || !soundOn) return;
      const osc = audioCtx.createOscillator(), g = audioCtx.createGain(), d = o.dur || 0.3, extras = [osc];
      osc.type = o.type || "sine"; osc.frequency.setValueAtTime(o.f0, t0);
      if (o.f1 && o.f1 !== o.f0) osc.frequency.exponentialRampToValueAtTime(o.f1, t0 + (o.tF || d));
      let bus = g;
      if (o.fltType) {
        const flt = audioCtx.createBiquadFilter(); flt.type = o.fltType; flt.frequency.setValueAtTime(o.flt0, t0);
        if (o.flt1) (o.fltLin ? flt.frequency.linearRampToValueAtTime : flt.frequency.exponentialRampToValueAtTime).call(flt.frequency, o.flt1, t0 + (o.fltT || d));
        if (o.q) flt.Q.value = o.q;
        flt.connect(g); osc.connect(flt); bus = flt;
      } else osc.connect(g);
      if (o.overF) {
        const ov = audioCtx.createOscillator(), og = audioCtx.createGain();
        ov.type = o.overType || "sine"; ov.frequency.setValueAtTime(o.overF, t0);
        if (o.overF1) ov.frequency.exponentialRampToValueAtTime(o.overF1, t0 + (o.tF || d));
        if (o.overDecay) { og.gain.setValueAtTime(o.overGain || 0.16, t0); og.gain.exponentialRampToValueAtTime(0.0001, t0 + o.overDecay); }
        else og.gain.value = o.overGain || 0.18;
        ov.connect(og); og.connect(bus); extras.push(ov);
      }
      if (o.lfoF) { const l = audioCtx.createOscillator(), lg = audioCtx.createGain(); l.frequency.value = o.lfoF; lg.gain.value = o.lfoG || 2.8; l.connect(lg); lg.connect(osc.frequency); extras.push(l); }
      if (o.fmMult) {
        const mod = audioCtx.createOscillator(), mg = audioCtx.createGain(); mod.type = "sine"; mod.frequency.setValueAtTime(o.fmMult, t0);
        if (o.fmEnd) mod.frequency.linearRampToValueAtTime(o.fmEnd, t0 + d);
        mg.gain.setValueAtTime(o.fmGain, t0); if (o.fmDecay) mg.gain.exponentialRampToValueAtTime(0.5, t0 + o.fmDecay);
        mod.connect(mg); mg.connect(osc.frequency); extras.push(mod);
      }
      g.gain.setValueAtTime(0.0001, t0); g.gain.linearRampToValueAtTime(o.amp || 0.022, t0 + (o.att || 0.008)); g.gain.exponentialRampToValueAtTime(0.0001, t0 + d);
      connectRoute(g, o.pan || 0, o.wet || 0, o.del || 0, o.direct);
      extras.forEach((n) => { n.start(t0); n.stop(t0 + d + 0.06); });
    }

    function playNoise(t0, o) {
      if (!audioCtx || !soundOn || !noiseBuffer) return;
      const src = audioCtx.createBufferSource(), flt = audioCtx.createBiquadFilter(), g = audioCtx.createGain(), d = o.dur || 0.08;
      src.buffer = noiseBuffer; flt.type = o.flt || "bandpass"; flt.frequency.value = o.freq || 1800; if (o.q) flt.Q.value = o.q;
      g.gain.setValueAtTime(o.att ? 0.0001 : o.amp, t0); if (o.att) g.gain.linearRampToValueAtTime(o.amp, t0 + o.att); g.gain.exponentialRampToValueAtTime(0.0001, t0 + d);
      src.connect(flt); flt.connect(g); connectRoute(g, o.pan || 0, o.wet || 0, o.del || 0, o.direct);
      src.start(t0, Math.random() * 1.5, d + 0.02);
    }

    function triggerNoteAt(t0, sIdx) {
      const cfg = activeProfile(), chords = cfg.chords, bar = Math.floor(sIdx / 16) % chords.length, step = sIdx % 16, ch = chords[bar];
      const bS = 60 / Math.max(20, cfg.bpm || 72), v = cfg.voice;
      if (step === 0 && ch && ch.pad) applyPadChord(ch.pad, false);
      if (v === "rhodes") {
        if ((step % 4) === 0 && ch.walk) playTone(t0, { type: "triangle", f0: ch.walk[step >> 2] * 1.012, f1: ch.walk[step >> 2], tF: 0.02, overType: "sine", overF: ch.walk[step >> 2], overGain: 0.65, fltType: "lowpass", flt0: 420, flt1: 140, fltT: bS * 0.56, amp: 0.052, att: 0.009, dur: bS * 0.72, pan: -0.06, wet: 0.05 });
        if ((bar % 2 === 0 && (step === 0 || step === 6)) || (bar % 2 === 1 && (step === 2 || step === 10))) (ch.chord || []).forEach((f, i) => playTone(t0 + i * 0.012, { type: "sine", f0: f, overType: "triangle", overF: f * 1.0012, overGain: 0.24, fmMult: f * 4, fmGain: f * 0.04, fmDecay: 0.05, amp: 0.018, att: 0.012, dur: bS * 0.85, pan: (step < 6 ? -0.16 : 0.16) + (i - 1.5) * 0.12, wet: 0.24 }));
        if ([0, 4, 6, 8, 12, 14].includes(step)) playNoise(t0, { freq: step % 8 === 4 ? 5400 : 4100, q: step % 8 === 4 ? 1.4 : 0.9, amp: step % 8 === 4 ? 0.02 : 0.011, att: 0.004, dur: step % 8 === 4 ? 0.085 : 0.042, pan: 0.30, wet: 0.09 });
        (ch.mel || []).forEach(([st, f, db]) => { if (st === step) playTone(t0, { type: "sawtooth", f0: f * 0.97, f1: f, tF: 0.045, overType: "triangle", overF: f, overGain: 0.65, lfoF: 5.4, lfoG: 2.8, fltType: "lowpass", flt0: 750, flt1: 1180, fltLin: 1, fltT: 0.09, q: 1.4, amp: 0.020, att: 0.032, dur: bS * db, pan: bar % 2 === 0 ? -0.14 : 0.18, wet: 0.28, del: 0.04 }); });
      } else if (v === "cosmos") {
        if (step === 0 && ch.bass) playTone(t0, { type: "triangle", f0: ch.bass * 1.012, f1: ch.bass, tF: 0.02, fltType: "lowpass", flt0: 360, flt1: 120, amp: 0.020, att: 0.01, dur: bS * 1.4, wet: 0.1 });
        (ch.arp || []).forEach(([st, f, db], i) => { if (st === step) playTone(t0, { f0: f, fmMult: f * 2, fmGain: f * 0.18, fmDecay: Math.min(0.55, bS * db * 0.45), amp: 0.020, att: 0.06, dur: bS * db, pan: i % 2 === 0 ? -0.38 : 0.38, wet: 0.44, del: 0.10 }); });
        if (bar === 3 && step === 14) playTone(t0, { f0: 2524, amp: 0.007, att: 0.012, dur: 0.15, pan: 0.40, wet: 0.36, del: 0.22 });
      } else if (v === "sonar") {
        if (step === 0 && ch.bass) playTone(t0, { type: "triangle", f0: ch.bass * 1.01, f1: ch.bass, tF: 0.02, fltType: "lowpass", flt0: 320, flt1: 110, amp: 0.040, att: 0.01, dur: bS * 1.5, wet: 0.1 });
        if (step === 0 && ch.sonar) playTone(t0, { f0: ch.sonar, f1: ch.sonar * 0.985, tF: 1.5, overType: "sine", overF: ch.sonar * 0.5, overGain: 0.2, amp: 0.028, att: 0.012, dur: 1.55, pan: bar === 0 ? -0.32 : 0.32, wet: 0.5, del: 0.3 });
        if (step === 8 && ch.creak) playTone(t0, { type: "sawtooth", f0: 148, f1: 92, fmMult: 49, fmEnd: 29, fmGain: 76, fltType: "bandpass", flt0: 410, flt1: 190, q: 5.2, amp: 0.026, att: 0.22, dur: 1.35, pan: 0.42, wet: 0.44, del: 0.18 });
        if (step === 2 && ch.groan) playTone(t0, { type: "sawtooth", f0: ch.groan[0], f1: ch.groan[1], tF: 2.2, overType: "sine", overF: ch.groan[0] * 1.414, overF1: ch.groan[1] * 1.414, overGain: 0.7, fltType: "lowpass", flt0: 340, flt1: 145, fltLin: 1, fltT: 2.2, amp: 0.024, att: 0.45, dur: 2.4, pan: bar === 1 ? -0.25 : 0.25, wet: 0.44, del: 0.16 });
        if (step === 12 && ch.bell) playTone(t0, { f0: ch.bell, fmMult: ch.bell * 2, fmGain: ch.bell * 0.18, fmDecay: 0.4, amp: 0.014, att: 0.06, dur: bS * 0.72, pan: 0.35, wet: 0.44, del: 0.10 });
      } else if (v === "sitar") {
        if ((step % 4) === 0 && ch.tanpura) playTone(t0, { type: "sawtooth", f0: ch.tanpura[step >> 2], fltType: "lowpass", flt0: 1180, flt1: 280, fltT: 0.48, q: 1.2, amp: 0.017, att: 0.018, dur: 0.52, pan: -0.22, wet: 0.22, del: 0.06 });
        if (step === 0 || step === 4 || step === 8) playTone(t0, { f0: 138, f1: 60, tF: 0.12, amp: 0.042, att: 0.004, dur: 0.19, pan: 0.14, wet: 0.09 });
        else if ([2, 6, 10, 12, 14].includes(step)) playTone(t0, { f0: 355, f1: 245, tF: 0.05, amp: 0.022, att: 0.004, dur: 0.09, pan: 0.24, wet: 0.09 });
        (ch.sitar || []).forEach(([st, [fA, fB], db]) => { if (st === step) playTone(t0, { type: "sawtooth", f0: fA, f1: fB, tF: 0.14, overF: fB * 2, overGain: 0.18, fltType: "bandpass", flt0: 1480, flt1: 540, fltT: bS * db * 0.82, q: 1.25, amp: 0.028, att: 0.014, dur: bS * db, pan: 0.20, wet: 0.28, del: 0.05 }); });
      } else if (v === "bowl") {
        if (step === 0 && ch.bowl) [[1, 0.026, 2.4], [2.756, 0.008, 1.5]].forEach(([r, amp, dur]) => playTone(t0, { f0: ch.bowl * r, amp, att: 0.05, dur, pan: bar === 0 ? -0.30 : 0.30, wet: 0.40, del: 0.12 }));
        (ch.flute || []).forEach(([st, f, db]) => { if (st === step) { playTone(t0, { f0: f * 0.95, f1: f, tF: 0.11, lfoF: 4.8, lfoG: 2.8, amp: 0.020, att: 0.14, dur: bS * db, pan: 0.16, wet: 0.40, del: 0.10 }); playNoise(t0, { freq: f * 1.4, q: 2.5, amp: 0.008, att: 0.05, dur: 0.22, pan: 0.16, wet: 0.25 }); } });
      } else if (v === "marimba") {
        if (ch.bass && (step === 0 || step === 8)) playTone(t0, { type: "triangle", f0: ch.bass[step === 0 ? 0 : 1] * 1.01, f1: ch.bass[step === 0 ? 0 : 1], tF: 0.02, fltType: "lowpass", flt0: 420, flt1: 140, amp: 0.034, att: 0.009, dur: bS * 0.85, wet: 0.05 });
        (ch.marimba || []).forEach(([st, f], i) => { if (st === step) playTone(t0, { f0: f, overType: "triangle", overF: f * 4, overGain: 0.16, overDecay: 0.042, amp: i === 0 ? 0.030 : 0.022, att: 0.005, dur: 0.26, pan: (i - 2.5) * 0.12, wet: 0.22, del: 0.06 }); });
        if (step % 4 === 2) playNoise(t0, { freq: 4100, q: 0.9, amp: 0.011, att: 0.004, dur: 0.042, pan: -0.28, wet: 0.09 });
      } else if (v === "koto") {
        if (ch.bass && (step === 0 || step === 8)) playTone(t0, { type: "triangle", f0: ch.bass[step === 0 ? 0 : 1] * 1.01, f1: ch.bass[step === 0 ? 0 : 1], tF: 0.02, fltType: "lowpass", flt0: 400, flt1: 140, amp: 0.036, att: 0.009, dur: bS * 0.88, wet: 0.05 });
        if (step === 0 || step === 6) (ch.chord || []).forEach((f, i) => playTone(t0 + i * 0.012, { f0: f, overType: "triangle", overF: f * 1.001, overGain: 0.22, amp: 0.015, att: 0.012, dur: bS * 0.82, pan: -0.16 + (i - 1.5) * 0.1, wet: 0.22 }));
        if (step === 0 || step === 7 || step === 10) playTone(t0, { f0: 118, f1: 46, tF: 0.10, amp: 0.052, att: 0.005, dur: 0.14, wet: 0.04 });
        else if (step === 4 || step === 12) playNoise(t0, { freq: 1850, q: 1.8, amp: 0.024, att: 0.004, dur: 0.075, pan: 0.18, wet: 0.16, del: 0.08 });
        (ch.koto || []).forEach(([st, f, dur]) => { if (st === step) playTone(t0, { type: "sawtooth", f0: f * 0.992, f1: f, tF: 0.022, fltType: "lowpass", flt0: 2200, flt1: 420, fltT: dur * 0.75, amp: 0.022, att: 0.005, dur, pan: 0.24, wet: 0.28, del: 0.06 }); });
      } else if (v === "desert") {
        if (step === 0 && ch.bass) playTone(t0, { type: "triangle", f0: ch.bass * 1.01, f1: ch.bass, tF: 0.02, fltType: "lowpass", flt0: 380, flt1: 140, amp: 0.032, att: 0.009, dur: bS * 0.9, wet: 0.05 });
        if (step === 0 || step === 6 || step === 8) playTone(t0, { f0: 138, f1: 60, tF: 0.12, amp: 0.042, att: 0.004, dur: 0.19, pan: -0.18, wet: 0.09 });
        else if ([2, 4, 10, 12, 14].includes(step)) playTone(t0, { f0: 355, f1: 245, tF: 0.05, amp: 0.022, att: 0.004, dur: 0.09, pan: 0.22, wet: 0.09 });
        (ch.oud || []).forEach(([st, f]) => { if (st === step) playTone(t0, { type: "triangle", f0: f * 0.98, f1: f, tF: 0.032, overType: "sawtooth", overF: f * 2, overGain: 0.16, fltType: "bandpass", flt0: f * 2.2, q: 1.0, amp: 0.028, att: 0.008, dur: 0.27, pan: 0.18, wet: 0.26, del: 0.06 }); });
      } else {
        if (step === 0 && ch.bass) playTone(t0, { type: "triangle", f0: ch.bass * 1.01, f1: ch.bass, tF: 0.02, fltType: "lowpass", flt0: 360, flt1: 120, amp: 0.020, att: 0.01, dur: bS * 1.4, wet: 0.05 });
        const idx = [2, 4, 6, 10, 12, 14].indexOf(step);
        if (idx >= 0 && ch.arp && ch.arp[idx]) playTone(t0, { f0: ch.arp[idx], overType: "triangle", overF: ch.arp[idx] * 2, overGain: 0.18, fltType: "lowpass", flt0: 980, flt1: 420, amp: 0.019, att: 0.016, dur: bS * (idx === 5 ? 0.40 : 0.48), pan: (idx - 2.5) * 0.14, wet: 0.28, del: 0.06 });
      }
    }

    function runScheduler(gen) {
      if (gen !== seqGen || !audioCtx || !soundOn || (doc && doc.hidden)) return;
      const cfg = activeProfile(), now = audioCtx.currentTime;
      if (!nextNoteTime || nextNoteTime < now - 0.025) nextNoteTime = now + 0.015;
      for (let sc = 0; nextNoteTime < now + 0.10 && sc < 6; sc++) {
        triggerNoteAt(nextNoteTime, stepIdx);
        nextNoteTime += stepDeltaSec(cfg, stepIdx);
        stepIdx = (stepIdx + 1) % (cfg.chords.length * 16);
      }
      stepTimer = setTimeout(() => runScheduler(gen), 25);
    }

    function scheduleFrom(delayMs) {
      const gen = seqGen;
      introTimer = setTimeout(() => {
        if (gen !== seqGen || !soundOn || (doc && doc.hidden) || !audioCtx) return;
        nextNoteTime = audioCtx.currentTime + 0.02;
        runScheduler(gen);
      }, delayMs);
    }

    function startPlayback(playImmediate) {
      clearTimeout(suspendTimer); clearSequencer();
      const isFresh = !audioCtx, ctx = ensureAudio();
      if (!ctx) { soundOn = false; syncSoundBtn(); return false; }
      if (!isFresh) rotateVoiceBus(true);
      if (ctx.state !== "running") ctx.resume().catch(() => {});
      syncSoundProfile(isFresh);
      cancelAt(masterGain.gain, ctx.currentTime);
      masterGain.gain.setTargetAtTime(1.18, ctx.currentTime, 0.24);
      if (playImmediate) { stepIdx = 0; scheduleFrom(65); }
      else { nextNoteTime = ctx.currentTime + 0.04; runScheduler(seqGen); }
      return true;
    }

    function stopPlayback() {
      clearSequencer();
      if (audioCtx && masterGain) {
        cancelAt(masterGain.gain, audioCtx.currentTime);
        masterGain.gain.setTargetAtTime(0.0001, audioCtx.currentTime, 0.10);
        suspendTimer = setTimeout(() => { if (!soundOn && audioCtx && audioCtx.state === "running") audioCtx.suspend().catch(() => {}); }, 380);
      }
    }

    function throttle(prev, gap) { const n = performance.now(); return n - prev < gap ? null : n; }
    function syncSoundBtn() {
      if (!btn) return;
      btn.classList.toggle("is-on", soundOn); btn.setAttribute("aria-pressed", soundOn ? "true" : "false");
      btn.title = soundOn ? "Mute soundscape (M)" : "Play soundscape (M)";
    }
    function unlockSilent(ctx) { try { const s = ctx.createBufferSource(); s.buffer = ctx.createBuffer(1, 1, 22050); s.connect(ctx.destination); s.start(0); } catch (_) {} }
    function onResumeFallback() {
      if (!audioCtx || !soundOn) { clearResumeArm(); return; }
      if (audioCtx.state !== "running") { unlockSilent(audioCtx); audioCtx.resume().then(() => { if (audioCtx && audioCtx.state === "running") clearResumeArm(); }).catch(() => {}); }
      else clearResumeArm();
    }
    const RESUME_EVS = ["touchend", "click", "keydown"], GESTURE_EVS = ["pointerdown", "touchend", "keydown", "click"];
    function armResumeFallback() { if (!resumeArmed && win) { resumeArmed = true; RESUME_EVS.forEach((ev) => win.addEventListener(ev, onResumeFallback, true)); } }
    function clearResumeArm() { if (resumeArmed && win) { resumeArmed = false; RESUME_EVS.forEach((ev) => win.removeEventListener(ev, onResumeFallback, true)); } }
    function clearGestureArm() { if (waitingForGesture && win) { waitingForGesture = false; GESTURE_EVS.forEach((ev) => win.removeEventListener(ev, onFirstGesture, true)); } }
    function onFirstGesture(e) {
      clearGestureArm();
      if (!soundOn || (btn && btn.contains(e.target)) || (e.type === "keydown" && (e.key === "m" || e.key === "M"))) return;
      startPlayback(true);
      if (audioCtx) { unlockSilent(audioCtx); if (audioCtx.state !== "running") armResumeFallback(); }
    }
    function toggle() {
      clearGestureArm(); soundOn = !soundOn;
      try { if (win && win.localStorage) win.localStorage.setItem("sound", soundOn ? "on" : "off"); } catch (_) {}
      if (soundOn) { startPlayback(true); if (audioCtx) { unlockSilent(audioCtx); if (audioCtx.state !== "running") armResumeFallback(); } }
      else { clearResumeArm(); stopPlayback(); }
      syncSoundBtn();
    }
    function setSeason(name) {
      if (!name || typeof name !== "string" || (!currentBiome && !SEASONS.includes(name)) || currentSeason === name) return;
      currentSeason = name; syncSoundProfile(false);
    }
    function setBiome(name) {
      if (!BIOME_AUDIO[name]) { if (currentBiome !== null) { currentBiome = null; syncSoundProfile(false); } return; }
      if (currentBiome === name) return;
      currentBiome = name; stepIdx = 0;
      if (waitingForGesture && !audioCtx) return;
      clearSequencer();
      if (audioCtx) rotateVoiceBus(true);
      syncSoundProfile(true);
      if (soundOn) {
        if (!audioCtx) startPlayback(true);
        else { if (audioCtx.state !== "running") audioCtx.resume().catch(() => {}); scheduleFrom(70); }
      }
    }

    if (doc && win) {
      syncSoundBtn();
      if (soundOn) { waitingForGesture = true; GESTURE_EVS.forEach((ev) => win.addEventListener(ev, onFirstGesture, true)); }
      if (btn) btn.addEventListener("click", (e) => { e.stopPropagation(); toggle(); });
      doc.addEventListener("visibilitychange", () => {
        if (!audioCtx || !soundOn || waitingForGesture) return;
        clearSequencer();
        if (doc.hidden) { if (audioCtx.state === "running") audioCtx.suspend().catch(() => {}); }
        else { if (audioCtx.state !== "running") audioCtx.resume().catch(() => {}); nextNoteTime = audioCtx.currentTime + 0.03; runScheduler(seqGen); }
      });
      doc.addEventListener("keydown", (e) => {
        if (e.metaKey || e.ctrlKey || e.altKey || (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA" || e.target.isContentEditable))) return;
        if (e.key === "m" || e.key === "M") toggle();
      });
    }

    return {
      toggle, isOn: () => soundOn, getBiome: () => currentBiome, getSeason: () => currentSeason,
      getVoice: () => activeProfile().voice || "chime", getBpm: () => activeProfile().bpm || 72,
      getActiveProfile: activeProfile, getSeqGen: () => seqGen, getVoiceBus: () => voiceBus,
      setSeason, setBiome, setSpeed,
      playBell: () => audioCtx && soundOn && (currentBiome === "moon" ? [880, 1318.5] : [1174.66, 2349.32]).forEach((f0, i) => playTone(audioCtx.currentTime, { f0, amp: i ? 0.009 : 0.024, att: 0.006, dur: i ? 0.26 : 0.50, direct: true })),
      playHop: (b) => { const t = throttle(lastHopAt, 90); if (t !== null && audioCtx && soundOn) { lastHopAt = t; playTone(audioCtx.currentTime, { f0: b === "mariana" ? 115 : b === "moon" ? 210 : 190, f1: b === "mariana" ? 210 : b === "moon" ? 390 : 350, tF: 0.085, amp: 0.024, att: 0.008, dur: 0.11, direct: true }); } },
      playLand: (v, b) => { const t = throttle(lastLandAt, 90); if (t !== null && audioCtx && soundOn) { lastLandAt = t; playTone(audioCtx.currentTime, { f0: b === "moon" || b === "mariana" ? 88 : 132, f1: 42, tF: 0.085, amp: 0.030 * Math.min(1, Math.max(0.22, Math.abs(v || 150) / 240)), att: 0.006, dur: 0.10, direct: true }); } },
      playMilestone: (b) => audioCtx && soundOn && (b === "mariana" ? [523.25, 739.99] : b === "moon" ? [659.25, 987.77] : [587.33, 880]).forEach((f0, i) => playTone(audioCtx.currentTime + i * 0.07, { type: "triangle", f0, amp: 0.026, att: 0.01, dur: 0.36, pan: i ? 0.15 : -0.15, wet: 0.2, del: 0.1 })),
      playSpokeTick: () => { const t = throttle(lastTickAt, 45); if (t !== null && audioCtx && soundOn) { lastTickAt = t; playNoise(audioCtx.currentTime, { flt: "highpass", freq: 1550, amp: 0.022, dur: 0.020, direct: true }); } },
      playRipple: () => { const t = throttle(lastRippleAt, 90); if (t !== null && audioCtx && soundOn) { lastRippleAt = t; playTone(audioCtx.currentTime, { f0: 460, f1: 810, tF: 0.06, amp: 0.018, att: 0.008, dur: 0.085, direct: true }); } },
      playKiteFlutter: () => audioCtx && soundOn && playNoise(audioCtx.currentTime, { freq: 1150, q: 1.6, amp: 0.040, att: 0.015, dur: 0.10, direct: true }),
    };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = { SEASONS, SEASON_AUDIO, BIOME_AUDIO, WEATHER_MOOD, resolveProfile, stepDeltaSec, createEngine };
  else if (root.document) root.SiteSound = createEngine(root.document, root);
})(typeof window !== "undefined" ? window : globalThis);
