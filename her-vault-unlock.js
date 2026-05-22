(function () {
  const API_UNLOCK = "/api/her-vault/unlock";
  const API_LOGOUT = "/api/her-vault/logout";

  const passwordInput = document.getElementById("passwordInput");
  const togglePassword = document.getElementById("togglePassword");
  const unlockForm = document.getElementById("unlockForm");
  const unlockStatus = document.getElementById("unlockStatus");

  function setPasswordVisible(visible) {
    if (!passwordInput) return;
    passwordInput.type = visible ? "text" : "password";
    if (togglePassword) {
      togglePassword.setAttribute("aria-pressed", visible ? "true" : "false");
      togglePassword.setAttribute("aria-label", visible ? "隐藏密码" : "显示密码");
      togglePassword.title = visible ? "隐藏密码" : "显示密码";
      togglePassword.textContent = visible ? "隐藏" : "显示";
    }
  }

  togglePassword?.addEventListener("click", () => {
    const visible = passwordInput?.type === "password";
    setPasswordVisible(visible);
    passwordInput?.focus();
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

  function redirectVault() {
    window.location.href = "her-vault.html?from=unlock";
  }

  (async function init() {
    await clearServerSession();
  })();

  function normalizePasswordInput(raw) {
    let text = String(raw || "").trim();
    if (text.normalize) {
      text = text.normalize("NFC");
    }
    return text.replace(/[\u200b\uFEFF\u2060]/g, "");
  }

  unlockForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const password = normalizePasswordInput(passwordInput?.value || "");
    if (!password) {
      setStatus("请输入私人密码", true);
      return;
    }
    setStatus("正在验证…");
    try {
      const resp = await fetch(API_UNLOCK, {
        method: "POST",
        credentials: "same-origin",
        cache: "no-store",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        setStatus(data.error || "密码不对，再想想～", true);
        return;
      }
      if (passwordInput) {
        passwordInput.value = "";
      }
      setStatus("欢迎回来，小薛 ♡ 正在打开…");
      window.setTimeout(redirectVault, 520);
    } catch (err) {
      setStatus(err.message || "网络异常", true);
    }
  });
})();
