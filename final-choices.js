(function () {
  const finalMask = document.getElementById("finalMask");
  const yesBtn = document.getElementById("finalYesBtn");
  const noBtn = document.getElementById("finalNoBtn");

  if (!finalMask || !yesBtn || !noBtn) {
    return;
  }

  let doomRunning = false;

  function finishEndingWarmly() {
    document.querySelectorAll(".love-pop").forEach((el) => {
      el.classList.add("love-pop-out");
      window.setTimeout(() => el.remove(), 480);
    });
    const hint = document.getElementById("endingHint");
    if (hint) {
      hint.classList.remove("show");
    }
    document.body.classList.add("ending-done");
    let done = document.getElementById("endingDone");
    if (!done) {
      done = document.createElement("p");
      done.id = "endingDone";
      done.className = "ending-done-msg";
      done.textContent = "会的呀。以后的路，也想一直牵着你慢慢走。";
      document.body.appendChild(done);
    }
    requestAnimationFrame(() => done.classList.add("show"));
  }

  yesBtn.addEventListener("click", (event) => {
    event.stopPropagation();
    finalMask.classList.remove("show");
    finalMask.setAttribute("aria-hidden", "true");
    window.finalClosedByYes = true;
    burstTinyHearts(12);
    if (document.querySelector(".love-pop")) {
      finishEndingWarmly();
    }
  });

  noBtn.addEventListener("click", (event) => {
    event.stopPropagation();
    if (doomRunning) {
      return;
    }
    doomRunning = true;
    noBtn.disabled = true;
    yesBtn.disabled = true;
    runDoomSequence();
  });

  function burstTinyHearts(count) {
    for (let i = 0; i < count; i += 1) {
      const heart = document.createElement("span");
      heart.textContent = "♥";
      heart.style.cssText = `
        position:fixed;left:50%;top:45%;z-index:30;pointer-events:none;
        color:#ff4f81;font-size:${14 + Math.random() * 14}px;
        animation:float-up ${1.2 + Math.random()}s ease forwards;
      `;
      heart.style.setProperty("--dx", `${(Math.random() - 0.5) * 180}px`);
      document.body.appendChild(heart);
      window.setTimeout(() => heart.remove(), 1600);
    }
  }

  function runDoomSequence() {
    const root = document.documentElement;
    root.classList.add("doom-gray");
    document.body.classList.add("doom-shake");

    window.setTimeout(() => {
      document.body.classList.remove("doom-shake");
      spawnBomb();
    }, 1400);

    window.setTimeout(() => {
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
})();
