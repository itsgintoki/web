(() => {
  const PAPER = {
    light: { spring: "#ffffff", summer: "#fdf6e7", monsoon: "#eef3f7", autumn: "#faf1eb" },
    dark: { spring: "#0d0d0c", summer: "#16110b", monsoon: "#0a1118", autumn: "#150e0c" },
  };
  const btn = document.getElementById("theme-toggle");

  function effectiveTheme() {
    const attr = document.documentElement.getAttribute("data-theme");
    if (attr === "light" || attr === "dark") return attr;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function syncThemeColor() {
    const metas = document.querySelectorAll('meta[name="theme-color"]');
    if (!metas.length) return;
    const mode = effectiveTheme();
    const s = document.documentElement.getAttribute("data-season");
    const color = (PAPER[mode] && PAPER[mode][s]) || PAPER[mode].spring;
    metas[0].setAttribute("content", color);
    metas[0].removeAttribute("media");
    for (let i = 1; i < metas.length; i++) metas[i].remove();
  }

  function syncToggle() {
    if (!btn) return;
    const dark = effectiveTheme() === "dark";
    btn.setAttribute("aria-pressed", dark ? "true" : "false");
    btn.title = dark ? "Switch to light mode (D)" : "Switch to dark mode (D)";
  }

  function toggleTheme() {
    const next = effectiveTheme() === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    try { localStorage.setItem("theme", next); } catch (_) {}
    syncToggle();
    syncThemeColor();
  }

  syncToggle();
  syncThemeColor();
  if (btn) btn.addEventListener("click", toggleTheme);

  if (window.matchMedia) {
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    if (mq.addEventListener) mq.addEventListener("change", () => { syncToggle(); syncThemeColor(); });
  }

  const bar = document.getElementById("read-progress");
  if (bar) {
    let ticking = false;
    const updateProgress = () => {
      ticking = false;
      const doc = document.documentElement;
      const max = doc.scrollHeight - window.innerHeight;
      const ratio = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      bar.style.transform = `scaleX(${ratio.toFixed(4)})`;
    };
    updateProgress();
    window.addEventListener("scroll", () => {
      if (!ticking) { ticking = true; requestAnimationFrame(updateProgress); }
    }, { passive: true });
    window.addEventListener("resize", updateProgress, { passive: true });
  }

  document.querySelectorAll(".state-diagram").forEach((box) => {
    const svg = box.querySelector("svg");
    const caption = box.querySelector(".diagram-caption");
    const steps = Array.from(box.querySelectorAll(".diagram-step[data-node]"));
    const edges = Array.from(box.querySelectorAll("[data-nodes]"));
    if (!svg || !caption || !steps.length) return;

    const defaultHtml = caption.innerHTML;
    let pinnedId = null;
    let simTimer = null;

    function applyState(activeId) {
      svg.classList.toggle("is-inspecting", Boolean(activeId));
      steps.forEach((step) => {
        const hit = step.getAttribute("data-node") === activeId;
        step.classList.toggle("is-selected", hit);
        step.setAttribute("aria-pressed", pinnedId === step.getAttribute("data-node") ? "true" : "false");
      });
      edges.forEach((edge) => {
        const list = (edge.getAttribute("data-nodes") || "").split(/\s+/);
        edge.classList.toggle("is-edge-hot", Boolean(activeId) && list.includes(activeId));
      });
      if (activeId) {
        const target = steps.find((s) => s.getAttribute("data-node") === activeId);
        if (target) {
          caption.textContent = target.getAttribute("data-note") || "";
          return;
        }
      }
      caption.innerHTML = defaultHtml;
    }

    steps.forEach((step, idx) => {
      const id = step.getAttribute("data-node");
      step.addEventListener("mouseenter", () => { if (!pinnedId) applyState(id); });
      step.addEventListener("mouseleave", () => { if (!pinnedId) applyState(null); });
      step.addEventListener("focus", () => { if (!pinnedId) applyState(id); });
      step.addEventListener("blur", () => { if (!pinnedId) applyState(null); });
      step.addEventListener("click", (e) => {
        e.stopPropagation();
        clearInterval(simTimer);
        pinnedId = pinnedId === id ? null : id;
        applyState(pinnedId);
      });
      step.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          clearInterval(simTimer);
          pinnedId = pinnedId === id ? null : id;
          applyState(pinnedId);
        } else if (e.key === "ArrowRight" || e.key === "ArrowDown") {
          e.preventDefault();
          steps[(idx + 1) % steps.length].focus();
        } else if (e.key === "ArrowLeft" || e.key === "ArrowUp") {
          e.preventDefault();
          steps[(idx - 1 + steps.length) % steps.length].focus();
        } else if (e.key === "Escape" && pinnedId) {
          pinnedId = null;
          applyState(null);
        }
      });
    });

    box.addEventListener("click", (e) => {
      if (pinnedId && !e.target.closest(".diagram-step") && !e.target.closest(".sim-bar")) {
        pinnedId = null;
        applyState(null);
      }
    });

    const simBar = box.querySelector(".sim-bar");
    const simTrace = box.querySelector(".sim-trace");
    if (simBar && simTrace) {
      const btns = Array.from(simBar.querySelectorAll(".sim-btn[data-trace]"));
      btns.forEach((b) => {
        b.addEventListener("click", (e) => {
          e.stopPropagation();
          clearInterval(simTimer);
          btns.forEach((x) => x.classList.remove("is-running"));
          b.classList.add("is-running");
          const seq = JSON.parse(b.getAttribute("data-trace") || "[]");
          let i = 0;
          function stepSim() {
            const cur = seq[i];
            if (!cur) { clearInterval(simTimer); return; }
            pinnedId = cur.node;
            applyState(cur.node);
            simTrace.textContent = cur.log;
            i += 1;
            if (i >= seq.length) clearInterval(simTimer);
          }
          stepSim();
          if (seq.length > 1) simTimer = setInterval(stepSim, 750);
        });
      });
      const resetBtn = simBar.querySelector(".sim-reset");
      if (resetBtn) {
        resetBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          clearInterval(simTimer);
          btns.forEach((x) => x.classList.remove("is-running"));
          pinnedId = null;
          applyState(null);
          simTrace.textContent = "Select a scenario above to step through live state transitions.";
        });
      }
    }
  });

  document.addEventListener("keydown", (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA" || e.target.isContentEditable)) return;
    if (e.key === "d" || e.key === "D") toggleTheme();
  });
})();
