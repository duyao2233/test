#!/usr/bin/env python3
"""小薛私人空间 JSON 存储（与纪念墙完全隔离）。"""

from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path
from typing import Any

from her_vault_auth import (
    INITIAL_PASSWORD,
    SESSION_TOUCH_INTERVAL,
    SESSION_TTL_SEC,
    DISPLAY_NAME,
    hash_passphrase,
    new_session_token,
    prune_sessions,
    verify_password,
)
from wall_auth import normalize_passphrase, validate_new_passphrase

ROOT = Path(__file__).resolve().parent
PERSISTENT_DATA_DIR = Path("/root/data")
DEFAULT_DATA_FILE = ROOT / "data" / "her_vault.json"

_lock = threading.Lock()
_id_re = re.compile(r"^[a-zA-Z0-9._-]{8,64}$")


def default_data_file() -> Path:
    persistent = PERSISTENT_DATA_DIR / "her_vault.json"
    if PERSISTENT_DATA_DIR.is_dir():
        return persistent
    return DEFAULT_DATA_FILE


def _iso_now() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _new_id() -> str:
    return f"{int(time.time() * 1000)}-{int(time.time() * 1_000_000) % 1_000_000:06d}"


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _normalize_attachment(raw: dict[str, Any]) -> dict[str, Any]:
    file_id = str(raw.get("id") or "")
    if not file_id:
        return {}
    return {
        "id": file_id[:80],
        "name": str(raw.get("name", "file"))[:200],
        "mime": str(raw.get("mime", "application/octet-stream"))[:120],
        "size": int(raw.get("size") or 0),
        "url": str(raw.get("url") or f"/api/her-vault/files/{file_id}")[:200],
        "createdAt": str(raw.get("createdAt") or _iso_now()),
    }


def _normalize_attachments(raw_list: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_list, list):
        return []
    out: list[dict[str, Any]] = []
    for item in raw_list:
        if not isinstance(item, dict):
            continue
        norm = _normalize_attachment(item)
        if norm.get("id"):
            out.append(norm)
    return out[:12]


def _normalize_reply(raw: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(raw.get("id") or _new_id()),
        "text": str(raw.get("text", ""))[:800],
        "createdAt": str(raw.get("createdAt") or _iso_now()),
        "attachments": _normalize_attachments(raw.get("attachments")),
    }


def _normalize_entry(raw: dict[str, Any]) -> dict[str, Any]:
    replies = raw.get("replies")
    if not isinstance(replies, list):
        replies = []
    return {
        "id": str(raw.get("id") or _new_id()),
        "text": str(raw.get("text", ""))[:1200],
        "createdAt": str(raw.get("createdAt") or _iso_now()),
        "attachments": _normalize_attachments(raw.get("attachments")),
        "replies": [_normalize_reply(r) for r in replies if isinstance(r, dict)],
    }


class HerVaultStore:
    def __init__(self, data_file: Path | None = None) -> None:
        self.data_file = (data_file or default_data_file()).resolve()

    def _load_payload(self) -> dict[str, Any]:
        with _lock:
            if not self.data_file.is_file():
                return self._fresh_payload()
            try:
                payload = json.loads(self.data_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                payload = {}
            if not isinstance(payload, dict):
                payload = {}
            entries = payload.get("entries")
            if not isinstance(entries, list):
                entries = []
            sessions = payload.get("sessions")
            if not isinstance(sessions, dict):
                sessions = {}
            password_hash = str(payload.get("passwordHash") or "")
            if not password_hash:
                password_hash = hash_passphrase(INITIAL_PASSWORD)
            return {
                "version": 1,
                "updatedAt": payload.get("updatedAt") or _iso_now(),
                "passwordHash": password_hash,
                "passwordUpdatedAt": payload.get("passwordUpdatedAt") or _iso_now(),
                "entries": [_normalize_entry(e) for e in entries if isinstance(e, dict)],
                "sessions": prune_sessions(sessions),
            }

    def _fresh_payload(self) -> dict[str, Any]:
        return {
            "version": 1,
            "updatedAt": _iso_now(),
            "passwordHash": hash_passphrase(INITIAL_PASSWORD),
            "passwordUpdatedAt": _iso_now(),
            "entries": [],
            "sessions": {},
        }

    def _save_payload(self, payload: dict[str, Any]) -> None:
        payload = {
            "version": 1,
            "updatedAt": _iso_now(),
            "passwordHash": str(payload.get("passwordHash") or hash_passphrase(INITIAL_PASSWORD)),
            "passwordUpdatedAt": str(payload.get("passwordUpdatedAt") or _iso_now()),
            "entries": payload.get("entries") or [],
            "sessions": prune_sessions(payload.get("sessions") or {}),
        }
        with _lock:
            _ensure_parent(self.data_file)
            tmp = self.data_file.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            tmp.replace(self.data_file)

    def verify_login(self, password: str) -> bool:
        payload = self._load_payload()
        return verify_password(password, payload["passwordHash"])

    def change_password(self, current: str, new_password: str) -> None:
        new_text = validate_new_passphrase(new_password)
        current_text = normalize_passphrase(current)
        payload = self._load_payload()
        if not verify_password(current_text, payload["passwordHash"]):
            raise ValueError("当前密码不对")
        payload["passwordHash"] = hash_passphrase(new_text)
        payload["passwordUpdatedAt"] = _iso_now()
        payload["sessions"] = {}
        self._save_payload(payload)

    def create_session(self) -> str:
        token = new_session_token()
        payload = self._load_payload()
        sessions = prune_sessions(payload.get("sessions") or {})
        sessions[token] = {
            "label": DISPLAY_NAME,
            "exp": time.time() + SESSION_TTL_SEC,
        }
        payload["sessions"] = sessions
        self._save_payload(payload)
        return token

    def verify_session(self, token: str | None) -> dict[str, Any] | None:
        if not token or len(token) < 16:
            return None
        payload = self._load_payload()
        sessions = prune_sessions(payload.get("sessions") or {})
        meta = sessions.get(token)
        if not isinstance(meta, dict):
            return None
        if float(meta.get("exp") or 0) <= time.time():
            sessions.pop(token, None)
            payload["sessions"] = sessions
            self._save_payload(payload)
            return None
        now = time.time()
        new_exp = now + SESSION_TTL_SEC
        old_exp = float(meta.get("exp") or 0)
        if new_exp - old_exp > SESSION_TOUCH_INTERVAL:
            meta["exp"] = new_exp
            sessions[token] = meta
            payload["sessions"] = sessions
            self._save_payload(payload)
        return {"ok": True, "label": DISPLAY_NAME, "displayName": DISPLAY_NAME}

    def revoke_session(self, token: str | None) -> None:
        if not token:
            return
        payload = self._load_payload()
        sessions = payload.get("sessions") or {}
        if token in sessions:
            sessions.pop(token, None)
            payload["sessions"] = prune_sessions(sessions)
            self._save_payload(payload)

    def load_entries(self) -> list[dict[str, Any]]:
        return self._load_payload()["entries"]

    def add_entry(self, text: str, attachments: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        text = text.strip()
        files = _normalize_attachments(attachments or [])
        if not text and not files:
            raise ValueError("empty text")
        entry = {
            "id": _new_id(),
            "text": text[:1200],
            "createdAt": _iso_now(),
            "attachments": files,
            "replies": [],
        }
        payload = self._load_payload()
        payload["entries"].append(entry)
        self._save_payload(payload)
        return entry

    def add_reply(
        self,
        entry_id: str,
        text: str,
        attachments: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        if not _id_re.match(entry_id):
            raise KeyError(entry_id)
        text = text.strip()
        files = _normalize_attachments(attachments or [])
        if not text and not files:
            raise ValueError("empty text")
        reply = {
            "id": _new_id(),
            "text": text[:800],
            "createdAt": _iso_now(),
            "attachments": files,
        }
        payload = self._load_payload()
        for entry in payload["entries"]:
            if entry["id"] == entry_id:
                entry.setdefault("replies", []).append(reply)
                self._save_payload(payload)
                return reply
        raise KeyError(entry_id)

    def replace_entries(self, incoming: list[dict[str, Any]]) -> list[dict[str, Any]]:
        payload = self._load_payload()
        by_id: dict[str, dict[str, Any]] = {}
        for entry in [*payload["entries"], *incoming]:
            if isinstance(entry, dict) and entry.get("id"):
                by_id[str(entry["id"])] = _normalize_entry(entry)
        merged = sorted(by_id.values(), key=lambda e: e.get("createdAt", ""))
        payload["entries"] = merged
        self._save_payload(payload)
        return merged
