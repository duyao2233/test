"""小薛私人空间附件（独立目录与 API）。"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from her_vault_store import HerVaultStore, _iso_now, _new_id
from wall_uploads import (
    FILE_ID_RE,
    MAX_FILE_BYTES,
    MAX_UPLOADS_PER_MINUTE,
    RATE_WINDOW_SEC,
    _safe_ext,
    parse_multipart,
)
from wall_uploads import UploadStore as _WallUploadStore

PERSISTENT_UPLOADS_DIR = Path("/root/data/her_vault_uploads")
DEFAULT_UPLOADS_DIR = Path(__file__).resolve().parent / "data" / "her_vault_uploads"


def default_uploads_dir() -> Path:
    if PERSISTENT_UPLOADS_DIR.parent.is_dir():
        return PERSISTENT_UPLOADS_DIR
    return DEFAULT_UPLOADS_DIR


class HerVaultUploadStore(_WallUploadStore):
    def __init__(self, vault_store: HerVaultStore, uploads_dir: Path | None = None) -> None:
        self.wall_store = vault_store  # rate limit uses _load_payload sessions
        self.uploads_dir = (uploads_dir or default_uploads_dir()).resolve()
        self.uploads_dir.mkdir(parents=True, exist_ok=True)

    def check_rate_limit(self, session_token: str, new_count: int) -> None:
        if not session_token or new_count <= 0:
            return
        payload = self.wall_store._load_payload()
        sessions = payload.get("sessions") or {}
        meta = sessions.get(session_token)
        if not isinstance(meta, dict):
            raise ValueError("请先输入私人空间密码")
        times = self._prune_upload_times(list(meta.get("uploadTimes") or []))
        if len(times) + new_count > MAX_UPLOADS_PER_MINUTE:
            raise ValueError(
                f"上传太频繁啦，一分钟最多 {MAX_UPLOADS_PER_MINUTE} 个文件，请稍后再试",
            )

    def save_file(self, filename: str, mime: str, data: bytes) -> dict[str, Any]:
        self.validate_file(filename, mime, data)
        import mimetypes

        ext = _safe_ext(filename) or mimetypes.guess_extension(mime) or ""
        file_id = f"f-{_new_id()}"
        path = self.uploads_dir / f"{file_id}{ext}"
        path.write_bytes(data)
        return {
            "id": file_id,
            "name": filename[:200],
            "mime": mime[:120],
            "size": len(data),
            "url": f"/api/her-vault/files/{file_id}",
            "createdAt": _iso_now(),
        }
