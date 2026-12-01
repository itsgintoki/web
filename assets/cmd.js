(() => {
  const s = document.currentScript || document.querySelector('script[src*="cmd.js"]');
  const src = s ? s.getAttribute("src") || "" : "";
  const rootPrefix = src.startsWith("../") ? "../" : "/";

  const STYLE = `
    .cmd-backdrop{
      position:fixed;inset:0;z-index:80;display:none;align-items:flex-start;justify-content:center;
      padding:min(14vh,96px) 16px 24px;
      background:rgba(12,12,11,0.45);backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);
    }
    .cmd-backdrop.is-open{display:flex;}
    .cmd-dialog{
      width:min(520px,100%);overflow:hidden;border-radius:8px;
      border:1px solid var(--line-strong, var(--badge-border, rgba(128,128,128,.28)));
      background:var(--bg, var(--paper, #fff));color:var(--text, var(--ink, #191918));
      box-shadow:0 22px 54px rgba(0,0,0,.28);font-family:var(--mono, ui-monospace, monospace);
    }
    .cmd-head{
      display:flex;align-items:center;gap:8px;padding:11px 14px;
      border-bottom:1px solid var(--line, var(--badge-border, rgba(128,128,128,.18)));
    }
    .cmd-prompt{color:var(--accent, var(--illus-red, #c84b31));font-size:12px;}
    .cmd-input{
      flex:1;min-width:0;border:0;outline:0;background:transparent;
      color:inherit;font-family:inherit;font-size:13px;line-height:1.4;
    }
    .cmd-esc{
      font-size:10px;padding:2px 6px;border-radius:4px;opacity:.7;
      border:1px solid var(--line, var(--badge-border, rgba(128,128,128,.24)));
      color:var(--dim, var(--ink-muted, #6f6c65));
    }
    .cmd-list{max-height:min(54vh,360px);overflow-y:auto;padding:6px;}
    .cmd-item{
      width:100%;display:flex;align-items:center;justify-content:space-between;gap:12px;
      padding:8px 10px;border:0;border-radius:5px;background:transparent;color:inherit;
      font-family:inherit;font-size:12px;text-align:left;cursor:pointer;
    }
    .cmd-item[aria-selected="true"],.cmd-item:hover{
      background:var(--toggle-hover, rgba(128,128,128,.12));
    }
    .cmd-item[aria-selected="true"] .cmd-label{
      color:var(--accent, var(--illus-red, #c84b31));
    }
    .cmd-meta{font-size:10.5px;color:var(--dim, var(--ink-muted, #6f6c65));white-space:nowrap;}
    .cmd-empty{padding:14px;text-align:center;font-size:11.5px;color:var(--dim, var(--ink-muted, #6f6c65));}
  `;

  function buildUrl(rel) {
    if (rel.startsWith("http") || rel.startsWith("mailto:")) return rel;
    return rootPrefix === "/" ? "/" + rel : rootPrefix + rel;
  }

  const WORLDS = [
    { id: "delhi", label: "New Delhi", note: "cyclist · 1.00g" },
    { id: "himalayas", label: "Himalayas", note: "alpine pass · 1.00g" },
    { id: "coast", label: "Coast", note: "headlands · 1.00g" },
    { id: "nyc", label: "NYC", note: "avenues · 1.00g" },
    { id: "moon", label: "Moon", note: "rover · 0.165g" },
    { id: "tokyo", label: "Tokyo", note: "shinkansen · rail" },
    { id: "thar", label: "Thar Desert", note: "buggy · dunes" },
    { id: "mariana", label: "Mariana Trench", note: "sub · 0.35g" },
  ];

  function buildItems() {
    const onHome = !!(window.SiteWorld && typeof window.SiteWorld.setWorld === "function");
    const onWorlds = !!(window.WorldsApp && typeof window.WorldsApp.loadWorld === "function");
    const activeWorld = onHome
      ? window.SiteWorld.getWorld()
      : (onWorlds ? window.WorldsApp.getWorld() : null);

    const items = [
      { label: "Home — Portfolio & horizon", meta: "g h", action: () => { location.href = buildUrl("index.html"); } },
      { label: "Now & Stack — What I'm building", meta: "g n", action: () => { location.href = buildUrl("now.html"); } },
      {
        label: "Worlds Playground — Infinite horizons",
        meta: activeWorld ? "g w · #" + activeWorld : "g w · 8 biomes",
        action: () => { location.href = buildUrl(activeWorld ? "worlds.html#" + activeWorld : "worlds.html"); },
      },
      { label: "Work Directory — All case studies", meta: "g k", action: () => { location.href = buildUrl("work/index.html"); } },
      { label: "Notes Index — All engineering notes", meta: "g t", action: () => { location.href = buildUrl("notes/index.html"); } },
    ];

    if (onHome) {
      WORLDS.forEach((w) => {
        const isActive = w.id === activeWorld;
        items.push({
          label: "Switch home world → " + w.label,
          meta: isActive ? "active on /" : "home / · " + w.note,
          action: () => window.SiteWorld.setWorld(w.id),
        });
      });
      WORLDS.forEach((w) => {
        items.push({
          label: "Open in Worlds playground: " + w.label,
          meta: "worlds.html#" + w.id,
          action: () => { location.href = buildUrl("worlds.html#" + w.id); },
        });
      });
      items.push({
        label: "Action: Cycle weather / atmosphere",
        meta: "key S",
        action: () => document.getElementById("season-pill")?.click(),
      });
    } else if (onWorlds) {
      WORLDS.forEach((w) => {
        const isActive = w.id === activeWorld;
        items.push({
          label: "Playground world: " + w.label,
          meta: isActive ? "active · #" + w.id : "worlds#" + w.id,
          action: () => window.WorldsApp.loadWorld(w.id),
        });
      });
      WORLDS.forEach((w) => {
        items.push({
          label: "Set home world on / → " + w.label,
          meta: "open / · " + w.note,
          action: () => {
            try { localStorage.setItem("world", w.id); } catch (_) {}
            location.href = buildUrl("index.html");
          },
        });
      });
    } else {
      WORLDS.forEach((w) => {
        items.push({
          label: "Open in Worlds playground: " + w.label,
          meta: "worlds.html#" + w.id,
          action: () => { location.href = buildUrl("worlds.html#" + w.id); },
        });
      });
      WORLDS.forEach((w) => {
        items.push({
          label: "Set home world on / → " + w.label,
          meta: "open / · " + w.note,
          action: () => {
            try { localStorage.setItem("world", w.id); } catch (_) {}
            location.href = buildUrl("index.html");
          },
        });
      });
    }

    items.push(
      { label: "Case study: Keel — Settlement & refunds", meta: "work", action: () => { location.href = buildUrl("work/keel.html"); } },
      { label: "Case study: LLM Gateway — Budgets & failover", meta: "work", action: () => { location.href = buildUrl("work/llm-gateway.html"); } },
      { label: "Case study: GateKeep — Zero-knowledge secrets", meta: "work", action: () => { location.href = buildUrl("work/gatekeep.html"); } },
      { label: "Case study: IdleForge — Authoritative economy", meta: "work", action: () => { location.href = buildUrl("work/idleforge.html"); } },
      { label: "Note: Plain-code reconciliation before the LLM", meta: "notes", action: () => { location.href = buildUrl("notes/reconcile-before-llm.html"); } },
      { label: "Note: Two-phase micro-USD reservations in SQL", meta: "notes", action: () => { location.href = buildUrl("notes/micro-usd-reservations.html"); } },
      { label: "Note: Verify passphrases before consuming a view", meta: "notes", action: () => { location.href = buildUrl("notes/verify-before-consume.html"); } },
      { label: "Note: Row locks, cursor outboxes, and Redis rebuilds", meta: "notes", action: () => { location.href = buildUrl("notes/cursor-outbox-leaderboards.html"); } },
      { label: "Action: Toggle theme (Light / Dark)", meta: "key D", action: () => document.getElementById("theme-toggle")?.click() },
      { label: "Action: Toggle soundscape / music", meta: "key M", action: () => document.getElementById("sound-toggle")?.click() },
      { label: "Action: Copy email (sinhaankit12jan@gmail.com)", meta: "clipboard", action: () => { navigator.clipboard?.writeText("sinhaankit12jan@gmail.com").catch(() => {}); } },
      { label: "Resume (PDF)", meta: "external", action: () => window.open(buildUrl("resume.pdf?v=4"), "_blank", "noopener") },
      { label: "GitHub (@itsgintoki)", meta: "external", action: () => window.open("https://github.com/itsgintoki", "_blank", "noopener") }
    );
    return items;
  }

  let backdrop = null, input = null, list = null, activeIdx = 0, currentItems = [], filtered = [];

  function ensureUI() {
    if (backdrop) return;
    const styleEl = document.createElement("style");
    styleEl.textContent = STYLE;
    document.head.appendChild(styleEl);

    backdrop = document.createElement("div");
    backdrop.className = "cmd-backdrop";
    backdrop.setAttribute("role", "dialog");
    backdrop.setAttribute("aria-modal", "true");
    backdrop.setAttribute("aria-label", "Quick jump command palette");
    backdrop.innerHTML =
      '<div class="cmd-dialog">' +
      '  <div class="cmd-head">' +
      '    <span class="cmd-prompt">&gt;</span>' +
      '    <input class="cmd-input" type="text" placeholder="Jump to page, world, note, or action..." aria-label="Search commands" autocomplete="off" spellcheck="false">' +
      '    <span class="cmd-esc">esc</span>' +
      '  </div>' +
      '  <div class="cmd-list" role="listbox"></div>' +
      '</div>';
    document.body.appendChild(backdrop);

    input = backdrop.querySelector(".cmd-input");
    list = backdrop.querySelector(".cmd-list");

    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) close();
    });
    input.addEventListener("input", () => {
      const q = input.value.trim().toLowerCase();
      filtered = q
        ? currentItems.filter((it) => (it.label + " " + it.meta).toLowerCase().includes(q))
        : currentItems;
      activeIdx = 0;
      render();
    });
    input.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        if (filtered.length) { activeIdx = (activeIdx + 1) % filtered.length; render(); }
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        if (filtered.length) { activeIdx = (activeIdx - 1 + filtered.length) % filtered.length; render(); }
      } else if (e.key === "Enter") {
        e.preventDefault();
        const item = filtered[activeIdx];
        if (item) { close(); item.action(); }
      } else if (e.key === "Escape") {
        e.preventDefault();
        close();
      }
    });
  }

  function render() {
    if (!filtered.length) {
      list.innerHTML = '<div class="cmd-empty">No matching destination or action</div>';
      return;
    }
    list.innerHTML = filtered.map((it, i) =>
      '<button class="cmd-item" type="button" role="option" aria-selected="' + (i === activeIdx ? "true" : "false") + '" data-cmd-idx="' + i + '">' +
      '  <span class="cmd-label">' + it.label + '</span>' +
      '  <span class="cmd-meta">' + it.meta + '</span>' +
      '</button>'
    ).join("");
    list.querySelectorAll(".cmd-item").forEach((el) => {
      el.addEventListener("click", () => {
        const idx = parseInt(el.getAttribute("data-cmd-idx"), 10);
        const item = filtered[idx];
        if (item) { close(); item.action(); }
      });
    });
    const sel = list.querySelector('[aria-selected="true"]');
    if (sel) sel.scrollIntoView({ block: "nearest" });
  }

  function open() {
    ensureUI();
    currentItems = buildItems();
    filtered = currentItems;
    activeIdx = 0;
    input.value = "";
    render();
    backdrop.classList.add("is-open");
    setTimeout(() => input.focus(), 10);
  }

  function close() {
    if (backdrop) backdrop.classList.remove("is-open");
  }

  document.querySelectorAll("[data-cmd-open]").forEach((el) => {
    el.addEventListener("click", (e) => { e.stopPropagation(); open(); });
  });

  // Silent hover/focus link prefetch
  const prefetched = new Set();
  function maybePrefetch(target) {
    const a = target && target.closest ? target.closest("a[href]") : null;
    if (!a) return;
    const raw = a.getAttribute("href") || "";
    if (!raw || raw.startsWith("#") || raw.startsWith("mailto:") || raw.startsWith("javascript:")) return;
    const conn = navigator.connection;
    if (conn && (conn.saveData || conn.effectiveType === "2g")) return;
    try {
      const u = new URL(a.href, location.href);
      if (u.origin !== location.origin) return;
      if (u.pathname.endsWith(".pdf") || u.pathname === location.pathname) return;
      const key = u.pathname + u.search;
      if (prefetched.has(key)) return;
      prefetched.add(key);
      const link = document.createElement("link");
      link.rel = "prefetch";
      link.href = u.href;
      document.head.appendChild(link);
    } catch (_) {}
  }
  document.addEventListener("pointerenter", (e) => maybePrefetch(e.target), { capture: true, passive: true });
  document.addEventListener("mouseover", (e) => maybePrefetch(e.target), { passive: true });
  document.addEventListener("focusin", (e) => maybePrefetch(e.target), { passive: true });

  // Vim-style g + key navigation chords
  const CHORDS = {
    h: "index.html",
    n: "now.html",
    w: "worlds.html",
    k: "work/index.html",
    t: "notes/index.html",
  };
  let gTimer = null;
  let gArmed = false;
  function clearChord() {
    gArmed = false;
    clearTimeout(gTimer);
  }

  document.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      clearChord();
      if (backdrop && backdrop.classList.contains("is-open")) close();
      else open();
      return;
    }
    if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA" || e.target.isContentEditable)) return;
    if (backdrop && backdrop.classList.contains("is-open")) return;
    if (e.metaKey || e.ctrlKey || e.altKey) { clearChord(); return; }
    if (e.key === "/") {
      e.preventDefault();
      clearChord();
      open();
      return;
    }
    const k = e.key.toLowerCase();
    if (gArmed) {
      clearChord();
      if (CHORDS[k]) {
        e.preventDefault();
        location.href = buildUrl(CHORDS[k]);
      }
      return;
    }
    if (k === "g") {
      gArmed = true;
      clearTimeout(gTimer);
      gTimer = setTimeout(clearChord, 900);
    }
  });

  window.SiteCmd = { open, close };
})();
