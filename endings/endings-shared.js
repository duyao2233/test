(function (global) {
  const WORDS = [
    "喜欢你", "想见你", "陪着你", "偏爱你", "保护你", "听你说",
    "抱抱你", "想着你", "等你来", "只给你", "小幸运", "慢慢爱",
    "每一天", "不缺席", "很认真", "向你靠近", "满心欢喜", "都是你",
    "今天很好", "以后也是", "温柔给你", "星星给你", "花也给你", "心给你",
  ];

  function heartPoint(index, total) {
    const t = Math.PI - (2 * Math.PI * index) / total;
    const scale = Math.min(window.innerWidth, window.innerHeight) / 34;
    const x = 16 * Math.pow(Math.sin(t), 3) * scale;
    const y = -(
      13 * Math.cos(t) -
      5 * Math.cos(2 * t) -
      2 * Math.cos(3 * t) -
      Math.cos(4 * t)
    ) * scale;
    return { x, y };
  }

  function ringPoint(index, total) {
    const t = (Math.PI * 2 * index) / total;
    const r = Math.min(window.innerWidth, window.innerHeight) * 0.22;
    return { x: Math.cos(t) * r, y: Math.sin(t) * r * 0.82 };
  }

  function gridPoint(index, total) {
    const cols = 8;
    const row = Math.floor(index / cols);
    const col = index % cols;
    const w = Math.min(window.innerWidth, 520);
    const x = (col - cols / 2) * (w / cols) * 0.9;
    const y = (row - total / cols / 2) * 42;
    return { x, y };
  }

  function gatherWords(variant, total) {
    const pointFn =
      variant === "grid" ? gridPoint : heartPoint;

    for (let i = 0; i < total; i += 1) {
      const point = pointFn(i, total);
      const pop = document.createElement("div");
      pop.className = "love-pop";
      pop.textContent = WORDS[i % WORDS.length];
      pop.style.setProperty("--start-x", `${Math.random() * 120 - 60}vw`);
      pop.style.setProperty("--start-y", `${Math.random() * 110 - 55}vh`);
      pop.style.setProperty("--mid-x", `${Math.random() * 80 - 40}vw`);
      pop.style.setProperty("--mid-y", `${Math.random() * 70 - 35}vh`);
      pop.style.setProperty("--heart-x", `${point.x}px`);
      pop.style.setProperty("--heart-y", `${point.y}px`);
      pop.style.setProperty("--delay", `${i * 0.055}s`);
      document.body.appendChild(pop);
    }
  }

  function typeLetter(el, text) {
    if (!el || !text) {
      return;
    }
    let cursor = 0;
    el.textContent = "";
    const timer = setInterval(() => {
      el.textContent += text[cursor];
      cursor += 1;
      if (cursor >= text.length) {
        clearInterval(timer);
      }
    }, 55);
  }

  function ensureEndingNavLinks() {
    const wall =
      document.querySelector('a.site-nav-link[href*="wall-unlock"]') ||
      document.querySelector("a.site-nav-link");
    if (!wall) {
      return;
    }
    if (!wall.classList.contains("site-nav-wall")) {
      wall.classList.add("site-nav-wall");
    }
    if (document.querySelector(".site-nav-vault")) {
      return;
    }
    const vault = document.createElement("a");
    vault.href = "../her-vault-unlock.html";
    vault.className = "site-nav-link site-nav-vault";
    vault.title = "小薛的私人空间";
    vault.textContent = "🌙 月光匣子";
    wall.parentNode
      ? wall.parentNode.insertBefore(vault, wall)
      : document.body.appendChild(vault);
  }

  function boot(options) {
    ensureEndingNavLinks();
    if (options.finale && typeof options.finale === "object") {
      window.__romanticFinaleOverride = options.finale;
    }
    const hint = document.getElementById("endingHint");
    const finalMask = document.getElementById("finalMask");
    const musicBtn = document.getElementById("musicBtn");
    const bgMusic = document.getElementById("bgMusic");
    let finalReady = false;
    let finalShown = false;

    document.title = options.title || "已经答应啦";

    if (options.letterEl && options.letterText) {
      typeLetter(options.letterEl, options.letterText);
    }

    if (options.dateEl) {
      options.dateEl.textContent = `爱你的每一天：${new Date().toLocaleDateString("zh-CN")}`;
    }

    const gatherCount = options.gatherCount ?? 24;
    if (options.gather && options.gather !== "none") {
      gatherWords(options.gather, gatherCount);
    }

    window.setTimeout(() => {
      finalReady = true;
      if (hint) {
        hint.textContent = options.hint || "心意已经汇聚好了，点一下任意地方，还有最后一句话。";
        hint.classList.add("show");
      }
    }, options.gatherDelay || 7800);

    function openFinal() {
      if (!finalReady || finalShown || window.finalClosedByYes || !finalMask) {
        return;
      }
      finalShown = true;
      finalMask.classList.add("show");
      finalMask.setAttribute("aria-hidden", "false");
      if (hint) {
        hint.classList.remove("show");
      }
    }

    document.addEventListener("click", (event) => {
      if (finalMask && finalMask.contains(event.target)) {
        return;
      }
      openFinal();
    });
    if (hint) {
      hint.addEventListener("click", (e) => {
        e.stopPropagation();
        openFinal();
      });
    }

    if (musicBtn && bgMusic && global.LoveSiteMusic) {
      global.LoveSiteMusic.init({ audio: bgMusic, btn: musicBtn, volume: 0.72 });
    } else if (musicBtn && bgMusic) {
      bgMusic.volume = 0.72;
      bgMusic.play().catch(() => {});
    }
  }

  global.Endings = { boot, gatherWords, typeLetter };
})(window);
