#!/usr/bin/env python3
"""小薛私人空间 HTTP 服务（与纪念墙数据/路由完全隔离）。"""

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

from her_vault_auth import COOKIE_NAME, SESSION_HEADER, parse_cookie
from wall_auth import cookie_max_age, cookie_secure_enabled
from her_vault_store import HerVaultStore
from her_vault_uploads import FILE_ID_RE, HerVaultUploadStore, parse_multipart
from serve_memory_wall import client_ip_from_handler

ROOT = Path(__file__).resolve().parent
UNLOCK_PAGE = ROOT / "her-vault-unlock.html"
VAULT_PAGE = ROOT / "her-vault.html"
PROTECTED_HTML = frozenset({"her-vault.html"})
BLOCKED_PREFIXES = ("data/", "scripts/", ".git/")

ALLOWED_FILES = {
    "her-vault.html",
    "her-vault.css",
    "her-vault.js",
    "her-vault-unlock.html",
    "her-vault-unlock.css",
    "her-vault-unlock.js",
    "site-common.css",
    "site-ui.css",
    "site-scrollbar.css",
    "site-scrollbar.js",
    "love-toast.css",
    "love-toast.js",
    "site-scale.js",
}

MIME_BY_SUFFIX = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}

ENTRY_ID_RE = re.compile(r"^[a-zA-Z0-9._-]{8,64}$")
MAX_BODY_BYTES = 32 * 1024 * 1024


class ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


def resolve_file(request_path: str) -> Path | None:
    path = unquote(urlparse(request_path).path).lstrip("/")
    if path in {"", "/"}:
        return UNLOCK_PAGE
    lowered = path.lower()
    if lowered.startswith(BLOCKED_PREFIXES):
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


def make_handler(store: HerVaultStore) -> type[http.server.BaseHTTPRequestHandler]:
    uploads = HerVaultUploadStore(store)

    class HerVaultHandler(http.server.BaseHTTPRequestHandler):
        def _session_token(self) -> str | None:
            token = parse_cookie(self.headers.get("Cookie", ""), COOKIE_NAME)
            if token:
                return token
            header = (self.headers.get(SESSION_HEADER) or "").strip()
            return header if len(header) >= 16 else None

        def _session(self) -> dict | None:
            return store.verify_session(HerVaultHandler._session_token(self))

        def _set_session_cookie(self, token: str) -> None:
            secure = "; Secure" if cookie_secure_enabled() else ""
            self.send_header(
                "Set-Cookie",
                f"{COOKIE_NAME}={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age={cookie_max_age()}{secure}",
            )

        def _clear_session_cookie(self) -> None:
            secure = "; Secure" if cookie_secure_enabled() else ""
            self.send_header(
                "Set-Cookie",
                f"{COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0{secure}",
            )

        def _wall_just_unlocked(self) -> bool:
            return parse_qs(urlparse(self.path).query).get("from") == ["unlock"]

        def _deny_vault_page(self) -> None:
            store.revoke_session(HerVaultHandler._session_token(self))
            self.send_response(HTTPStatus.FOUND)
            self.send_header("Location", "/her-vault-unlock.html")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            HerVaultHandler._clear_session_cookie(self)
            self.end_headers()

        def _require_session(self) -> dict | None:
            session = HerVaultHandler._session(self)
            if session:
                return session
            HerVaultHandler.send_json(
                self,
                HTTPStatus.UNAUTHORIZED,
                {"error": "请先输入私人空间密码"},
            )
            return None

        def do_GET(self) -> None:
            h = HerVaultHandler
            parsed = urlparse(self.path)
            if parsed.path == "/api/her-vault/session":
                session = h._session(self)
                if not session:
                    h.send_json(self, HTTPStatus.UNAUTHORIZED, {"error": "unauthorized"})
                    return
                h.send_json(self, HTTPStatus.OK, {**session})
                return
            if parsed.path == "/api/her-vault":
                if not h._require_session(self):
                    return
                h.send_json(self, HTTPStatus.OK, {"entries": store.load_entries()})
                return
            match = re.fullmatch(r"/api/her-vault/files/([^/]+)", parsed.path)
            if match and FILE_ID_RE.match(match.group(1)):
                if not h._require_session(self):
                    return
                path = uploads.resolve_file_path(match.group(1))
                if not path:
                    self.send_error(HTTPStatus.NOT_FOUND, "not found")
                    return
                data = path.read_bytes()
                mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "private, no-store")
                self.end_headers()
                self.wfile.write(data)
                return
            target = resolve_file(self.path)
            if not target:
                self.send_error(HTTPStatus.NOT_FOUND, "not found")
                return
            if target.name in PROTECTED_HTML and not h._wall_just_unlocked(self):
                h._deny_vault_page(self)
                return
            h._send_static(self, target)

        def do_POST(self) -> None:
            h = HerVaultHandler
            parsed = urlparse(self.path)
            if parsed.path == "/api/her-vault/unlock":
                h.api_unlock(self)
                return
            if parsed.path == "/api/her-vault/logout":
                h.api_logout(self)
                return
            if parsed.path == "/api/her-vault/change-password":
                h.api_change_password(self)
                return
            if parsed.path == "/api/her-vault/entries":
                if not h._require_session(self):
                    return
                h.api_add_entry(self)
                return
            match = re.fullmatch(r"/api/her-vault/entries/([^/]+)/replies", parsed.path)
            if match and ENTRY_ID_RE.match(match.group(1)):
                if not h._require_session(self):
                    return
                h.api_add_reply(self, match.group(1))
                return
            self.send_error(HTTPStatus.NOT_FOUND, "not found")

        def do_PUT(self) -> None:
            h = HerVaultHandler
            if urlparse(self.path).path == "/api/her-vault":
                if not h._require_session(self):
                    return
                body = h._read_json(self)
                if body is None:
                    return
                incoming = body.get("entries")
                if not isinstance(incoming, list):
                    h.send_json(self, HTTPStatus.BAD_REQUEST, {"error": "entries must be a list"})
                    return
                merged = store.replace_entries(incoming)
                h.send_json(self, HTTPStatus.OK, {"entries": merged})
                return
            self.send_error(HTTPStatus.NOT_FOUND, "not found")

        def do_HEAD(self) -> None:
            h = HerVaultHandler
            target = resolve_file(self.path)
            if not target:
                self.send_error(HTTPStatus.NOT_FOUND, "not found")
                return
            if target.name in PROTECTED_HTML and not h._wall_just_unlocked(self):
                h._deny_vault_page(self)
                return
            data = target.read_bytes()
            mime = MIME_BY_SUFFIX.get(target.suffix.lower(), "application/octet-stream")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()

        def api_unlock(self) -> None:
            body = HerVaultHandler._read_json(self)
            if body is None:
                return
            from wall_auth import classify_passphrase_script, normalize_passphrase

            password = normalize_passphrase(str(body.get("password", "")))
            if not password:
                HerVaultHandler.send_json(
                    self,
                    HTTPStatus.UNAUTHORIZED,
                    {"error": "请输入私人密码"},
                )
                return
            if not store.verify_login(password):
                script = classify_passphrase_script(password)
                hint = "密码不对，再想想～"
                if script == "zh":
                    hint = "密码不对，请确认中文输入完整、无多余空格"
                elif script == "en":
                    hint = "密码不对，请确认英文大小写"
                HerVaultHandler.send_json(self, HTTPStatus.UNAUTHORIZED, {"error": hint})
                return
            token = store.create_session()
            data = json.dumps(
                {"ok": True, "label": "小薛", "displayName": "小薛"},
                ensure_ascii=False,
            ).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            HerVaultHandler._set_session_cookie(self, token)
            self.end_headers()
            self.wfile.write(data)

        def api_logout(self) -> None:
            store.revoke_session(HerVaultHandler._session_token(self))
            HerVaultHandler.send_json(self, HTTPStatus.OK, {"ok": True})
            HerVaultHandler._clear_session_cookie(self)

        def api_change_password(self) -> None:
            if not HerVaultHandler._require_session(self):
                return
            body = HerVaultHandler._read_json(self)
            if body is None:
                return
            try:
                store.change_password(
                    str(body.get("currentPassword", body.get("currentPassphrase", ""))),
                    str(body.get("newPassword", body.get("newPassphrase", ""))),
                )
            except ValueError as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            token = store.create_session()
            raw = json.dumps(
                {"ok": True, "message": "密码已更新，请牢记新密码"},
                ensure_ascii=False,
            ).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            HerVaultHandler._set_session_cookie(self, token)
            self.end_headers()
            self.wfile.write(raw)

        def api_add_entry(self) -> None:
            parsed = HerVaultHandler._parse_payload(self)
            if parsed is None:
                return
            text, attachments = parsed
            try:
                entry = store.add_entry(text, attachments)
            except ValueError as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc) or "empty"})
                return
            self.send_json(HTTPStatus.CREATED, {"entry": entry})

        def api_add_reply(self, entry_id: str) -> None:
            parsed = HerVaultHandler._parse_payload(self)
            if parsed is None:
                return
            text, attachments = parsed
            try:
                reply = store.add_reply(entry_id, text, attachments)
            except KeyError:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "entry not found"})
                return
            except ValueError as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc) or "empty"})
                return
            self.send_json(HTTPStatus.CREATED, {"reply": reply})

        def _parse_payload(self) -> tuple[str, list] | None:
            ct = self.headers.get("Content-Type", "")
            if "multipart/form-data" in ct.lower():
                length = int(self.headers.get("Content-Length", "0") or 0)
                if length > MAX_BODY_BYTES:
                    self.send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "too large"})
                    return None
                body = self.rfile.read(length)
                try:
                    text, files = parse_multipart(ct, body)
                    token = HerVaultHandler._session_token(self) or ""
                    att = uploads.process_uploads(token, files)
                    return text, att
                except ValueError as exc:
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return None
            body = HerVaultHandler._read_json(self)
            if body is None:
                return None
            return str(body.get("text", "")), []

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
            return data if isinstance(data, dict) else None

        def send_json(self, status: HTTPStatus, payload: dict) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _send_static(self, path: Path) -> None:
            data = path.read_bytes()
            mime = MIME_BY_SUFFIX.get(path.suffix.lower(), "application/octet-stream")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            self.end_headers()
            self.wfile.write(data)

    return HerVaultHandler
