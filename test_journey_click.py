#!/usr/bin/env python3
"""Simulate clicks: journey step 6「去回答」must work; noBtn must not run during journey."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORT = 8777
BASE = f"http://127.0.0.1:{PORT}"


def main() -> int:
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "serve_love_site.py"), "--port", str(PORT)],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(1.5)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("FAIL: pip install playwright && playwright install chromium")
        proc.terminate()
        return 1

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 900, "height": 700})
            page.goto(f"{BASE}/", wait_until="domcontentloaded", timeout=20000)

            for _ in range(8):
                page.click("#nextBtn", timeout=8000)

            assert page.locator(".journey-mask.show").is_visible(), "journey should open"

            # Steps 1-5
            for step in range(5):
                no_visible = page.evaluate(
                    """() => {
                      const n = document.getElementById('noBtn');
                      return n && getComputedStyle(n).visibility !== 'hidden'
                        && n.classList.contains('runaway');
                    }"""
                )
                assert not no_visible, f"runaway noBtn visible during journey step {step + 1}"
                page.click("#journeyBtn", timeout=8000)
                page.wait_for_timeout(500)

            assert page.locator("#journeyCount").inner_text() == "6 / 6"
            assert "去回答" in page.locator("#journeyBtn").inner_text()

            # Critical: one click on 去回答
            page.click("#journeyBtn", timeout=8000, force=True)
            page.wait_for_timeout(400)

            assert not page.locator(".journey-mask.show").count(), "journey must close"
            assert page.evaluate(
                """() => {
                  const n = document.getElementById('noBtn');
                  return n.classList.contains('runaway');
                }"""
            ), "noBtn should be runaway after 去回答"

            # Chase works
            r0 = page.locator("#result").inner_text()
            box = page.locator("#noBtn").bounding_box()
            assert box, "noBtn needs layout box"
            page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            page.wait_for_timeout(200)
            r1 = page.locator("#result").inner_text()
            assert r0 != r1, "love line should change on hover chase"

            page.click("#yesBtn", timeout=5000)
            browser.close()
        print("PASS: journey 去回答 + noBtn chase")
        return 0
    except Exception as exc:
        print(f"FAIL: {exc}")
        return 1
    finally:
        proc.terminate()
        proc.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
