"""Memorial wall auth: hashed passphrases + opaque session tokens (never store plaintext keys)."""

from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
import time
import unicodedata
from pathlib import Path
from typing import Any

COOKIE_NAME = "wall_session"
SESSION_HEADER = "X-Wall-Session"
SESSION_TTL_SEC = 30 * 86400  # 30 days
SESSION_TOUCH_INTERVAL = 3600  # extend at most once per hour

# Canonical passphrases (terminal / set_love_keys only — not written to API responses)
PASSPHRASE_ME = "永远爱你小薛"
PASSPHRASE_HER = "永远爱你小杜"

AUTHOR_DISPLAY_ME = "小杜"
AUTHOR_DISPLAY_HER = "小薛"


def _read_secret_file(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def auth_secret() -> bytes:
    raw = os.environ.get("WALL_AUTH_SECRET", "").strip()
    if not raw:
        env_file = os.environ.get("WALL_AUTH_SECRET_FILE", "").strip()
        candidates: list[Path] = []
        if env_file:
            candidates.append(Path(env_file))
        data_dir = os.environ.get("WALL_DATA_DIR", "/root/data").strip() or "/root/data"
        candidates.append(Path(data_dir) / "wall_auth.secret")
        candidates.append(Path(__file__).resolve().parent / "data" / "wall_auth.secret")
        for path in candidates:
            raw = _read_secret_file(path)
            if raw:
                break
    if not raw:
        raw = "love-wall-dev-secret-change-in-production"
    return raw.encode("utf-8")


PASSPHRASE_MIN_LEN = 2
PASSPHRASE_MAX_LEN = 128


_INVISIBLE_RE = re.compile(r"[\u200b-\u200d\u2060\ufeff]")
_FULLWIDTH_ASCII_TRANS = str.maketrans(
    "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ"
    "ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ"
    "０１２３４５６７８９",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "abcdefghijklmnopqrstuvwxyz"
    "0123456789",
)


def normalize_passphrase(passphrase: str) -> str:
    text = unicodedata.normalize("NFC", str(passphrase or ""))
    text = _INVISIBLE_RE.sub("", text).strip()
    return text


def classify_passphrase_script(passphrase: str) -> str:
    """Return zh | en | mixed | other for logging / client hints."""
    text = normalize_passphrase(passphrase)
    if not text:
        return "empty"
    has_cjk = any("\u4e00" <= ch <= "\u9fff" for ch in text)
    has_latin = any("A" <= ch <= "Z" or "a" <= ch <= "z" for ch in text)
    if has_cjk and has_latin:
        return "mixed"
    if has_cjk:
        return "zh"
    if has_latin:
        return "en"
    return "other"


def passphrase_verify_candidates(passphrase: str) -> list[str]:
    """Build equivalent forms (NFC/NFKC, full-width Latin/digits) for verify."""
    base = normalize_passphrase(passphrase)
    if not base:
        return []
    seen: set[str] = set()
    out: list[str] = []

    def add(value: str) -> None:
        v = value.strip()
        if v and v not in seen:
            seen.add(v)
            out.append(v)

    add(base)
    nfkc = unicodedata.normalize("NFKC", base)
    add(nfkc)
    fw = nfkc.translate(_FULLWIDTH_ASCII_TRANS)
    add(fw)
    return out


def validate_new_passphrase(passphrase: str) -> str:
    """Allow Chinese, English, digits, and common symbols; block control chars."""
    text = normalize_passphrase(passphrase)
    if len(text) < PASSPHRASE_MIN_LEN:
        raise ValueError(f"新密码至少 {PASSPHRASE_MIN_LEN} 个字符")
    if len(text) > PASSPHRASE_MAX_LEN:
        raise ValueError(f"新密码过长（最多 {PASSPHRASE_MAX_LEN} 个字符）")
    for ch in text:
        if ord(ch) < 32:
            raise ValueError("密码不能包含换行等不可见字符")
    return text


def hash_passphrase(passphrase: str) -> str:
    text = normalize_passphrase(passphrase)
    return hmac.new(auth_secret(), text.encode("utf-8"), hashlib.sha256).hexdigest()


def verify_passphrase(passphrase: str, stored_hash: str) -> bool:
    if not stored_hash:
        return False
    try:
        for candidate in passphrase_verify_candidates(passphrase):
            expected = hash_passphrase(candidate)
            if hmac.compare_digest(expected, stored_hash):
                return True
        return False
    except (TypeError, ValueError):
        return False


def public_love_key_slots() -> dict[str, dict[str, str]]:
    return {
        "me": {
            "label": "小杜的心动密钥",
            "hint": "小杜用这把钥匙",
        },
        "her": {
            "label": "小薛的心动密钥",
            "hint": "小薛用这把钥匙",
        },
    }


def default_love_keys_hashed() -> dict[str, Any]:
    slots = public_love_key_slots()
    return {
        "me": {
            **slots["me"],
            "passphraseHash": hash_passphrase(PASSPHRASE_ME),
        },
        "her": {
            **slots["her"],
            "passphraseHash": hash_passphrase(PASSPHRASE_HER),
        },
    }


def sanitize_love_keys(keys: dict[str, Any]) -> dict[str, Any]:
    """Remove plaintext passphrase; ensure passphraseHash exists."""
    out: dict[str, Any] = {}
    defaults = default_love_keys_hashed()
    for role in ("me", "her"):
        slot = keys.get(role) if isinstance(keys.get(role), dict) else {}
        merged = {**defaults[role], **slot}
        plain = merged.pop("passphrase", None)
        if plain and not merged.get("passphraseHash"):
            merged["passphraseHash"] = hash_passphrase(str(plain))
        merged.pop("passphrase", None)
        out[role] = merged
    return out


def parse_cookie(header: str, name: str = COOKIE_NAME) -> str | None:
    if not header:
        return None
    prefix = name + "="
    for part in header.split(";"):
        part = part.strip()
        if part.startswith(prefix):
            token = part[len(prefix) :].strip()
            return token if len(token) >= 16 else None
    return None


def cookie_secure_enabled() -> bool:
    """Default off for HTTP :8080; set WALL_COOKIE_SECURE=1 behind HTTPS only."""
    return os.environ.get("WALL_COOKIE_SECURE", "").strip().lower() in (
        "1",
        "true",
        "yes",
        "on",
    )


def cookie_max_age() -> int:
    return SESSION_TTL_SEC


def prune_sessions(sessions: dict[str, Any]) -> dict[str, Any]:
    now = time.time()
    kept: dict[str, Any] = {}
    for token, meta in sessions.items():
        if not isinstance(meta, dict):
            continue
        exp = float(meta.get("exp") or 0)
        if exp > now:
            kept[token] = meta
    return kept


def new_session_token() -> str:
    return secrets.token_urlsafe(32)
