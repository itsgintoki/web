import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const H = require(path.join(ROOT, "assets/horizon.js"));
const S = require(path.join(ROOT, "assets/sound.js"));

function extractJsonConst(html, name) {
  const idx = html.indexOf(name + "=");
  assert(idx !== -1, `${name}= found in index.html`);
  let start = html.indexOf("{", idx);
  let depth = 0, inStr = false, esc = false;
  for (let i = start; i < html.length; i++) {
    const ch = html[i];
    if (inStr) {
      if (esc) esc = false;
      else if (ch === "\\") esc = true;
      else if (ch === '"') inStr = false;
    } else {
      if (ch === '"') inStr = true;
      else if (ch === "{") depth++;
      else if (ch === "}") {
        depth--;
        if (depth === 0) return JSON.parse(html.slice(start, i + 1));
      }
    }
  }
  throw new Error(`Unclosed ${name} object`);
}

function loadDelhiSegsFromIndexHtml() {
  return extractJsonConst(fs.readFileSync(path.join(ROOT, "index.html"), "utf8"), "SEGMENTS");
}

function loadWorlds() {
  const dir = path.join(ROOT, "worlds");
  return fs.readdirSync(dir).filter((f) => f.endsWith(".json")).sort()
    .map((f) => JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")));
}

function loadThemes() {
  return extractJsonConst(fs.readFileSync(path.join(ROOT, "index.html"), "utf8"), "THEMES");
}

function makeRng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------------------------------------------------------------------------
// 1. Commit 050b078: Infinite skyline contiguity, G-M-G-M, zero adjacent dupes, O(1) independence
// ---------------------------------------------------------------------------
function testDelhiChunkerProperties() {
  const segs = loadDelhiSegsFromIndexHtml();
  const chunker = H.createDelhiChunker(segs);
  const rng = makeRng(2026);
  const isMon = (id) => !id.startsWith("g");

  // Forward & backward contiguous scan around origin across 10 cycles both ways
  const span = chunker.range(-120000, 120000);
  assert(span.length > 800, "Large range returns hundreds of chunks");
  let prevMon = null;
  for (let i = 0; i < span.length; i++) {
    const c = span[i];
    assert.equal(c.x1 - c.x0, segs[c.id].w, `Exact width for ${c.id}`);
    if (i > 0) {
      assert.equal(span[i - 1].x1, c.x0, `Contiguous boundary at idx ${c.idx}`);
      assert.equal(span[i - 1].idx + 1, c.idx, `Monotonic idx at ${c.idx}`);
      assert.notEqual(isMon(span[i - 1].id), isMon(c.id), `Strict G-M alternation at idx ${c.idx}`);
    }
    if (isMon(c.id)) {
      if (prevMon !== null) assert.notEqual(prevMon, c.id, `Zero consecutive duplicate monuments near ${c.idx}: ${c.id}`);
      prevMon = c.id;
    }
  }

  // Random-jump O(1) equivalence & containment for extreme coordinates [-1e8, 1e8]
  const freshChunker = H.createDelhiChunker(segs);
  for (let t = 0; t < 2500; t++) {
    const wx = (rng() - 0.5) * 2e8;
    const c = chunker.chunkAt(wx);
    assert(c.x0 <= wx && wx < c.x1, `Containment failed at wx=${wx}: [${c.x0}, ${c.x1})`);
    const c2 = freshChunker.chunkAt(wx);
    assert.deepEqual(c, c2, `O(1) deterministic parity at wx=${wx}`);
  }
  console.log("[PASS] Delhi chunker properties (050b078): contiguity, G-M alternation, 0 dupes, O(1) parity over +-1e8");
}

function testCycleChunkerProperties(worlds) {
  const rng = makeRng(909);
  for (const w of worlds) {
    const c = H.createCycleChunker(w.cycle, w.segments);
    const span = c.range(-50000, 50000);
    for (let i = 1; i < span.length; i++) {
      assert(Math.abs(span[i - 1].x1 - span[i].x0) < 1e-6, `${w.id} contiguous at ${span[i].idx}`);
      assert.equal(span[i - 1].idx + 1, span[i].idx, `${w.id} monotonic idx`);
    }
    for (let t = 0; t < 300; t++) {
      const wx = (rng() - 0.5) * 1e7;
      const ch = c.chunkAt(wx);
      assert(ch.x0 - 1e-6 <= wx && wx < ch.x1 + 1e-6, `${w.id} chunkAt containment at ${wx}`);
    }
  }
  console.log(`[PASS] Cycle chunker properties (${worlds.length} worlds): contiguity + O(1) containment over +-1e7`);
}

// ---------------------------------------------------------------------------
// 2. Commits 9a93c6f, adaa0f6, aff20b8, b6fb62a: Physics, Mariana clamp, IK, buffer, drag
// ---------------------------------------------------------------------------
function testPhysicsAndIKProperties(worlds) {
  const rng = makeRng(777);
  const mariana = worlds.find((w) => w.id === "mariana");
  assert(mariana, "mariana world pack exists");

  // (a) adaa0f6: stationary state moves strictly 0
  const st0 = { worldX: 1234, vel: 0, inputDir: 0, autoActive: false, dragging: false, jumpOffset: 0, jumpVel: 0, jumpBuffer: 0, shiftDown: false };
  const r0 = H.stepPhysics(st0, 0.016, { gravity: 760, jumpVel: -185, drag: 4.2, cruise: 325 });
  assert.equal(r0.dx, 0);
  assert.equal(st0.jumpOffset, 0);

  // (b) 9a93c6f: legPathDelhi valid IK without NaN across extreme angles
  for (let i = 0; i < 5000; i++) {
    const a = (rng() - 0.5) * 1e6;
    const d = H.legPathDelhi(a);
    assert(/^M0-14L-?\d+\.\d -?\d+\.\dL-?\d+\.\d -?\d+\.\d$/.test(d), `Valid IK path ${d}`);
    assert(!d.includes("NaN"));
  }

  // (c) aff20b8: Mariana ceiling clamp invariants across 5000 fuzz steps + hops
  const subSt = { worldX: 0, vel: 180, inputDir: 1, autoActive: false, dragging: false, jumpOffset: 0, jumpVel: 0, jumpBuffer: 0, shiftDown: false };
  for (let step = 0; step < 5000; step++) {
    if (rng() < 0.25) {
      H.tryHop(subSt, { isSub: true, pack: mariana, baseX: 720, baseY: 214, jumpVel: -142 });
    }
    const dt = 0.005 + rng() * 0.04;
    const out = H.stepPhysics(subSt, dt, { gravity: mariana.gravity, jumpVel: -142, drag: 3.4, cruise: 310, isSub: true, pack: mariana, baseX: 720, baseY: 214 });
    subSt.worldX += out.dx;
    const gy = H.terrainY(mariana, subSt.worldX + 720, 214);
    assert(gy + subSt.jumpOffset >= 96 - 1e-6, `Mariana sub y=${gy + subSt.jumpOffset} breached ceiling 96!`);
    assert(subSt.jumpOffset <= 0, `Landed subOffset=${subSt.jumpOffset} went below terrain!`);
  }

  // (d) aff20b8: Jump buffering fires re-jump on landing within buffer window
  const jmpSt = { worldX: 0, vel: 200, inputDir: 0, autoActive: false, dragging: false, jumpOffset: -8, jumpVel: 140, jumpBuffer: 0, shiftDown: false };
  const hoppedMidair = H.tryHop(jmpSt, { isSub: false, jumpVel: -185, coyotePx: 3, bufferSec: 0.18 });
  assert.equal(hoppedMidair, false);
  assert.equal(jmpSt.jumpBuffer, 0.18);
  let sawReJump = false;
  for (let i = 0; i < 10; i++) {
    const out = H.stepPhysics(jmpSt, 0.016, { gravity: 760, jumpVel: -185, drag: 4.2, cruise: 325 });
    if (out.reJumped) sawReJump = true;
  }
  assert(sawReJump, "Buffered hop executed automatically upon landing");

  // Expired buffer must NOT re-jump
  const expSt = { worldX: 0, vel: 0, inputDir: 0, autoActive: false, dragging: false, jumpOffset: -80, jumpVel: 50, jumpBuffer: 0, shiftDown: false };
  H.tryHop(expSt, { isSub: false, jumpVel: -185, coyotePx: 3, bufferSec: 0.05 });
  for (let i = 0; i < 40; i++) {
    const out = H.stepPhysics(expSt, 0.016, { gravity: 760, jumpVel: -185, drag: 4.2, cruise: 325 });
    assert.equal(out.reJumped, false, "Expired jump buffer must not trigger delayed hop");
  }

  // (e) b6fb62a: Drag clamp & ignore behavior
  const listeners = {};
  const fakeEl = {
    addEventListener(ev, fn) { (listeners[ev] ||= []).push(fn); },
    setPointerCapture() {},
    releasePointerCapture() {},
  };
  const origPerf = globalThis.performance;
  let fakeNow = 100;
  globalThis.performance = { now: () => fakeNow };
  const dragSt = { worldX: 0, vel: 0, autoActive: true, dragging: false };
  let dragDeltaSum = 0;
  H.bindPointerDrag(fakeEl, dragSt, {
    scale: 1, maxVel: 340,
    shouldIgnore: (e) => !!e.ignoreMe,
    onDrag: (dx) => { dragDeltaSum += dx; dragSt.worldX += dx; },
    ensureLoop: () => {},
  });
  listeners.pointerdown[0]({ clientX: 100, pointerId: 1, ignoreMe: true });
  assert.equal(dragSt.dragging, false, "Ignored child element doesn't start drag");
  listeners.pointerdown[0]({ clientX: 200, pointerId: 1 });
  assert.equal(dragSt.dragging, true);
  assert.equal(dragSt.autoActive, false);
  fakeNow = 110;
  listeners.pointermove[0]({ clientX: 180 }); // moved 20px left -> dx = +20
  fakeNow = 112; // 8ms min clamp -> high instantaneous dragVel
  listeners.pointermove[0]({ clientX: 100 }); // dx = +80
  listeners.pointerup[0]({ pointerId: 1 });
  assert.equal(dragSt.dragging, false);
  assert.equal(dragDeltaSum, 100);
  assert(Math.abs(dragSt.vel) <= 340, `Release vel ${dragSt.vel} clamped to [-340, 340]`);
  globalThis.performance = origPerf;

  console.log("[PASS] Physics, IK, Mariana clamp, jump buffer, and pointer drag properties (9a93c6f, adaa0f6, aff20b8, b6fb62a)");
}

// ---------------------------------------------------------------------------
// 3. Commits 05a9b95, ab76798, b6fb62a, 6ee91f4, f52aa48: Sound engine properties
// ---------------------------------------------------------------------------
function makeMockAudioEnv() {
  const buses = [];
  const docListeners = {}, winListeners = {};
  const btn = { classList: { toggle() {} }, setAttribute() {}, addEventListener() {}, contains: () => false };
  const doc = {
    hidden: false,
    documentElement: { getAttribute: (k) => (k === "data-season" ? "spring" : null) },
    getElementById: (id) => (id === "sound-toggle" ? btn : null),
    addEventListener(ev, fn) { (docListeners[ev] ||= []).push(fn); },
  };
  let timers = [], tid = 1;
  const fakeSetTimeout = (fn, ms) => { const id = tid++; timers.push({ id, fn, ms }); return id; };
  const fakeClearTimeout = (id) => { timers = timers.filter((t) => t.id !== id); };

  class MockAudioContext {
    constructor() {
      this.currentTime = 1.0;
      this.sampleRate = 44100;
      this.state = "suspended";
      this.destination = { id: "dest" };
      this._stateListeners = [];
    }
    addEventListener(ev, fn) { if (ev === "statechange") this._stateListeners.push(fn); }
    resume() {
      this.state = "running";
      this._stateListeners.forEach((f) => f());
      return Promise.resolve();
    }
    suspend() { this.state = "suspended"; return Promise.resolve(); }
    _mkParam(v = 0) {
      return { value: v, setValueAtTime() {}, setTargetAtTime() {}, linearRampToValueAtTime() {}, exponentialRampToValueAtTime() {}, cancelScheduledValues() {}, cancelAndHoldAtTime() {} };
    }
    _mkNode(kind) {
      const n = {
        kind, connectedTo: [], disconnected: false, gain: this._mkParam(1), frequency: this._mkParam(440), Q: this._mkParam(1),
        delayTime: this._mkParam(0.2), type: "sine", pan: this._mkParam(0),
        connect(dest) { this.connectedTo.push(dest); return dest; },
        disconnect() { this.disconnected = true; },
        start() {}, stop() {},
      };
      if (kind === "gain") buses.push(n);
      return n;
    }
    createGain() { return this._mkNode("gain"); }
    createOscillator() { return this._mkNode("osc"); }
    createBiquadFilter() { return this._mkNode("filter"); }
    createDelay() { return this._mkNode("delay"); }
    createStereoPanner() { return this._mkNode("panner"); }
    createConvolver() { return { buffer: null, connect(d) { return d; } }; }
    createDynamicsCompressor() { return { threshold: this._mkParam(), knee: this._mkParam(), ratio: this._mkParam(), attack: this._mkParam(), release: this._mkParam(), connect(d) { return d; } }; }
    createBuffer(ch, len) { return { getChannelData: () => new Float32Array(len) }; }
    createBufferSource() { return { buffer: null, loop: false, connect(d) { return d; }, start() {} }; }
  }

  const store = {};
  const win = {
    AudioContext: MockAudioContext,
    localStorage: { getItem: (k) => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); } },
    addEventListener(ev, fn) { (winListeners[ev] ||= []).push(fn); },
    removeEventListener(ev, fn) { winListeners[ev] = (winListeners[ev] || []).filter((x) => x !== fn); },
  };
  return { doc, win, docListeners, winListeners, timers: () => timers, clearAllTimers: () => { timers = []; }, fakeSetTimeout, fakeClearTimeout, buses };
}

async function testSoundProperties() {
  // (a) stepDeltaSec mathematical invariants over all biomes, moods & fuzzed inputs
  for (const [b, cfg] of Object.entries(S.BIOME_AUDIO)) {
    for (const w of Object.keys(S.WEATHER_MOOD)) {
      const p = S.resolveProfile(b, w);
      const q = 60 / Math.max(20, p.bpm);
      let barQuarter = 0;
      for (let i = 0; i < 4; i++) {
        const d = S.stepDeltaSec(p, i);
        assert(d > 0, `${b}/${w} step ${i} positive delta`);
        barQuarter += d;
      }
      assert(Math.abs(barQuarter - q) < 1e-12, `${b}/${w} 4-step beat conservation`);
      if (b === "moon") assert.equal(p.surfGain, 0, `Moon ${w} vacuum surfGain === 0`);
    }
  }
  const rng = makeRng(314);
  for (let i = 0; i < 1000; i++) {
    const cfg = { bpm: rng() * 400, swing: (rng() - 0.5) * 10 };
    const q = 60 / Math.max(20, cfg.bpm || 72);
    const base = rng() * 64 | 0;
    let sum4 = 0;
    for (let k = 0; k < 4; k++) {
      const d = S.stepDeltaSec(cfg, base * 4 + k);
      assert(d > 0 && Number.isFinite(d));
      sum4 += d;
    }
    assert(Math.abs(sum4 - q) < 1e-11, "Swing never breaks beat total or produces <= 0");
  }

  // (b) Zero overlap & stale timer immunity + mobile unlock lifecycle
  const env = makeMockAudioEnv();
  const origSetTO = globalThis.setTimeout, origClrTO = globalThis.clearTimeout;
  globalThis.setTimeout = env.fakeSetTimeout;
  globalThis.clearTimeout = env.fakeClearTimeout;
  try {
    const eng = S.createEngine(env.doc, env.win);
    eng.toggle(); // on
    assert.equal(eng.isOn(), true);
    let prevGen = eng.getSeqGen();
    let prevBus = eng.getVoiceBus();
    assert(prevBus, "Initial voiceBus allocated");

    const biomes = ["nyc", "moon", "mariana", "tokyo", "thar", "himalayas", "coast", "delhi"];
    for (const b of biomes) {
      eng.setBiome(b);
      const g = eng.getSeqGen(), bus = eng.getVoiceBus();
      assert(g > prevGen, `seqGen incremented on switch to ${b}`);
      assert.notEqual(bus, prevBus, `New voiceBus rotated on switch to ${b}`);
      prevGen = g; prevBus = bus;
    }

    // Stale timer callbacks must not spawn any additional pending timers once toggled off
    const capturedTimers = env.timers().slice();
    eng.toggle(); // off -> clears pending timers and increments seqGen
    assert.equal(eng.isOn(), false);
    assert(eng.getSeqGen() > prevGen, "seqGen bumped on stopPlayback");
    const afterOff = env.timers().length;
    capturedTimers.forEach((t) => { if (t.ms < 100) t.fn(); }); // invoke stale intro/step timers
    assert.equal(env.timers().length, afterOff, "Stale callbacks produce zero re-scheduling");

    // Visibility hide/show safety
    eng.toggle(); // on again
    env.doc.hidden = true;
    (env.docListeners.visibilitychange || []).forEach((f) => f());
    const genHidden = eng.getSeqGen();
    env.doc.hidden = false;
    (env.docListeners.visibilitychange || []).forEach((f) => f());
    assert(eng.getSeqGen() >= genHidden && env.timers().length > 0, "Resumes cleanly on visible");
  } finally {
    globalThis.setTimeout = origSetTO;
    globalThis.clearTimeout = origClrTO;
  }

  // (c) Stored sound=on defers AudioContext creation until first user gesture (05a9b95 + b6fb62a)
  const env2 = makeMockAudioEnv();
  env2.win.localStorage.setItem("sound", "on");
  const origS2 = globalThis.setTimeout, origC2 = globalThis.clearTimeout;
  globalThis.setTimeout = env2.fakeSetTimeout;
  globalThis.clearTimeout = env2.fakeClearTimeout;
  try {
    const eng2 = S.createEngine(env2.doc, env2.win);
    assert.equal(eng2.isOn(), true);
    assert.equal(eng2.getVoiceBus(), null, "Deferred AudioContext before gesture");
    eng2.setBiome("moon"); // switching biome before gesture updates state safely
    assert.equal(eng2.getBiome(), "moon");
    assert.equal(eng2.getVoiceBus(), null);
    // Simulate first touch gesture
    (env2.winListeners.touchend || [])[0]({ type: "touchend", target: {} });
    assert(eng2.getVoiceBus() !== null, "First gesture allocates AudioContext + voiceBus");
    assert.equal(eng2.getBiome(), "moon", "Starts directly in moon biome");
  } finally {
    globalThis.setTimeout = origS2;
    globalThis.clearTimeout = origC2;
  }
  console.log("[PASS] Sound engine properties (05a9b95, ab76798, b6fb62a, 6ee91f4): swing/beat bounds, zero bus overlap, stale timer immunity, deferred gesture unlock");
}

// ---------------------------------------------------------------------------
// 4. Commit e3b39fd, f52aa48, 362e023: Palette completeness, terrain drawer, milestone pool, defs cache
// ---------------------------------------------------------------------------
function testDOMHelpersAndPalettes(worlds) {
  const themes = loadThemes();
  const props = new Map();
  const origDoc = globalThis.document;
  globalThis.document = {
    documentElement: { style: { setProperty: (k, v) => props.set(k, v) } },
    createDocumentFragment() {
      const ch = [];
      return { children: ch, appendChild(n) { ch.push(n); }, cloneNode() { return { children: ch.slice(), cloned: true }; } };
    },
    createElementNS(ns, tag) {
      const attrs = {};
      return {
        tag, attrs, parentNode: null, style: {}, innerHTML: "", textContent: "",
        setAttribute(k, v) { attrs[k] = v; },
        getAttribute(k) { return attrs[k]; },
        appendChild(c) { c.parentNode = this; (this.kids ||= []).push(c); return c; },
        removeChild(c) { c.parentNode = null; this.kids = (this.kids || []).filter((x) => x !== c); },
      };
    },
  };

  try {
    // (a) applyPalette sets all 17 keys cleanly for every world/weather/mode
    let checked = 0;
    for (const [w, wmap] of Object.entries(themes)) {
      for (const [s, mmap] of Object.entries(wmap)) {
        for (const mode of ["light", "dark"]) {
          props.clear();
          H.applyPalette(themes, w, s, mode);
          assert.equal(props.size, 17, `17 CSS vars for ${w}/${s}/${mode}`);
          for (const [k, v] of props.entries()) {
            assert(v && !String(v).includes("undefined") && !String(v).includes("NaN"), `Valid ${k}=${v}`);
          }
          checked++;
        }
      }
    }

    // (b) createTerrainDrawer quantization cache + dry floor for flat worlds (delhi/nyc/tokyo)
    const lineEl = { d: "", setAttribute(k, v) { if (k === "d") this.d = v; } };
    const fillEl = { d: "", setAttribute(k, v) { if (k === "d") this.d = v; } };
    const draw = H.createTerrainDrawer(lineEl, fillEl);
    const nyc = worlds.find((w) => w.id === "nyc");
    const thar = worlds.find((w) => w.id === "thar");
    assert.equal(draw(nyc, 0, 240, true), true);
    assert.equal(fillEl.d, "", "Flat terrain emits empty fill");
    assert.equal(draw(nyc, 123, 240, true), false, "Flat terrain skips redundant redraws on pan");
    assert.equal(draw(thar, 100.01, 240, false), true);
    assert.equal(draw(thar, 100.05, 240, false), false, "0.25px quantization hits cache");
    assert.equal(draw(thar, 100.40, 240, false), true, "Next quantization bucket updates path");

    // (c) createMilestonePool bounds DOM nodes and omits slot 0 & collected slots
    const layer = globalThis.document.createElementNS("http://www.w3.org/2000/svg", "g");
    const updatePool = H.createMilestonePool(layer);
    const collected = new Set([1, 2]);
    updatePool(thar, 0, 240, collected);
    const slots = (layer.kids || []).map((k) => Number(k.getAttribute("data-slot")));
    assert(!slots.includes(0), "Slot 0 excluded");
    assert(!slots.includes(1) && !slots.includes(2), "Collected slots excluded");
    assert(slots.length <= 5, `Bounded active milestone DOM nodes (${slots.length})`);
    updatePool(thar, 50000, 240, collected);
    for (const s of (layer.kids || []).map((k) => Number(k.getAttribute("data-slot")))) {
      assert(s > 90, "Old milestone nodes pruned on jump");
    }

    // (d) mountBiomeDefs caches fragment template per world id
    const defsEl = globalThis.document.createElementNS("http://www.w3.org/2000/svg", "defs");
    defsEl.appendChild = (node) => { defsEl.lastAppended = node; };
    const tplCache = new Map();
    H.mountBiomeDefs(defsEl, thar, tplCache);
    assert.equal(tplCache.has("thar"), true);
    assert.equal(defsEl.lastAppended.cloned, true);
    H.mountBiomeDefs(defsEl, thar, tplCache);
    assert.equal(tplCache.size, 1, "Cache reused without rebuilding DOM");

    console.log(`[PASS] Palette (${checked} themes), quantized terrain cache, milestone pool, & biome defs cache properties`);
  } finally {
    globalThis.document = origDoc;
  }
}

const worlds = loadWorlds();
testDelhiChunkerProperties();
testCycleChunkerProperties(worlds);
testPhysicsAndIKProperties(worlds);
await testSoundProperties();
testDOMHelpersAndPalettes(worlds);
console.log("ALL PROPERTY TEST SUITES PASSED.");
