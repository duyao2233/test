#!/usr/bin/env python3
"""Generate 10 distinct full-page confession flows."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FLOWS = ROOT / "flows"

PROFILES = [
    {
        "id": "01",
        "slug": "moonlit",
        "title": "月夜告白",
        "h1": "我喜欢你",
        "sub": "晚风把云吹软的时候，我会先想起你，再想起怎么把喜欢说完整。",
        "deco": "moon",
        "whispers": ["晚风也偏爱你", "月色很温柔", "只对你偏心", "星星替你眨眼", "心动慢慢靠近", "答案等你"],
    },
    {
        "id": "02",
        "slug": "timeline",
        "title": "时光情书",
        "h1": "想和你慢慢写",
        "sub": "不是突然心动，是很多个普通日子叠在一起，最后都指向你。",
        "deco": "timeline",
        "whispers": ["初见你那天", "偷偷记得", "想共度的黄昏", "认真且笨拙", "未来想有你", "轮到你了"],
    },
    {
        "id": "03",
        "slug": "polaroid",
        "title": "拍立得纪念",
        "h1": "我们的小瞬间",
        "sub": "每一格画面都想留白给你，连快门声都像在喊你的名字。",
        "deco": "polaroid",
        "whispers": ["🌇 那次日落", "🌸 路边花开", "💌 未寄的信", "☕ 慢慢聊天", "🎵 一起听歌", "✨ 以后也是"],
    },
    {
        "id": "04",
        "slug": "starry",
        "title": "星空夜信",
        "h1": "写给你的夜",
        "sub": "星星不说话，但每一颗亮起来，都像在替我说喜欢你。",
        "deco": "starry",
        "whispers": ["银河很亮", "想你", "夜航", "秘密", "偏爱你", "等你回答"],
    },
    {
        "id": "05",
        "slug": "envelope",
        "title": "未拆的信",
        "h1": "给你",
        "sub": "这封信没有邮编，因为目的地永远是你的心。",
        "deco": "envelope",
        "whispers": ["折好的角", "火漆的心", "第一行字", "读给你听", "落款是我", "请你拆封"],
    },
    {
        "id": "06",
        "slug": "cinema",
        "title": "我们的电影",
        "h1": "我们的故事",
        "sub": "主演：我和你。配乐：慢慢喜欢你。结局：想和你一起演下去。",
        "deco": "cinema",
        "whispers": ["片头", "第一幕", "心动特写", "慢镜头", "高潮", "彩蛋是你"],
    },
    {
        "id": "07",
        "slug": "lyrics",
        "title": "歌词漫游",
        "h1": "慢慢喜欢你",
        "sub": "书里总爱写到喜出望外的傍晚，而我想把每个傍晚都过成有你的版本。",
        "deco": "lyrics",
        "whispers": ["傍晚", "慢慢亲密", "聊自己", "走在一起", "慢慢给你", "靠近你"],
    },
    {
        "id": "08",
        "slug": "calendar",
        "title": "未来日历",
        "h1": "想和你过的日子",
        "sub": "想把每一个明天都预约成「我们」，从春天到冬天都不缺席。",
        "deco": "calendar",
        "whispers": ["春天看花", "夏天听海", "秋天散步", "冬天火锅", "跨年", "每一年"],
    },
    {
        "id": "09",
        "slug": "danmaku",
        "title": "弹幕告白",
        "h1": "满屏喜欢你",
        "sub": "如果喜欢能发弹幕，我想刷屏只写你的名字。",
        "deco": "danmaku",
        "whispers": ["喜欢你", "想见你", "偏爱你", "慢慢来", "认真", "等你"],
    },
    {
        "id": "10",
        "slug": "neon",
        "title": "霓虹心动",
        "h1": "爱你",
        "sub": "城市很亮，但我只想在你眼里定居。",
        "deco": "neon",
        "whispers": ["心动信号", "只为你亮", "偏爱模式", "晚安电台", "未来在线", "永久订阅"],
    },
]

DECO = {
    "moon": """<div class="sky" aria-hidden="true"><div class="moon"></div></div>""",
    "timeline": """<div class="deco-timeline" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span><span></span></div>""",
    "polaroid": """<div class="deco-polaroids" aria-hidden="true"><div>🌇</div><div>🌸</div><div>💌</div><div>☕</div></div>""",
    "starry": """<div class="deco-stars" id="starField" aria-hidden="true"></div>""",
    "envelope": """<div class="deco-envelope" aria-hidden="true">💌</div>""",
    "cinema": """<div class="deco-cinema-bars" aria-hidden="true"><span></span><span></span></div>""",
    "lyrics": """<div class="deco-lyrics-bg" aria-hidden="true">慢慢喜欢你 · 慢慢的亲密</div>""",
    "calendar": """<div class="deco-calendar" aria-hidden="true"><span>春</span><span>夏</span><span>秋</span><span>冬</span></div>""",
    "danmaku": """<div class="deco-danmaku" id="danmakuField" aria-hidden="true"></div>""",
    "neon": """<div class="deco-neon" aria-hidden="true"><span class="neon-ring"></span></div>""",
}

CORE = """
  <audio id="bgMusic" preload="auto" loop playsinline>
    <source src="../music/慢慢喜欢你.mp3" type="audio/mpeg">
  </audio>
  <div id="musicStream" class="music-stream" hidden aria-label="网易云音乐播放器">
    <iframe title="莫文蔚 慢慢喜欢你" src="https://music.163.com/outchain/player?type=2&id=541687281&auto=1&height=66" width="340" height="86" frameborder="0" allow="autoplay"></iframe>
  </div>
  {deco}
  <main class="page">
    <section class="card flow-card" aria-label="告白卡片">
      <p class="flow-verse" id="flowVerse"></p>
      <h1 id="flowH1">{h1}</h1>
      <p class="subtitle" id="flowSub">{sub}</p>
      <div class="buttons" id="buttonsBox">
        <button type="button" class="yes" id="yesBtn">愿意和我在一起</button>
        <button type="button" class="no" id="noBtn">我再想想</button>
      </div>
      <div class="result" id="result" aria-live="polite"></div>
    </section>
  </main>
  <div class="modal-mask" id="modalMask">
    <div class="modal" role="dialog" aria-modal="true">
      <h2 id="modalTitle"></h2>
      <p id="modalText"></p>
      <div class="progress" id="progress" aria-hidden="true"></div>
      <button type="button" id="nextBtn">继续</button>
    </div>
  </div>
  <a href="../wall-unlock.html" class="site-nav-link site-nav-wall">💌 思念纪念墙</a>
  <button type="button" class="music-btn" id="musicBtn" aria-pressed="true">🎵 莫文蔚 · 慢慢喜欢你</button>
  <div class="journey-mask" id="journeyMask">
    <div class="journey-floaters" id="journeyFloaters" aria-hidden="true"></div>
    <div class="journey-card" role="dialog">
      <p class="journey-whisper" id="journeyBadge"></p>
      <div class="journey-progress" id="journeyProgress" aria-hidden="true"></div>
      <h2 id="journeyTitle"></h2>
      <p class="journey-lyric" id="journeyLyric"></p>
      <p id="journeyText"></p>
      <p class="journey-quote" id="journeyQuote"></p>
      <div class="journey-tags" id="journeyTags"></div>
      <div class="journey-actions">
        <button type="button" id="journeyBtn">继续听我说</button>
        <span class="journey-count" id="journeyCount">1 / 6</span>
      </div>
    </div>
  </div>
  <div class="final-mask" id="finalMask" aria-hidden="true">
    <div class="final-dialog" role="dialog">
      <h2 id="finalTitle">爱你，小薛</h2>
      <p>把这句话放大一点，再认真一点，送到你面前。</p>
      <p class="final-signature">你会永远爱我嘛，无论我是否变成双马尾</p>
      <div class="final-actions">
        <button type="button" class="final-btn final-btn-yes" id="finalYesBtn">会的</button>
        <button type="button" class="final-btn final-btn-no" id="finalNoBtn">不会</button>
      </div>
    </div>
  </div>
"""

FLOW_CSS = """
/* flow-{id} {slug} */
body.flow-{id} {{
  --bg-start: {bg1};
  --bg-end: {bg2};
  --primary: {primary};
  --primary-dark: {pdark};
  --card: {card};
  --text: {text};
}}
{extra}
"""

THEMES = {
    "01": ("#ffdde1", "#ee9ca7", "#ff4f81", "#d93666", "rgba(255,255,255,0.86)", "#4a2430", ""),
    "02": ("#fff8f0", "#ffd4b8", "#e85d04", "#c44d00", "rgba(255,255,255,0.92)", "#5c3018",
           ".flow-02 .flow-card{border-left:4px solid var(--primary)} .deco-timeline{position:fixed;left:12px;top:0;bottom:0;width:4px;background:linear-gradient(var(--primary),transparent);display:flex;flex-direction:column;justify-content:space-around;padding:40vh 0;opacity:.35}"),
    "03": ("#f5f0ff", "#e8c8f8", "#8b5cf6", "#6d28d9", "rgba(255,255,255,0.94)", "#3d2f5c",
           ".deco-polaroids{position:fixed;inset:0;display:flex;flex-wrap:wrap;justify-content:center;align-content:center;gap:16px;opacity:.22;pointer-events:none;font-size:48px}"),
    "04": ("#0f1428", "#1a2540", "#7c9eff", "#c8d8ff", "rgba(20,28,50,0.88)", "#f0e8ff",
           "body.flow-04{background:#0f1428} .deco-stars{position:fixed;inset:0}"),
    "05": ("#ffe8d6", "#ffc4b8", "#ff8a7a", "#e06555", "rgba(255,252,250,0.95)", "#5c3830",
           ".flow-05 .flow-card{border-radius:8px 8px 24px 24px} .deco-envelope{position:fixed;top:12vh;right:8vw;font-size:80px;opacity:.15}"),
    "06": ("#0d0d12", "#1a1020", "#ffd56a", "#e8c060", "rgba(30,20,30,0.92)", "#fff",
           "body.flow-06{color:#fff} .deco-cinema-bars span{position:fixed;left:0;right:0;height:10vh;background:#000;z-index:1} .deco-cinema-bars span:last-child{bottom:0}"),
    "07": ("#1a1020", "#2d1838", "#ff8ab8", "#ffb8d0", "rgba(30,16,36,0.9)", "#ffe8f0",
           ".deco-lyrics-bg{position:fixed;inset:0;display:grid;place-items:center;font-size:clamp(32px,8vw,64px);opacity:.08;font-weight:900}"),
    "08": ("#fff5f8", "#ffd0e0", "#e87a9a", "#c45a78", "rgba(255,255,255,0.93)", "#5c3344",
           ".deco-calendar{position:fixed;inset:0;display:grid;grid-template-columns:repeat(4,1fr);opacity:.12;font-size:clamp(40px,12vw,100px);font-weight:900}"),
    "09": ("#0a1628", "#1a2848", "#ff6b9d", "#ffb8d0", "rgba(15,24,40,0.9)", "#fff",
           "body.flow-09{color:#fff} .deco-danmaku{position:fixed;inset:0;overflow:hidden}"),
    "10": ("#1a0a20", "#3a1048", "#ff3d9a", "#ffd56a", "rgba(40,16,48,0.85)", "#fff",
           "body.flow-10{color:#fff} .neon-ring{position:fixed;left:50%;top:40%;width:60vmin;height:60vmin;margin:-30vmin 0 0 -30vmin;border:2px solid rgba(255,61,154,.4);border-radius:50%;box-shadow:0 0 80px rgba(255,61,154,.35)}"),
}


def extract_base_css() -> str:
    src = (ROOT / "flows" / "_index-source.html").read_text(encoding="utf-8")
    start = src.index("<style>") + len("<style>")
    end = src.index("</style>")
    css = src[start:end]
    css = css.replace("overflow: hidden", "overflow-x: hidden")
    return css


def write_flow_engine() -> None:
    engine = (ROOT / "flows" / "flow-engine.js").read_text(encoding="utf-8") if (FLOWS / "flow-engine.js").is_file() else ""
    if not engine:
        # written separately
        pass


def main() -> None:
    FLOWS.mkdir(exist_ok=True)
    base_css = extract_base_css()
    theme_css = "\n".join(
        FLOW_CSS.format(id=p["id"], slug=p["slug"], bg1=THEMES[p["id"]][0], bg2=THEMES[p["id"]][1],
                        primary=THEMES[p["id"]][2], pdark=THEMES[p["id"]][3], card=THEMES[p["id"]][4],
                        text=THEMES[p["id"]][5], extra=THEMES[p["id"]][6])
        for p in PROFILES
    )
    (FLOWS / "flow-base.css").write_text(
        base_css
        + "\n.journey-whisper{margin:0 0 12px;font-size:14px;font-weight:800;color:var(--primary-dark);letter-spacing:.12em}\n.journey-ribbon,.journey-music,.journey-polaroids,.after-yes{display:none!important}\n.flow-verse{margin:0 0 8px;font-size:13px;opacity:.72;font-style:italic}\n.deco-stars .star{position:absolute;width:3px;height:3px;border-radius:50%;background:#fff;box-shadow:0 0 8px #fff;animation:twinkle 2.8s ease-in-out infinite}\n.danmaku-line{position:absolute;left:0;white-space:nowrap;font-weight:800;font-size:15px;color:rgba(255,120,170,.55);animation:danmaku-drift linear infinite}\n@keyframes danmaku-drift{from{transform:translateX(105vw)}to{transform:translateX(-110%)}}\n#journeyCount{opacity:.55;font-size:13px}\n"
        + theme_css,
        encoding="utf-8",
    )

    for p in PROFILES:
        whispers_js = ",".join(f'"{w}"' for w in p["whispers"])
        html = f"""<!doctype html>
<html lang="zh-CN" class="flow-{p['id']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{p['title']} · 有句话想对你说</title>
  <link rel="stylesheet" href="../final-choices.css">
  <link rel="stylesheet" href="flow-base.css">
  <link rel="stylesheet" href="flow-{p['id']}.css">
</head>
<body class="flow-{p['id']} flow-{p['slug']}">
{CORE.format(deco=DECO[p['deco']], h1=p['h1'], sub=p['sub'])}
  <script>
    window.FLOW_PROFILE = {{
      id: "{p['id']}",
      slug: "{p['slug']}",
      title: "{p['title']}",
      whispers: [{whispers_js}],
      deco: "{p['deco']}"
    }};
  </script>
  <script src="flow-engine.js"></script>
  <script src="../final-choices.js"></script>
</body>
</html>
"""
        (FLOWS / f"flow-{p['id']}.html").write_text(html, encoding="utf-8")
        (FLOWS / f"flow-{p['id']}.css").write_text(
            f"/* {p['title']} — layout accents */\nbody.flow-{p['slug']} .flow-card {{ animation: pop .45s ease; }}\n",
            encoding="utf-8",
        )

    router = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>有句话想对你说</title>
  <meta http-equiv="refresh" content="0;url=flows/flow-01.html">
  <style>body{margin:0;min-height:100vh;display:grid;place-items:center;font-family:sans-serif;color:#d93666;background:linear-gradient(135deg,#ffdde1,#ee9ca7)}</style>
</head>
<body>
  <p>正在为你随机打开今晚的浪漫…</p>
  <script>
    var n = 1 + Math.floor(Math.random() * 10);
    location.replace('flows/flow-' + String(n).padStart(2, '0') + '.html');
  </script>
</body>
</html>
"""
    (ROOT / "index.html").write_text(router, encoding="utf-8")
    print(f"Generated {len(PROFILES)} flows + index router")


if __name__ == "__main__":
    main()
