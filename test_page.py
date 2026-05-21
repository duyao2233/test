#!/usr/bin/env python3
"""Smoke-test page load, music file, and button clicks."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check_files() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "data:audio/mpeg;base64" not in html, "Remove embedded base64 audio"
    assert len(html) < 200_000, f"index.html too large: {len(html)} bytes"
    assert "music/慢慢喜欢你.mp3" in html
    assert "music.163.com/outchain/player" in html
    assert "runaway" in html
    mp3 = ROOT / "music" / "慢慢喜欢你.mp3"
    assert mp3.is_file() and mp3.stat().st_size > 1_000_000, "MP3 missing or too small"
    print("file checks ok")


def check_server_and_playwright() -> None:
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "serve_confession.py"), "--port", "8765"],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(1.2)
    try:
        import urllib.request

        with urllib.request.urlopen("http://127.0.0.1:8765/") as resp:
            page = resp.read().decode("utf-8", errors="ignore")
        assert "我喜欢你" in page
        with urllib.request.urlopen("http://127.0.0.1:8765/music/%E6%85%A2%E6%85%A2%E5%96%9C%E6%AC%A2%E4%BD%A0.mp3") as resp:
            assert resp.status == 200
            assert int(resp.headers.get("Content-Length", "0")) > 1_000_000
        print("http checks ok")

        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto("http://127.0.0.1:8765/", wait_until="domcontentloaded")
            page.click("#nextBtn")
            for _ in range(7):
                page.click("#nextBtn")
            for _ in range(6):
                page.click("#journeyBtn")
            page.wait_for_selector("#yesBtn")
            box = page.locator("#yesBtn").bounding_box()
            assert box and box["width"] > 0
            page.click("#yesBtn")
            assert "已经答应啦" in page.locator("#yesBtn").inner_text()
            page.evaluate(
                """() => {
                  const no = document.getElementById('noBtn');
                  return no.classList.contains('runaway') && no.style.position === 'fixed';
                }"""
            )
            browser.close()
        print("playwright click flow ok")
    finally:
        proc.terminate()
        proc.wait(timeout=5)


def main() -> None:
    check_files()
    try:
        check_server_and_playwright()
    except ImportError:
        print("playwright not installed; skipped browser test")
    except Exception as exc:
        print(f"browser test failed: {exc}")
        raise


if __name__ == "__main__":
    main()
