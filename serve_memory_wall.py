#!/usr/bin/env python3
"""
Serve memory wall with server-side JSON persistence.

Usage:
  python3 serve_memory_wall.py
  python3 serve_memory_wall.py --host 0.0.0.0 --port 8081
  python3 serve_memory_wall.py --data /root/love-test/data/wall.json

API:
  GET  /api/wall
  POST /api/wall/entries          JSON or multipart (text + files)
  POST /api/wall/entries/{id}/replies
  GET  /api/wall/files/{id}       download attachment (auth required)
  PUT  /api/wall                  {"entries":[...]}  merge import
"""

from __future__ import annotations

import argparse
import json
import mimetypes
from http import HTTPStatus
import http.server
from pathlib import Path
import re
import socketserver
from urllib.parse import parse_qs, unquote, urlparse

from wall_auth import COOKIE_NAME, cookie_max_age, cookie_secure_enabled, parse_cookie
from wall_store import WallStore
from wall_uploads import FILE_ID_RE, UploadStore, parse_multipart

ROOT = Path(__file__).resolve().parent
DEFAULT_PAGE = ROOT / "memory-wall.html"
WALL_UNLOCK_PAGE = ROOT / "wall-unlock.html"
PROTECTED_HTML = frozenset({"memory-wall.html"})
BLOCKED_PREFIXES = ("data/", "scripts/", ".git/")

ALLOWED_FILES = {
    "memory-wall.html",
    "memory-wall.css",
    "memory-wall.js",
    "index.html",
    "site-common.css",
    "site-ui.css",
    "site-scrollbar.css",
    "site-scrollbar.js",
    "love-toast.css",
    "love-toast.js",
    "site-scale.js",
    "site-links.js",
    "final-choices.css",
    "final-choices.js",
    "broken-404.html",
    "wall-unlock.html",
    "wall-unlock.css",
    "wall-unlock.js",
    "shared-music.js",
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
MAX_BODY_BYTES = 32 * 1024 * 1024


def client_ip_from_handler(handler: http.server.BaseHTTPRequestHandler) -> str:
    forwarded = (handler.headers.get("X-Forwarded-For") or "").strip()
    if forwarded:
        return forwarded.split(",")[0].strip()[:64]
    if handler.headers.get("X-Real-IP"):
        return str(handler.headers.get("X-Real-IP")).strip()[:64]
    return str(handler.client_address[0])[:64]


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
        return WALL_UNLOCK_PAGE
    lowered = path.lower()
    if lowered.startswith(BLOCKED_PREFIXES) or "/../" in f"/{lowered}/":
        return None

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
    uploads = UploadStore(store)

    class WallHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:
            if str(args[0]).startswith("GET /api/"):
                return
            if "/api/wall/unlock" in str(args[0]):
                return
            super().log_message(format, *args)

        def _session_token(self) -> str | None:
            return parse_cookie(self.headers.get("Cookie", ""), COOKIE_NAME)

        def _wall_just_unlocked(self) -> bool:
            qs = parse_qs(urlparse(self.path).query)
            return qs.get("from") == ["unlock"]

        def _deny_wall_page(self) -> None:
            token = self._session_token()
            if token:
                store.revoke_session(token)
            self.send_response(HTTPStatus.FOUND)
            self.send_header("Location", "/wall-unlock.html")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self._clear_session_cookie()
            self.end_headers()

        def _session(self) -> dict | None:
            return store.verify_session(self._session_token())

        def _set_session_cookie(self, token: str) -> None:
            secure = "; Secure" if cookie_secure_enabled() else ""
            max_age = cookie_max_age()
            self.send_header(
                "Set-Cookie",
                f"{COOKIE_NAME}={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age={max_age}{secure}",
            )

        def _clear_session_cookie(self) -> None:
            secure = "; Secure" if cookie_secure_enabled() else ""
            self.send_header(
                "Set-Cookie",
                f"{COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0{secure}",
            )

        def _require_session(self) -> dict | None:
            session = self._session()
            if session and session.get("author"):
                return session
            self.send_json(
                HTTPStatus.UNAUTHORIZED,
                {"error": "请先输入心动解锁密钥"},
            )
            return None

        def _redirect(self, location: str) -> None:
            self.send_response(HTTPStatus.FOUND)
            self.send_header("Location", location)
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()

        def do_OPTIONS(self) -> None:
            self.send_response(HTTPStatus.NO_CONTENT)
            self._cors()
            self.end_headers()

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/wall/session":
                session = self._session()
                if not session:
                    self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "unauthorized"})
                    return
                self.send_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "author": session["author"],
                        "label": session.get("label"),
                        "displayName": session.get("displayName"),
                    },
                )
                return
            if parsed.path == "/api/wall":
                if not self._require_session():
                    return
                self.api_get_wall()
                return
            if parsed.path == "/api/wall/keys":
                self.send_json(HTTPStatus.FORBIDDEN, {"error": "keys are not exposed via API"})
                return
            if parsed.path == "/api/wall/no-stats":
                stats = store.no_stats_today()
                self.send_json(HTTPStatus.OK, {"ok": True, **stats})
                return
            file_match = re.fullmatch(r"/api/wall/files/([^/]+)", parsed.path)
            if file_match and FILE_ID_RE.match(file_match.group(1)):
                if not self._require_session():
                    return
                self.api_get_file(file_match.group(1))
                return
            target = resolve_file(self.path)
            if not target:
                self.send_error(HTTPStatus.NOT_FOUND, "Not found")
                return
            if target.name in PROTECTED_HTML and not self._wall_just_unlocked():
                self._deny_wall_page()
                return
            self.send_file(target)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/wall/unlock":
                self.api_unlock()
                return
            if parsed.path == "/api/wall/no-click":
                stats = store.record_no_click(client_ip_from_handler(self))
                self.send_json(HTTPStatus.OK, {"ok": True, **stats})
                return
            if parsed.path == "/api/wall/logout":
                self.api_logout()
                return
            if parsed.path == "/api/wall/change-password":
                self.api_change_password()
                return
            if parsed.path == "/api/wall/entries":
                if not self._require_session():
                    return
                self.api_add_entry()
                return
            match = re.fullmatch(r"/api/wall/entries/([^/]+)/replies", parsed.path)
            if match and ENTRY_ID_RE.match(match.group(1)):
                if not self._require_session():
                    return
                self.api_add_reply(match.group(1))
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        def do_PUT(self) -> None:
            if urlparse(self.path).path == "/api/wall":
                if not self._require_session():
                    return
                self.api_put_wall()
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        def do_HEAD(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/wall/session":
                session = self._session()
                if not session:
                    self.send_response(HTTPStatus.UNAUTHORIZED)
                else:
                    self.send_response(HTTPStatus.OK)
                self._cors()
                self.end_headers()
                return
            target = resolve_file(self.path)
            if not target:
                self.send_error(HTTPStatus.NOT_FOUND, "Not found")
                return
            if target.name in PROTECTED_HTML and not self._wall_just_unlocked():
                self._deny_wall_page()
                return
            self.send_file(target, send_body=False)

        def api_get_wall(self) -> None:
            entries = store.load_entries()
            self.send_json(HTTPStatus.OK, {"entries": entries})

        def api_unlock(self) -> None:
            body = self._read_json()
            if not body:
                return
            from wall_auth import classify_passphrase_script, normalize_passphrase

            raw = str(body.get("passphrase", ""))
            passphrase = normalize_passphrase(raw)
            if not passphrase:
                self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "请输入心动解锁密钥"})
                return
            result = store.verify_passphrase(passphrase)
            if not result:
                script = classify_passphrase_script(passphrase)
                hint = "密钥不对，再想想心动的那一秒"
                if script == "zh":
                    hint = "密钥不对，请确认是中文密钥、没有多余空格"
                elif script == "en":
                    hint = "密钥不对，请确认英文大小写与字符"
                elif script == "mixed":
                    hint = "密钥不对，请确认中英文与标点都输入正确"
                self.send_json(HTTPStatus.UNAUTHORIZED, {"error": hint})
                return
            token = store.create_session(result)
            store.record_login(
                client_ip_from_handler(self),
                str(result.get("author", "")),
                str(result.get("label", "")),
            )
            data = json.dumps(
                {"ok": True, **result},
                ensure_ascii=False,
            ).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self._set_session_cookie(token)
            self._cors()
            self.end_headers()
            self.wfile.write(data)

        def api_logout(self) -> None:
            store.revoke_session(self._session_token())
            data = json.dumps({"ok": True}, ensure_ascii=False).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self._clear_session_cookie()
            self._cors()
            self.end_headers()
            self.wfile.write(data)

        def api_change_password(self) -> None:
            session = self._require_session()
            if not session:
                return
            body = self._read_json()
            if body is None:
                return
            author = str(session.get("author") or "")
            try:
                store.change_passphrase(
                    author,
                    str(body.get("currentPassphrase", body.get("currentPassword", ""))),
                    str(body.get("newPassphrase", body.get("newPassword", ""))),
                )
            except ValueError as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            token = store.create_session(session)
            raw = json.dumps(
                {"ok": True, "message": "密钥已更新，请牢记新密钥"},
                ensure_ascii=False,
            ).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self._set_session_cookie(token)
            self._cors()
            self.end_headers()
            self.wfile.write(raw)

        def _read_body_raw(self, max_bytes: int = MAX_BODY_BYTES) -> bytes | None:
            length = int(self.headers.get("Content-Length", "0") or 0)
            if length <= 0:
                return b""
            if length > max_bytes:
                self.send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "内容过大"})
                return None
            return self.rfile.read(length)

        def _parse_entry_payload(self, session: dict) -> tuple[str, list] | None:
            content_type = self.headers.get("Content-Type", "")
            if "multipart/form-data" in content_type.lower():
                body = self._read_body_raw()
                if body is None:
                    return None
                try:
                    text, files = parse_multipart(content_type, body)
                    token = self._session_token() or ""
                    attachments = uploads.process_uploads(token, files)
                    return text, attachments
                except ValueError as exc:
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return None
            body = self._read_json()
            if body is None:
                return None
            return str(body.get("text", "")), []

        def api_add_entry(self) -> None:
            session = self._require_session()
            if not session:
                return
            parsed = self._parse_entry_payload(session)
            if parsed is None:
                return
            text, attachments = parsed
            try:
                entry = store.add_entry(
                    str(session["author"]),
                    text,
                    attachments,
                )
            except ValueError as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc) or "empty text"})
                return
            self.send_json(HTTPStatus.CREATED, {"entry": entry})

        def api_add_reply(self, entry_id: str) -> None:
            session = self._require_session()
            if not session:
                return
            parsed = self._parse_entry_payload(session)
            if parsed is None:
                return
            text, attachments = parsed
            try:
                reply = store.add_reply(
                    entry_id,
                    str(session["author"]),
                    text,
                    attachments,
                )
            except KeyError:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "entry not found"})
                return
            except ValueError as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc) or "empty text"})
                return
            self.send_json(HTTPStatus.CREATED, {"reply": reply})

        def api_get_file(self, file_id: str) -> None:
            path = uploads.resolve_file_path(file_id)
            if not path:
                self.send_error(HTTPStatus.NOT_FOUND, "file not found")
                return
            mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            data = path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "private, max-age=3600")
            self._cors()
            self.end_headers()
            self.wfile.write(data)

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
            self.send_header("Access-Control-Allow-Headers", "Content-Type")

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
