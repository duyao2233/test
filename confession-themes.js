(function () {
  const THEMES = [
    { id: "rose", label: "玫瑰晚霞", deco: "♥" },
    { id: "sakura", label: "樱花初绽", deco: "🌸" },
    { id: "sunset", label: "落日橘光", deco: "🌅" },
    { id: "lavender", label: "薰衣草梦", deco: "💜" },
    { id: "ocean", label: "海风轻蓝", deco: "🌊" },
    { id: "mint", label: "薄荷清晨", deco: "🍃" },
    { id: "golden", label: "香槟金夜", deco: "✨" },
    { id: "starry", label: "星空深蓝", deco: "🌙" },
    { id: "peach", label: "蜜桃奶霜", deco: "🍑" },
    { id: "candy", label: "糖果霓虹", deco: "🍬" },
  ];

  const root = document.documentElement;
  let themeId = root.dataset.theme;

  if (!themeId || !THEMES.some((t) => t.id === themeId)) {
    const pick = THEMES[Math.floor(Math.random() * THEMES.length)];
    themeId = pick.id;
    root.className = "theme-" + themeId;
    root.dataset.theme = themeId;
  }

  const theme = THEMES.find((t) => t.id === themeId) || THEMES[0];
  const badge = document.getElementById("themeBadge");
  if (badge) {
    badge.textContent = theme.deco + " " + theme.label;
  }

  document.title = "有句话想对你说 · " + theme.label;

  window.__confessionTheme = theme.id;
})();
