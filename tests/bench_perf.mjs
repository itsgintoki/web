import { performance } from "node:perf_hooks";
import { createRequire } from "node:module";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const H = require(path.join(ROOT, "assets/horizon.js"));

function extractJsonConst(html, name) {
  const idx = html.indexOf(name + "=");
  const start = html.indexOf("{", idx);
  let depth = 0, inStr = false, esc = false;
  for (let i = start; i < html.length; i++) {
    const ch = html[i];
    if (inStr) { if (esc) esc = false; else if (ch === "\\") esc = true; else if (ch === '"') inStr = false; }
    else { if (ch === '"') inStr = true; else if (ch === "{") depth++; else if (ch === "}") { depth--; if (depth === 0) return JSON.parse(html.slice(start, i + 1)); } }
  }
  throw new Error(`Missing ${name}`);
}

const SEGMENTS = extractJsonConst(fs.readFileSync(path.join(ROOT, "index.html"), "utf8"), "SEGMENTS");
const thar = JSON.parse(fs.readFileSync(path.join(ROOT, "worlds/thar.json"), "utf8"));
const tokyo = JSON.parse(fs.readFileSync(path.join(ROOT, "worlds/tokyo.json"), "utf8"));

// Exact baseline f52aa48 chunking algorithm (extracted from git show f52aa48:index.html)
function makeBaselineDelhiChunker(segs) {
  const INIT = ["g0", "qutub", "g1", "india_gate", "g2", "safdarjung", "g3"];
  const GROVES = ["g0","g0","g0","g1","g1","g1","g1","g2","g2","g2","g3","g3","g3","g3"];
  const ALL_MON = ["qutub","india_gate","safdarjung","lotus","humayun","red_fort","jama_masjid","jantar_mantar","signature_bridge","purana_qila","baoli","rashtrapati","hauz_khas","connaught"];
  const NEW_MON = ["signature_bridge","lotus","jama_masjid","jantar_mantar","rashtrapati","humayun","purana_qila","baoli","red_fort","hauz_khas","connaught"];
  const OPEN_MON = ["qutub","india_gate","safdarjung"];
  const posCycles = [], negCycles = [], posChunks = [];
  let posFrontier = 0, posStepCount = 0;

  function shuffle(arr, s) {
    const c = arr.slice(), r = H.mulberry32(s);
    for (let i = c.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); const t = c[i]; c[i] = c[j]; c[j] = t; }
    return c;
  }
  function getPosCycle(k) {
    while (posCycles.length <= k) {
      const ck = posCycles.length, seed = 0x9E3779B9 ^ Math.imul(ck + 1, 0x85EBCA6B);
      let deck = ck === 0 ? shuffle(NEW_MON, seed).concat(shuffle(OPEN_MON, seed ^ 0x51F3A1)) : shuffle(ALL_MON, seed);
      if (ck > 0) { const prev = posCycles[ck - 1].mons; if (deck[0] === prev[prev.length - 1]) { const t = deck[0]; deck[0] = deck[1]; deck[1] = t; } }
      const groves = shuffle(GROVES, 0x4A3C2B1D ^ Math.imul(ck + 1, 0x9E3779B1));
      const ids = [];
      for (let i = 0; i < 14; i++) { ids.push(deck[i]); ids.push(groves[i]); }
      posCycles.push({ mons: deck, ids });
    }
    return posCycles[k];
  }
  function pickSegId(step) {
    if (step < INIT.length) return INIT[step];
    const rel = step - INIT.length;
    return getPosCycle(Math.floor(rel / 28)).ids[rel % 28];
  }
  function ensureRightTo(maxX) {
    while (posFrontier < maxX) {
      const step = posStepCount++;
      const id = pickSegId(step);
      const w = segs[id].w;
      posChunks.push({ idx: step, id, x0: posFrontier, x1: posFrontier + w });
      posFrontier += w;
    }
  }
  function range(minX, maxX) {
    ensureRightTo(maxX);
    const out = [];
    for (let i = 0; i < posChunks.length; i++) {
      const pc = posChunks[i];
      if (pc.x0 > maxX) break;
      if (pc.x1 >= minX) out.push(pc);
    }
    return out;
  }
  return { range };
}

function bench(name, fn, iters = 1) {
  fn(); // warmup
  const t0 = performance.now();
  let sink = 0;
  for (let i = 0; i < iters; i++) sink += fn(i);
  const dt = performance.now() - t0;
  return { name, dt, perCallMs: dt / iters, sink };
}

// 1a. Cold distant seek to worldX = 20,000,000 (10x baseline 2M -> baseline allocates ~100k chunk objects!)
const baseSeek20M = bench("baseline cold seek@20M", () => {
  const bc = makeBaselineDelhiChunker(SEGMENTS);
  return bc.range(20_000_000 - 540, 20_000_000 + 1980).length;
}, 3);
const dcGlobal = H.createDelhiChunker(SEGMENTS);
const curSeek20M = bench("current O(1) seek@20M", () => {
  const dc = H.createDelhiChunker(SEGMENTS);
  return dc.range(20_000_000 - 540, 20_000_000 + 1980).length;
}, 100);

// 1b. Steady-state 200 panning frames at worldX = 2,000,000
const bcWarm = makeBaselineDelhiChunker(SEGMENTS);
bcWarm.range(2_000_000 - 540, 2_000_000 + 3000);
const baseWarm = bench("baseline warm pan@2M (200 frames)", () => {
  let n = 0;
  for (let f = 0; f < 200; f++) {
    const x = 2_000_000 + f * 5;
    n += bcWarm.range(x - 540, x + 1980).length;
  }
  return n;
}, 5);
const curWarm = bench("current O(1) warm pan@2M (200 frames)", () => {
  let n = 0;
  for (let f = 0; f < 200; f++) {
    const x = 2_000_000 + f * 5;
    n += dcGlobal.range(x - 540, x + 1980).length;
  }
  return n;
}, 5);

// 2. Terrain tessellation: baseline (every frame rebuilds path) vs current (cached flat + 0.25px quantized)
function baselineDrawTerrain(pack, worldX, baseY) {
  const parts = [];
  for (let sx = -96; sx <= 1536; sx += 24) {
    parts.push((sx === -96 ? "M" : "L") + sx + " " + H.terrainY(pack, sx + worldX, baseY).toFixed(1));
  }
  const d = parts.join("");
  return [d, d + "L1536 241L-96 241Z"];
}

let dLine = "", dFill = "";
const fakeLine = { setAttribute(k, v) { if (k === "d") dLine = v; } };
const fakeFill = { setAttribute(k, v) { if (k === "d") dFill = v; } };
const drawFlat = H.createTerrainDrawer(fakeLine, fakeFill);
const drawHill = H.createTerrainDrawer(fakeLine, fakeFill);

const baseTerrFlat = bench("baseline terrain flat (2000 frames)", () => {
  let c = 0;
  for (let f = 0; f < 2000; f++) c += baselineDrawTerrain(tokyo, f * 0.1, 240)[0].length;
  return c;
}, 5);
const curTerrFlat = bench("current cached terrain flat (2000 frames)", () => {
  let c = 0;
  for (let f = 0; f < 2000; f++) { drawFlat(tokyo, f * 0.1, 240, true); c += dLine.length; }
  return c;
}, 5);

const baseTerrHill = bench("baseline terrain hilly (2000 slow frames)", () => {
  let c = 0;
  for (let f = 0; f < 2000; f++) c += baselineDrawTerrain(thar, f * 0.05, 240)[0].length;
  return c;
}, 5);
const curTerrHill = bench("current quantized terrain hilly (2000 slow frames)", () => {
  let c = 0;
  for (let f = 0; f < 2000; f++) { drawHill(thar, f * 0.05, 240, false); c += dLine.length; }
  return c;
}, 5);

console.log(JSON.stringify({
  coldSeek20M: {
    baseline_ms: +baseSeek20M.perCallMs.toFixed(3),
    current_ms: +curSeek20M.perCallMs.toFixed(3),
    speedup: +(baseSeek20M.perCallMs / curSeek20M.perCallMs).toFixed(1),
  },
  warmPan2M_200f: {
    baseline_ms: +baseWarm.perCallMs.toFixed(3),
    current_ms: +curWarm.perCallMs.toFixed(3),
    speedup: +(baseWarm.perCallMs / curWarm.perCallMs).toFixed(1),
  },
  terrainFlat2000: {
    baseline_ms: +baseTerrFlat.perCallMs.toFixed(3),
    current_ms: +curTerrFlat.perCallMs.toFixed(3),
    speedup: +(baseTerrFlat.perCallMs / curTerrFlat.perCallMs).toFixed(1),
  },
  terrainHilly2000: {
    baseline_ms: +baseTerrHill.perCallMs.toFixed(3),
    current_ms: +curTerrHill.perCallMs.toFixed(3),
    speedup: +(baseTerrHill.perCallMs / curTerrHill.perCallMs).toFixed(1),
  },
}, null, 2));
