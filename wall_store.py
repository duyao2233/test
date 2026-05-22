#!/usr/bin/env python3
"""JSON file persistence for the memory wall (thread-safe)."""

from __future__ import annotations

import json
import random
import re
import threading
import time
from pathlib import Path
from typing import Any

from wall_auth import (
    AUTHOR_DISPLAY_HER,
    AUTHOR_DISPLAY_ME,
    SESSION_TOUCH_INTERVAL,
    SESSION_TTL_SEC,
    default_love_keys_hashed,
    hash_passphrase,
    new_session_token,
    normalize_passphrase,
    prune_sessions,
    sanitize_love_keys,
    validate_new_passphrase,
    verify_passphrase as check_passphrase_hash,
)

ROOT = Path(__file__).resolve().parent
PERSISTENT_DATA_DIR = Path("/root/data")
DEFAULT_DATA_FILE = ROOT / "data" / "wall.json"

_ME_WORDS = (
    "晚风", "心动", "慢慢", "喜欢你", "星河", "告白", "靠近", "温柔", "余生", "秘密",
)
_HER_WORDS = (
    "小杜", "小薛", "双马尾", "晚霞", "莫文蔚", "便签", "纪念", "月光", "偏爱", "欢喜", "答应",
)
_SUFFIX = ("520", "1314", "99", "77", "01", "2024", "2025", "2026")


def default_data_file() -> Path:
    """Server uses /root/data; local dev uses ./data/wall.json."""
    persistent = PERSISTENT_DATA_DIR / "wall.json"
    if PERSISTENT_DATA_DIR.is_dir():
        return persistent
    return DEFAULT_DATA_FILE


_lock = threading.Lock()
_id_re = re.compile(r"^[a-zA-Z0-9._-]{8,64}$")
_MAX_NO_EVENTS = 200
_MAX_LOGIN_EVENTS = 300


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _normalize_author(author: str) -> str:
    return "her" if author == "her" else "me"


def _new_id() -> str:
    return f"{int(time.time() * 1000)}-{int(time.time() * 1_000_000) % 1_000_000:06d}"


def _iso_now() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _today_date() -> str:
    from datetime import datetime, timezone, timedelta

    cn = timezone(timedelta(hours=8))
    return datetime.now(cn).strftime("%Y-%m-%d")


def _normalize_analytics(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raw = {}
    no_by_day: dict[str, int] = {}
    raw_days = raw.get("noByDay")
    if isinstance(raw_days, dict):
        for key, value in raw_days.items():
            day = str(key)[:10]
            if day:
                no_by_day[day] = max(0, int(value or 0))
    no_events: list[dict[str, Any]] = []
    raw_events = raw.get("noEvents")
    if isinstance(raw_events, list):
        for item in raw_events[-_MAX_NO_EVENTS :]:
            if not isinstance(item, dict):
                continue
            no_events.append(
                {
                    "at": str(item.get("at") or "")[:40],
                    "ip": str(item.get("ip") or "")[:64],
                }
            )
    logins: list[dict[str, Any]] = []
    raw_logins = raw.get("logins")
    if isinstance(raw_logins, list):
        for item in raw_logins[-_MAX_LOGIN_EVENTS :]:
            if not isinstance(item, dict):
                continue
            logins.append(
                {
                    "at": str(item.get("at") or "")[:40],
                    "ip": str(item.get("ip") or "")[:64],
                    "author": str(item.get("author") or "")[:16],
                    "label": str(item.get("label") or "")[:32],
                }
            )
    return {"noByDay": no_by_day, "noEvents": no_events, "logins": logins}


def _default_love_keys() -> dict[str, Any]:
    return default_love_keys_hashed()


def ensure_love_keys(store: "WallStore") -> dict[str, Any]:
    """Create loveKeys on first run only; do not overwrite user-changed passphrases."""
    payload = store._load_payload()
    keys = payload.get("loveKeys")
    if isinstance(keys, dict):
        me = keys.get("me")
        her = keys.get("her")
        if (
            isinstance(me, dict)
            and me.get("passphraseHash")
            and isinstance(her, dict)
            and her.get("passphraseHash")
        ):
            return store.get_love_keys_public()
    payload["loveKeys"] = _default_love_keys()
    store._save_payload(payload)
    return store.get_love_keys_public()


def apply_default_love_keys(store: "WallStore") -> dict[str, Any]:
    """Reset loveKeys to canonical initial passphrases (admin / --force only)."""
    payload = store._load_payload()
    payload["loveKeys"] = _default_love_keys()
    store._save_payload(payload)
    return store.get_love_keys_public()


def _normalize_attachment(raw: dict[str, Any]) -> dict[str, Any]:
    file_id = str(raw.get("id") or "")
    if not file_id:
        return {}
    return {
        "id": file_id[:80],
        "name": str(raw.get("name", "file"))[:200],
        "mime": str(raw.get("mime", "application/octet-stream"))[:120],
        "size": int(raw.get("size") or 0),
        "url": str(raw.get("url") or f"/api/wall/files/{file_id}")[:200],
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
        "author": _normalize_author(str(raw.get("author", "me"))),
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
        "author": _normalize_author(str(raw.get("author", "me"))),
        "text": str(raw.get("text", ""))[:1200],
        "createdAt": str(raw.get("createdAt") or _iso_now()),
        "attachments": _normalize_attachments(raw.get("attachments")),
        "replies": [_normalize_reply(r) for r in replies if isinstance(r, dict)],
    }


class WallStore:
    def __init__(self, data_file: Path | None = None) -> None:
        self.data_file = (data_file or default_data_file()).resolve()

    def _load_payload(self) -> dict[str, Any]:
        with _lock:
            if not self.data_file.is_file():
                return {
                    "version": 1,
                    "entries": [],
                    "loveKeys": None,
                    "analytics": _normalize_analytics(None),
                }
            try:
                raw = self.data_file.read_text(encoding="utf-8")
                payload = json.loads(raw)
            except json.JSONDecodeError:
                payload = {}
            except OSError:
                payload = {}
            if not isinstance(payload, dict):
                payload = {}
            entries = payload.get("entries")
            if not isinstance(entries, list):
                entries = []
            love_keys = payload.get("loveKeys")
            if not isinstance(love_keys, dict) or not love_keys.get("me") or not love_keys.get("her"):
                love_keys = None
            else:
                love_keys = sanitize_love_keys(love_keys)
            sessions = payload.get("sessions")
            if not isinstance(sessions, dict):
                sessions = {}
            sessions = prune_sessions(sessions)
            analytics = _normalize_analytics(payload.get("analytics"))
            return {
                "version": 1,
                "updatedAt": payload.get("updatedAt") or _iso_now(),
                "entries": [_normalize_entry(e) for e in entries if isinstance(e, dict)],
                "loveKeys": love_keys,
                "sessions": sessions,
                "analytics": analytics,
            }

    def _save_payload(self, payload: dict[str, Any]) -> None:
        love_keys = payload.get("loveKeys")
        if not isinstance(love_keys, dict) or not love_keys.get("me") or not love_keys.get("her"):
            love_keys = _default_love_keys()
        else:
            love_keys = sanitize_love_keys(love_keys)
        sessions = payload.get("sessions")
        if not isinstance(sessions, dict):
            sessions = {}
        analytics = _normalize_analytics(payload.get("analytics"))
        payload = {
            "version": 1,
            "updatedAt": _iso_now(),
            "entries": payload.get("entries") or [],
            "loveKeys": love_keys,
            "sessions": prune_sessions(sessions),
            "analytics": analytics,
        }
        with _lock:
            _ensure_parent(self.data_file)
            tmp = self.data_file.with_suffix(".json.tmp")
            tmp.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            tmp.replace(self.data_file)

    def load_entries(self) -> list[dict[str, Any]]:
        return self._load_payload()["entries"]

    def _ensure_love_keys(self) -> dict[str, Any]:
        payload = self._load_payload()
        keys = payload.get("loveKeys")
        if not isinstance(keys, dict) or not keys.get("me") or not keys.get("her"):
            payload["loveKeys"] = _default_love_keys()
            self._save_payload(payload)
            keys = payload["loveKeys"]
        return sanitize_love_keys(keys)

    def get_love_keys_public(self) -> dict[str, Any]:
        """Labels only — never expose passphrase or hash."""
        keys = self._ensure_love_keys()
        return {
            role: {
                "label": slot.get("label", ""),
                "hint": slot.get("hint", ""),
            }
            for role, slot in keys.items()
            if role in ("me", "her") and isinstance(slot, dict)
        }

    def set_love_keys(self, keys: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = self._load_payload()
        raw = keys if keys is not None else _default_love_keys()
        payload["loveKeys"] = sanitize_love_keys(raw)
        self._save_payload(payload)
        return self.get_love_keys_public()

    def verify_passphrase(self, passphrase: str) -> dict[str, Any] | None:
        from wall_auth import normalize_passphrase

        if not normalize_passphrase(passphrase):
            return None
        keys = self._ensure_love_keys()
        for author in ("me", "her"):
            slot = keys.get(author)
            if not isinstance(slot, dict):
                continue
            stored = slot.get("passphraseHash") or ""
            if check_passphrase_hash(passphrase, stored):
                label = AUTHOR_DISPLAY_ME if author == "me" else AUTHOR_DISPLAY_HER
                return {
                    "author": author,
                    "label": label,
                    "displayName": label,
                }
        return None

    def change_passphrase(self, author: str, current: str, new_passphrase: str) -> None:
        if author not in ("me", "her"):
            raise ValueError("无效身份")
        new_text = validate_new_passphrase(new_passphrase)
        current_text = normalize_passphrase(current)
        payload = self._load_payload()
        keys = self._ensure_love_keys()
        slot = keys.get(author)
        if not isinstance(slot, dict):
            raise ValueError("密钥配置异常")
        stored = str(slot.get("passphraseHash") or "")
        if not check_passphrase_hash(current_text, stored):
            raise ValueError("当前密钥不对")
        other = "her" if author == "me" else "me"
        other_slot = keys.get(other)
        if isinstance(other_slot, dict):
            other_hash = str(other_slot.get("passphraseHash") or "")
            if other_hash and check_passphrase_hash(new_text, other_hash):
                raise ValueError("这把密钥不能和对方相同哦")
        slot["passphraseHash"] = hash_passphrase(new_text)
        slot["passphraseUpdatedAt"] = _iso_now()
        keys[author] = slot
        payload["loveKeys"] = keys
        sessions = prune_sessions(payload.get("sessions") or {})
        for token in list(sessions.keys()):
            meta = sessions.get(token)
            if isinstance(meta, dict) and meta.get("author") == author:
                sessions.pop(token, None)
        payload["sessions"] = sessions
        self._save_payload(payload)

    def create_session(self, identity: dict[str, Any]) -> str:
        token = new_session_token()
        payload = self._load_payload()
        sessions = prune_sessions(payload.get("sessions") or {})
        sessions[token] = {
            "author": identity["author"],
            "label": identity.get("label", ""),
            "displayName": identity.get("displayName", identity.get("label", "")),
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
            if sessions != payload.get("sessions"):
                payload["sessions"] = sessions
                self._save_payload(payload)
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
        return {
            "author": meta.get("author"),
            "label": meta.get("label"),
            "displayName": meta.get("displayName") or meta.get("label"),
        }

    def record_no_click(self, client_ip: str) -> dict[str, Any]:
        today = _today_date()
        ip = str(client_ip or "unknown")[:64]
        payload = self._load_payload()
        analytics = _normalize_analytics(payload.get("analytics"))
        analytics["noByDay"][today] = int(analytics["noByDay"].get(today, 0)) + 1
        analytics["noEvents"].append({"at": _iso_now(), "ip": ip})
        if len(analytics["noEvents"]) > _MAX_NO_EVENTS:
            analytics["noEvents"] = analytics["noEvents"][-_MAX_NO_EVENTS:]
        payload["analytics"] = analytics
        self._save_payload(payload)
        return {"date": today, "todayCount": analytics["noByDay"][today]}

    def no_stats_today(self) -> dict[str, Any]:
        today = _today_date()
        analytics = _normalize_analytics(self._load_payload().get("analytics"))
        return {"date": today, "todayCount": int(analytics["noByDay"].get(today, 0))}

    def record_login(self, client_ip: str, author: str, label: str) -> None:
        ip = str(client_ip or "unknown")[:64]
        payload = self._load_payload()
        analytics = _normalize_analytics(payload.get("analytics"))
        analytics["logins"].append(
            {
                "at": _iso_now(),
                "ip": ip,
                "author": _normalize_author(author),
                "label": str(label or "")[:32],
            }
        )
        if len(analytics["logins"]) > _MAX_LOGIN_EVENTS:
            analytics["logins"] = analytics["logins"][-_MAX_LOGIN_EVENTS:]
        payload["analytics"] = analytics
        self._save_payload(payload)

    def revoke_session(self, token: str | None) -> None:
        if not token:
            return
        payload = self._load_payload()
        sessions = payload.get("sessions") or {}
        if token in sessions:
            sessions.pop(token, None)
            payload["sessions"] = prune_sessions(sessions)
            self._save_payload(payload)

    def save_entries(self, entries: list[dict[str, Any]]) -> None:
        payload = self._load_payload()
        payload["entries"] = [_normalize_entry(e) for e in entries if isinstance(e, dict)]
        self._save_payload(payload)

    def add_entry(
        self,
        author: str,
        text: str,
        attachments: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        text = text.strip()
        files = _normalize_attachments(attachments or [])
        if not text and not files:
            raise ValueError("empty text")
        entry = {
            "id": _new_id(),
            "author": _normalize_author(author),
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
        author: str,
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
            "author": _normalize_author(author),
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
        merged = _merge_entries(payload["entries"], incoming)
        payload["entries"] = merged
        self._save_payload(payload)
        return merged


def _merge_entries(
    existing: list[dict[str, Any]],
    incoming: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    by_id: dict[str, dict[str, Any]] = {}
    for entry in [*existing, *incoming]:
        if not isinstance(entry, dict) or not entry.get("id"):
            continue
        norm = _normalize_entry(entry)
        prev = by_id.get(norm["id"])
        if not prev:
            by_id[norm["id"]] = norm
            continue
        replies: dict[str, dict[str, Any]] = {}
        for r in prev.get("replies", []) + norm.get("replies", []):
            if isinstance(r, dict) and r.get("id"):
                replies[str(r["id"])] = _normalize_reply(r)
        newer = norm if norm["createdAt"] >= prev["createdAt"] else prev
        newer["replies"] = list(replies.values())
        by_id[norm["id"]] = newer
    return list(by_id.values())
