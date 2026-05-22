(function () {
  const UPLOAD_LIMIT_RE =
    /5\s*MB|5MB|上传太频繁|一分钟|最多\s*5|文件过大|不能超过|too large|文件是空的|不支持该类型/i;

  let maskEl = null;
  let textEl = null;
  let hideTimer = null;

  function ensureDom() {
    if (maskEl) return;
    maskEl = document.createElement("div");
    maskEl.className = "love-toast-mask";
    maskEl.hidden = true;
    maskEl.setAttribute("role", "alertdialog");
    maskEl.setAttribute("aria-modal", "true");
    maskEl.innerHTML = `
      <div class="love-toast-card">
        <p class="love-toast-text" id="loveToastText"></p>
        <button type="button" class="love-toast-btn" id="loveToastBtn">知道啦</button>
      </div>
    `;
    document.body.appendChild(maskEl);
    textEl = maskEl.querySelector("#loveToastText");
    const btn = maskEl.querySelector("#loveToastBtn");
    btn?.addEventListener("click", hide);
    maskEl.addEventListener("click", (event) => {
      if (event.target === maskEl) hide();
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && maskEl && !maskEl.hidden) hide();
    });
  }

  function hide() {
    if (!maskEl) return;
    maskEl.hidden = true;
    if (hideTimer) {
      window.clearTimeout(hideTimer);
      hideTimer = null;
    }
  }

  function show(message, options = {}) {
    ensureDom();
    if (!textEl) return;
    textEl.textContent = String(message || "").trim() || "稍后再试一下吧～";
    maskEl.hidden = false;
    if (hideTimer) window.clearTimeout(hideTimer);
    const autoMs = Number(options.autoHideMs);
    if (autoMs > 0) {
      hideTimer = window.setTimeout(hide, autoMs);
    }
  }

  function isUploadLimitMessage(message) {
    return UPLOAD_LIMIT_RE.test(String(message || ""));
  }

  function friendlyUploadMessage(message) {
    const msg = String(message || "");
    if (/5\s*MB|5MB|不能超过/i.test(msg)) {
      return "这份温柔有点太重啦，单个文件请不要超过 5MB 哦～";
    }
    if (/上传太频繁|一分钟/i.test(msg)) {
      return "慢一点呀，一分钟里附件别装太满，最多 5 个，晚风都忙不过来啦～";
    }
    if (/一次最多|最多选择/i.test(msg)) {
      return "一次先选 5 个就好，剩下的下次再轻轻放进来了～";
    }
    if (/不支持|文件类型/i.test(msg)) {
      return "这种格式匣子还收不下，换一张图片或常见文件试试呀～";
    }
    if (/文件是空的/i.test(msg)) {
      return "好像是空文件呢，换一份再试试吧～";
    }
    return msg || "上传没有成功，稍后再试一次吧～";
  }

  function showUploadLimit(message) {
    show(friendlyUploadMessage(message));
  }

  window.LoveToast = {
    show,
    hide,
    isUploadLimitMessage,
    showUploadLimit,
    friendlyUploadMessage,
  };
})();
