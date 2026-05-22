(function () {
  const finalMask = document.getElementById("finalMask");
  const yesBtn = document.getElementById("finalYesBtn");
  const noBtn = document.getElementById("finalNoBtn");

  if (!finalMask || !yesBtn || !noBtn) {
    return;
  }

  let doomRunning = false;
  let romanticStarted = false;
  let cursorTrailBound = false;
  let lastCursorTrailAt = 0;
  let petalTimer = null;
  let lineTimer = null;

  function getConfig() {
    if (window.RomanticFinaleConfig && typeof window.RomanticFinaleConfig.getConfig === "function") {
      return window.RomanticFinaleConfig.getConfig();
    }
    return {
      theme: "theme-moon",
      badge: "♥ 余生请多指教",
      title: "会的呀，小薛",
      sub: "把喜欢写进以后的每一个今天里。",
      lines: ["晚风会把喜欢，悄悄吹到你耳边。"],
      chips: ["日落", "晚风", "牵手"],
      floatWords: ["喜欢你", "想见你"],
      cursor: ["✦", "★", "✨", "♥"],
      petals: ["🌸", "♡", "✨"],
    };
  }

  function burstTinyHearts(count) {
    for (let i = 0; i < count; i += 1) {
      const heart = document.createElement("span");
      heart.className = "romantic-heart-burst";
      heart.textContent = Math.random() > 0.35 ? "♥" : "♡";
      heart.style.left = 48 + (Math.random() - 0.5) * 36 + "%";
      heart.style.top = 38 + (Math.random() - 0.5) * 22 + "%";
      heart.style.fontSize = 14 + Math.random() * 18 + "px";
      heart.style.animationDuration = 1.1 + Math.random() * 1.4 + "s";
      heart.style.setProperty("--dx", (Math.random() - 0.5) * 220 + "px");
      heart.style.setProperty("--dy", -80 - Math.random() * 160 + "px");
      document.body.appendChild(heart);
      window.setTimeout(() => heart.remove(), 2200);
    }
  }

  function spawnPetal(cfg) {
    const pool = cfg.petals || ["🌸", "♡", "✨"];
    const petal = document.createElement("span");
    petal.className = "romantic-petal";
    petal.textContent = pool[Math.floor(Math.random() * pool.length)];
    petal.style.left = Math.random() * 100 + "vw";
    petal.style.animationDuration = 5 + Math.random() * 5 + "s";
    petal.style.setProperty("--drift", (Math.random() - 0.5) * 120 + "px");
    document.body.appendChild(petal);
    petal.addEventListener("animationend", () => petal.remove());
  }

  function spawnFloatWord(cfg) {
    const pool = cfg.floatWords || ["喜欢你"];
    const w = document.createElement("span");
    w.className = "romantic-float-word";
    w.textContent = pool[Math.floor(Math.random() * pool.length)];
    w.style.left = 8 + Math.random() * 84 + "vw";
    w.style.top = 12 + Math.random() * 70 + "vh";
    w.style.animationDelay = Math.random() * 2 + "s";
    document.body.appendChild(w);
    window.setTimeout(() => w.remove(), 5200);
  }

  function startCursorStarTrail(cfg) {
    if (cursorTrailBound) {
      return;
    }
    cursorTrailBound = true;
    const symbols = cfg.cursor || ["✦", "★", "✨", "♥"];

    document.addEventListener(
      "pointermove",
      (event) => {
        if (!document.body.classList.contains("romantic-after-yes-active")) {
          return;
        }
        const now = Date.now();
        if (now - lastCursorTrailAt < 36) {
          return;
        }
        lastCursorTrailAt = now;

        const spark = document.createElement("span");
        spark.className = "cursor-star-trail";
        spark.textContent = symbols[Math.floor(Math.random() * symbols.length)];
        spark.style.left = event.clientX + "px";
        spark.style.top = event.clientY + "px";
        spark.style.fontSize = 12 + Math.random() * 16 + "px";
        spark.style.setProperty("--trail-x", Math.random() * 48 - 24 + "px");
        spark.style.setProperty("--trail-y", -28 - Math.random() * 40 + "px");
        document.body.appendChild(spark);
        spark.addEventListener("animationend", () => spark.remove());
      },
      { passive: true }
    );
  }

  function ensureRomanticLayer(cfg) {
    let layer = document.getElementById("romanticAfterYes");
    if (layer) {
      layer.className = "romantic-after-yes show " + (cfg.theme || "");
      return layer;
    }
    layer = document.createElement("div");
    layer.id = "romanticAfterYes";
    layer.className = "romantic-after-yes " + (cfg.theme || "");
    layer.setAttribute("aria-hidden", "true");
    layer.innerHTML = `
      <div class="romantic-glow" aria-hidden="true"></div>
      <div class="romantic-sparkles" aria-hidden="true"></div>
      <div class="romantic-finale-card">
        <p class="romantic-finale-badge"></p>
        <h3 class="romantic-finale-title"></h3>
        <p class="romantic-finale-line" id="romanticFinaleLine"></p>
        <p class="romantic-finale-sub"></p>
        <div class="romantic-finale-chips" id="romanticFinaleChips"></div>
      </div>
    `;
    document.body.appendChild(layer);
    return layer;
  }

  function applyCardCopy(cfg, layer) {
    const badge = layer.querySelector(".romantic-finale-badge");
    const title = layer.querySelector(".romantic-finale-title");
    const sub = layer.querySelector(".romantic-finale-sub");
    if (badge) badge.textContent = cfg.badge || "";
    if (title) title.textContent = cfg.title || "会的呀，小薛";
    if (sub) sub.textContent = cfg.sub || "";
  }

  function fillChips(cfg) {
    const chipsEl = document.getElementById("romanticFinaleChips");
    if (!chipsEl) {
      return;
    }
    chipsEl.innerHTML = "";
    (cfg.chips || []).forEach((t) => {
      const c = document.createElement("span");
      c.className = "romantic-chip";
      c.textContent = t;
      chipsEl.appendChild(c);
    });
  }

  function startLineRotation(cfg) {
    const lineEl = document.getElementById("romanticFinaleLine");
    const lines = cfg.lines && cfg.lines.length ? cfg.lines : ["会的呀。"];
    if (!lineEl) {
      return;
    }
    let idx = 0;
    lineEl.textContent = lines[0];
    if (lineTimer) {
      clearInterval(lineTimer);
    }
    lineTimer = window.setInterval(() => {
      idx = (idx + 1) % lines.length;
      lineEl.classList.remove("fade-in");
      void lineEl.offsetWidth;
      lineEl.textContent = lines[idx];
      lineEl.classList.add("fade-in");
    }, 4000);
  }

  function startRomanticAmbience() {
    if (romanticStarted) {
      return;
    }
    romanticStarted = true;
    const cfg = getConfig();

    document.body.classList.add("romantic-after-yes-active");

    document.querySelectorAll(".love-pop").forEach((el) => {
      el.classList.add("love-pop-out");
      window.setTimeout(() => el.remove(), 480);
    });
    const hint = document.getElementById("endingHint");
    if (hint) {
      hint.classList.remove("show");
    }

    const layer = ensureRomanticLayer(cfg);
    applyCardCopy(cfg, layer);
    fillChips(cfg);
    layer.classList.add("show");
    layer.setAttribute("aria-hidden", "false");

    startLineRotation(cfg);
    startCursorStarTrail(cfg);

    burstTinyHearts(28);
    for (let i = 0; i < 16; i += 1) {
      window.setTimeout(() => spawnPetal(cfg), i * 180);
    }
    for (let i = 0; i < 10; i += 1) {
      window.setTimeout(() => spawnFloatWord(cfg), 400 + i * 320);
    }
    if (petalTimer) {
      clearInterval(petalTimer);
    }
    petalTimer = window.setInterval(() => {
      if (!document.body.classList.contains("romantic-after-yes-active")) {
        clearInterval(petalTimer);
        return;
      }
      spawnPetal(cfg);
      if (Math.random() > 0.4) {
        spawnFloatWord(cfg);
      }
    }, 2200);
  }

  yesBtn.addEventListener("click", (event) => {
    event.stopPropagation();
    finalMask.classList.remove("show");
    finalMask.setAttribute("aria-hidden", "true");
    window.finalClosedByYes = true;
    startRomanticAmbience();
  });

  function recordNoClick() {
    fetch("/api/wall/no-click", {
      method: "POST",
      credentials: "same-origin",
      keepalive: true,
    }).catch(() => {});
  }

  noBtn.addEventListener("click", (event) => {
    event.stopPropagation();
    if (doomRunning) {
      return;
    }
    doomRunning = true;
    noBtn.disabled = true;
    yesBtn.disabled = true;
    recordNoClick();
    runDoomSequence();
  });

  function runDoomSequence() {
    const root = document.documentElement;
    root.classList.add("doom-gray");
    document.body.classList.add("doom-shake");

    window.setTimeout(() => {
      document.body.classList.remove("doom-shake");
      spawnBomb();
    }, 1400);

    window.setTimeout(() => {
      const bg = document.getElementById("bgMusic");
      if (bg && window.LoveSiteMusic) {
        LoveSiteMusic.saveNow(bg);
      }
      const base = window.location.pathname.includes("/endings/")
        ? new URL("../broken-404.html", window.location.href)
        : new URL("/broken-404.html", window.location.origin);
      base.searchParams.set("from", "no");
      window.location.href = base.href;
    }, 3000);
  }

  function spawnBomb() {
    const layer = document.createElement("div");
    layer.className = "doom-bomb-layer";
    layer.setAttribute("aria-hidden", "true");
    layer.innerHTML = `
      <div class="doom-flash"></div>
      <div class="doom-ring"></div>
      <div class="doom-ring two"></div>
      <div class="doom-ring three"></div>
      <div class="doom-bomb-core"></div>
    `;

    for (let i = 0; i < 24; i += 1) {
      const frag = document.createElement("span");
      frag.className = "doom-fragment";
      const angle = (Math.PI * 2 * i) / 24;
      const dist = 80 + Math.random() * 220;
      const dx = Math.cos(angle) * dist;
      const dy = Math.sin(angle) * dist;
      frag.style.left = "50%";
      frag.style.top = "50%";
      frag.style.background = i % 3 === 0 ? "#ff4f81" : i % 3 === 1 ? "#ffd56a" : "#fff";
      frag.style.setProperty("--fx", `${dx}px`);
      frag.style.setProperty("--fy", `${dy}px`);
      frag.style.animation = `doom-frag 0.75s ease-out ${i * 0.02}s forwards`;
      layer.appendChild(frag);
    }

    document.body.appendChild(layer);
    requestAnimationFrame(() => {
      window.setTimeout(() => layer.classList.add("explode"), 520);
    });
  }
})(window);
