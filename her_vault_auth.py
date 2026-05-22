"""小薛私人空间：单密码鉴权（哈希存储，可改密）。"""

from __future__ import annotations

from wall_auth import (
    hash_passphrase,
    new_session_token,
    parse_cookie,
    prune_sessions,
)

COOKIE_NAME = "her_vault_session"
SESSION_HEADER = "X-Her-Vault-Session"
SESSION_TTL_SEC = 30 * 86400
SESSION_TOUCH_INTERVAL = 3600

# 初始密码（仅终端脚本输出，勿写入公开页面）
INITIAL_PASSWORD = "小薛的月光匣子"

DISPLAY_NAME = "小薛"


def verify_password(passphrase: str, stored_hash: str) -> bool:
    from wall_auth import verify_passphrase

    return verify_passphrase(passphrase, stored_hash)
