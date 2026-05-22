#!/usr/bin/env python3
"""
Unified site: confession (/) + memory wall + 小薛私人空间.
Does not modify serve_confession.py or serve_memory_wall.py.

Usage:
  python3 serve_love_site.py --port 8080
  python3 serve_love_site.py --data /root/love-test/data/wall.json
"""

from __future__ import annotations

import argparse
from http import HTTPStatus
import http.server
from pathlib import Path
import socketserver

from serve_confession import make_handler as make_confession_handler
from serve_confession import resolve_page
from serve_her_vault import make_handler as make_her_vault_handler
from serve_memory_wall import make_handler as make_wall_handler
from serve_memory_wall import resolve_file as resolve_wall_file
from her_vault_store import HerVaultStore
from wall_store import WallStore

ROOT = Path(__file__).resolve().parent


class ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serve confession + memory wall + her vault.")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--file", default="", help="Confession HTML (default index.html)")
    parser.add_argument("--data", default="", help="wall.json path")
    return parser.parse_args()


def urlparse_path(path: str) -> str:
    from urllib.parse import urlparse

    return urlparse(path).path


def _is_wall_route(path: str) -> bool:
    bare = path.split("?", 1)[0]
    if bare.startswith("/api/wall"):
        return True
    if bare.startswith("/data/") or bare.startswith("/scripts/"):
        return True
    if bare in {
        "/memory-wall.html",
        "/memory-wall.css",
        "/memory-wall.js",
        "/site-common.css",
        "/site-ui.css",
        "/site-scrollbar.css",
        "/site-scrollbar.js",
        "/love-toast.css",
        "/love-toast.js",
        "/site-scale.js",
        "/site-links.js",
        "/final-choices.css",
        "/final-choices.js",
        "/broken-404.html",
        "/wall-unlock.html",
        "/wall-unlock.css",
        "/wall-unlock.js",
        "/shared-music.js",
        "/api/wall/keys",
    }:
        return True
    if bare.startswith("/endings/") or bare.startswith("/flows/") or bare.startswith("/stories/"):
        return resolve_wall_file(path) is not None
    return resolve_wall_file(path) is not None and bare not in {"", "/"}


def _is_her_vault_route(path: str) -> bool:
    bare = path.split("?", 1)[0]
    if bare.startswith("/api/her-vault"):
        return True
    return bare in {
        "/her-vault.html",
        "/her-vault.css",
        "/her-vault.js",
        "/her-vault-unlock.html",
        "/her-vault-unlock.css",
        "/her-vault-unlock.js",
    }


def make_combined_handler(
    confession_handler: type[http.server.BaseHTTPRequestHandler],
    wall_handler: type[http.server.BaseHTTPRequestHandler],
    vault_handler: type[http.server.BaseHTTPRequestHandler],
) -> type[http.server.BaseHTTPRequestHandler]:
    # 继承 wall + confession；月光匣子仅委托调用，且 vault 内部须用 HerVaultHandler.xxx(self)
    class CombinedHandler(wall_handler, confession_handler):
        def do_GET(self) -> None:
            if _is_her_vault_route(self.path):
                return vault_handler.do_GET(self)
            if _is_wall_route(self.path):
                return wall_handler.do_GET(self)
            return confession_handler.do_GET(self)

        def do_HEAD(self) -> None:
            if _is_her_vault_route(self.path):
                return vault_handler.do_HEAD(self)
            if _is_wall_route(self.path):
                return wall_handler.do_HEAD(self)
            return confession_handler.do_HEAD(self)

        def do_POST(self) -> None:
            path = urlparse_path(self.path)
            if path.startswith("/api/her-vault"):
                return vault_handler.do_POST(self)
            if path.startswith("/api/wall"):
                return wall_handler.do_POST(self)
            self.send_error(HTTPStatus.NOT_FOUND)

        def do_PUT(self) -> None:
            path = urlparse_path(self.path)
            if path == "/api/her-vault":
                return vault_handler.do_PUT(self)
            if path == "/api/wall":
                return wall_handler.do_PUT(self)
            self.send_error(HTTPStatus.NOT_FOUND)

        def do_OPTIONS(self) -> None:
            path = urlparse_path(self.path)
            if path.startswith("/api/wall"):
                return wall_handler.do_OPTIONS(self)
            self.send_error(HTTPStatus.NOT_FOUND)

    return CombinedHandler


def main() -> int:
    args = parse_args()
    page = resolve_page(args.file)
    from wall_store import default_data_file

    data_file = (
        Path(args.data).expanduser().resolve()
        if args.data
        else default_data_file()
    )
    store = WallStore(data_file)
    vault_store = HerVaultStore()

    confession_handler = make_confession_handler(page)
    wall_handler = make_wall_handler(store)
    vault_handler = make_her_vault_handler(vault_store)
    handler = make_combined_handler(confession_handler, wall_handler, vault_handler)

    with ReusableThreadingTCPServer((args.host, args.port), handler) as httpd:
        print(f"Confession: {page}")
        print(f"Memory wall: {ROOT / 'memory-wall.html'}")
        print(f"Her vault:   {ROOT / 'her-vault-unlock.html'} (no public links)")
        print(f"Wall data: {store.data_file}")
        print(f"Vault data: {vault_store.data_file}")
        print(f"Open: http://127.0.0.1:{args.port}/")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
