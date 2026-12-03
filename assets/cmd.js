(() => {
  const s = document.currentScript || document.querySelector('script[src*="cmd.js"]');
  const rootPrefix = (s && s.getAttribute("src") || "").startsWith("../") ? "../" : "/";
  const url = (rel) => rel.startsWith("http") || rel.startsWith("mailto:") ? rel : (rootPrefix === "/" ? "/" : rootPrefix) + rel;

  const STYLE = `
.cmd-backdrop{position:fixed;inset:0;z-index:80;display:none;align-items:flex-start;justify-content:center;padding:min(14vh,96px) 16px 24px;background:rgba(12,12,11,.45);backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);}
.cmd-backdrop.is-open{display:flex;}
.cmd-dialog{width:min(520px,100%);overflow:hidden;border-radius:8px;border:1px solid var(--line-strong,var(--badge-border,rgba(128,128,128,.28)));background:var(--bg,var(--paper,#fff));color:var(--text,var(--ink,#191918));box-shadow:0 22px 54px rgba(0,0,0,.28);font-family:var(--mono,ui-monospace,monospace);}
.cmd-head{display:flex;align-items:center;gap:8px;padding:11px 14px;border-bottom:1px solid var(--line,var(--badge-border,rgba(128,128,128,.18)));}
.cmd-prompt{color:var(--accent,var(--illus-red,#c84b31));font-size:12px;}
.cmd-input{flex:1;min-width:0;border:0;outline:0;background:transparent;color:inherit;font-family:inherit;font-size:13px;line-height:1.4;}
.cmd-esc{font-size:10px;padding:2px 6px;border-radius:4px;opacity:.7;border:1px solid var(--line,var(--badge-border,rgba(128,128,128,.24)));color:var(--dim,var(--ink-muted,#6f6c65));}
.cmd-list{max-height:min(54vh,360px);overflow-y:auto;padding:6px;}
.cmd-item{width:100%;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:8px 10px;border:0;border-radius:5px;background:transparent;color:inherit;font-family:inherit;font-size:12px;text-align:left;cursor:pointer;}
.cmd-item[aria-selected="true"],.cmd-item:hover{background:var(--toggle-hover,rgba(128,128,128,.12));}
.cmd-item[aria-selected="true"] .cmd-label{color:var(--accent,var(--illus-red,#c84b31));}
.cmd-meta{font-size:10.5px;color:var(--dim,var(--ink-muted,#6f6c65));white-space:nowrap;}
.cmd-empty{padding:14px;text-align:center;font-size:11.5px;color:var(--dim,var(--ink-muted,#6f6c65));}`;

  const WORLDS = [
    ["delhi", "New Delhi", "cyclist · 1.00g"], ["himalayas", "Himalayas", "alpine pass · 1.00g"],
    ["coast", "Coast", "headlands · 1.00g"], ["nyc", "NYC", "avenues · 1.00g"],
    ["moon", "Moon", "rover · 0.165g"], ["tokyo", "Tokyo", "shinkansen · rail"],
    ["thar", "Thar Desert", "buggy · dunes"], ["mariana", "Mariana Trench", "sub · 0.35g"],
  ];
  const PAGES = [
    ["Home — Portfolio & horizon", "g h", "index.html"], ["Now & Stack — What I'm building", "g n", "now.html"],
    ["Work Directory — All case studies", "g k", "work/index.html"], ["Notes Index — All engineering notes", "g t", "notes/index.html"],
    ["Case study: Relay — Drop-in agent proxy & control plane", "work", "work/relay.html"], ["Case study: LLM Gateway — Budgets & failover", "work", "work/llm-gateway.html"],
    ["Case study: GateKeep — Zero-knowledge secrets", "work", "work/gatekeep.html"], ["Case study: IdleForge — Authoritative economy", "work", "work/idleforge.html"],
    ["Note: Plain-code reconciliation before the LLM", "notes", "notes/reconcile-before-llm.html"], ["Note: Two-phase micro-USD reservations in SQL", "notes", "notes/micro-usd-reservations.html"],
    ["Note: Verify passphrases before consuming a view", "notes", "notes/verify-before-consume.html"], ["Note: Row locks, cursor outboxes, and Redis rebuilds", "notes", "notes/cursor-outbox-leaderboards.html"],
  ];

  function buildItems() {
    const onHome = !!(window.SiteWorld && typeof window.SiteWorld.setWorld === "function");
    const onWorlds = !!(window.WorldsApp && typeof window.WorldsApp.loadWorld === "function");
    const activeWorld = onHome ? window.SiteWorld.getWorld() : (onWorlds ? window.WorldsApp.getWorld() : null);
    const items = [
      { label: PAGES[0][0], meta: PAGES[0][1], action: () => { location.href = url(PAGES[0][2]); } },
      { label: PAGES[1][0], meta: PAGES[1][1], action: () => { location.href = url(PAGES[1][2]); } },
      { label: "Worlds Playground — Infinite horizons", meta: activeWorld ? "g w · #" + activeWorld : "g w · 8 biomes", action: () => { location.href = url(activeWorld ? "worlds.html#" + activeWorld : "worlds.html"); } },
      ...PAGES.slice(2, 4).map(([label, meta, rel]) => ({ label, meta, action: () => { location.href = url(rel); } })),
    ];

    if (onHome) {
      WORLDS.forEach(([id, label, note]) => items.push({ label: "Switch home world → " + label, meta: id === activeWorld ? "active on /" : "home / · " + note, action: () => window.SiteWorld.setWorld(id) }));
      WORLDS.forEach(([id, label]) => items.push({ label: "Open in Worlds playground: " + label, meta: "worlds.html#" + id, action: () => { location.href = url("worlds.html#" + id); } }));
      items.push({ label: "Action: Cycle weather / atmosphere", meta: "key S", action: () => document.getElementById("season-pill")?.click() });
    } else if (onWorlds) {
      WORLDS.forEach(([id, label]) => items.push({ label: "Playground world: " + label, meta: id === activeWorld ? "active · #" + id : "worlds#" + id, action: () => window.WorldsApp.loadWorld(id) }));
      WORLDS.forEach(([id, label, note]) => items.push({ label: "Set home world on / → " + label, meta: "open / · " + note, action: () => { try { localStorage.setItem("world", id); } catch (_) {} location.href = url("index.html"); } }));
    } else {
      WORLDS.forEach(([id, label]) => items.push({ label: "Open in Worlds playground: " + label, meta: "worlds.html#" + id, action: () => { location.href = url("worlds.html#" + id); } }));
      WORLDS.forEach(([id, label, note]) => items.push({ label: "Set home world on / → " + label, meta: "open / · " + note, action: () => { try { localStorage.setItem("world", id); } catch (_) {} location.href = url("index.html"); } }));
    }

    PAGES.slice(4).forEach(([label, meta, rel]) => items.push({ label, meta, action: () => { location.href = url(rel); } }));
    items.push(
      { label: "Action: Toggle theme (Light / Dark)", meta: "key D", action: () => document.getElementById("theme-toggle")?.click() },
      { label: "Action: Toggle soundscape / music", meta: "key M", action: () => document.getElementById("sound-toggle")?.click() },
      { label: "Action: Copy email (sinhaankit12jan@gmail.com)", meta: "clipboard", action: () => { navigator.clipboard?.writeText("sinhaankit12jan@gmail.com").catch(() => {}); } },
      { label: "Resume (PDF)", meta: "external", action: () => window.open(url("resume.pdf?v=4"), "_blank", "noopener") },
      { label: "GitHub (@itsgintoki)", meta: "external", action: () => window.open("https://github.com/itsgintoki", "_blank", "noopener") }
    );
    return items;
  }

  let backdrop = null, input = null, list = null, activeIdx = 0, currentItems = [], filtered = [];
  function render() {
    if (!filtered.length) { list.innerHTML = '<div class="cmd-empty">No matching destination or action</div>'; return; }
    list.innerHTML = filtered.map((it, i) => `<button class="cmd-item" type="button" role="option" aria-selected="${i === activeIdx}" data-cmd-idx="${i}"><span class="cmd-label">${it.label}</span><span class="cmd-meta">${it.meta}</span></button>`).join("");
    list.querySelectorAll(".cmd-item").forEach((el) => el.addEventListener("click", () => {
      const it = filtered[parseInt(el.getAttribute("data-cmd-idx"), 10)];
      if (it) { close(); it.action(); }
    }));
    list.querySelector('[aria-selected="true"]')?.scrollIntoView({ block: "nearest" });
  }
  function ensureUI() {
    if (backdrop) return;
    const styleEl = document.createElement("style"); styleEl.textContent = STYLE; document.head.appendChild(styleEl);
    backdrop = document.createElement("div"); backdrop.className = "cmd-backdrop";
    backdrop.setAttribute("role", "dialog"); backdrop.setAttribute("aria-modal", "true"); backdrop.setAttribute("aria-label", "Quick jump command palette");
    backdrop.innerHTML = '<div class="cmd-dialog"><div class="cmd-head"><span class="cmd-prompt">&gt;</span><input class="cmd-input" type="text" placeholder="Jump to page, world, note, or action..." aria-label="Search commands" autocomplete="off" spellcheck="false"><span class="cmd-esc">esc</span></div><div class="cmd-list" role="listbox"></div></div>';
    document.body.appendChild(backdrop);
    input = backdrop.querySelector(".cmd-input"); list = backdrop.querySelector(".cmd-list");
    backdrop.addEventListener("click", (e) => { if (e.target === backdrop) close(); });
    input.addEventListener("input", () => {
      const q = input.value.trim().toLowerCase();
      filtered = q ? currentItems.filter((it) => (it.label + " " + it.meta).toLowerCase().includes(q)) : currentItems;
      activeIdx = 0; render();
    });
    input.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown" && filtered.length) { e.preventDefault(); activeIdx = (activeIdx + 1) % filtered.length; render(); }
      else if (e.key === "ArrowUp" && filtered.length) { e.preventDefault(); activeIdx = (activeIdx - 1 + filtered.length) % filtered.length; render(); }
      else if (e.key === "Enter") { e.preventDefault(); const it = filtered[activeIdx]; if (it) { close(); it.action(); } }
      else if (e.key === "Escape") { e.preventDefault(); close(); }
    });
  }
  function open() {
    ensureUI(); currentItems = buildItems(); filtered = currentItems; activeIdx = 0; input.value = "";
    render(); backdrop.classList.add("is-open"); setTimeout(() => input.focus(), 10);
  }
  function close() { if (backdrop) backdrop.classList.remove("is-open"); }

  const prefetched = new Set();
  function maybePrefetch(target) {
    const a = target?.closest?.("a[href]"), raw = a?.getAttribute("href") || "";
    if (!a || !raw || raw.startsWith("#") || raw.startsWith("mailto:") || raw.startsWith("javascript:")) return;
    const conn = navigator.connection; if (conn && (conn.saveData || conn.effectiveType === "2g")) return;
    try {
      const u = new URL(a.href, location.href), key = u.pathname + u.search;
      if (u.origin !== location.origin || prefetched.has(key) || key === location.pathname + location.search) return;
      prefetched.add(key);
      const link = document.createElement("link"); link.rel = "prefetch"; link.href = u.href; document.head.appendChild(link);
    } catch (_) {}
  }
  document.addEventListener("pointerenter", (e) => maybePrefetch(e.target), true);
  document.addEventListener("focusin", (e) => maybePrefetch(e.target), true);
  document.addEventListener("click", (e) => { if (e.target.closest("[data-cmd-open]")) { e.preventDefault(); open(); } });

  const CHORDS = { h: "index.html", n: "now.html", w: "worlds.html", k: "work/index.html", t: "notes/index.html" };
  let chordPending = false, chordTimer = null;
  function clearChord() { chordPending = false; clearTimeout(chordTimer); }

  document.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault(); backdrop?.classList.contains("is-open") ? close() : open(); return;
    }
    if (e.key === "Escape" && backdrop?.classList.contains("is-open")) { close(); return; }
    if (e.metaKey || e.ctrlKey || e.altKey || e.target?.tagName === "INPUT" || e.target?.tagName === "TEXTAREA" || e.target?.isContentEditable || backdrop?.classList.contains("is-open")) return;
    const k = e.key.toLowerCase();
    if (chordPending && CHORDS[k]) { e.preventDefault(); clearChord(); location.href = url(CHORDS[k]); return; }
    if (k === "g") { chordPending = true; clearTimeout(chordTimer); chordTimer = setTimeout(clearChord, 900); return; }
    clearChord();
    if (e.key === "/") { e.preventDefault(); open(); }
  });
})();
