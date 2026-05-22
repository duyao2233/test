#!/usr/bin/env python3
"""Smoke-test memorial wall auth: refresh requires re-unlock."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wall_auth import PASSPHRASE_ME  # noqa: E402


def main() -> int:
    base = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080").rstrip("/")
    jar = CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    failures: list[str] = []

    def check(name: str, ok: bool) -> None:
        print(f"{'ok' if ok else 'FAIL'}: {name}")
        if not ok:
            failures.append(name)

    def fetch(path: str, *, method: str = "GET", data: dict | None = None) -> tuple[int, bytes]:
        body = None
        headers = {}
        if data is not None:
            body = json.dumps(data).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(base + path, data=body, headers=headers, method=method)
        try:
            resp = opener.open(req, timeout=8)
            return resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read()

    code, _ = fetch("/api/wall")
    check("GET /api/wall without login -> 401", code == 401)

    code, _ = fetch("/data/wall.json")
    check("GET /data/wall.json blocked", code == 404)

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    no_redir = urllib.request.build_opener(
        NoRedirect,
        urllib.request.HTTPCookieProcessor(jar),
    )
    try:
        no_redir.open(urllib.request.Request(base + "/memory-wall.html"), timeout=8)
        check("memory-wall without from=unlock redirects", False)
    except urllib.error.HTTPError as exc:
        loc = exc.headers.get("Location", "")
        check(
            "memory-wall without from=unlock redirects to unlock",
            exc.code in {301, 302, 303, 307, 308} and "wall-unlock" in loc,
        )

    fetch("/api/wall/unlock", method="POST", data={"passphrase": PASSPHRASE_ME})
    code, body = fetch("/api/wall/session")
    check("session after unlock", code == 200 and b"author" in body)

    try:
        resp = no_redir.open(
            urllib.request.Request(base + "/memory-wall.html?from=unlock"),
            timeout=8,
        )
        check("memory-wall with from=unlock -> 200", resp.status == 200)
    except urllib.error.HTTPError as exc:
        check("memory-wall with from=unlock -> 200", False)

    try:
        exc_resp = no_redir.open(urllib.request.Request(base + "/memory-wall.html"), timeout=8)
        check("refresh memory-wall (no query) redirects", False)
    except urllib.error.HTTPError as exc:
        loc = exc.headers.get("Location", "")
        check(
            "refresh memory-wall (no query) redirects",
            "wall-unlock" in loc,
        )

    code, _ = fetch("/api/wall")
    check(
        "API session revoked after refresh redirect (no from=unlock)",
        code == 401,
    )

    if failures:
        print("\nFailed:", ", ".join(failures))
        return 1
    print("\nAll wall auth checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
