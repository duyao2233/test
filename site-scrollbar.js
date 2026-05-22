(function () {
  const HOST_SELECTOR =
    ".journey-mask, .final-mask, .modal-mask, html.site-compact, html.site-compact body";
  const HIDE_DELAY_MS = 900;
  const WHEEL_HIDE_DELAY_MS = 1400;
  const SCROLL_SLOP = 2;

  const hideTimers = new WeakMap();
  const resizeObservers = new WeakMap();

  function clearHideTimer(el) {
    const t = hideTimers.get(el);
    if (t) {
      window.clearTimeout(t);
      hideTimers.delete(el);
    }
  }

  function isVisible(el) {
    if (!el.isConnected) return false;
    const style = getComputedStyle(el);
    return style.display !== "none" && style.visibility !== "hidden";
  }

  function isScrollable(el) {
    if (!isVisible(el)) return false;
    return el.scrollHeight > el.clientHeight + SCROLL_SLOP;
  }

  function updateOverflowState(el) {
    if (!el.classList.contains("scrollbar-auto-hide")) return;
    const canScroll = isScrollable(el);
    el.classList.toggle("scrollbar-no-overflow", !canScroll);
    if (!canScroll) {
      el.classList.remove("scrollbar-show");
      clearHideTimer(el);
    }
  }

  function scheduleHide(el) {
    clearHideTimer(el);
    hideTimers.set(
      el,
      window.setTimeout(() => {
        if (!el.classList.contains("scrollbar-show")) return;
        if (el.matches && el.matches(":hover")) return;
        el.classList.remove("scrollbar-show");
      }, HIDE_DELAY_MS),
    );
  }

  function showScrollbar(el) {
    if (!isScrollable(el)) return;
    el.classList.add("scrollbar-show");
    clearHideTimer(el);
  }

  function showThenAutoHide(el, delay) {
    if (!isScrollable(el)) return;
    showScrollbar(el);
    hideTimers.set(
      el,
      window.setTimeout(() => {
        if (el.matches && el.matches(":hover")) return;
        el.classList.remove("scrollbar-show");
      }, delay),
    );
  }

  function watchSize(el) {
    if (resizeObservers.has(el)) return;
    if (typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(() => updateOverflowState(el));
    ro.observe(el);
    resizeObservers.set(el, ro);
  }

  function bindHost(el) {
    if (!el || el.dataset.scrollbarBound === "1") return;
    el.dataset.scrollbarBound = "1";
    el.classList.add("scrollbar-auto-hide");
    updateOverflowState(el);
    watchSize(el);

    el.addEventListener(
      "mouseenter",
      () => {
        showScrollbar(el);
      },
      { passive: true },
    );

    el.addEventListener(
      "mouseleave",
      () => {
        scheduleHide(el);
      },
      { passive: true },
    );

    el.addEventListener(
      "wheel",
      (event) => {
        if (event.deltaY > 0) {
          showThenAutoHide(el, WHEEL_HIDE_DELAY_MS);
        }
      },
      { passive: true },
    );
  }

  function collectHosts() {
    const seen = new Set();
    const out = [];
    document.querySelectorAll(HOST_SELECTOR).forEach((el) => {
      if (seen.has(el)) return;
      seen.add(el);
      out.push(el);
    });
    return out;
  }

  let refreshScheduled = false;
  function refreshAll() {
    refreshScheduled = false;
    collectHosts().forEach((el) => {
      if (el.dataset.scrollbarBound === "1") {
        updateOverflowState(el);
      } else {
        bindHost(el);
      }
    });
  }

  function scheduleRefresh() {
    if (refreshScheduled) return;
    refreshScheduled = true;
    window.requestAnimationFrame(refreshAll);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", refreshAll);
  } else {
    refreshAll();
  }

  window.addEventListener("resize", scheduleRefresh);
  window.addEventListener("orientationchange", scheduleRefresh);

  const observer = new MutationObserver(scheduleRefresh);
  observer.observe(document.documentElement, {
    subtree: true,
    childList: true,
    attributes: true,
    attributeFilter: ["class", "style"],
  });

  document.addEventListener(
    "click",
    (event) => {
      const t = event.target;
      if (
        t instanceof Element &&
        t.closest("#journeyBtn, #nextBtn, #journeyMask, #modalMask, #yesBtn, #noBtn, .final-mask")
      ) {
        window.setTimeout(scheduleRefresh, 80);
      }
    },
    true,
  );
})();
