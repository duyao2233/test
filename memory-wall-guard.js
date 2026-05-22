(function () {
  const KEY = "wallUnlockSession";
  try {
    const raw = sessionStorage.getItem(KEY);
    if (!raw) {
      window.location.replace("wall-unlock.html");
      return;
    }
    const data = JSON.parse(raw);
    if (!data || !data.author) {
      sessionStorage.removeItem(KEY);
      window.location.replace("wall-unlock.html");
    }
  } catch {
    sessionStorage.removeItem(KEY);
    window.location.replace("wall-unlock.html");
  }
})();
