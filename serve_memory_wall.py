#!/usr/bin/env python3
"""
Serve memory wall with server-side JSON persistence.

Usage:
  python3 serve_memory_wall.py
  python3 serve_memory_wall.py --host 0.0.0.0 --port 8081
  python3 serve_memory_wall.py --data /root/love-test/data/wall.json

API:
  GET  /api/wall
  POST /api/wall/entries          {"author":"me|her","text":"..."}
  POST /api/wall/entries/{id}/replies
  PUT  /api/wall                  {"entries":[...]}  merge import
"""

from __future__ import annotations

import argparse
import json
from http import HTTPStatus
import http.server
from pathlib import Path
import re
import socketserver
from urllib.parse import unquote, urlparse

from wall_store import WallStore

ROOT = Path(__file__).resolve().parent
DEFAULT_PAGE = ROOT / "memory-wall.html"

ALLOWED_FILES = {
    "memory-wall.html",
    "memory-wall.css",
    "memory-wall.js",
    "index.html",
    "site-common.css",
    "site-ui.css",
    "site-scale.js",
    "site-links.js",
    "final-choices.css",
    "final-choices.js",
    "broken-404.html",
    "wall-unlock.html",
    "wall-unlock.css",
    "wall-unlock.js",
    "memory-wall-guard.js",
}

AUDIO_MIME_TYPES = {
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".ogg": "audio/ogg",
    ".wav": "audio/wav",
}

MIME_BY_SUFFIX = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    **AUDIO_MIME_TYPES,
}

ENTRY_ID_RE = re.compile(r"^[a-zA-Z0-9._-]{8,64}$")


class ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serve memory wall with JSON API.")
    parser.add_argument("--host", default="0.0.0.0", help="Bind address")
    parser.add_argument("--port", type=int, default=8081, help="Bind port")
    parser.add_argument("--data", default="", help="Path to wall.json")
    return parser.parse_args()


def resolve_file(request_path: str) -> Path | None:
    path = unquote(urlparse(request_path).path).lstrip("/")
    if path in {"", "/"}:
        return DEFAULT_PAGE

    if path.startswith("endings/") or path.startswith("flows/") or path.startswith("stories/"):
        candidate = (ROOT / path).resolve()
        try:
            candidate.relative_to(ROOT.resolve())
        except ValueError:
            return None
        if candidate.suffix.lower() in {".html", ".css", ".js"} and candidate.is_file():
            return candidate
        return None

    if path.startswith("music/"):
        candidate = (ROOT / path).resolve()
        try:
            candidate.relative_to(ROOT)
        except ValueError:
            return None
        if candidate.suffix.lower() in AUDIO_MIME_TYPES and candidate.is_file():
            return candidate
        return None

    name = Path(path).name
    if name not in ALLOWED_FILES:
        return None

    candidate = (ROOT / name).resolve()
    try:
        candidate.relative_to(ROOT)
    except ValueError:
        return None
    if candidate.is_file():
        return candidate
    return None


def make_handler(store: WallStore) -> type[http.server.BaseHTTPRequestHandler]:
    class WallHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:
            if str(args[0]).startswith("GET /api/"):
                return
            super().log_message(format, *args)

        def do_OPTIONS(self) -> None:
            self.send_response(HTTPStatus.NO_CONTENT)
            self._cors()
            self.end_headers()

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/wall":
                self.api_get_wall()
                return
            if parsed.path == "/api/wall/keys":
                self.api_get_keys()
                return
            target = resolve_file(self.path)
            if not target:
                self.send_error(HTTPStatus.NOT_FOUND, "Not found")
                return
            self.send_file(target)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/wall/unlock":
                self.api_unlock()
                return
            if parsed.path == "/api/wall/entries":
                self.api_add_entry()
                return
            match = re.fullmatch(r"/api/wall/entries/([^/]+)/replies", parsed.path)
            if match and ENTRY_ID_RE.match(match.group(1)):
                self.api_add_reply(match.group(1))
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        def do_PUT(self) -> None:
            if urlparse(self.path).path == "/api/wall":
                self.api_put_wall()
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        def do_HEAD(self) -> None:
            target = resolve_file(self.path)
            if not target:
                self.send_error(HTTPStatus.NOT_FOUND, "Not found")
                return
            self.send_file(target, send_body=False)

        def api_get_wall(self) -> None:
            entries = store.load_entries()
            self.send_json(HTTPStatus.OK, {"entries": entries})

        def api_get_keys(self) -> None:
            keys = store.get_love_keys()
            self.send_json(HTTPStatus.OK, {"loveKeys": keys})

        def api_unlock(self) -> None:
            body = self._read_json()
            if not body:
                return
            result = store.verify_passphrase(str(body.get("passphrase", "")))
            if not result:
                self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "密钥不对，再想想心动的那一秒"})
                return
            self.send_json(HTTPStatus.OK, {"ok": True, **result})

        def api_add_entry(self) -> None:
            body = self._read_json()
            if not body:
                return
            try:
                entry = store.add_entry(
                    str(body.get("author", "me")),
                    str(body.get("text", "")),
                )
            except ValueError:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "empty text"})
                return
            self.send_json(HTTPStatus.CREATED, {"entry": entry})

        def api_add_reply(self, entry_id: str) -> None:
            body = self._read_json()
            if not body:
                return
            try:
                reply = store.add_reply(
                    entry_id,
                    str(body.get("author", "me")),
                    str(body.get("text", "")),
                )
            except KeyError:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "entry not found"})
                return
            except ValueError:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "empty text"})
                return
            self.send_json(HTTPStatus.CREATED, {"reply": reply})

        def api_put_wall(self) -> None:
            body = self._read_json()
            if not body:
                return
            incoming = body.get("entries")
            if not isinstance(incoming, list):
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "entries must be a list"})
                return
            merged = store.replace_entries(incoming)
            self.send_json(HTTPStatus.OK, {"entries": merged})

        def _read_json(self) -> dict | None:
            length = int(self.headers.get("Content-Length", "0") or 0)
            if length > 512_000:
                self.send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "too large"})
                return None
            raw = self.rfile.read(length) if length else b"{}"
            try:
                data = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid json"})
                return None
            if not isinstance(data, dict):
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "json object required"})
                return None
            return data

        def send_json(self, status: HTTPStatus, payload: dict) -> None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self._cors()
            self.end_headers()
            self.wfile.write(data)

        def _cors(self) -> None:
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")
            self.send_header(
                "Access-Control-Allow-Headers",
                "Content-Type",
            )

        def send_file(self, path: Path, send_body: bool = True) -> None:
            data = path.read_bytes()
            mime = MIME_BY_SUFFIX.get(path.suffix.lower(), "application/octet-stream")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            if send_body:
                self.wfile.write(data)

    return WallHandler


def main() -> int:
    args = parse_args()
    data_file = Path(args.data).expanduser().resolve() if args.data else None
    store = WallStore(data_file)
    handler = make_handler(store)

    with ReusableThreadingTCPServer((args.host, args.port), handler) as httpd:
        print(f"Memory wall: {DEFAULT_PAGE}")
        print(f"Data file: {store.data_file}")
        print(f"Open: http://127.0.0.1:{args.port}/")
        print(f"API:  http://127.0.0.1:{args.port}/api/wall")
        print("Press Ctrl+C to stop.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
