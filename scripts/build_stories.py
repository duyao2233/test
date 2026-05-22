#!/usr/bin/env python3
"""Generate confession story page (拆信 · story-01 only)."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORIES = ROOT / "stories"

HEAD = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <link rel="stylesheet" href="../final-choices.css">
  <link rel="stylesheet" href="story-base.css">
  <link rel="stylesheet" href="story-{id}.css">
</head>
<body class="story-body story-{id}">
  <audio id="bgMusic" preload="auto" loop playsinline><source src="../music/慢慢喜欢你.mp3" type="audio/mpeg"></audio>
  <a href="../wall-unlock.html" class="site-nav-link">💌 思念纪念墙</a>
  <button type="button" class="music-btn" id="musicBtn">🎵 莫文蔚 · 慢慢喜欢你</button>
"""

TAIL = """
  <div class="final-mask" id="finalMask" aria-hidden="true">
    <div class="final-dialog" role="dialog">
      <h2>爱你，小薛</h2>
      <p>你会永远爱我嘛，无论我是否变成双马尾</p>
      <div class="final-actions">
        <button type="button" class="final-btn final-btn-yes" id="finalYesBtn">会的</button>
        <button type="button" class="final-btn final-btn-no" id="finalNoBtn">不会</button>
      </div>
    </div>
  </div>
  <script src="story-utils.js"></script>
  <script src="story-{id}.js"></script>
  <script src="../final-choices.js"></script>
</body>
</html>
"""

QUESTION = """
  <section class="question-box" id="questionBox">
    <h1>我喜欢你</h1>
    <p class="sub">{sub}</p>
    <p class="result-line" id="result"></p>
    <div class="btns">
      <button type="button" class="btn-yes" id="yesBtn">愿意和我在一起</button>
      <button type="button" class="btn-no" id="noBtn">我再想想</button>
    </div>
    <p class="hint-final" id="hintFinal" hidden>心意聚成心形了，点一下屏幕，还有最后一句话</p>
  </section>
"""

STORY_DEFS = [
    {
        "id": "01",
        "title": "拆信 · 有句话想对你说",
        "sub": "三封信叠在一起，最后一封才是真心话。",
        "body": """
  <main class="stage" id="stage">
    <div class="envelope" id="envelope">
      <button type="button" class="seal" id="sealBtn">拆开蜡封</button>
      <div class="letter hidden" id="letter">
        <p id="typeLine"></p>
      </div>
    </div>
  </main>
""",
        "css": "body.story-01{background:linear-gradient(160deg,#fff5eb,#ffd9c8)}.envelope{width:min(340px,88vw);margin:18vh auto;padding:48px 24px;background:#fff;border-radius:8px 8px 24px 24px;box-shadow:0 24px 60px rgba(160,90,60,.2);text-align:center}.seal{padding:12px 28px;border:0;border-radius:999px;background:#e8a87c;color:#fff;font-weight:800;cursor:pointer}.letter{margin-top:20px;text-align:left;line-height:1.9;min-height:120px}.hidden{display:none}",
        "js": """
StoryUtils.initMusic();
StoryUtils.initFinalMask();
const line='谢谢你愿意拆开。我想把以后写成很长很长的信，每一页都有你。';
const seal=document.getElementById('sealBtn');
const letter=document.getElementById('letter');
const typeLine=document.getElementById('typeLine');
let i=0;
seal.addEventListener('click',()=>{
  seal.classList.add('hidden');
  letter.classList.remove('hidden');
  const t=setInterval(()=>{
    typeLine.textContent+=line[i++];
    if(i>=line.length){clearInterval(t);setTimeout(()=>StoryUtils.showQuestion('questionBox'),800);}
  },45);
});
StoryUtils.onYes(()=>{
  StoryUtils.gatherHeart(['喜欢你','想见你','陪着你','偏爱你','慢慢爱','心给你','每一天','都是你'],()=>{
    document.getElementById('hintFinal').hidden=false;
    document.body.classList.add('ready-final');
  });
});
StoryUtils.initNoChase(document.getElementById('noBtn'),document.getElementById('result'));
""",
    },
]

KEEP_IDS = {s["id"] for s in STORY_DEFS}


def main() -> None:
    STORIES.mkdir(exist_ok=True)
    for s in STORY_DEFS:
        html = HEAD.format(title=s["title"], id=s["id"]) + s["body"] + QUESTION.format(sub=s["sub"]) + TAIL.format(id=s["id"])
        (STORIES / f"story-{s['id']}.html").write_text(html, encoding="utf-8")
        (STORIES / f"story-{s['id']}.css").write_text(s["css"], encoding="utf-8")
        (STORIES / f"story-{s['id']}.js").write_text(s["js"].strip() + "\n", encoding="utf-8")

    for path in STORIES.glob("story-[0-9][0-9].*"):
        sid = path.stem.split("-", 1)[-1]
        if sid not in KEEP_IDS:
            path.unlink()

    print(f"Built story-01 only ({len(STORY_DEFS)} page); index.html unchanged (use flows/_index-source.html)")


if __name__ == "__main__":
    main()
