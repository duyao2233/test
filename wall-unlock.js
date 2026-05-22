(function () {
  const API_UNLOCK = "/api/wall/unlock";
  const STORAGE_KEY = "wallUnlockSession";

  const passphraseInput = document.getElementById("passphraseInput");
  const unlockForm = document.getElementById("unlockForm");
  const unlockStatus = document.getElementById("unlockStatus");

  function setStatus(text, isError) {
    if (!unlockStatus) return;
    unlockStatus.textContent = text;
    unlockStatus.classList.toggle("error", Boolean(isError));
    unlockStatus.classList.toggle("ok", Boolean(text) && !isError);
  }

  function saveSession(data) {
    sessionStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({
        author: data.author,
        label: data.label,
        displayName: data.displayName || data.label,
        at: Date.now(),
      }),
    );
  }

  function redirectWall() {
    window.location.href = "memory-wall.html";
  }

  if (new URLSearchParams(window.location.search).get("switch") === "1") {
    sessionStorage.removeItem(STORAGE_KEY);
  }

  const existing = sessionStorage.getItem(STORAGE_KEY);
  if (existing && new URLSearchParams(window.location.search).get("switch") !== "1") {
    try {
      if (JSON.parse(existing).author) {
        redirectWall();
        return;
      }
    } catch {
      sessionStorage.removeItem(STORAGE_KEY);
    }
  }

  unlockForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const passphrase = (passphraseInput?.value || "").trim();
    if (!passphrase) {
      setStatus("请输入心动解锁密钥", true);
      return;
    }
    setStatus("正在验证…");
    try {
      const resp = await fetch(API_UNLOCK, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ passphrase }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        setStatus(data.error || "密钥不对，再想想心动的那一秒", true);
        return;
      }
      saveSession(data);
      setStatus(`欢迎回来，${data.label} ♡ 正在打开纪念墙…`);
      window.setTimeout(redirectWall, 520);
    } catch (err) {
      setStatus(err.message || "网络异常", true);
    }
  });
})();
