#!/usr/bin/env python3
"""
Serve the confession page on port 8080 without exposing a directory listing.

Usage:
  python3 serve_confession.py
  python3 serve_confession.py --host 0.0.0.0 --port 8080
  python3 serve_confession.py --file ./confession.html
  python3 serve_confession.py --file ./index.html
"""

from __future__ import annotations

import argparse
from http import HTTPStatus
import http.server
from pathlib import Path
import socketserver
from urllib.parse import unquote, urlparse


DEFAULT_FILENAMES = ("confession.html", "index.html")
AUDIO_MIME_TYPES = {
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".ogg": "audio/ogg",
    ".wav": "audio/wav",
}


class ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serve a single HTML page.")
    parser.add_argument("--host", default="0.0.0.0", help="Bind address, default: 0.0.0.0")
    parser.add_argument("--port", type=int, default=8080, help="Bind port, default: 8080")
    parser.add_argument(
        "--file",
        default="",
        help="HTML file to serve. Defaults to confession.html, then index.html.",
    )
    return parser.parse_args()


def resolve_page(file_arg: str) -> Path:
    if file_arg:
        page = Path(file_arg).expanduser().resolve()
        if page.is_file():
            return page
        raise FileNotFoundError(f"HTML file not found: {page}")

    search_roots = [Path.cwd(), Path(__file__).resolve().parent]
    for root in search_roots:
        for filename in DEFAULT_FILENAMES:
            page = root / filename
            if page.is_file():
                return page.resolve()

    searched = "\n  - ".join(str(root / name) for root in search_roots for name in DEFAULT_FILENAMES)
    raise FileNotFoundError(f"Could not find an HTML page. Searched:\n  - {searched}")


def make_handler(page: Path) -> type[http.server.BaseHTTPRequestHandler]:
    page_bytes = page.read_bytes()
    page_name = page.name
    root = page.parent

    class SinglePageHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path.split("?", 1)[0] in {"", "/", f"/{page_name}"}:
                self.send_page()
                return

            audio_path = self.resolve_audio_path()
            if audio_path:
                self.send_audio(audio_path)
                return

            if self.path == "/favicon.ico":
                self.send_response(HTTPStatus.NO_CONTENT)
                self.end_headers()
                return

            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        def do_HEAD(self) -> None:
            if self.path.split("?", 1)[0] in {"", "/", f"/{page_name}"}:
                self.send_page(send_body=False)
                return

            audio_path = self.resolve_audio_path()
            if audio_path:
                self.send_audio(audio_path, send_body=False)
                return

            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        def send_page(self, send_body: bool = True) -> None:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page_bytes)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if send_body:
                self.wfile.write(page_bytes)

        def resolve_audio_path(self) -> Path | None:
            request_path = unquote(urlparse(self.path).path).lstrip("/")
            if not request_path.startswith("music/"):
                return None

            candidate = (root / request_path).resolve()
            try:
                candidate.relative_to(root)
            except ValueError:
                return None

            if candidate.suffix.lower() not in AUDIO_MIME_TYPES or not candidate.is_file():
                return None
            return candidate

        def send_audio(self, audio_path: Path, send_body: bool = True) -> None:
            audio_bytes = audio_path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", AUDIO_MIME_TYPES[audio_path.suffix.lower()])
            self.send_header("Content-Length", str(len(audio_bytes)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if send_body:
                self.wfile.write(audio_bytes)

    return SinglePageHandler


def main() -> int:
    args = parse_args()
    page = resolve_page(args.file)
    handler = make_handler(page)

    with ReusableThreadingTCPServer((args.host, args.port), handler) as httpd:
        print(f"Serving page: {page}")
        print(f"Open: http://127.0.0.1:{args.port}/")
        print(f"Bind: http://{args.host}:{args.port}/")
        print("Press Ctrl+C to stop.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
