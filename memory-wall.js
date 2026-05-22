(function () {
  const API = "/api/wall";
  const AUTHORS = {
    me: { id: "me", label: "小杜" },
    her: { id: "her", label: "小薛" },
  };

  let session = null;
  let currentAuthor = "me";

  function goUnlock() {
    const dest = "wall-unlock.html";
    if (!window.location.pathname.endsWith(dest)) {
      window.location.replace(dest);
    }
  }

  function wallEntryAllowed() {
    return new URLSearchParams(window.location.search).get("from") === "unlock";
  }

  async function logoutServer() {
    try {
      await fetch("/api/wall/logout", {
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
      resp = await fetch("/api/wall/session", {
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
    if (!data || !data.author) {
      goUnlock();
      return null;
    }
    return data;
  }

  const sky = document.getElementById("sky");
  const wallIdentity = document.getElementById("wallIdentity");
  const listEl = document.getElementById("wallList");
  const countEl = document.getElementById("wallCount");
  const composeForm = document.getElementById("composeForm");
  const composeText = document.getElementById("composeText");
  const composeFiles = document.getElementById("composeFiles");
  const uploadPreview = document.getElementById("uploadPreview");
  const MAX_FILE_BYTES = 5 * 1024 * 1024;
  const MAX_FILES_PER_MIN = 5;
  let pendingFiles = [];
  const filterBtns = document.querySelectorAll(".filter-btn");
  const exportBtn = document.getElementById("exportBtn");
  const importBtn = document.getElementById("importBtn");
  const importInput = document.getElementById("importInput");
  const syncStatus = document.getElementById("syncStatus");
  const changePasswordForm = document.getElementById("changePasswordForm");
  const wallPwStatus = document.getElementById("wallPwStatus");

  let filter = "all";
  let entriesCache = [];
  let loading = false;

  function spawnStars() {
    if (!sky) return;
    for (let i = 0; i < 48; i += 1) {
      const star = document.createElement("span");
      star.className = "star";
      star.style.left = `${Math.random() * 100}%`;
      star.style.top = `${Math.random() * 100}%`;
      star.style.animationDelay = `${Math.random() * 2.8}s`;
      sky.appendChild(star);
    }
  }

  function setStatus(text, isError) {
    if (!syncStatus) return;
    syncStatus.textContent = text;
    syncStatus.classList.toggle("error", Boolean(isError));
  }

  function setPwStatus(text, isError) {
    if (!wallPwStatus) return;
    wallPwStatus.textContent = text;
    wallPwStatus.classList.toggle("error", Boolean(isError));
    wallPwStatus.classList.toggle("ok", Boolean(text) && !isError);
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
      throw new Error("请先解锁纪念墙");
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

  function authorMeta(authorId) {
    return AUTHORS[authorId] || { id: authorId, label: "我们" };
  }

  function filteredEntries(entries) {
    if (filter === "all") return entries;
    return entries.filter((e) => e.author === filter);
  }

  function render() {
    const entries = [...entriesCache].sort(
      (a, b) => new Date(b.createdAt) - new Date(a.createdAt),
    );
    const visible = filteredEntries(entries);
    const totalReplies = entries.reduce(
      (sum, e) => sum + (e.replies ? e.replies.length : 0),
      0,
    );

    countEl.textContent =
      visible.length === 0 && entries.length > 0
        ? "这一筛选下还没有纸条"
        : `共 ${entries.length} 张纸条 · ${totalReplies} 句回信`;

    if (visible.length === 0) {
      listEl.innerHTML =
        entries.length === 0
          ? `<div class="wall-empty">还没有纸条。<br>写第一句想念吧，会保存在服务器上。</div>`
          : `<div class="wall-empty">换个筛选看看，或写一张新纸条吧。</div>`;
      return;
    }

    listEl.innerHTML = visible.map((entry) => renderNote(entry)).join("");
    bindNoteEvents();
  }

  function renderNote(entry) {
    const author = authorMeta(entry.author);
    const fromClass = entry.author === "her" ? "from-her" : "from-me";
    const replies = Array.isArray(entry.replies) ? entry.replies : [];
    const repliesHtml =
      replies.length > 0
        ? `<div class="replies">${replies
            .sort((a, b) => new Date(a.createdAt) - new Date(b.createdAt))
            .map((r) => renderReply(r))
            .join("")}</div>`
        : "";

    return `
      <article class="note ${fromClass}" data-id="${entry.id}">
        <div class="note-meta">
          <span class="note-author">${escapeHtml(author.label)}</span>
          <time class="note-time">${formatTime(entry.createdAt)}</time>
        </div>
        ${entry.text ? `<p class="note-body">${escapeHtml(entry.text)}</p>` : ""}
        ${renderAttachments(entry.attachments)}
        <div class="note-actions">
          <button type="button" data-reply-toggle="${entry.id}">回信</button>
        </div>
        <div class="reply-compose" id="replyBox-${entry.id}">
          <textarea placeholder="以「${escapeHtml(session.label || "")}」的身份，轻轻回一句…" maxlength="800" aria-label="回信内容"></textarea>
          <label class="upload-label reply-upload">
            <input type="file" class="reply-files" data-entry="${entry.id}" multiple accept="image/*,.pdf,.txt,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.zip,.mp4,.mp3">
            附上图片或文件
          </label>
          <div class="compose-actions">
            <button type="button" class="btn-primary" data-reply-submit="${entry.id}">放进回信</button>
            <button type="button" class="btn-ghost" data-reply-cancel="${entry.id}">收起</button>
          </div>
        </div>
        ${repliesHtml}
      </article>
    `;
  }

  function renderReply(reply) {
    const author = authorMeta(reply.author);
    const fromClass = reply.author === "her" ? "from-her" : "from-me";
    return `
      <div class="reply ${fromClass}">
        <div class="note-meta">
          <span class="note-author">${escapeHtml(author.label)}</span>
          <time class="note-time">${formatTime(reply.createdAt)}</time>
        </div>
        ${reply.text ? `<p class="note-body">${escapeHtml(reply.text)}</p>` : ""}
        ${renderAttachments(reply.attachments)}
      </div>
    `;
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

  if (composeFiles) {
    composeFiles.addEventListener("change", () => {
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
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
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
          setStatus("正在保存回信…");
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
          render();
          setStatus("已保存到服务器");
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
      currentAuthor = srv.author === "her" ? "her" : "me";
      if (wallIdentity) {
        wallIdentity.innerHTML = `
      <span class="wall-identity-badge">当前身份：<strong>${escapeHtml(srv.label || AUTHORS[currentAuthor].label)}</strong></span>
      <a href="wall-unlock.html?switch=1" class="wall-identity-switch">换一把密钥</a>
    `;
      }
      setStatus("正在同步…");
      entriesCache = await loadEntries();
      render();
      setStatus("已与服务器同步");
    } catch (err) {
      setStatus(err.message || "无法连接服务器", true);
      listEl.innerHTML =
        `<div class="wall-empty">暂时读不到纪念墙数据。<br>${escapeHtml(err.message || "请稍后刷新")}</div>`;
    }
  }

  changePasswordForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const current = document.getElementById("wallCurrentPassphrase")?.value || "";
    const newPw = document.getElementById("wallNewPassphrase")?.value || "";
    const confirm = document.getElementById("wallConfirmPassphrase")?.value || "";
    if (newPw !== confirm) {
      setPwStatus("两次新密钥不一致", true);
      return;
    }
    setPwStatus("正在更新…");
    try {
      const data = await apiFetch(`${API}/change-password`, {
        method: "POST",
        body: JSON.stringify({
          currentPassphrase: current,
          newPassphrase: newPw,
        }),
      });
      changePasswordForm.reset();
      setPwStatus(data.message || "密钥已更新");
    } catch (err) {
      setPwStatus(err.message || "更新失败", true);
    }
  });

  composeForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (loading) return;
    const text = composeText.value.trim();
    if (!text && !pendingFiles.length) {
      setStatus("写点什么，或选一张图片/文件吧", true);
      return;
    }

    try {
      validatePendingFiles(pendingFiles);
      loading = true;
      setStatus("正在放进纸条盒…");
      let body;
      if (pendingFiles.length) {
        const fd = new FormData();
        fd.append("text", text);
        pendingFiles.forEach((f) => fd.append("files", f, f.name));
        body = fd;
      } else {
        body = JSON.stringify({ text });
      }
      await apiFetch(`${API}/entries`, {
        method: "POST",
        body,
      });
      entriesCache = await loadEntries();
      composeText.value = "";
      pendingFiles = [];
      refreshUploadPreview();
      render();
      setStatus("已保存到服务器");
    } catch (err) {
      notifyError(err);
    } finally {
      loading = false;
    }
  });

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      filterBtns.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      filter = btn.dataset.filter || "all";
      render();
    });
  });

  exportBtn.addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(entriesCache, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `思念纪念墙-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  });

  importBtn.addEventListener("click", () => importInput.click());

  importInput.addEventListener("change", () => {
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
        setStatus(`已合并，共 ${entriesCache.length} 张纸条`);
        alert(`导入完成，纪念墙共 ${entriesCache.length} 张纸条。`);
      } catch (err) {
        setStatus(err.message || "导入失败", true);
        alert("导入失败，请确认是纪念墙导出的 JSON 文件。");
      } finally {
        loading = false;
        importInput.value = "";
      }
    };
    reader.readAsText(file, "utf-8");
  });

  function stripEntryQuery() {
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, "", window.location.pathname);
    }
  }

  window.addEventListener("beforeunload", () => {
    logoutServer();
  });
  window.addEventListener("pagehide", () => {
    logoutServer();
  });

  spawnStars();

  (async function boot() {
    if (!wallEntryAllowed()) {
      await logoutServer();
      goUnlock();
      return;
    }
    stripEntryQuery();
    await refresh();
  })();
})();
