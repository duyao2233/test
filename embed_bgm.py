#!/usr/bin/env python3
"""Embed music/慢慢喜欢你.mp3 into index.html as a data URI."""

from __future__ import annotations

import base64
import re
from pathlib import Path

HTML_PATH = Path("index.html")
MP3_PATH = Path("music/慢慢喜欢你.mp3")
MARKER = "data:audio/mpeg;base64,"


def main() -> None:
    if not MP3_PATH.is_file():
        raise FileNotFoundError(f"Missing audio file: {MP3_PATH}")

    encoded = base64.b64encode(MP3_PATH.read_bytes()).decode("ascii")
    data_uri = f"{MARKER}{encoded}"
    html = HTML_PATH.read_text(encoding="utf-8")

    pattern = (
        r'(<audio id="bgMusic"[^>]*>\s*'
        r')<source src="[^"]+" type="audio/mpeg">\s*'
        r'(?:<source src="[^"]+" type="audio/mpeg">\s*)*'
    )
    replacement = (
        rf'\1<source src="{data_uri}" type="audio/mpeg">\n  '
        rf'    <source src="music/慢慢喜欢你.mp3" type="audio/mpeg">\n  '
    )
    updated, count = re.subn(pattern, replacement, html, count=1)
    if count != 1:
        raise RuntimeError("Could not locate <audio> block in index.html")

    HTML_PATH.write_text(updated, encoding="utf-8")
    print(f"Embedded {MP3_PATH} into {HTML_PATH} ({len(encoded)} base64 chars)")


if __name__ == "__main__":
    main()
