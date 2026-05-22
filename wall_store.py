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

ROOT = Path(__file__).resolve().parent
PERSISTENT_DATA_DIR = Path("/root/data")
DEFAULT_DATA_FILE = ROOT / "data" / "wall.json"

_ME_WORDS = (
    "晚风", "心动", "慢慢", "喜欢你", "星河", "告白", "靠近", "温柔", "余生", "秘密",
)
_HER_WORDS = (
    "小薛", "双马尾", "晚霞", "莫文蔚", "便签", "纪念", "月光", "偏爱", "欢喜", "答应",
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


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _normalize_author(author: str) -> str:
    return "her" if author == "her" else "me"


def _new_id() -> str:
    return f"{int(time.time() * 1000)}-{int(time.time() * 1_000_000) % 1_000_000:06d}"


def _iso_now() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _make_passphrase(pool: tuple[str, ...]) -> str:
    return f"{random.choice(pool)}{random.choice(pool)}·{random.choice(_SUFFIX)}"


def _default_love_keys() -> dict[str, Any]:
    return {
        "me": {
            "passphrase": _make_passphrase(_ME_WORDS),
            "label": "我的心动密钥",
            "hint": "写纸条的人用这把钥匙",
        },
        "her": {
            "passphrase": _make_passphrase(_HER_WORDS),
            "label": "小薛的心动密钥",
            "hint": "小薛用这把钥匙",
        },
    }


def _normalize_reply(raw: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": str(raw.get("id") or _new_id()),
        "author": _normalize_author(str(raw.get("author", "me"))),
        "text": str(raw.get("text", ""))[:800],
        "createdAt": str(raw.get("createdAt") or _iso_now()),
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
        "replies": [_normalize_reply(r) for r in replies if isinstance(r, dict)],
    }


class WallStore:
    def __init__(self, data_file: Path | None = None) -> None:
        self.data_file = (data_file or default_data_file()).resolve()

    def _load_payload(self) -> dict[str, Any]:
        with _lock:
            if not self.data_file.is_file():
                return {"version": 1, "entries": [], "loveKeys": None}
            try:
                payload = json.loads(self.data_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                payload = {}
            if not isinstance(payload, dict):
                payload = {}
            entries = payload.get("entries")
            if not isinstance(entries, list):
                entries = []
            love_keys = payload.get("loveKeys")
            if not isinstance(love_keys, dict) or not love_keys.get("me") or not love_keys.get("her"):
                love_keys = None
            return {
                "version": 1,
                "updatedAt": payload.get("updatedAt") or _iso_now(),
                "entries": [_normalize_entry(e) for e in entries if isinstance(e, dict)],
                "loveKeys": love_keys,
            }

    def _save_payload(self, payload: dict[str, Any]) -> None:
        love_keys = payload.get("loveKeys")
        if not isinstance(love_keys, dict) or not love_keys.get("me") or not love_keys.get("her"):
            love_keys = _default_love_keys()
        payload = {
            "version": 1,
            "updatedAt": _iso_now(),
            "entries": payload.get("entries") or [],
            "loveKeys": love_keys,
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

    def get_love_keys(self) -> dict[str, Any]:
        payload = self._load_payload()
        keys = payload.get("loveKeys")
        if not isinstance(keys, dict) or not keys.get("me") or not keys.get("her"):
            keys = _default_love_keys()
            payload["loveKeys"] = keys
            self._save_payload(payload)
        return keys

    def verify_passphrase(self, passphrase: str) -> dict[str, Any] | None:
        text = passphrase.strip()
        if not text:
            return None
        keys = self.get_love_keys()
        for author in ("me", "her"):
            slot = keys.get(author)
            if isinstance(slot, dict) and slot.get("passphrase") == text:
                return {
                    "author": author,
                    "label": "我" if author == "me" else "小薛",
                    "displayName": slot.get("label") or ("我" if author == "me" else "小薛"),
                }
        return None

    def save_entries(self, entries: list[dict[str, Any]]) -> None:
        payload = self._load_payload()
        payload["entries"] = [_normalize_entry(e) for e in entries if isinstance(e, dict)]
        self._save_payload(payload)

    def add_entry(self, author: str, text: str) -> dict[str, Any]:
        text = text.strip()
        if not text:
            raise ValueError("empty text")
        entry = {
            "id": _new_id(),
            "author": _normalize_author(author),
            "text": text[:1200],
            "createdAt": _iso_now(),
            "replies": [],
        }
        payload = self._load_payload()
        payload["entries"].append(entry)
        self._save_payload(payload)
        return entry

    def add_reply(self, entry_id: str, author: str, text: str) -> dict[str, Any]:
        if not _id_re.match(entry_id):
            raise KeyError(entry_id)
        text = text.strip()
        if not text:
            raise ValueError("empty text")
        reply = {
            "id": _new_id(),
            "author": _normalize_author(author),
            "text": text[:800],
            "createdAt": _iso_now(),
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
