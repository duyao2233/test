(function () {
  const API_UNLOCK = "/api/wall/unlock";
  const API_LOGOUT = "/api/wall/logout";

  const passphraseInput = document.getElementById("passphraseInput");
  const togglePassphrase = document.getElementById("togglePassphrase");
  const unlockForm = document.getElementById("unlockForm");
  const unlockStatus = document.getElementById("unlockStatus");

  function setPassphraseVisible(visible) {
    if (!passphraseInput) return;
    passphraseInput.classList.toggle("passphrase-masked", !visible);
    if (togglePassphrase) {
      togglePassphrase.setAttribute("aria-pressed", visible ? "true" : "false");
      togglePassphrase.setAttribute("aria-label", visible ? "隐藏密钥" : "显示密钥明文");
      togglePassphrase.title = visible ? "隐藏密钥" : "显示密钥";
      togglePassphrase.textContent = visible ? "隐藏" : "显示";
    }
  }

  togglePassphrase?.addEventListener("click", () => {
    const visible = passphraseInput?.classList.contains("passphrase-masked");
    setPassphraseVisible(Boolean(visible));
    passphraseInput?.focus();
  });

  function setStatus(text, isError) {
    if (!unlockStatus) return;
    unlockStatus.textContent = text;
    unlockStatus.classList.toggle("error", Boolean(isError));
    unlockStatus.classList.toggle("ok", Boolean(text) && !isError);
  }

  async function clearServerSession() {
    try {
      await fetch(API_LOGOUT, {
        method: "POST",
        credentials: "same-origin",
        cache: "no-store",
      });
    } catch {
      /* ignore */
    }
  }

  function redirectWall() {
    window.location.href = "memory-wall.html?from=unlock";
  }

  (async function init() {
    if (new URLSearchParams(window.location.search).get("switch") === "1") {
      await clearServerSession();
      setStatus("请用另一把密钥重新解锁");
      return;
    }
    await clearServerSession();
  })();

  function normalizePassphraseInput(raw) {
    let text = String(raw || "").trim();
    if (text.normalize) {
      text = text.normalize("NFC");
    }
    return text.replace(/[\u200b\uFEFF\u2060]/g, "");
  }

  unlockForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const passphrase = normalizePassphraseInput(passphraseInput?.value || "");
    if (!passphrase) {
      setStatus("请输入心动解锁密钥", true);
      return;
    }
    setStatus("正在验证…");
    try {
      const resp = await fetch(API_UNLOCK, {
        method: "POST",
        credentials: "same-origin",
        cache: "no-store",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ passphrase }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        setStatus(data.error || "密钥不对，再想想心动的那一秒", true);
        return;
      }
      if (passphraseInput) {
        passphraseInput.value = "";
      }
      setStatus(`欢迎回来，${data.label} ♡ 正在打开纪念墙…`);
      window.setTimeout(redirectWall, 520);
    } catch (err) {
      setStatus(err.message || "网络异常", true);
    }
  });
})();
