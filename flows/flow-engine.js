const FLOW_PROFILE = window.FLOW_PROFILE || {};
    const messages = [
      ["等等，先别关", "这个网页有一点点重要，我想把它送给你。"],
      ["先给你一朵云", "因为每次看到温柔的天气，我都会突然想起你。"],
      ["再给你一颗星星", "它不一定最亮，但我希望它能替我陪你走过很多夜晚。"],
      ["我想了很久", "有些话当面说会紧张，所以先认真写在这里。"],
      ["喜欢这件事", "不是一秒钟的冲动，是很多个瞬间悄悄加起来的答案。"],
      ["比如见到你的时候", "世界会自动变慢一点，连普通的一天都变得值得期待。"],
      ["如果你看到这里", "说明我已经鼓起勇气，把心意递到你面前了。"],
      ["最后一句", "我喜欢你，可以给我一个机会，和你一起把以后慢慢写长吗？"]
    ];

    const journeySteps = [
      ["第一站：把时间放慢", "如果今天是一封信，我想先把风、云、星星和心跳都装进去，再慢慢递给你。"],
      ["第二站：遇见你的瞬间", "有些人出现以后，普通的日子会突然有了光。你对我来说，就是这样的存在。"],
      ["第三站：偷偷存下的小事", "你说过的话、笑起来的样子、偶尔认真又可爱的表情，我其实都悄悄记得。"],
      ["第四站：想和你一起", "想和你看日落，想陪你吃好吃的，想在很多很多平凡的下午，牵着你慢慢走。"],
      ["第五站：我的认真", "我不是只想制造一个好看的网页，我是真的想让你知道：你很重要，我很珍惜。"],
      ["第六站：现在轮到你啦", "前面的浪漫都铺好了，接下来我把最重要的问题，认真交给你。"]
    ];

    const journeyQuotes = [
      "“书里总爱写到喜出望外的傍晚，而我总想把你写进每一个温柔的瞬间。”",
      "“慢慢喜欢你，慢慢靠近你，连普通的日子都开始发着光。”",
      "“想把晚风、晚霞、和每一次想你，都悄悄存进心里。”",
      "“如果喜欢有形状，那一定是你笑起来的样子。”",
      "“我不是想吓到你，只是想让你知道：你值得被认真偏爱。”",
      "“前面的路我都铺好了浪漫，现在只差你的一句愿意。”"
    ];

    const journeyTags = [
      ["晚风也偏爱你", "星星替你眨眼", "心动慢慢靠近"],
      ["云朵想起你", "月色很温柔", "只对你偏心"],
      ["想把日落分你", "想把晚安说给你", "想陪你很久"],
      ["心跳为你加速", "世界自动变慢", "你是小幸运"],
      ["认真且笨拙", "温柔都给你", "未来想有你"],
      ["浪漫已就位", "答案等你", "我在等你点头"]
    ];

    const journeyLyrics = [
      "书里总爱写到喜出望外的傍晚",
      "慢慢喜欢你，慢慢的亲密",
      "慢慢聊自己，慢慢和你走在一起",
      "慢慢喜欢你，慢慢的回忆",
      "慢慢地陪你，慢慢地老去",
      "因为慢慢喜欢你，所以慢慢靠近你"
    ];

    const loveLines = [
      "你一靠近，连风都变甜了。",
      "认真考虑之前，先收下我一点点喜欢。",
      "今天的心跳，是专门为你加速的。",
      "你是我藏不住的温柔。",
      "想把所有好天气都分给你。",
      "遇见你以后，普通日子也会发光。",
      "我喜欢你这件事，越想越确定。",
      "你笑一下，我的世界就亮一下。",
      "如果喜欢有声音，那一定在叫你的名字。",
      "我想陪你把以后慢慢过长。",
      "星星很多，但我只看向你。",
      "我把偏爱都留给你。",
      "每一次靠近你，都是心动在赶路。",
      "你是我想认真珍惜的人。",
      "喜欢你，不止今天，也不止此刻。",
      "想和你一起看很多次日落。",
      "想把晚安说给你听很多年。",
      "我的温柔有了具体的名字。",
      "你出现的时候，时间会自动变慢。",
      "我想成为你开心时第一个想分享的人。",
      "你是心里最柔软的那一处。",
      "我想把未来的浪漫都写给你。",
      "你在的时候，连沉默都很可爱。",
      "喜欢你，是我最勇敢的小秘密。",
      "我想牵着你走过每个晴天和雨天。",
      "你的名字，是我见过最短的情诗。",
      "我喜欢你，认真又笨拙。",
      "想把每一个明天都过成有你的样子。",
      "你是我眼里最温柔的风景。",
      "我想把好运气都攒起来给你。",
      "只要想到你，嘴角就会先替我告白。",
      "你是我想反复确认的心动答案。",
      "想陪你吃饭、散步、看云、看海。",
      "你不用很完美，我就是很喜欢。",
      "我想和你一起收藏平凡的小幸福。",
      "你是我心里偷偷亮起的小灯。",
      "喜欢你，是每天都会更新的心事。",
      "你一出现，浪漫就有了落点。",
      "我想把拥抱留给你，把偏心也留给你。",
      "如果可以，我想一直站在你身边。",
      "你值得被认真喜欢，也值得被温柔对待。",
      "我想把这份喜欢慢慢证明给你看。",
      "你的每一次回应，我都会偷偷开心很久。",
      "你是我想用很久去爱的人。",
      "想和你把小日子过成小诗。",
      "我的答案一直都是你。",
      "遇见你，是今天也是以后最好的事。",
      "我想认真喜欢你，也认真陪着你。",
      "你别急着点，我还想多说一句喜欢你。",
      "最后还是这句：我真的好喜欢你。"
    ];

    const modalMask = document.getElementById("modalMask");
    const modalTitle = document.getElementById("modalTitle");
    const modalText = document.getElementById("modalText");
    const progress = document.getElementById("progress");
    const nextBtn = document.getElementById("nextBtn");
    const journeyBadge = document.getElementById("journeyBadge");
    const journeyTitle = document.getElementById("journeyTitle");
    const journeyText = document.getElementById("journeyText");
    const journeyBtn = document.getElementById("journeyBtn");
    const journeyCount = document.getElementById("journeyCount");
    const journeyQuote = document.getElementById("journeyQuote");
    const journeyTagsEl = document.getElementById("journeyTags");
    const journeyLyric = document.getElementById("journeyLyric");
    const journeyProgress = document.getElementById("journeyProgress");
    const journeyFloaters = document.getElementById("journeyFloaters");
    const journeyMask = document.getElementById("journeyMask");
    const buttonsBox = document.getElementById("buttonsBox");
    const musicStream = document.getElementById("musicStream");
    const musicBtn = document.getElementById("musicBtn");
    const yesBtn = document.getElementById("yesBtn");
    const noBtn = document.getElementById("noBtn");
    const result = document.getElementById("result");
    const bgMusic = document.getElementById("bgMusic");
    const afterYes = document.getElementById("afterYes");
    const letter = document.getElementById("letter");
    const dateCard = document.getElementById("dateCard");
    const finalMask = document.getElementById("finalMask");

    let index = 0;
    let journeyIndex = 0;
    let loveLineIndex = 0;
    let noFloatTimer = null;
    let lastNoEscapeAt = 0;
    let lastCursorHeartAt = 0;
    let musicStarted = false;
    let webAudioFallback = null;
    let questionReady = false;
    let modalClosed = false;
    let journeyPetalTimer = null;
    let finalReady = false;
    let finalShown = false;

    function renderModal() {
      modalTitle.textContent = messages[index][0];
      modalText.textContent = messages[index][1];
      nextBtn.textContent = index === messages.length - 1 ? "去回答" : "继续";
      progress.innerHTML = messages
        .map((_, currentIndex) => `<span class="dot ${currentIndex === index ? "active" : ""}"></span>`)
        .join("");
    }

    function setJourneyActive(active) {
      document.documentElement.classList.toggle("journey-active", active);
    }

    function resetNoButtonForJourney() {
      if (noFloatTimer) {
        clearInterval(noFloatTimer);
        noFloatTimer = null;
      }
      questionReady = false;
      noBtn.classList.remove("runaway", "evading");
      noBtn.textContent = "我再想想";
      noBtn.style.left = "";
      noBtn.style.top = "";
      noBtn.style.zIndex = "";
      if (buttonsBox && noBtn.parentElement !== buttonsBox) {
        buttonsBox.appendChild(noBtn);
      }
    }

    function finishJourney() {
      journeyMask.classList.remove("show");
      setJourneyActive(false);
      questionReady = true;
      modalClosed = true;
      document.documentElement.classList.add("question-phase");
      result.textContent = "我把想说的话都放在这里了，现在认真等你的答案。";
      startNoButtonFloating();
      burstHearts(12);
    }

    function renderJourney() {
      journeyBadge.textContent = (FLOW_PROFILE.whispers && FLOW_PROFILE.whispers[journeyIndex]) || "";
      journeyTitle.textContent = journeySteps[journeyIndex][0];
      journeyText.textContent = journeySteps[journeyIndex][1];
      journeyQuote.textContent = journeyQuotes[journeyIndex];
      journeyLyric.textContent = `「${journeyLyrics[journeyIndex]}」`;
      journeyCount.textContent = `${journeyIndex + 1} / ${journeySteps.length}`;
      journeyBtn.textContent = journeyIndex === journeySteps.length - 1 ? "去回答" : "继续听我说";
      const tags = journeyTags[journeyIndex];
      journeyTagsEl.innerHTML = tags
        .map((tag) => `<span class="journey-tag">${tag}</span>`)
        .join("");
      journeyProgress.innerHTML = journeySteps
        .map((_, stepIndex) => {
          const state =
            stepIndex === journeyIndex
              ? "active"
              : stepIndex < journeyIndex
                ? "done"
                : "";
          return `<span class="journey-heart-step ${state}"></span>`;
        })
        .join("");
      burstHearts(8);
      spawnJourneyPetals(4);
      requestAnimationFrame(() => {
        const btn = document.getElementById("journeyBtn");
        btn?.scrollIntoView({ block: "nearest", behavior: "smooth" });
      });
    }

    function initJourneyDecor() {
      if (!journeyFloaters || journeyFloaters.childElementCount > 0) {
        return;
      }

      const icons = ["♥", "❤", "💕", "✿", "🌸", "✨", "💗", "🌙", "🌹", "💫"];
      for (let i = 0; i < 24; i += 1) {
        const floater = document.createElement("span");
        floater.className = "journey-float";
        floater.textContent = icons[i % icons.length];
        floater.style.left = `${Math.random() * 100}%`;
        floater.style.top = `${Math.random() * 100}%`;
        floater.style.fontSize = `${18 + Math.random() * 16}px`;
        floater.style.animationDelay = `${Math.random() * 4}s`;
        floater.style.animationDuration = `${7 + Math.random() * 5}s`;
        journeyFloaters.appendChild(floater);
      }

      if (!journeyPetalTimer) {
        journeyPetalTimer = setInterval(() => {
          if (journeyMask.classList.contains("show")) {
            spawnJourneyPetals(2);
          }
        }, 1400);
      }
    }

    function spawnJourneyPetals(count) {
      for (let i = 0; i < count; i += 1) {
        const petal = document.createElement("div");
        petal.className = "journey-petal";
        petal.textContent = ["🌸", "💮", "🌹", "♡"][Math.floor(Math.random() * 4)];
        petal.style.left = `${Math.random() * 100}%`;
        petal.style.top = "-6vh";
        petal.style.fontSize = `${16 + Math.random() * 14}px`;
        petal.style.animationDuration = `${5 + Math.random() * 4}s`;
        journeyMask.appendChild(petal);
        petal.addEventListener("animationend", () => petal.remove());
      }
    }

    nextBtn.addEventListener("click", () => {
      startBackgroundMusic();
      index += 1;
      if (index >= messages.length) {
        modalMask.style.display = "none";
        modalClosed = true;
        resetNoButtonForJourney();
        journeyIndex = 0;
        journeyMask.classList.add("show");
        setJourneyActive(true);
        initJourneyDecor();
        renderJourney();
        startBackgroundMusic();
        return;
      }
      renderModal();
    });

    let lastJourneyTap = 0;

    function onJourneyBtnClick(event) {
      const now = Date.now();
      if (now - lastJourneyTap < 280) {
        return;
      }
      lastJourneyTap = now;

      if (event) {
        event.preventDefault();
        event.stopPropagation();
      }

      journeyIndex += 1;
      if (journeyIndex >= journeySteps.length) {
        finishJourney();
        return;
      }
      renderJourney();
    }

    window.__journeyStep = onJourneyBtnClick;
    journeyBtn.addEventListener("click", onJourneyBtnClick);
    journeyBtn.addEventListener("touchend", (event) => {
      event.preventDefault();
      onJourneyBtnClick(event);
    }, { passive: false });

    musicBtn.addEventListener("click", () => {
      const usingStream = musicStream && !musicStream.hidden;
      if (usingStream || (bgMusic && !bgMusic.paused)) {
        if (bgMusic) {
          bgMusic.pause();
        }
        hideMusicStream();
        stopWebAudioFallback();
        musicBtn.textContent = "🔇 点击播放";
        musicBtn.classList.add("muted");
        musicBtn.setAttribute("aria-pressed", "false");
        return;
      }

      startBackgroundMusic();
      musicBtn.textContent = "🎵 莫文蔚 · 慢慢喜欢你";
      musicBtn.classList.remove("muted");
      musicBtn.setAttribute("aria-pressed", "true");
    });

    noBtn.addEventListener("pointerenter", (event) => evadeNoButton(event));
    noBtn.addEventListener("pointerdown", blockNoButton);
    noBtn.addEventListener("click", blockNoButton);
    noBtn.addEventListener("focus", (event) => evadeNoButton(event));
    document.addEventListener("pointermove", chaseNoButton);
    document.addEventListener("touchmove", chaseNoButton, { passive: true });
    document.addEventListener("pointermove", createCursorHeartTrail);
    document.addEventListener("pointerdown", unlockBackgroundMusic, { once: true });
    document.addEventListener("keydown", unlockBackgroundMusic, { once: true });

    function pickEndingPage() {
      const n = 1 + Math.floor(Math.random() * 10);
      return `../endings/ending-${String(n).padStart(2, "0")}.html`;
    }

    yesBtn.addEventListener("click", () => {
      startBackgroundMusic();
      burstHearts(40);
      window.location.href = pickEndingPage();
    });

    document.addEventListener("click", (event) => {
      if (!finalReady || finalShown || window.finalClosedByYes || finalMask.contains(event.target)) {
        return;
      }
      finalShown = true;
      finalMask.classList.add("show");
      finalMask.setAttribute("aria-hidden", "false");
      burstHearts(60);
    });

    function showMusicStream() {
      if (!musicStream) {
        return;
      }
      musicStream.hidden = false;
      musicBtn.textContent = "🎵 网易云播放中";
    }

    function hideMusicStream() {
      if (!musicStream) {
        return;
      }
      musicStream.hidden = true;
    }

    function startBackgroundMusic() {
      if (!bgMusic) {
        showMusicStream();
        return;
      }

      bgMusic.volume = 0.72;
      const playPromise = bgMusic.play();
      if (!playPromise || typeof playPromise.then !== "function") {
        musicStarted = true;
        hideMusicStream();
        return;
      }

      playPromise
        .then(() => {
          musicStarted = true;
          hideMusicStream();
          stopWebAudioFallback();
        })
        .catch(() => {
          musicStarted = false;
          showMusicStream();
          startWebAudioFallback();
        });
    }

    function unlockBackgroundMusic() {
      startBackgroundMusic();
    }

    function stopWebAudioFallback() {
      if (webAudioFallback) {
        clearInterval(webAudioFallback.timer);
        webAudioFallback.context.close();
        webAudioFallback = null;
      }
    }

    function startWebAudioFallback() {
      if (webAudioFallback) {
        return;
      }

      const AudioContext = window.AudioContext || window.webkitAudioContext;
      if (!AudioContext) {
        return;
      }

      const context = new AudioContext();
      const master = context.createGain();
      master.gain.value = 0.04;
      master.connect(context.destination);

      const melody = [523.25, 587.33, 659.25, 587.33, 523.25, 493.88, 523.25, 659.25, 698.46, 659.25, 587.33, 523.25];
      const playPhrase = () => {
        melody.forEach((frequency, index) => {
          playSoftNote(context, master, frequency, context.currentTime + index * 0.55, 0.95);
        });
      };

      playPhrase();
      const timer = setInterval(playPhrase, melody.length * 550 + 400);
      webAudioFallback = { context, timer };
      musicBtn.textContent = "🎵 莫文蔚 · 慢慢喜欢你";
    }

    function createCursorHeartTrail(event) {
      const now = Date.now();
      if (now - lastCursorHeartAt < 42) {
        return;
      }
      lastCursorHeartAt = now;

      const heart = document.createElement("div");
      heart.className = "cursor-heart";
      heart.textContent = ["♥", "❤", "💕", "💗", "💖"][Math.floor(Math.random() * 5)];
      heart.style.left = `${event.clientX}px`;
      heart.style.top = `${event.clientY}px`;
      heart.style.fontSize = `${14 + Math.random() * 18}px`;
      heart.style.setProperty("--trail-x", `${Math.random() * 54 - 27}px`);
      heart.style.setProperty("--trail-y", `${-34 - Math.random() * 42}px`);
      document.body.appendChild(heart);
      heart.addEventListener("animationend", () => heart.remove());
    }

    function canInteractWithNo() {
      return (
        questionReady &&
        modalClosed &&
        !journeyMask.classList.contains("show")
      );
    }

    function blockNoButton(event) {
      if (!canInteractWithNo()) {
        return;
      }
      event.preventDefault();
      event.stopPropagation();
      evadeNoButton(event);
    }

    function chaseNoButton(event) {
      if (!canInteractWithNo()) {
        return;
      }

      const rect = noBtn.getBoundingClientRect();
      if (!rect.width || !rect.height) {
        return;
      }
      const centerX = rect.left + rect.width / 2;
      const centerY = rect.top + rect.height / 2;
      const distance = Math.hypot(event.clientX - centerX, event.clientY - centerY);
      if (distance < 280) {
        evadeNoButton(event);
      }
    }

    function evadeNoButton(event) {
      if (!canInteractWithNo()) {
        return;
      }

      const now = Date.now();
      if (now - lastNoEscapeAt < 50) {
        return;
      }
      lastNoEscapeAt = now;
      noBtn.textContent = "再认真想想";
      result.textContent = loveLines[loveLineIndex % loveLines.length];
      result.classList.add("romantic");
      loveLineIndex = (loveLineIndex + 1) % loveLines.length;
      noBtn.classList.add("evading");
      moveNoButton(event);
      spawnButtonSparkles(3);
    }

    function startNoButtonFloating() {
      if (noFloatTimer) {
        return;
      }

      if (noBtn.parentElement !== document.body) {
        document.body.appendChild(noBtn);
      }
      noBtn.classList.add("runaway");
      noBtn.style.zIndex = "35";
      noBtn.style.pointerEvents = "auto";
      moveNoButton();
      noFloatTimer = setInterval(() => {
        if (canInteractWithNo()) {
          moveNoButton();
        }
      }, 640);
    }

    function moveNoButton(event) {
      const margin = 14;
      const btnW = noBtn.offsetWidth;
      const btnH = noBtn.offsetHeight;
      const maxX = Math.max(window.innerWidth - btnW - margin * 2, 0);
      const maxY = Math.max(window.innerHeight - btnH - margin * 2, 0);
      let nextX = margin + Math.random() * maxX;
      let nextY = margin + Math.random() * maxY;

      if (event) {
        const pointerX = event.clientX;
        const pointerY = event.clientY;
        const awayX = pointerX < window.innerWidth / 2 ? maxX + margin : margin;
        const awayY = pointerY < window.innerHeight / 2 ? maxY + margin : margin;
        nextX = awayX * 0.65 + nextX * 0.35;
        nextY = awayY * 0.65 + nextY * 0.35;
      }

      noBtn.style.left = `${nextX}px`;
      noBtn.style.top = `${nextY}px`;
    }

    function spawnButtonSparkles(count) {
      for (let i = 0; i < count; i += 1) {
        const spark = document.createElement("span");
        spark.className = "cursor-heart";
        spark.textContent = "💕";
        const rect = buttonsBox.getBoundingClientRect();
        spark.style.left = `${rect.left + Math.random() * rect.width}px`;
        spark.style.top = `${rect.top + Math.random() * rect.height}px`;
        document.body.appendChild(spark);
        spark.addEventListener("animationend", () => spark.remove());
      }
    }

    function burstHearts(count) {
      for (let i = 0; i < count; i += 1) {
        setTimeout(createHeart, i * 22);
      }
    }

    function createHeart() {
      const heart = document.createElement("div");
      heart.className = "heart";
      heart.textContent = ["♥", "❤", "💕", "💗"][Math.floor(Math.random() * 4)];
      heart.style.left = `${Math.random() * 100}vw`;
      heart.style.bottom = "-40px";
      heart.style.fontSize = `${18 + Math.random() * 28}px`;
      heart.style.animationDuration = `${3.5 + Math.random() * 2.5}s`;
      document.body.appendChild(heart);
      heart.addEventListener("animationend", () => heart.remove());
    }

    function typeLetter() {
      const text = "谢谢你愿意走近我。以后我想把很多很多小事都和你分享：清晨的风、傍晚的云、路边突然开得很好看的花，还有每一次见到你时，心里偷偷亮起来的那一秒。";
      let cursor = 0;
      letter.textContent = "";
      const timer = setInterval(() => {
        letter.textContent += text[cursor];
        cursor += 1;
        if (cursor >= text.length) {
          clearInterval(timer);
        }
      }, 55);
    }

    function startSoftMusic() {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      if (!AudioContext) {
        return;
      }

      const context = new AudioContext();
      const master = context.createGain();
      master.gain.value = 0.035;
      master.connect(context.destination);

      const notes = [523.25, 659.25, 783.99, 987.77, 880, 783.99, 659.25, 587.33];
      notes.forEach((frequency, index) => {
        playSoftNote(context, master, frequency, context.currentTime + index * 0.42, 1.1);
      });

      setInterval(() => {
        notes.forEach((frequency, index) => {
          playSoftNote(context, master, frequency, context.currentTime + index * 0.42, 1.1);
        });
      }, notes.length * 420);
    }

    function playSoftNote(context, destination, frequency, start, duration) {
      const oscillator = context.createOscillator();
      const gain = context.createGain();

      oscillator.type = "sine";
      oscillator.frequency.value = frequency;
      gain.gain.setValueAtTime(0, start);
      gain.gain.linearRampToValueAtTime(0.8, start + 0.08);
      gain.gain.exponentialRampToValueAtTime(0.001, start + duration);

      oscillator.connect(gain);
      gain.connect(destination);
      oscillator.start(start);
      oscillator.stop(start + duration + 0.05);
    }

    function gatherLovePopups() {
      const words = [
        "喜欢你", "想见你", "陪着你", "偏爱你", "保护你", "听你说",
        "抱抱你", "想着你", "等你来", "只给你", "小幸运", "慢慢爱",
        "每一天", "不缺席", "很认真", "向你靠近", "满心欢喜", "都是你",
        "今天很好", "以后也是", "温柔给你", "星星给你", "花也给你", "心给你"
      ];
      const total = 56;

      for (let i = 0; i < total; i += 1) {
        const point = heartPoint(i, total);
        const pop = document.createElement("div");
        pop.className = "love-pop";
        pop.textContent = words[i % words.length];
        pop.style.setProperty("--start-x", `${Math.random() * 120 - 60}vw`);
        pop.style.setProperty("--start-y", `${Math.random() * 110 - 55}vh`);
        pop.style.setProperty("--mid-x", `${Math.random() * 80 - 40}vw`);
        pop.style.setProperty("--mid-y", `${Math.random() * 70 - 35}vh`);
        pop.style.setProperty("--heart-x", `${point.x}px`);
        pop.style.setProperty("--heart-y", `${point.y}px`);
        pop.style.setProperty("--delay", `${i * 0.055}s`);
        document.body.appendChild(pop);
      }

      setTimeout(() => {
        finalReady = true;
        result.textContent = "心意已经汇聚好了，点一下任意地方，还有最后一句话。";
      }, 7800);
    }

    function heartPoint(index, total) {
      const t = (Math.PI * 2 * index) / total;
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

    function initStars() {
      const sky = document.querySelector(".sky");
      if (!sky) return;
      for (let i = 0; i < 34; i += 1) {
        const star = document.createElement("span");
        star.className = "star";
        star.style.left = `${Math.random() * 100}%`;
        star.style.top = `${Math.random() * 72}%`;
        star.style.animationDelay = `${Math.random() * 3}s`;
        star.style.transform = `scale(${0.7 + Math.random() * 1.2})`;
        sky.appendChild(star);
      }
    }

    function startPetalRain() {
      for (let i = 0; i < 48; i += 1) {
        setTimeout(createPetal, i * 120);
      }
    }

    function createPetal() {
      const petal = document.createElement("div");
      petal.className = "petal";
      petal.textContent = ["🌸", "♡", "❀", "💮"][Math.floor(Math.random() * 4)];
      petal.style.left = `${Math.random() * 100}vw`;
      petal.style.top = "-40px";
      petal.style.fontSize = `${16 + Math.random() * 18}px`;
      petal.style.setProperty("--drift", `${Math.random() * 160 - 80}px`);
      petal.style.animationDuration = `${6 + Math.random() * 5}s`;
      document.body.appendChild(petal);
      petal.addEventListener("animationend", () => petal.remove());
    }

    initStars();
    renderModal();
    journeyProgress.innerHTML = journeySteps
      .map((_, stepIndex) => `<span class="journey-heart-step ${stepIndex === 0 ? "active" : ""}"></span>`)
      .join("");
    setInterval(createHeart, 900);

function initFlowDeco() {
  const v = document.getElementById("flowVerse");
  if (v && FLOW_PROFILE.title) {
    v.textContent = "「" + FLOW_PROFILE.title + "」";
  }
  if (FLOW_PROFILE.deco === "starry") {
    const field = document.getElementById("starField");
    if (field) {
      for (let i = 0; i < 80; i += 1) {
        const s = document.createElement("span");
        s.className = "star";
        s.style.left = Math.random() * 100 + "%";
        s.style.top = Math.random() * 100 + "%";
        s.style.animationDelay = Math.random() * 3 + "s";
        field.appendChild(s);
      }
    }
  }
  if (FLOW_PROFILE.deco === "danmaku") {
    const field = document.getElementById("danmakuField");
    const words = ["喜欢你","想见你","慢慢来","偏爱你","今晚月色好","心给你"];
    if (field) {
      for (let i = 0; i < 18; i += 1) {
        const d = document.createElement("span");
        d.className = "danmaku-line";
        d.textContent = words[i % words.length];
        d.style.top = 8 + Math.random() * 84 + "%";
        d.style.animationDuration = 8 + Math.random() * 10 + "s";
        d.style.animationDelay = Math.random() * 6 + "s";
        field.appendChild(d);
      }
    }
  }
  const sky = document.querySelector(".sky");
  if (sky && FLOW_PROFILE.deco === "moon") {
    for (let i = 0; i < 34; i += 1) {
      const star = document.createElement("span");
      star.className = "star";
      star.style.left = Math.random() * 100 + "%";
      star.style.top = Math.random() * 72 + "%";
      sky.appendChild(star);
    }
  }
}

initFlowDeco();
