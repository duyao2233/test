(function () {
  const API = "/api/her-vault";
  const UNLOCK_PAGE = "her-vault-unlock.html";

  let session = null;
  let entriesCache = [];
  let loading = false;

  const vaultSky = document.getElementById("vaultSky");
  const vaultIdentity = document.getElementById("vaultIdentity");
  const listEl = document.getElementById("vaultList");
  const countEl = document.getElementById("vaultCount");
  const composeForm = document.getElementById("composeForm");
  const composeText = document.getElementById("composeText");
  const composeFiles = document.getElementById("composeFiles");
  const uploadPreview = document.getElementById("uploadPreview");
  const syncStatus = document.getElementById("syncStatus");
  const lockBtn = document.getElementById("lockBtn");
  const exportBtn = document.getElementById("exportBtn");
  const importBtn = document.getElementById("importBtn");
  const importInput = document.getElementById("importInput");
  const changePasswordForm = document.getElementById("changePasswordForm");
  const pwStatus = document.getElementById("pwStatus");

  const MAX_FILE_BYTES = 5 * 1024 * 1024;
  const MAX_FILES_PER_MIN = 5;
  let pendingFiles = [];

  function goUnlock() {
    if (!window.location.pathname.endsWith(UNLOCK_PAGE)) {
      window.location.replace(UNLOCK_PAGE);
    }
  }

  function vaultEntryAllowed() {
    return new URLSearchParams(window.location.search).get("from") === "unlock";
  }

  async function logoutServer() {
    try {
      await fetch(`${API}/logout`, {
        method: "POST",
        credentials: "same-origin",
        cache: "no-store",
        keepalive: true,
      });
    } catch {
      /* ignore */
    }
  }

  async function ensureServerSession() {
    let resp;
    try {
      resp = await fetch(`${API}/session`, {
        credentials: "same-origin",
        cache: "no-store",
      });
    } catch {
      throw new Error("网络异常，请稍后重试");
    }
    if (!resp.ok) {
      goUnlock();
      return null;
    }
    const data = await resp.json();
    if (!data || !data.ok) {
      goUnlock();
      return null;
    }
    return data;
  }

  function spawnStars() {
    if (!vaultSky) return;
    for (let i = 0; i < 40; i += 1) {
      const star = document.createElement("span");
      star.className = "star";
      star.style.left = `${Math.random() * 100}%`;
      star.style.top = `${Math.random() * 100}%`;
      star.style.animationDelay = `${Math.random() * 2.8}s`;
      vaultSky.appendChild(star);
    }
  }

  function setStatus(text, isError) {
    if (!syncStatus) return;
    syncStatus.textContent = text;
    syncStatus.classList.toggle("error", Boolean(isError));
  }

  function notifyError(err) {
    const msg = (err && err.message) || String(err || "");
    if (window.LoveToast && window.LoveToast.isUploadLimitMessage(msg)) {
      window.LoveToast.showUploadLimit(msg);
      setStatus("");
      return;
    }
    setStatus(msg, true);
  }

  function setPwStatus(text, isError) {
    if (!pwStatus) return;
    pwStatus.textContent = text;
    pwStatus.classList.toggle("error", Boolean(isError));
    pwStatus.classList.toggle("ok", Boolean(text) && !isError);
  }

  async function apiFetch(url, options = {}) {
    const headers = { ...(options.headers || {}) };
    if (options.body && !(options.body instanceof FormData)) {
      headers["Content-Type"] = headers["Content-Type"] || "application/json";
    }
    const resp = await fetch(url, {
      credentials: "same-origin",
      cache: "no-store",
      ...options,
      headers,
    });
    if (resp.status === 401) {
      goUnlock();
      throw new Error("请先输入私人密码");
    }
    let data = null;
    try {
      data = await resp.json();
    } catch {
      data = null;
    }
    if (!resp.ok) {
      const msg = (data && data.error) || `请求失败 (${resp.status})`;
      throw new Error(msg);
    }
    return data;
  }

  async function loadEntries() {
    const data = await apiFetch(API);
    return Array.isArray(data.entries) ? data.entries : [];
  }

  function formatTime(iso) {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return "";
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, "0");
    const day = String(d.getDate()).padStart(2, "0");
    const h = String(d.getHours()).padStart(2, "0");
    const min = String(d.getMinutes()).padStart(2, "0");
    return `${y}.${m}.${day} ${h}:${min}`;
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatSize(bytes) {
    const n = Number(bytes) || 0;
    if (n < 1024) return `${n} B`;
    if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
    return `${(n / (1024 * 1024)).toFixed(1)} MB`;
  }

  function renderAttachments(attachments) {
    if (!attachments || !attachments.length) return "";
    const items = attachments
      .map((att) => {
        const url = escapeHtml(att.url || "");
        const name = escapeHtml(att.name || "文件");
        const mime = String(att.mime || "");
        if (mime.startsWith("image/")) {
          return `<a class="att-img" href="${url}" target="_blank" rel="noopener noreferrer"><img src="${url}" alt="${name}" loading="lazy"></a>`;
        }
        return `<a class="att-file" href="${url}" target="_blank" rel="noopener noreferrer" download>📎 ${name} <span class="att-size">${formatSize(att.size)}</span></a>`;
      })
      .join("");
    return `<div class="note-attachments">${items}</div>`;
  }

  function renderReply(reply) {
    return `
      <div class="reply">
        <div class="note-meta">
          <span class="note-author">小薛</span>
          <time class="note-time">${formatTime(reply.createdAt)}</time>
        </div>
        ${reply.text ? `<p class="note-body">${escapeHtml(reply.text)}</p>` : ""}
        ${renderAttachments(reply.attachments)}
      </div>
    `;
  }

  function renderNote(entry) {
    const replies = Array.isArray(entry.replies) ? entry.replies : [];
    const repliesHtml =
      replies.length > 0
        ? `<div class="replies">${replies
            .sort((a, b) => new Date(a.createdAt) - new Date(b.createdAt))
            .map((r) => renderReply(r))
            .join("")}</div>`
        : "";

    return `
      <article class="note" data-id="${entry.id}">
        <div class="note-meta">
          <span class="note-author">小薛</span>
          <time class="note-time">${formatTime(entry.createdAt)}</time>
        </div>
        ${entry.text ? `<p class="note-body">${escapeHtml(entry.text)}</p>` : ""}
        ${renderAttachments(entry.attachments)}
        <div class="note-actions">
          <button type="button" data-reply-toggle="${entry.id}">追加一句</button>
        </div>
        <div class="reply-compose" id="replyBox-${entry.id}">
          <textarea placeholder="再写一句悄悄话…" maxlength="800" aria-label="追加内容"></textarea>
          <label class="upload-label reply-upload">
            <input type="file" class="reply-files" data-entry="${entry.id}" multiple accept="image/*,.pdf,.txt,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.zip,.mp4,.mp3">
            附上图片或文件
          </label>
          <div class="compose-actions">
            <button type="button" class="btn-primary" data-reply-submit="${entry.id}">保存</button>
            <button type="button" class="btn-ghost" data-reply-cancel="${entry.id}">收起</button>
          </div>
        </div>
        ${repliesHtml}
      </article>
    `;
  }

  function render() {
    const entries = [...entriesCache].sort(
      (a, b) => new Date(b.createdAt) - new Date(a.createdAt),
    );
    const totalReplies = entries.reduce(
      (sum, e) => sum + (e.replies ? e.replies.length : 0),
      0,
    );
    countEl.textContent =
      entries.length === 0
        ? "还没有记录"
        : `共 ${entries.length} 条 · ${totalReplies} 句追加`;

    if (entries.length === 0) {
      listEl.innerHTML =
        `<div class="vault-empty">匣子还是空的。<br>写下第一句心事吧，会悄悄保存在服务器上。</div>`;
      return;
    }
    listEl.innerHTML = entries.map((e) => renderNote(e)).join("");
    bindNoteEvents();
  }

  function validatePendingFiles(files) {
    if (files.length > MAX_FILES_PER_MIN) {
      throw new Error(`一次最多选择 ${MAX_FILES_PER_MIN} 个文件`);
    }
    for (const f of files) {
      if (f.size > MAX_FILE_BYTES) {
        throw new Error(`「${f.name}」超过 5MB，请换小一点的文件`);
      }
    }
  }

  function refreshUploadPreview() {
    if (!uploadPreview) return;
    if (!pendingFiles.length) {
      uploadPreview.hidden = true;
      uploadPreview.innerHTML = "";
      return;
    }
    uploadPreview.hidden = false;
    uploadPreview.innerHTML = pendingFiles
      .map(
        (f, i) =>
          `<li><span>${escapeHtml(f.name)}</span> <em>${formatSize(f.size)}</em> <button type="button" data-rm-file="${i}" aria-label="移除">×</button></li>`,
      )
      .join("");
    uploadPreview.querySelectorAll("[data-rm-file]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.getAttribute("data-rm-file"));
        pendingFiles.splice(idx, 1);
        refreshUploadPreview();
      });
    });
  }

  function bindNoteEvents() {
    listEl.querySelectorAll("[data-reply-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.getAttribute("data-reply-toggle");
        const box = document.getElementById(`replyBox-${id}`);
        if (!box) return;
        const open = box.classList.toggle("open");
        if (open) {
          const ta = box.querySelector("textarea");
          if (ta) ta.focus();
        }
      });
    });

    listEl.querySelectorAll("[data-reply-cancel]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.getAttribute("data-reply-cancel");
        const box = document.getElementById(`replyBox-${id}`);
        if (box) {
          box.classList.remove("open");
          const ta = box.querySelector("textarea");
          if (ta) ta.value = "";
        }
      });
    });

    listEl.querySelectorAll("[data-reply-submit]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const id = btn.getAttribute("data-reply-submit");
        const box = document.getElementById(`replyBox-${id}`);
        if (!box || loading) return;
        const ta = box.querySelector("textarea");
        const text = (ta?.value || "").trim();
        const fileInput = box.querySelector(".reply-files");
        const files = fileInput ? [...(fileInput.files || [])] : [];
        if (!text && !files.length) return;

        try {
          validatePendingFiles(files);
          loading = true;
          setStatus("正在保存…");
          let body;
          if (files.length) {
            const fd = new FormData();
            fd.append("text", text);
            files.forEach((f) => fd.append("files", f, f.name));
            body = fd;
          } else {
            body = JSON.stringify({ text });
          }
          await apiFetch(`${API}/entries/${encodeURIComponent(id)}/replies`, {
            method: "POST",
            body,
          });
          entriesCache = await loadEntries();
          box.classList.remove("open");
          if (ta) ta.value = "";
          if (fileInput) fileInput.value = "";
          render();
          setStatus("已保存");
        } catch (err) {
          notifyError(err);
        } finally {
          loading = false;
        }
      });
    });
  }

  async function refresh() {
    try {
      const srv = await ensureServerSession();
      if (!srv) return;
      session = srv;
      if (vaultIdentity) {
        vaultIdentity.innerHTML = `<span>已打开月光匣子 · <strong>${escapeHtml(srv.displayName || "小薛")}</strong></span>`;
      }
      setStatus("正在同步…");
      entriesCache = await loadEntries();
      render();
      setStatus("已与服务器同步");
    } catch (err) {
      setStatus(err.message || "无法连接", true);
      listEl.innerHTML =
        `<div class="vault-empty">暂时读不到数据。<br>${escapeHtml(err.message || "请稍后刷新")}</div>`;
    }
  }

  composeFiles?.addEventListener("change", () => {
    const picked = [...(composeFiles.files || [])];
    composeFiles.value = "";
    try {
      pendingFiles = picked;
      validatePendingFiles(pendingFiles);
      refreshUploadPreview();
      setStatus("");
    } catch (err) {
      pendingFiles = [];
      refreshUploadPreview();
      notifyError(err);
    }
  });

  composeForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (loading) return;
    const text = (composeText?.value || "").trim();
    if (!text && !pendingFiles.length) {
      setStatus("写点什么，或选一张图片/文件吧", true);
      return;
    }
    try {
      validatePendingFiles(pendingFiles);
      loading = true;
      setStatus("正在保存…");
      let body;
      if (pendingFiles.length) {
        const fd = new FormData();
        fd.append("text", text);
        pendingFiles.forEach((f) => fd.append("files", f, f.name));
        body = fd;
      } else {
        body = JSON.stringify({ text });
      }
      await apiFetch(`${API}/entries`, { method: "POST", body });
      entriesCache = await loadEntries();
      composeText.value = "";
      pendingFiles = [];
      refreshUploadPreview();
      render();
      setStatus("已保存");
    } catch (err) {
      notifyError(err);
    } finally {
      loading = false;
    }
  });

  changePasswordForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const current = document.getElementById("currentPassword")?.value || "";
    const newPw = document.getElementById("newPassword")?.value || "";
    const confirm = document.getElementById("confirmPassword")?.value || "";
    if (newPw !== confirm) {
      setPwStatus("两次新密码不一致", true);
      return;
    }
    setPwStatus("正在更新…");
    try {
      const data = await apiFetch(`${API}/change-password`, {
        method: "POST",
        body: JSON.stringify({
          currentPassword: current,
          newPassword: newPw,
          currentPassphrase: current,
          newPassphrase: newPw,
        }),
      });
      changePasswordForm.reset();
      setPwStatus(data.message || "密码已更新");
      document.getElementById("currentPassword")?.blur();
    } catch (err) {
      setPwStatus(err.message || "更新失败", true);
    }
  });

  lockBtn?.addEventListener("click", async () => {
    await logoutServer();
    goUnlock();
  });

  exportBtn?.addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(entriesCache, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `月光匣子-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  });

  importBtn?.addEventListener("click", () => importInput?.click());

  importInput?.addEventListener("change", () => {
    const file = importInput.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = async () => {
      try {
        const incoming = JSON.parse(String(reader.result));
        if (!Array.isArray(incoming)) throw new Error("invalid");
        loading = true;
        setStatus("正在合并导入…");
        const data = await apiFetch(API, {
          method: "PUT",
          body: JSON.stringify({ entries: incoming }),
        });
        entriesCache = data.entries || [];
        render();
        setStatus(`已合并，共 ${entriesCache.length} 条`);
      } catch (err) {
        setStatus(err.message || "导入失败", true);
      } finally {
        loading = false;
        importInput.value = "";
      }
    };
    reader.readAsText(file, "utf-8");
  });

  function stripEntryQuery() {
    if (window.history?.replaceState) {
      window.history.replaceState(null, "", window.location.pathname);
    }
  }

  let vaultSessionReady = false;

  window.addEventListener("beforeunload", () => {
    if (vaultSessionReady) {
      logoutServer();
    }
  });
  window.addEventListener("pagehide", (event) => {
    if (!vaultSessionReady) {
      return;
    }
    if (event.persisted) {
      return;
    }
    logoutServer();
  });

  spawnStars();

  (async function boot() {
    if (!vaultEntryAllowed()) {
      await logoutServer();
      goUnlock();
      return;
    }
    const srv = await ensureServerSession();
    if (!srv) {
      return;
    }
    vaultSessionReady = true;
    stripEntryQuery();
    session = srv;
    await refresh();
  })();
})();
