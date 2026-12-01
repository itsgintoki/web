(() => {
  const PAPER = {
    light: { spring: "#ffffff", summer: "#fdf6e7", monsoon: "#eef3f7", autumn: "#faf1eb" },
    dark: { spring: "#0d0d0c", summer: "#16110b", monsoon: "#0a1118", autumn: "#150e0c" },
  };
  const root = document.documentElement, btn = document.getElementById("theme-toggle");
  const effectiveTheme = () => {
    const a = root.getAttribute("data-theme");
    return (a === "light" || a === "dark") ? a : (window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  };
  function syncFavicon() {
    const link = document.querySelector('link[rel="icon"]');
    if (!link) return;
    const cs = getComputedStyle(root);
    const hex = cs.getPropertyValue("--accent").trim() || cs.getPropertyValue("--illus-red").trim() || "#c84b31";
    const svg = `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='10' fill='${hex}'/><text x='32' y='42' text-anchor='middle' font-family='Georgia,serif' font-size='26' fill='white'>A</text></svg>`;
    link.setAttribute("href", "data:image/svg+xml," + encodeURIComponent(svg));
  }
  window.SiteFavicon = { sync: syncFavicon };
  function syncMeta() {
    const metas = document.querySelectorAll('meta[name="theme-color"]');
    if (!metas.length) return;
    const m = effectiveTheme(), s = root.getAttribute("data-season");
    metas[0].setAttribute("content", PAPER[m][s] || PAPER[m].spring);
    metas[0].removeAttribute("media");
    for (let i = 1; i < metas.length; i++) metas[i].remove();
  }
  function syncAll() {
    if (btn) {
      const dark = effectiveTheme() === "dark";
      btn.setAttribute("aria-pressed", String(dark));
      btn.title = dark ? "Switch to light mode (D)" : "Switch to dark mode (D)";
    }
    syncMeta(); syncFavicon();
  }
  function toggleTheme() {
    const next = effectiveTheme() === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("theme", next); } catch (_) {}
    syncAll();
  }
  syncAll();
  btn?.addEventListener("click", toggleTheme);
  window.matchMedia?.("(prefers-color-scheme: dark)").addEventListener?.("change", syncAll);

  const bar = document.getElementById("read-progress");
  if (bar) {
    let ticking = false;
    const upd = () => {
      ticking = false;
      const max = root.scrollHeight - window.innerHeight;
      bar.style.transform = `scaleX(${(max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0).toFixed(4)})`;
    };
    upd();
    window.addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(upd); } }, { passive: true });
    window.addEventListener("resize", upd, { passive: true });
  }

  const eyebrow = document.querySelector(".case-header .eyebrow"), sections = document.querySelectorAll(".case-section");
  if (eyebrow && sections.length && !eyebrow.querySelector(".read-time")) {
    let words = 0;
    sections.forEach((sec) => {
      const c = sec.cloneNode(true);
      c.querySelectorAll("svg,.sim-bar,.sim-trace").forEach((n) => n.remove());
      words += (c.textContent || "").trim().split(/\s+/).filter(Boolean).length;
    });
    if (words >= 45) {
      const sp = document.createElement("span"); sp.className = "read-time";
      sp.textContent = ` · ${Math.max(1, Math.round(words / 210))} min read`;
      eyebrow.appendChild(sp);
    }
  }

  document.querySelectorAll("h2[id] .h-anchor").forEach((a) => {
    let timer = null;
    a.addEventListener("click", () => {
      const href = a.getAttribute("href") || ""; if (!href.startsWith("#")) return;
      const fullUrl = location.origin + location.pathname + href;
      const mark = () => { clearTimeout(timer); a.classList.add("is-copied"); timer = setTimeout(() => a.classList.remove("is-copied"), 1500); };
      const fb = () => { const ta = Object.assign(document.createElement("textarea"), { value: fullUrl }); ta.style.cssText = "position:fixed;opacity:0"; document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); } catch (_) {} ta.remove(); mark(); };
      (navigator.clipboard?.writeText ? navigator.clipboard.writeText(fullUrl).then(mark).catch(fb) : fb());
    });
  });

  document.querySelectorAll(".state-diagram").forEach((box) => {
    const svg = box.querySelector("svg"), caption = box.querySelector(".diagram-caption");
    const steps = Array.from(box.querySelectorAll(".diagram-step[data-node]")), edges = Array.from(box.querySelectorAll("[data-nodes]"));
    if (!svg || !caption || !steps.length) return;
    const defHtml = caption.innerHTML;
    let pinnedId = null, simTimer = null;
    function apply(activeId) {
      const on = Boolean(activeId);
      svg.classList.toggle("is-inspecting", on); svg.classList.toggle("has-selection", on);
      steps.forEach((s) => { const id = s.getAttribute("data-node"); s.classList.toggle("is-selected", id === activeId); s.setAttribute("aria-pressed", String(pinnedId === id)); });
      edges.forEach((e) => e.classList.toggle("is-edge-hot", on && (e.getAttribute("data-nodes") || "").split(/\s+/).includes(activeId)));
      const t = activeId && steps.find((s) => s.getAttribute("data-node") === activeId);
      if (t) caption.textContent = t.getAttribute("data-note") || ""; else caption.innerHTML = defHtml;
    }
    steps.forEach((step, idx) => {
      const id = step.getAttribute("data-node"), togglePin = () => { clearInterval(simTimer); pinnedId = pinnedId === id ? null : id; apply(pinnedId); };
      step.addEventListener("mouseenter", () => { if (!pinnedId) apply(id); });
      step.addEventListener("mouseleave", () => { if (!pinnedId) apply(null); });
      step.addEventListener("focus", () => { if (!pinnedId) apply(id); });
      step.addEventListener("blur", () => { if (!pinnedId) apply(null); });
      step.addEventListener("click", (e) => { e.stopPropagation(); togglePin(); });
      step.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); togglePin(); }
        else if (e.key === "ArrowRight" || e.key === "ArrowDown") { e.preventDefault(); steps[(idx + 1) % steps.length].focus(); }
        else if (e.key === "ArrowLeft" || e.key === "ArrowUp") { e.preventDefault(); steps[(idx - 1 + steps.length) % steps.length].focus(); }
        else if (e.key === "Escape" && pinnedId) { pinnedId = null; apply(null); }
      });
    });
    box.addEventListener("click", (e) => { if (pinnedId && !e.target.closest(".diagram-step,.sim-bar")) { pinnedId = null; apply(null); } });
    const simBar = box.querySelector(".sim-bar"), simTrace = box.querySelector(".sim-trace");
    if (simBar && simTrace) {
      const btns = Array.from(simBar.querySelectorAll(".sim-btn[data-trace]"));
      btns.forEach((b) => b.addEventListener("click", (e) => {
        e.stopPropagation(); clearInterval(simTimer); btns.forEach((x) => x.classList.remove("is-running")); b.classList.add("is-running");
        const seq = JSON.parse(b.getAttribute("data-trace") || "[]"); let i = 0;
        const go = () => { const c = seq[i++]; if (!c) { clearInterval(simTimer); return; } pinnedId = c.node; apply(c.node); simTrace.textContent = c.log; if (i >= seq.length) clearInterval(simTimer); };
        go(); if (seq.length > 1) simTimer = setInterval(go, 750);
      }));
      simBar.querySelector(".sim-reset")?.addEventListener("click", (e) => {
        e.stopPropagation(); clearInterval(simTimer); btns.forEach((x) => x.classList.remove("is-running"));
        pinnedId = null; apply(null); simTrace.textContent = "Select a scenario above to step through live state transitions.";
      });
    }
  });

  document.addEventListener("keydown", (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey || e.target?.tagName === "INPUT" || e.target?.tagName === "TEXTAREA" || e.target?.isContentEditable || document.querySelector(".cmd-backdrop.is-open")) return;
    if (e.key === "d" || e.key === "D") toggleTheme();
    else if (e.key === "[") { const p = document.querySelector(".case-footer .prev,.case-footer .back"); if (p?.href) location.href = p.href; }
    else if (e.key === "]") { const n = document.querySelector(".case-footer .next"); if (n?.href) location.href = n.href; }
  });
})();
