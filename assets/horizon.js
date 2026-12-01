(function(global){
  "use strict";
  var SVG_NS = "http://www.w3.org/2000/svg";
  var PALETTE_KEYS = [
    "--paper","--ink","--ink-muted","--rule","--badge-bg","--badge-border","--toggle-hover",
    "--sky-glow","--horizon-glow","--illus-red","--illus-gold","--illus-amber",
    "--illus-sage","--illus-trunk","--illus-water","--illus-ink","--sun-opacity"
  ];

  function wrapMod(v, m){ return ((v % m) + m) % m; }

  function mulberry32(seed){
    return function(){
      seed = (seed + 0x6D2B79F5) | 0;
      var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function shuffleWithSeed(arr, seed){
    var copy = arr.slice(), rnd = mulberry32(seed);
    for(var i = copy.length - 1; i > 0; i--){
      var j = Math.floor(rnd() * (i + 1)), tmp = copy[i]; copy[i] = copy[j]; copy[j] = tmp;
    }
    return copy;
  }

  function applyPalette(themes, world, weather, mode){
    var root = global.document && global.document.documentElement;
    if(!root || !themes) return;
    var w = themes[world] || themes.delhi, sObj = w[weather] || w[Object.keys(w)[0]], row = sObj && (sObj[mode] || sObj.light);
    if(!row) return;
    var st = root.style;
    for(var i = 0; i < PALETTE_KEYS.length; i++){
      var v = row[i];
      if(i >= 3 && i <= 6) v = "rgba(" + row[3] + "," + (i === 3 ? "0.25" : row[i + 9]) + ")";
      else if(i === 15) v = row[1];
      else if(i === 16) v = row[12];
      else if(i >= 7) v = row[i - 3];
      st.setProperty(PALETTE_KEYS[i], v);
    }
  }

  function bsearchPrefix(pref, rem, hi){
    var lo = 0, top = hi;
    while(lo <= hi){
      var mid = (lo + hi) >> 1;
      if(rem < pref[mid]) hi = mid - 1;
      else if(rem >= pref[mid + 1]) lo = mid + 1;
      else return mid;
    }
    return Math.max(0, Math.min(top, lo));
  }

  function createCycleChunker(cycle, segs){
    var n = cycle.length, prefix = new Float64Array(n + 1);
    for(var i = 0; i < n; i++) prefix[i + 1] = prefix[i] + segs[cycle[i]].w;
    var totalW = prefix[n];
    function chunkAt(wx){
      var q = Math.floor(wx / totalW), rem = wx - q * totalW;
      if(rem >= totalW){ q++; rem -= totalW; } else if(rem < 0){ q--; rem += totalW; }
      var r = bsearchPrefix(prefix, rem, n - 1);
      return { idx: q * n + r, id: cycle[r], x0: q * totalW + prefix[r], x1: q * totalW + prefix[r + 1] };
    }
    function range(minX, maxX){
      var out = [], cur = chunkAt(minX), idx = cur.idx;
      while(cur.x0 <= maxX){
        out.push(cur); idx += 1;
        var r = wrapMod(idx, n), x0 = cur.x1;
        cur = { idx: idx, id: cycle[r], x0: x0, x1: x0 + segs[cycle[r]].w };
      }
      return out;
    }
    return { chunkAt: chunkAt, range: range, totalW: totalW };
  }

  var DELHI_GROVES = ["g0","g0","g0","g1","g1","g1","g1","g2","g2","g2","g3","g3","g3","g3"];
  var DELHI_INIT = ["g0","qutub","g1","india_gate","g2","safdarjung","g3"];
  var ALL_MON = ["qutub","india_gate","safdarjung","lotus","humayun","red_fort","jama_masjid","jantar_mantar","signature_bridge","purana_qila","baoli","rashtrapati","hauz_khas","connaught"];
  var NEW_MON = ["signature_bridge","lotus","jama_masjid","jantar_mantar","rashtrapati","humayun","purana_qila","baoli","red_fort","hauz_khas","connaught"];
  var OPEN_MON = ["qutub","india_gate","safdarjung"];

  function createDelhiChunker(segs){
    var initPrefix = [0], cycleW = 0, i;
    for(i = 0; i < DELHI_INIT.length; i++) initPrefix.push(initPrefix[i] + segs[DELHI_INIT[i]].w);
    for(i = 0; i < DELHI_GROVES.length; i++) cycleW += segs[DELHI_GROVES[i]].w;
    for(i = 0; i < ALL_MON.length; i++) cycleW += segs[ALL_MON[i]].w;
    var initW = initPrefix[DELHI_INIT.length], monCache = new Map(), cycCache = new Map();

    function swap(arr, a, b){ var t = arr[a]; arr[a] = arr[b]; arr[b] = t; }
    function rawMonDeck(dir, c){
      var seed = dir > 0 ? (0x9E3779B9 ^ Math.imul(c + 1, 0x85EBCA6B)) : (0xC2B2AE35 ^ Math.imul(c + 1, 0x27D4EB2F));
      return (c === 0 && dir > 0) ? shuffleWithSeed(NEW_MON, seed).concat(shuffleWithSeed(OPEN_MON, seed ^ 0x51F3A1)) : shuffleWithSeed(ALL_MON, seed);
    }
    function getMonDeck(dir, c){
      var key = dir + ":" + c;
      if(monCache.has(key)) return monCache.get(key);
      var deck = rawMonDeck(dir, c);
      if(c === 0 && dir < 0 && deck[deck.length - 1] === "qutub") swap(deck, deck.length - 1, deck.length - 2);
      if(c > 0){
        var prev = rawMonDeck(dir, c - 1);
        if(dir > 0 && deck[0] === prev[prev.length - 1]) swap(deck, 0, 1);
        else if(dir < 0 && deck[deck.length - 1] === prev[0]) swap(deck, deck.length - 1, deck.length - 2);
      }
      if(monCache.size > 24) monCache.delete(monCache.keys().next().value);
      monCache.set(key, deck);
      return deck;
    }
    function buildCycle(dir, c){
      var key = dir + ":" + c;
      if(cycCache.has(key)) return cycCache.get(key);
      var mons = getMonDeck(dir, c), groves = shuffleWithSeed(DELHI_GROVES, (dir > 0 ? 0x4A3C2B1D : 0x6F1D3A91) ^ Math.imul(c + 1, 0x9E3779B1));
      var ids = [], pref = [0];
      for(var s = 0; s < 28; s++){
        var id = ((dir > 0 && (s & 1) === 0) || (dir < 0 && (s & 1) === 1)) ? mons[s >> 1] : groves[s >> 1];
        ids.push(id); pref.push(pref[s] + segs[id].w);
      }
      var entry = { ids: ids, pref: pref };
      if(cycCache.size > 12) cycCache.delete(cycCache.keys().next().value);
      cycCache.set(key, entry);
      return entry;
    }
    function chunkFromSlot(dir, c, s){
      var base = dir > 0 ? initW + c * cycleW : -(c + 1) * cycleW, cyc = buildCycle(dir, c);
      var idx = dir > 0 ? DELHI_INIT.length + c * 28 + s : -((c + 1) * 28) + s;
      return { idx: idx, id: cyc.ids[s], x0: base + cyc.pref[s], x1: base + cyc.pref[s + 1] };
    }
    function chunkAt(wx){
      if(wx >= 0 && wx < initW){
        var r = bsearchPrefix(initPrefix, wx, DELHI_INIT.length - 1);
        return { idx: r, id: DELHI_INIT[r], x0: initPrefix[r], x1: initPrefix[r + 1] };
      }
      if(wx >= initW){
        var c = Math.floor((wx - initW) / cycleW), rem = wx - initW - c * cycleW;
        if(rem >= cycleW){ c++; rem -= cycleW; }
        return chunkFromSlot(1, c, bsearchPrefix(buildCycle(1, c).pref, rem, 27));
      }
      var q = Math.floor(wx / cycleW), nrem = wx - q * cycleW;
      if(nrem >= cycleW){ q++; if(q === 0) return { idx: 0, id: DELHI_INIT[0], x0: 0, x1: initPrefix[1] }; nrem -= cycleW; }
      var nc = -q - 1;
      return chunkFromSlot(-1, nc, bsearchPrefix(buildCycle(-1, nc).pref, nrem, 27));
    }
    function nextIdxChunk(cur){
      var idx = cur.idx + 1;
      if(idx >= 0 && idx < DELHI_INIT.length) return { idx: idx, id: DELHI_INIT[idx], x0: initPrefix[idx], x1: initPrefix[idx + 1] };
      if(idx >= DELHI_INIT.length){ var off = idx - DELHI_INIT.length; return chunkFromSlot(1, Math.floor(off / 28), off % 28); }
      return chunkFromSlot(-1, Math.floor((-idx - 1) / 28), 27 - ((-idx - 1) % 28));
    }
    function range(minX, maxX){
      var out = [], cur = chunkAt(minX);
      while(cur.x0 <= maxX){ out.push(cur); cur = nextIdxChunk(cur); }
      return out;
    }
    return { chunkAt: chunkAt, range: range, cycleW: cycleW, initW: initW };
  }

  function terrainY(pack, wx, baseY){
    if(!pack || !pack.terrain || !pack.terrain.amp) return baseY;
    var t = pack.terrain;
    return baseY + t.amp * Math.sin(wx * t.freq) + (t.amp2 || 0) * Math.cos(wx * (t.freq2 || t.freq * 2.1));
  }
  function terrainSlopeDeg(pack, wx, baseY){
    if(!pack || !pack.terrain || !pack.terrain.amp) return 0;
    return Math.atan2(terrainY(pack, wx + 8, baseY) - terrainY(pack, wx - 8, baseY), 16) * 180 / Math.PI;
  }
  function clampSubOffset(gy, off){ return Math.max(off, 96 - gy); }

  // Proven valid IK: max |hip-pedal| = 9.4178 < 2*L = 9.80 -> h >= 1.35 > 0 for all angles
  function legPathDelhi(angle){
    var fx = -0.5 + 2.4 * Math.cos(angle), fy = -7 + 2.4 * Math.sin(angle), dx = fx, dy = fy + 14;
    var d = Math.hypot(dx, dy), h = Math.sqrt(Math.max(0, 4.9 * 4.9 - d * d * 0.25));
    return "M0-14L" + (dx * 0.5 + (dy / d) * h).toFixed(1) + " " + (-14 + dy * 0.5 - (dx / d) * h).toFixed(1) + "L" + fx.toFixed(1) + " " + fy.toFixed(1);
  }

  function tryHop(st, cfg, onHop){
    if(cfg.isSub){
      var minOff = 96 - terrainY(cfg.pack, st.worldX + cfg.baseX, cfg.baseY);
      if(st.jumpOffset <= minOff + 3){ st.jumpOffset = minOff; if(st.jumpVel < 0) st.jumpVel = 0; return false; }
      st.jumpVel = (cfg.jumpVel || -142) * (st.jumpOffset < minOff * 0.55 ? 0.72 : 1);
      if(onHop) onHop(); return true;
    }
    if(st.jumpOffset >= -(cfg.coyotePx || 3) && st.jumpVel >= -20){
      st.jumpOffset = Math.min(0, st.jumpOffset); st.jumpVel = cfg.jumpVel || -185; st.jumpBuffer = 0;
      if(onHop) onHop(); return true;
    }
    st.jumpBuffer = cfg.bufferSec || 0.18;
    return false;
  }

  function stepPhysics(st, dt, cfg){
    var grav = cfg.gravity || 760, jv = cfg.jumpVel || -185, drag = cfg.drag || 4.2, cruise = cfg.cruise || 325;
    var sprint = cfg.sprint || Math.round(cruise * 1.48), landed = false, impactVel = 0, reJumped = false;
    if(!st.dragging){
      if(st.inputDir !== 0){
        st.autoActive = false;
        st.vel += (st.inputDir * (st.shiftDown ? sprint : cruise) - st.vel) * Math.min(1, 10 * dt);
      } else if(st.autoActive){
        if(cfg.autoTargetX !== undefined){
          var rem = cfg.autoTargetX - st.worldX;
          if(Math.abs(rem) <= 1.5){ st.vel = 0; st.autoActive = false; return { dx: rem, landed: false, impactVel: 0, reJumped: false }; }
          st.vel += ((rem >= 0 ? 1 : -1) * Math.min(420, Math.max(120, Math.abs(rem) * 3.0)) - st.vel) * Math.min(1, 10 * dt);
          var s = st.vel * dt;
          if(Math.sign(s) === Math.sign(rem) && Math.abs(s) >= Math.abs(rem)){ st.vel = 0; st.autoActive = false; return { dx: rem, landed: false, impactVel: 0, reJumped: false }; }
        } else st.vel += (cruise * 0.62 - st.vel) * Math.min(1, 4.5 * dt);
      } else if(st.vel !== 0){
        st.vel *= Math.exp(-drag * dt);
        if(Math.abs(st.vel) < 1.2) st.vel = 0;
      }
    }
    var dx = !st.dragging ? st.vel * dt : 0;
    if(st.jumpBuffer > 0) st.jumpBuffer = Math.max(0, st.jumpBuffer - dt);
    if(st.jumpOffset < 0 || st.jumpVel !== 0){
      st.jumpOffset += st.jumpVel * dt; st.jumpVel += grav * dt;
      if(st.jumpOffset >= 0 && st.jumpVel > 0){
        landed = true; impactVel = st.jumpVel; st.jumpOffset = 0; st.jumpVel = 0;
        if(st.jumpBuffer > 0){ st.jumpBuffer = 0; st.jumpVel = jv; reJumped = true; }
      }
    }
    if(cfg.isSub){
      var cOff = clampSubOffset(terrainY(cfg.pack, st.worldX + dx + cfg.baseX, cfg.baseY), st.jumpOffset);
      if(cOff > st.jumpOffset){ st.jumpOffset = cOff; if(st.jumpVel < 0) st.jumpVel = 0; }
    }
    return { dx: dx, landed: landed, impactVel: impactVel, reJumped: reJumped };
  }

  function renderSkyEl(el, mode){
    if(!el) return;
    var stars = '<g class="sky-stars" stroke="none">';
    for(var i = 0; i < 30; i++) stars += '<circle fill="var(--illus-ink)" opacity="' + (0.35 + (i % 4) * 0.16).toFixed(2) + '" cx="' + (42 + (i * 49) % 1365) + '" cy="' + (69 + (i * 29) % 82) + '" r="' + (i % 3 === 0 ? "1.15" : "0.7") + '"/>';
    stars += "</g>";
    if(mode === "lunar") el.innerHTML = stars + '<g class="sky-orb" style="cursor:pointer"><circle class="illus-water" cx="235" cy="104" r="16.5" stroke-width="1.35"/><path class="illus-sage" stroke-width="1.15" d="M225 99q5-6 11-2t4 8q-4 5-10 2t-5-8Z"/><path class="illus-sage" stroke-width="1.05" d="M240 107q4-1 5 4t-5 4"/><path class="illus-ink" opacity="0.45" stroke-width="0.9" d="M224 92a17 17 0 0 1 22 22"/></g><path id="meteor-hit" class="lunar-meteor illus-gold" stroke-width="1.2" d="M840 78l34 14"/>';
    else if(mode === "abyss") el.innerHTML = stars + '<g class="sky-orb" style="cursor:pointer"><path class="illus-water" stroke-width="1.2" d="M222 104q13-14 26 0z"/><path class="illus-gold" stroke-width="0.95" opacity="0.7" d="M228 105q-2 10 1 16M235 105v18M242 105q2 10-1 16"/></g><circle class="abyss-bubble illus-water" cx="480" cy="180" r="2.2" stroke-width="1"/><circle class="abyss-bubble illus-gold" style="animation-delay:-2.1s" cx="920" cy="190" r="1.8" stroke-width="1"/><circle class="abyss-bubble illus-water" style="animation-delay:-3.7s" cx="1180" cy="176" r="2.6" stroke-width="1"/>';
    else el.innerHTML = stars + '<g class="sky-orb" style="cursor:pointer"><circle class="illus-gold" cx="235" cy="104" r="13.5" stroke-width="1.4"/><circle class="illus-gold" cx="235" cy="104" r="24" stroke-width="0.85" stroke-dasharray="3 7" opacity="0.45"/></g>' + (mode === "coast"
      ? '<path class="illus-ink" opacity="0.65" stroke-width="1.15" d="M880 96q4-4 8 0 4-4 8 0M940 110q3-3 6 0 3-3 6 0M1080 90q4-4 8 0 4-4 8 0"/>'
      : '<path class="illus-ink" opacity="0.52" stroke-width="1.15" d="M980 96q3-3 6 0 3-3 6 0M1050 112q2.5-2.5 5 0 2.5-2.5 5 0"/>');
  }

  var WHEEL_POS = { rover: ["translate(-10 -5)", "translate(10 -5)"], shinkansen: ["translate(-11 -4)", "translate(10 -4)"], buggy: ["translate(-10 -6.5)", "translate(11 -5.5)"], bike: ["translate(-7 -6)", "translate(9 -6)"], delhi: ["translate(-7 -6)", "translate(9 -6)"] };
  var VEHICLES = {
    rover: '<g stroke-width="1.25"><g id="wheel-back" transform="translate(-10 -5)"><circle class="illus-gold" r="5" stroke-width="1.35"/><path class="illus-amber" stroke-width="1" d="M-4 0h8M0-4v8"/></g><g id="wheel-front" transform="translate(10 -5)"><circle class="illus-gold" r="5" stroke-width="1.35"/><path class="illus-amber" stroke-width="1" d="M-4 0h8M0-4v8"/></g><path class="illus-ink" stroke-width="1.3" d="M-10-5l4-5h12l4 5"/><path class="illus-red" fill="var(--paper,var(--bg))" stroke-width="1.4" d="M-11-10h22v-6h-22Z"/><path class="illus-water" stroke-width="1.2" d="M4-16v-8l5-4"/></g>',
    shinkansen: '<g stroke-width="1.25"><g id="wheel-back" transform="translate(-11 -4)"><circle class="illus-gold" r="4" stroke-width="1.2"/><path class="illus-ink" stroke-width="0.7" d="M-3 0h6"/></g><g id="wheel-front" transform="translate(10 -4)"><circle class="illus-gold" r="4" stroke-width="1.2"/><path class="illus-ink" stroke-width="0.7" d="M-3 0h6"/></g><path class="illus-ink" fill="var(--paper,var(--bg))" stroke-width="1.4" d="M-16-6h26q9 0 11-5-4-4-11-4h-26z"/><path class="illus-red" stroke-width="1.3" d="M-15-9h27"/><path class="illus-water" stroke-width="1.15" d="M4-13h8l3 2"/></g>',
    buggy: '<g stroke-width="1.3"><g id="wheel-back" transform="translate(-10 -6.5)"><circle class="illus-ink" r="6.5" stroke-width="1.4"/><path class="illus-amber" stroke-width="0.9" d="M-5 0h10M0-5v10"/></g><g id="wheel-front" transform="translate(11 -5.5)"><circle class="illus-ink" r="5.5" stroke-width="1.35"/><path class="illus-amber" stroke-width="0.9" d="M-4 0h8M0-4v8"/></g><path class="illus-red" stroke-width="1.4" d="M-10-6.5l5-5h11l5 6"/><path class="illus-gold" stroke-width="1.3" d="M-6-11.5l4-7h9l3 7"/></g>',
    sub: '<g stroke-width="1.3"><path class="illus-water" fill="var(--paper,var(--bg))" stroke-width="1.45" d="M-14-12q0-6 14-6t15 6q0 6-15 6t-14-6z"/><path class="illus-gold" stroke-width="1.3" d="M-4-18v-5h8v5"/><circle class="illus-gold" cx="6" cy="-12" r="2.6" stroke-width="1.15"/><path id="prop" class="illus-red" stroke-width="1.3" d="M-17-16v8M-15-12h-4"/></g>',
    bike: '<g stroke-width="1.35"><g id="wheel-back" transform="translate(-7 -6)"><circle class="illus-ink" r="6" stroke-width="1.3"/><path class="illus-ink" stroke-width="0.7" opacity="0.55" d="M-5.4 0h10.8M0-5.4v10.8"/></g><g id="wheel-front" transform="translate(9 -6)"><circle class="illus-ink" r="6" stroke-width="1.3"/><path class="illus-ink" stroke-width="0.7" opacity="0.55" d="M-5.4 0h10.8M0-5.4v10.8"/></g><path class="illus-red" stroke-width="1.4" d="M-7-6 0-6 5-15-4-15ZM-7-6-4-15M5-15 9-6M5-15 6-19 9-19"/><path id="leg-back" class="illus-ink" stroke-width="1.2" opacity="0.65" d="M0-14 3-11 2-6"/><path class="illus-ink" stroke-width="1.4" d="M-3-16 0-14 2-20 8-19"/><circle class="runner-head illus-ink" cx="2" cy="-24" r="3" stroke-width="1.3"/><path class="illus-red" stroke-width="1.3" d="M2-23q-4-3-7-2"/><path id="leg-front" class="illus-ink" stroke-width="1.35" d="M0-14-1-10 1-6"/></g>',
    delhi: '<g id="wheel-back" transform="translate(-7 -6)"><circle cx="0" cy="0" r="5"/><path d="M0 0L4.6 0M0 0L-2.3 3.98M0 0L-2.3 -3.98" stroke-width=".85" stroke-opacity=".65"/></g><g id="wheel-front" transform="translate(9 -6)"><circle cx="0" cy="0" r="5"/><path d="M0 0L4.6 0M0 0L-2.3 3.98M0 0L-2.3 -3.98" stroke-width=".85" stroke-opacity=".65"/></g><path id="leg-back" d="M0-14L2.0 -11.4L-2.3 -8.6" stroke-opacity=".46"/><path d="M-7-6 0-14h7l2 8M0-14l-2-4m9 4 2-3"/><circle class="runner-head" cx="2" cy="-23" r="2.6"/><path d="M2-20l-2 6M0-17l6-1"/><path id="leg-front" d="M0-14L3.8 -10.3L1.3 -5.4"/>'
  };

  function renderVehicleEl(container, type){
    if(!container) return {};
    container.innerHTML = VEHICLES[type] || VEHICLES.bike;
    return { wheelBack: container.querySelector("#wheel-back"), wheelFront: container.querySelector("#wheel-front"), legFront: container.querySelector("#leg-front"), legBack: container.querySelector("#leg-back"), propEl: container.querySelector("#prop") };
  }

  function updateVehicleAnim(vEls, type, wheelAngle, crankAngle){
    if(!vEls) return;
    var pos = WHEEL_POS[type] || WHEEL_POS.bike, rot = " rotate(" + wheelAngle.toFixed(1) + ")";
    if(vEls.wheelBack) vEls.wheelBack.setAttribute("transform", pos[0] + rot);
    if(vEls.wheelFront) vEls.wheelFront.setAttribute("transform", pos[1] + rot);
    if(vEls.propEl) vEls.propEl.setAttribute("d", "M-17 " + (-16 + Math.sin(crankAngle * 1.4) * 2.5).toFixed(1) + "v8M-15-12h-4");
    if(vEls.legFront && vEls.legBack){
      if(type === "delhi"){ vEls.legFront.setAttribute("d", legPathDelhi(crankAngle)); vEls.legBack.setAttribute("d", legPathDelhi(crankAngle + Math.PI)); }
      else {
        var drawLeg = function(el, a){ el.setAttribute("d", "M0-14 " + (1.5 + Math.cos(a) * 2.8).toFixed(1) + " " + (-9.5 + Math.sin(a) * 2.2).toFixed(1) + " " + (Math.cos(a) * 3.4).toFixed(1) + " " + (-6 + Math.sin(a) * 2.0).toFixed(1)); };
        drawLeg(vEls.legFront, crankAngle); drawLeg(vEls.legBack, crankAngle + Math.PI);
      }
    }
  }

  function initParticles(fxLayer, worldId){
    var ps = [];
    if(!fxLayer) return ps;
    fxLayer.innerHTML = "";
    if(!worldId || worldId === "delhi") return ps;
    for(var i = 0; i < 14; i++){
      var el = global.document.createElementNS(SVG_NS, "line");
      el.setAttribute("class", "fx-mote");
      el.setAttribute("stroke-width", (worldId === "mariana" || worldId === "moon") ? "1.3" : "0.95");
      fxLayer.appendChild(el);
      ps.push({ el: el, x: (i * 109 + 37) % 1440, y: 84 + (i * 43) % 126, len: worldId === "tokyo" ? 11 : (worldId === "mariana" || worldId === "moon") ? 1.6 : 6, spd: 18 + (i % 5) * 9 });
    }
    stepParticles(ps, 0, 0, worldId);
    return ps;
  }

  function stepParticles(particles, dt, vel, worldId){
    if(!particles || !particles.length) return;
    var isM = worldId === "mariana", isMn = worldId === "moon", wind = isMn ? (-vel * 0.28) : ((isM ? -8 : -22) - vel * 0.48), ls = Math.abs(vel);
    for(var i = 0; i < particles.length; i++){
      var p = particles[i];
      if(dt > 0){ p.x = wrapMod(p.x + (wind - ((isM || isMn) ? 0 : p.spd)) * dt, 1460); if(isM) p.y = 84 + wrapMod(p.y - 84 - p.spd * 0.55 * dt, 132); }
      var len = isMn ? (1.4 + Math.min(6, ls * 0.015)) : (p.len + Math.min(18, ls * 0.032));
      p.el.setAttribute("x1", p.x.toFixed(1)); p.el.setAttribute("y1", p.y.toFixed(1));
      p.el.setAttribute("x2", (isM ? p.x : p.x + len).toFixed(1)); p.el.setAttribute("y2", (isM ? p.y - 4.5 : p.y).toFixed(1));
    }
  }

  function spawnTemp(parent, tag, attrs, ms){
    if(!parent) return;
    var el = global.document.createElementNS(SVG_NS, tag);
    Object.keys(attrs).forEach(function(k){ el.setAttribute(k, attrs[k]); });
    parent.appendChild(el);
    setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el); }, ms);
  }
  function spawnPuff(ripples, sx, sy){
    for(var i = -1; i <= 1; i += 2) spawnTemp(ripples, "circle", { "class": "dust-puff", cx: (sx + i * 7).toFixed(1), cy: (sy - 1.5).toFixed(1), r: "1.4", "stroke-width": "1.05" }, 460);
  }
  function spawnRippleEl(ripples, x, y){
    spawnTemp(ripples, "ellipse", { "class": "water-ripple", cx: x.toFixed(1), cy: y.toFixed(1), rx: "2", ry: "0.8" }, 1050);
  }

  function svgCoords(svg, e){
    var r = svg.getBoundingClientRect();
    if(!r.width || !r.height) return null;
    var sc = Math.max(r.width / 1440, r.height / 214);
    return { sx: (e.clientX - r.left - (r.width - 1440 * sc) / 2) / sc, sy: 62 + (e.clientY - r.top - (r.height - 214 * sc)) / sc };
  }

  function bindHold(el, dir, cb){
    if(!el) return;
    function start(e){ e.stopPropagation(); e.preventDefault(); el.classList.add("active"); if(el.setPointerCapture) try{ el.setPointerCapture(e.pointerId); }catch(_){} cb.onStart(dir); }
    function stop(e){ e.stopPropagation(); if(e.type === "pointerleave" && el.hasPointerCapture && e.pointerId !== undefined && el.hasPointerCapture(e.pointerId)) return; if(el.releasePointerCapture && e.pointerId !== undefined) try{ el.releasePointerCapture(e.pointerId); }catch(_){} el.classList.remove("active"); cb.onStop(dir); }
    ["pointerup","pointercancel","lostpointercapture","pointerleave"].forEach(function(ev){ el.addEventListener(ev, stop); });
    el.addEventListener("pointerdown", start); el.addEventListener("click", function(e){ e.stopPropagation(); });
  }

  function bindPointerDrag(el, st, opts){
    var moved = false, startX = 0, lastX = 0, lastT = 0, dragVel = 0, suppress = false;
    el.addEventListener("pointerdown", function(e){
      if(opts.shouldIgnore && opts.shouldIgnore(e)) return;
      if(opts.onDown) opts.onDown(e);
      st.autoActive = false; st.dragging = true; moved = false; startX = e.clientX; lastX = e.clientX; lastT = performance.now(); dragVel = 0; st.vel = 0;
      try{ el.setPointerCapture(e.pointerId); }catch(_){}
      opts.ensureLoop();
    });
    el.addEventListener("pointermove", function(e){
      if(!st.dragging){ if(opts.onHover) opts.onHover(e); return; }
      var now = performance.now();
      if(!moved && Math.abs(e.clientX - startX) > 5){ moved = true; suppress = true; }
      if(moved){
        var dx = (lastX - e.clientX) * (opts.scale || 1);
        opts.onDrag(dx);
        dragVel = (dx / Math.max(8, now - lastT)) * 1000;
        lastX = e.clientX; lastT = now;
      }
    });
    function end(e){
      if(!st.dragging) return;
      st.dragging = false;
      try{ el.releasePointerCapture(e.pointerId); }catch(_){}
      if(moved){
        if(performance.now() - lastT < 90){ var cap = opts.maxVel || 340; st.vel = Math.max(-cap, Math.min(cap, dragVel)); }
        opts.ensureLoop();
        setTimeout(function(){ suppress = false; }, 0);
      }
    }
    el.addEventListener("pointerup", end); el.addEventListener("pointercancel", end);
    return { isMoved: function(){ return moved; }, consumeSuppress: function(){ if(!suppress) return false; suppress = false; return true; } };
  }

  function createChunkTrack(trackEl){
    var active = new Map();
    return {
      clear: function(){ active.clear(); if(trackEl) trackEl.textContent = ""; },
      render: function(chunker, minX, maxX, prefix){
        if(!trackEl || !chunker) return;
        var vis = chunker.range(minX, maxX), needed = new Set();
        for(var i = 0; i < vis.length; i++){
          var c = vis[i]; needed.add(c.idx);
          if(!active.has(c.idx)){
            var u = global.document.createElementNS(SVG_NS, "use");
            u.setAttribute("href", prefix + c.id); u.setAttribute("x", String(c.x0));
            trackEl.appendChild(u); active.set(c.idx, u);
          }
        }
        active.forEach(function(el, idx){ if(!needed.has(idx)){ if(el.parentNode) el.parentNode.removeChild(el); active.delete(idx); } });
      }
    };
  }

  function createTerrainDrawer(lineEl, fillEl){
    var lastKey = "";
    return function draw(pack, worldX, baseY, skipFillIfFlat){
      if(!lineEl || !fillEl) return false;
      if(!pack){ if(lastKey !== "none"){ lineEl.setAttribute("d", ""); fillEl.setAttribute("d", ""); lastKey = "none"; } return false; }
      if(!pack.terrain || !pack.terrain.amp){
        var k = "flat:" + baseY + ":" + (skipFillIfFlat ? 1 : 0);
        if(lastKey === k) return false;
        lastKey = k; lineEl.setAttribute("d", "M-96 " + baseY + "L1536 " + baseY); fillEl.setAttribute("d", ""); return true;
      }
      var sk = pack.id + ":" + (Math.round(worldX * 4) / 4) + ":" + baseY;
      if(lastKey === sk) return false;
      lastKey = sk;
      var parts = [];
      for(var sx = -96; sx <= 1536; sx += 24) parts.push((sx === -96 ? "M" : "L") + sx + " " + terrainY(pack, sx + worldX, baseY).toFixed(1));
      var dLine = parts.join("");
      lineEl.setAttribute("d", dLine); fillEl.setAttribute("d", dLine + "L1536 241L-96 241Z");
      return true;
    };
  }

  function createMilestonePool(layer){
    var pool = new Map();
    return function update(pack, worldX, baseY, collectedSlots){
      if(!layer || !pack) return;
      var startSlot = Math.floor((worldX - 160) / 520), endSlot = Math.ceil((worldX + 1600) / 520), needed = new Set();
      for(var slot = startSlot; slot <= endSlot; slot++){
        if(slot === 0 || collectedSlots.has(slot)) continue;
        var wx = slot * 520 + 260, sx = wx - worldX;
        if(sx < -40 || sx > 1480) continue;
        needed.add(slot);
        var g = pool.get(slot);
        if(!g){
          g = global.document.createElementNS(SVG_NS, "g"); g.setAttribute("class", "milestone-token"); g.setAttribute("data-slot", String(slot));
          g.innerHTML = '<circle class="illus-gold" cx="0" cy="0" r="6.5" stroke-width="1.25"/><path class="illus-red" stroke-width="1.1" d="M0-3v6M-3 0h6"/>';
          layer.appendChild(g); pool.set(slot, g);
        }
        g.setAttribute("transform", "translate(" + sx.toFixed(1) + " " + (terrainY(pack, wx, baseY) - 42).toFixed(1) + ")");
      }
      pool.forEach(function(el, slot){ if(!needed.has(slot)){ if(el.parentNode) el.parentNode.removeChild(el); pool.delete(slot); } });
    };
  }

  function mountBiomeDefs(defsEl, data, tplCache){
    if(!defsEl || !data) return;
    var cached = tplCache.get(data.id);
    if(!cached){
      var frag = global.document.createDocumentFragment();
      var addG = function(id, html){ var g = global.document.createElementNS(SVG_NS, "g"); g.setAttribute("id", id); g.innerHTML = html; frag.appendChild(g); };
      if(data.bgParallax) addG("bg-tile", data.bgParallax);
      if(data.segments) Object.keys(data.segments).forEach(function(id){ addG("wseg-" + id, data.segments[id].svg); });
      if(data.boats) addG("biome-water-tile", data.boats);
      tplCache.set(data.id, frag); cached = frag;
    }
    defsEl.textContent = ""; defsEl.appendChild(cached.cloneNode(true));
  }

  var api = {
    applyPalette: applyPalette, wrapMod: wrapMod, mulberry32: mulberry32, shuffleWithSeed: shuffleWithSeed,
    createCycleChunker: createCycleChunker, createDelhiChunker: createDelhiChunker, terrainY: terrainY, terrainSlopeDeg: terrainSlopeDeg,
    clampSubOffset: clampSubOffset, legPathDelhi: legPathDelhi, tryHop: tryHop, stepPhysics: stepPhysics,
    renderSkyEl: renderSkyEl, renderVehicleEl: renderVehicleEl, updateVehicleAnim: updateVehicleAnim,
    initParticles: initParticles, stepParticles: stepParticles, spawnPuff: spawnPuff, spawnRippleEl: spawnRippleEl,
    svgCoords: svgCoords, bindHold: bindHold, bindPointerDrag: bindPointerDrag, createChunkTrack: createChunkTrack,
    createTerrainDrawer: createTerrainDrawer, createMilestonePool: createMilestonePool, mountBiomeDefs: mountBiomeDefs
  };
  if(typeof module !== "undefined" && module.exports) module.exports = api;
  else global.SiteHorizon = api;
})(typeof window !== "undefined" ? window : globalThis);
