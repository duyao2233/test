/**
 * Cross-page background music: save progress in sessionStorage, resume on next page.
 */
(function (global) {
  const STORAGE_KEY = "loveSiteBgMusic_v1";
  const DEFAULT_VOLUME = 0.72;
  const BTN_ON = "🎵 莫文蔚 · 慢慢喜欢你";
  const BTN_OFF = "🔇 点击播放";

  let activeAudio = null;
  let lastSaveAt = 0;

  function readState() {
    try {
      const raw = sessionStorage.getItem(STORAGE_KEY);
      if (!raw) return null;
      const state = JSON.parse(raw);
      return state && typeof state === "object" ? state : null;
    } catch {
      return null;
    }
  }

  function writeState(state) {
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch {
      /* ignore */
    }
  }

  function capture(audio) {
    if (!audio) return null;
    return {
      currentTime: Number(audio.currentTime) || 0,
      playing: !audio.paused && !audio.ended,
      volume: typeof audio.volume === "number" ? audio.volume : DEFAULT_VOLUME,
      muted: Boolean(audio.muted),
      updatedAt: Date.now(),
    };
  }

  function saveNow(audio) {
    const target = audio || activeAudio;
    const state = capture(target);
    if (state) writeState(state);
    return state;
  }

  function updateBtn(btn, playing) {
    if (!btn) return;
    btn.textContent = playing ? BTN_ON : BTN_OFF;
    btn.classList.toggle("muted", !playing);
    btn.setAttribute("aria-pressed", playing ? "true" : "false");
  }

  function waitForMedia(audio) {
    if (audio.readyState >= 2) {
      return Promise.resolve();
    }
    return new Promise((resolve) => {
      const done = () => resolve();
      audio.addEventListener("loadeddata", done, { once: true });
      audio.addEventListener("canplay", done, { once: true });
      window.setTimeout(done, 1200);
    });
  }

  function seekToSaved(audio) {
    const saved = readState();
    if (!saved || !(saved.currentTime > 0)) {
      return Promise.resolve();
    }
    const target = saved.currentTime;

    const applySeek = () => {
      return new Promise((resolve) => {
        try {
          const duration = audio.duration || 0;
          if (duration > 1 && target < duration - 0.35) {
            audio.currentTime = target;
          } else if (target > 0 && duration > 0) {
            audio.currentTime = target % duration;
          } else if (target > 0) {
            audio.currentTime = target;
          }
        } catch {
          resolve();
          return;
        }
        audio.addEventListener("seeked", () => resolve(), { once: true });
        window.setTimeout(resolve, 400);
      });
    };

    if (audio.readyState >= 1) {
      return applySeek();
    }
    return new Promise((resolve) => {
      audio.addEventListener("loadedmetadata", () => {
        applySeek().then(resolve);
      }, { once: true });
    });
  }

  function bindPersistence(audio) {
    if (!audio || audio.__loveMusicPersist) return;
    audio.__loveMusicPersist = true;
    activeAudio = audio;

    const persist = () => saveNow(audio);
    window.addEventListener("pagehide", persist);
    window.addEventListener("beforeunload", persist);

    audio.addEventListener("timeupdate", () => {
      const now = Date.now();
      if (now - lastSaveAt < 900) return;
      lastSaveAt = now;
      if (!audio.paused) saveNow(audio);
    });
  }

  function bindNavSave() {
    if (global.__loveMusicNavBound) return;
    global.__loveMusicNavBound = true;
    document.addEventListener(
      "click",
      (event) => {
        const link = event.target.closest("a[href]");
        if (!link || link.target === "_blank") return;
        const href = link.getAttribute("href");
        if (!href || href.startsWith("#") || href.startsWith("mailto:")) return;
        try {
          const url = new URL(href, global.location.href);
          if (url.origin === global.location.origin && activeAudio) {
            saveNow(activeAudio);
          }
        } catch {
          /* ignore */
        }
      },
      true,
    );
  }

  async function playContinued(audio, options) {
    if (!audio) return false;
    const volume = options?.volume ?? DEFAULT_VOLUME;
    const btn = options?.btn;
    audio.volume = volume;
    bindPersistence(audio);
    bindNavSave();

    const saved = readState();
    const shouldPlay = Boolean(options?.forcePlay || saved?.playing);

    await waitForMedia(audio);
    await seekToSaved(audio);

    if (!shouldPlay) {
      updateBtn(btn, false);
      return false;
    }

    try {
      await audio.play();
      saveNow(audio);
      updateBtn(btn, true);
      return true;
    } catch {
      updateBtn(btn, false);
      return false;
    }
  }

  function init(options) {
    const audio = options?.audio;
    const btn = options?.btn;
    if (!audio) return;

    bindPersistence(audio);
    bindNavSave();

    if (options?.bindToggle !== false && btn && !btn.__loveMusicBound) {
      btn.__loveMusicBound = true;
      btn.addEventListener("click", async () => {
        if (audio.paused) {
          await playContinued(audio, {
            volume: options?.volume ?? DEFAULT_VOLUME,
            btn,
            forcePlay: true,
          });
        } else {
          audio.pause();
          saveNow(audio);
          updateBtn(btn, false);
        }
      });
    }

    playContinued(audio, {
      volume: options?.volume ?? DEFAULT_VOLUME,
      btn,
      autoResume: options?.autoResume,
    });
  }

  function applyResume(audio, options) {
    if (!audio) return false;
    audio.volume = options?.volume ?? DEFAULT_VOLUME;
    const saved = readState();
    if (saved?.muted) audio.muted = true;
    return Boolean(saved?.playing);
  }

  bindNavSave();

  global.LoveSiteMusic = {
    init,
    playContinued,
    saveNow,
    applyResume,
    bindPersistence,
    updateBtn,
    readState,
  };
})(window);
