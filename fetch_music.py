#!/usr/bin/env python3
"""Download 莫文蔚《慢慢喜欢你》from NetEase and refresh embedded audio in index.html."""

from __future__ import annotations

import subprocess
from pathlib import Path

from musicdl.modules.sources.netease import NeteaseMusicClient

OUTPUT_MP3 = Path("music/慢慢喜欢你.mp3")
TEMP_FLAC = Path("music/_temp.flac")


def pick_song(results):
    for item in results:
        if (
            item.song_name == "慢慢喜欢你"
            and item.singers == "莫文蔚"
            and "我们在中场相遇" in (item.album or "")
        ):
            return item
    for item in results:
        if item.song_name == "慢慢喜欢你" and item.singers == "莫文蔚":
            return item
    return results[0]


def main() -> None:
    client = NeteaseMusicClient(work_dir="music")
    results = client.search("慢慢喜欢你 莫文蔚")
    song = pick_song(results)
    if not song.download_url:
        raise RuntimeError("No download URL for 慢慢喜欢你")

    print(f"Downloading: {song.song_name} — {song.singers} ({song.album})")
    subprocess.run(
        ["curl", "-L", "-s", song.download_url, "-o", str(TEMP_FLAC)],
        check=True,
        timeout=300,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(TEMP_FLAC),
            "-codec:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(OUTPUT_MP3),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    TEMP_FLAC.unlink(missing_ok=True)
    print(f"Saved {OUTPUT_MP3} ({OUTPUT_MP3.stat().st_size} bytes)")

    subprocess.run(["python3", "embed_bgm.py"], check=True, cwd=Path(__file__).resolve().parent)


if __name__ == "__main__":
    main()
