#!/usr/bin/env python3
"""Remove huge base64 audio from index.html; use external file + stream fallback."""

from __future__ import annotations

import re
from pathlib import Path

HTML_PATH = Path("index.html")

AUDIO_BLOCK = '''  <audio id="bgMusic" preload="auto" loop playsinline>
    <source src="music/慢慢喜欢你.mp3" type="audio/mpeg">
  </audio>
  <div id="musicStream" class="music-stream" hidden aria-label="网易云音乐播放器">
    <iframe
      title="莫文蔚 慢慢喜欢你"
      src="https://music.163.com/outchain/player?type=2&id=541687281&auto=1&height=66"
      width="340"
      height="86"
      frameborder="0"
      allow="autoplay"
    ></iframe>
  </div>'''


def main() -> None:
    html = HTML_PATH.read_text(encoding="utf-8")
    updated, count = re.subn(
        r'<audio id="bgMusic"[^>]*>.*?</audio>',
        AUDIO_BLOCK,
        html,
        count=1,
        flags=re.DOTALL,
    )
    if count != 1:
        raise RuntimeError("Could not replace audio block")
    HTML_PATH.write_text(updated, encoding="utf-8")
    print(f"Updated {HTML_PATH} ({len(updated) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
