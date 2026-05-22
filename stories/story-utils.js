/** Shared: music, 逃跑按钮, 最终弹窗, 跳转结局 */
(function (global) {
  function pickEnding() {
    const n = 1 + Math.floor(Math.random() * 10);
    return `../endings/ending-${String(n).padStart(2, "0")}.html`;
  }

  function initMusic() {
    const bg = document.getElementById("bgMusic");
    const btn = document.getElementById("musicBtn");
    if (!bg || !btn) return;
    bg.volume = 0.65;
    const play = () => bg.play().catch(() => {});
    btn.addEventListener("click", () => {
      if (bg.paused) {
        play();
        btn.textContent = "🎵 莫文蔚 · 慢慢喜欢你";
      } else {
        bg.pause();
        btn.textContent = "🔇 点击播放";
      }
    });
    document.addEventListener("click", play, { once: true });
  }

  function initFinalMask() {
    const mask = document.getElementById("finalMask");
    if (!mask) return;
    let shown = false;
    document.addEventListener("click", (e) => {
      if (shown || window.finalClosedByYes || mask.contains(e.target)) return;
      if (!document.body.classList.contains("ready-final")) return;
      shown = true;
      mask.classList.add("show");
      mask.setAttribute("aria-hidden", "false");
    });
  }

  function initNoChase(noBtn, resultEl, lines) {
    if (!noBtn) return;
    const pool = lines || ["再靠近一点点好不好", "我会更认真", "再想想我的心意"];
    let i = 0;
    const move = (ev) => {
      const w = noBtn.offsetWidth;
      const h = noBtn.offsetHeight;
      const mx = 12;
      const maxX = Math.max(window.innerWidth - w - mx * 2, 0);
      const maxY = Math.max(window.innerHeight - h - mx * 2, 0);
      let x = mx + Math.random() * maxX;
      let y = mx + Math.random() * maxY;
      if (ev) {
        x = ev.clientX < innerWidth / 2 ? maxX * 0.7 : mx;
        y = ev.clientY < innerHeight / 2 ? maxY * 0.7 : mx;
      }
      noBtn.style.position = "fixed";
      noBtn.style.left = x + "px";
      noBtn.style.top = y + "px";
      noBtn.style.zIndex = "40";
      noBtn.textContent = "再认真想想";
      if (resultEl) {
        resultEl.textContent = pool[i % pool.length];
        i += 1;
      }
    };
    document.body.appendChild(noBtn);
    noBtn.classList.add("runaway");
    move();
    document.addEventListener("pointermove", (e) => {
      const r = noBtn.getBoundingClientRect();
      const d = Math.hypot(e.clientX - (r.left + r.width / 2), e.clientY - (r.top + r.height / 2));
      if (d < 220) move(e);
    });
    noBtn.addEventListener("click", (e) => {
      e.preventDefault();
      move(e);
    });
  }

  function showQuestion(boxId) {
    const box = document.getElementById(boxId || "questionBox");
    if (box) box.classList.add("show");
    document.body.classList.add("question-phase");
  }

  function onYes(heartGatherFn) {
    const yes = document.getElementById("yesBtn");
    if (!yes) return;
    yes.addEventListener("click", () => {
      if (typeof heartGatherFn === "function") {
        heartGatherFn(() => {
          document.body.classList.add("ready-final");
        });
      } else {
        window.location.href = pickEnding();
      }
    });
  }

  function heartPoint(index, total) {
    const t = Math.PI - (2 * Math.PI * index) / total;
    const scale = Math.min(window.innerWidth, window.innerHeight) / 32;
    return {
      x: 16 * Math.pow(Math.sin(t), 3) * scale,
      y: -(
        13 * Math.cos(t) -
        5 * Math.cos(2 * t) -
        2 * Math.cos(3 * t) -
        Math.cos(4 * t)
      ) * scale,
    };
  }

  function gatherHeart(words, onDone) {
    const total = words.length;
    words.forEach((word, i) => {
      const p = heartPoint(i, total);
      const el = document.createElement("div");
      el.className = "heart-word";
      el.textContent = word;
      el.style.setProperty("--hx", p.x + "px");
      el.style.setProperty("--hy", p.y + "px");
      el.style.setProperty("--delay", i * 0.06 + "s");
      el.style.setProperty("--sx", (Math.random() * 80 - 40) + "vw");
      el.style.setProperty("--sy", (Math.random() * 80 - 40) + "vh");
      document.body.appendChild(el);
    });
    window.setTimeout(onDone || (() => {}), total * 60 + 4200);
  }

  global.StoryUtils = {
    pickEnding,
    initMusic,
    initFinalMask,
    initNoChase,
    showQuestion,
    onYes,
    gatherHeart,
    heartPoint,
  };
})(window);
