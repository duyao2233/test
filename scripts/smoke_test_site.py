#!/usr/bin/env python3
"""Full-site smoke tests for confession + memorial wall + her vault."""

from __future__ import annotations

import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from her_vault_auth import INITIAL_PASSWORD as VAULT_INITIAL  # noqa: E402
from wall_auth import COOKIE_NAME as WALL_COOKIE, PASSPHRASE_HER, PASSPHRASE_ME  # noqa: E402

VAULT_COOKIE = "her_vault_session"
REDIRECT_CODES = {301, 302, 303, 307, 308}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def cookie_names(jar: CookieJar) -> list[str]:
    return [c.name for c in jar]


def main() -> int:
    base = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080").rstrip("/")
    failures: list[str] = []
    passed = 0

    def check(name: str, ok: bool, detail: str = "") -> None:
        nonlocal passed
        tag = "ok" if ok else "FAIL"
        extra = f" ({detail})" if detail and not ok else ""
        print(f"{tag}: {name}{extra}")
        if ok:
            passed += 1
        else:
            failures.append(f"{name}{extra}" if extra else name)

    def fetch(
        path: str,
        *,
        jar: CookieJar | None = None,
        method: str = "GET",
        data: dict | None = None,
        no_redirect: bool = False,
    ) -> tuple[int, bytes, dict[str, str]]:
        body = None
        headers: dict[str, str] = {}
        if data is not None:
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json; charset=utf-8"
        req = urllib.request.Request(base + path, data=body, headers=headers, method=method)
        handlers: list = []
        if no_redirect:
            handlers.append(NoRedirect)
        if jar is not None:
            handlers.append(urllib.request.HTTPCookieProcessor(jar))
        opener = urllib.request.build_opener(*handlers)
        try:
            resp = opener.open(req, timeout=15)
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            return resp.status, resp.read(), hdrs
        except urllib.error.HTTPError as exc:
            hdrs = {k.lower(): v for k, v in exc.headers.items()}
            return exc.code, exc.read(), hdrs

    def fetch_text(path: str, **kwargs) -> tuple[int, str, dict[str, str]]:
        code, raw, hdrs = fetch(path, **kwargs)
        return code, raw.decode("utf-8", errors="replace"), hdrs

    print(f"\n=== Site smoke test: {base} ===\n")

    static_paths = [
        "/",
        "/index.html",
        "/wall-unlock.html",
        "/memory-wall.html",
        "/memory-wall.html?from=unlock",
        "/her-vault-unlock.html",
        "/her-vault.html",
        "/her-vault.html?from=unlock",
        "/broken-404.html",
        "/endings/ending-01.html",
        "/endings/ending-10.html",
        "/site-common.css",
        "/site-ui.css",
        "/site-scrollbar.css",
        "/love-toast.css",
        "/love-toast.js",
        "/shared-music.js",
        "/wall-unlock.js",
        "/her-vault-unlock.js",
        "/her-vault.js",
        "/memory-wall.js",
    ]
    for path in static_paths:
        code, _, _ = fetch_text(path, no_redirect=(path.endswith(".html") and "from=unlock" not in path and path in {"/memory-wall.html", "/her-vault.html"}))
        if path in {"/memory-wall.html", "/her-vault.html"}:
            check(f"GET {path} blocks direct access", code in REDIRECT_CODES, f"http {code}")
        else:
            check(f"GET {path.split('?')[0]}", code == 200, f"http {code}")

    code, home, _ = fetch_text("/")
    check("confession journey-active", "journey-active" in home)
    check("confession 月光匣子 link", "her-vault-unlock" in home)
    check("confession 纪念墙 link", "wall-unlock" in home)

    code, ending, _ = fetch_text("/endings/ending-01.html")
    check("ending has endings-shared.js", "endings-shared.js" in ending)

    code, _, hdrs = fetch_text("/memory-wall.html", no_redirect=True)
    check("memory-wall redirect to unlock", "wall-unlock" in hdrs.get("location", ""))

    code, _, hdrs = fetch_text("/her-vault.html", no_redirect=True)
    check("her-vault redirect to unlock", "her-vault-unlock" in hdrs.get("location", ""))

    code, _, _ = fetch_text("/data/wall.json")
    check("data/wall.json blocked", code == 404)

    code, body, _ = fetch_text("/api/wall/keys")
    check("wall keys API hidden", code in {403, 404} or "not exposed" in body.lower())

    # --- Memorial wall ---
    wall_jar = CookieJar()
    check("wall API unauth", fetch("/api/wall", jar=wall_jar)[0] == 401)

    code, body, hdrs = fetch_text(
        "/api/wall/unlock",
        jar=wall_jar,
        method="POST",
        data={"passphrase": PASSPHRASE_ME},
    )
    check("wall unlock 小杜", code == 200 and '"author": "me"' in body, body[:100])
    check("wall cookie name", WALL_COOKIE in cookie_names(wall_jar), str(cookie_names(wall_jar)))
    check("wall not vault cookie on unlock", VAULT_COOKIE not in cookie_names(wall_jar))

    code, body, _ = fetch_text("/api/wall/session", jar=wall_jar)
    check("wall session", code == 200 and "小杜" in body)

    code, body, _ = fetch_text("/api/wall", jar=wall_jar)
    check("wall entries", code == 200 and "entries" in body)

    code, bad, _ = fetch_text(
        "/api/wall/unlock",
        method="POST",
        data={"password": VAULT_INITIAL},
    )
    check(
        "wall rejects vault password",
        code == 401 and "密钥" in bad and "密码不对，再想想～" not in bad,
        bad[:60],
    )

    wall_jar2 = CookieJar()
    fetch("/api/wall/unlock", jar=wall_jar2, method="POST", data={"passphrase": PASSPHRASE_HER})
    code, body, _ = fetch_text("/api/wall/session", jar=wall_jar2)
    check("wall unlock 小薛", code == 200 and '"author": "her"' in body)

    # --- Her vault (login flash regression) ---
    vault_jar = CookieJar()
    check("vault API unauth", fetch("/api/her-vault", jar=vault_jar)[0] == 401)

    code, body, _ = fetch_text(
        "/api/her-vault/unlock",
        jar=vault_jar,
        method="POST",
        data={"password": VAULT_INITIAL},
    )
    check("vault unlock", code == 200 and "小薛" in body, body[:80])
    check("vault cookie name", VAULT_COOKIE in cookie_names(vault_jar), str(cookie_names(vault_jar)))
    check("vault not wall cookie on unlock", WALL_COOKIE not in cookie_names(vault_jar))

    code, body, _ = fetch_text("/api/her-vault/session", jar=vault_jar)
    check("vault session after unlock", code == 200 and '"ok":true' in body.replace(" ", ""))

    code, body, _ = fetch_text("/api/her-vault", jar=vault_jar)
    check("vault entries", code == 200 and "entries" in body)

    code, bad, _ = fetch_text(
        "/api/her-vault/unlock",
        method="POST",
        data={"passphrase": PASSPHRASE_ME},
    )
    check(
        "vault rejects wall passphrase",
        code == 401 and "密码" in bad,
        bad[:60],
    )

    code, _, _ = fetch_text("/api/her-vault/logout", jar=vault_jar, method="POST")
    check("vault logout", code == 200)
    code, body, _ = fetch_text(
        "/api/her-vault/unlock",
        jar=vault_jar,
        method="POST",
        data={"password": VAULT_INITIAL},
    )
    check("vault re-login after logout", code == 200)

    # --- Local store ---
    try:
        from her_vault_store import HerVaultStore
        from wall_store import WallStore

        ws = WallStore()
        check("store wall 小杜", ws.verify_passphrase(PASSPHRASE_ME) is not None)
        check("store wall 小薛", ws.verify_passphrase(PASSPHRASE_HER) is not None)
        vs = HerVaultStore()
        check("store vault login", vs.verify_login(VAULT_INITIAL))
    except Exception as exc:
        check("local store", False, str(exc))

    # --- Static code sanity ---
    index_src = (ROOT / "index.html").read_text(encoding="utf-8")
    n = len(re.findall(r"journeyBtn\.addEventListener\s*\(\s*[\"']click", index_src))
    check("index one journey click listener", n == 1, f"found {n}")

    if (ROOT / "serve_love_site.py").is_file():
        src = (ROOT / "serve_love_site.py").read_text(encoding="utf-8")
        check("combined handler no vault MRO inherit", "class CombinedHandler(wall_handler" in src)

    print(f"\n=== Results: {passed} passed, {len(failures)} failed ===")
    if failures:
        print("\nFailures:")
        for item in failures:
            print(f"  - {item}")
        return 1
    print("\nAll smoke checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
