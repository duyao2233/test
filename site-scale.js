(function () {
  const COMPACT_H = 760;
  const COMPACT_W = 500;

  function apply() {
    const root = document.documentElement;
    const body = document.body;
    if (!body) {
      return;
    }
    const compact =
      window.innerHeight < COMPACT_H || window.innerWidth < COMPACT_W;
    root.classList.toggle("site-compact", compact);
    body.classList.toggle("site-compact", compact);
  }

  window.addEventListener("resize", apply);
  window.addEventListener("orientationchange", apply);
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", apply);
  } else {
    apply();
  }
  window.setTimeout(apply, 400);

  document.addEventListener("click", (event) => {
    const t = event.target;
    if (
      t instanceof Element &&
      t.closest("#journeyBtn, #nextBtn, #journeyMask, #modalMask, #yesBtn, #noBtn")
    ) {
      window.setTimeout(apply, 80);
    }
  });
})();
