(function () {
  const wallLink = document.querySelector(".site-nav-wall");
  const yesBtn = document.getElementById("yesBtn");

  if (yesBtn && wallLink) {
    yesBtn.addEventListener("click", () => {
      wallLink.classList.add("pulse");
      wallLink.setAttribute("aria-label", "愿意啦，去纪念墙留句话");
    });
  }
})();
