#!/usr/bin/env python3
"""Deploy smoke test: journey「去回答」must be clickable (z-index + Playwright)."""

from __future__ import annotations

import sys
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"


def check_css() -> None:
    url = f"{BASE.rstrip('/')}/site-common.css"
    if "v=" not in url:
        url += "?v=4"
    with urllib.request.urlopen(url, timeout=10) as resp:
        css = resp.read().decode("utf-8", errors="ignore")
    assert ".journey-mask.show" in css and "z-index: 40" in css, "missing journey z-index fix"
    assert "pointer-events: auto" in css, "missing journey button pointer-events"
    print("css checks ok")


def check_playwright() -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 900, "height": 640})
        page.goto(f"{BASE.rstrip('/')}/", wait_until="domcontentloaded", timeout=20000)

        for _ in range(8):
            page.click("#nextBtn", timeout=5000)

        page.wait_for_selector(".journey-mask.show", timeout=5000)
        for step in range(6):
            btn = page.locator("#journeyBtn")
            btn.scroll_into_view_if_needed()
            assert btn.is_visible(), f"journeyBtn not visible at step {step}"
            box = btn.bounding_box()
            assert box and box["height"] > 0, f"journeyBtn no box at step {step}"
            page.click("#journeyBtn", timeout=5000, force=False)
            page.wait_for_timeout(500)

        page.wait_for_selector("#yesBtn", timeout=8000)
        assert page.locator(".journey-mask.show").count() == 0, "journey should close"
        text = page.locator("#journeyBtn").inner_text()
        print(f"journey flow ok, main page ready (last journey label was: {text})")
        browser.close()


def main() -> int:
    check_css()
    try:
        check_playwright()
    except ImportError:
        print("playwright not installed; css-only checks passed")
        return 0
    except Exception as exc:
        print(f"playwright failed: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
