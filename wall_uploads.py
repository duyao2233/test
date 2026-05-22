"""Memorial wall file uploads: persistence, size limits, rate limits."""

from __future__ import annotations

import cgi
import mimetypes
import re
import time
from io import BytesIO
from pathlib import Path
from typing import Any

from wall_store import _iso_now, _new_id

ROOT = Path(__file__).resolve().parent
PERSISTENT_UPLOADS_DIR = Path("/root/data/wall_uploads")
DEFAULT_UPLOADS_DIR = ROOT / "data" / "wall_uploads"

MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_UPLOADS_PER_MINUTE = 5
RATE_WINDOW_SEC = 60

FILE_ID_RE = re.compile(r"^[a-zA-Z0-9._-]{8,80}$")

BLOCKED_EXTENSIONS = {
    ".exe",
    ".bat",
    ".cmd",
    ".sh",
    ".php",
    ".html",
    ".htm",
    ".js",
    ".mjs",
    ".jar",
    ".dll",
    ".so",
    ".dmg",
    ".app",
}

ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".bmp",
    ".heic",
    ".heif",
    ".pdf",
    ".txt",
    ".md",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
    ".zip",
    ".rar",
    ".7z",
    ".mp3",
    ".mp4",
    ".m4a",
    ".wav",
    ".csv",
    ".json",
}


def default_uploads_dir() -> Path:
    if PERSISTENT_UPLOADS_DIR.parent.is_dir():
        return PERSISTENT_UPLOADS_DIR
    return DEFAULT_UPLOADS_DIR


def _safe_ext(name: str) -> str:
    ext = Path(name).suffix.lower()
    if not ext or len(ext) > 12:
        return ""
    if not re.match(r"^\.[a-z0-9]+$", ext):
        return ""
    return ext


def _is_image_mime(mime: str) -> bool:
    return mime.startswith("image/")


def parse_multipart(content_type: str | None, body: bytes) -> tuple[str, list[dict[str, Any]]]:
    """Return (text, list of {filename, mime, data})."""
    if not content_type or "multipart/form-data" not in content_type.lower():
        return "", []
    if len(body) > MAX_FILE_BYTES * 6 + 512_000:
        raise ValueError("payload too large")

    environ = {
        "REQUEST_METHOD": "POST",
        "CONTENT_TYPE": content_type,
        "CONTENT_LENGTH": str(len(body)),
    }
    fs = cgi.FieldStorage(fp=BytesIO(body), environ=environ, keep_blank_values=True)

    text = ""
    if fs.getvalue("text") is not None:
        raw = fs.getvalue("text")
        if isinstance(raw, bytes):
            text = raw.decode("utf-8", errors="replace")
        else:
            text = str(raw)

    files: list[dict[str, Any]] = []
    if fs.list is None:
        return text.strip(), files

    for item in fs.list:
        if not item.name or item.name != "files":
            continue
        if not getattr(item, "filename", None):
            continue
        data = item.file.read() if item.file else b""
        filename = Path(item.filename).name
        mime = item.type or mimetypes.guess_type(filename)[0] or "application/octet-stream"
        files.append({"filename": filename, "mime": mime, "data": data})
    return text.strip(), files


class UploadStore:
    def __init__(self, wall_store: Any, uploads_dir: Path | None = None) -> None:
        self.wall_store = wall_store
        self.uploads_dir = (uploads_dir or default_uploads_dir()).resolve()
        self.uploads_dir.mkdir(parents=True, exist_ok=True)

    def _prune_upload_times(self, times: list[float]) -> list[float]:
        cutoff = time.time() - RATE_WINDOW_SEC
        return [t for t in times if t >= cutoff]

    def check_rate_limit(self, session_token: str, new_count: int) -> None:
        if not session_token or new_count <= 0:
            return
        payload = self.wall_store._load_payload()
        sessions = payload.get("sessions") or {}
        meta = sessions.get(session_token)
        if not isinstance(meta, dict):
            raise ValueError("请先解锁纪念墙")
        times = self._prune_upload_times(list(meta.get("uploadTimes") or []))
        if len(times) + new_count > MAX_UPLOADS_PER_MINUTE:
            raise ValueError(
                f"上传太频繁啦，一分钟最多 {MAX_UPLOADS_PER_MINUTE} 个文件，请稍后再试",
            )

    def record_uploads(self, session_token: str, count: int) -> None:
        if not session_token or count <= 0:
            return
        payload = self.wall_store._load_payload()
        sessions = payload.get("sessions") or {}
        meta = sessions.get(session_token)
        if not isinstance(meta, dict):
            return
        times = self._prune_upload_times(list(meta.get("uploadTimes") or []))
        now = time.time()
        times.extend([now] * count)
        meta["uploadTimes"] = times[-MAX_UPLOADS_PER_MINUTE * 3 :]
        sessions[session_token] = meta
        payload["sessions"] = sessions
        self.wall_store._save_payload(payload)

    def validate_file(self, filename: str, mime: str, data: bytes) -> None:
        if not data:
            raise ValueError("文件是空的")
        if len(data) > MAX_FILE_BYTES:
            raise ValueError(f"单个文件不能超过 {MAX_FILE_BYTES // (1024 * 1024)}MB")
        ext = _safe_ext(filename)
        if ext in BLOCKED_EXTENSIONS:
            raise ValueError("不支持该类型文件")
        if ext and ext not in ALLOWED_EXTENSIONS:
            raise ValueError("不支持该类型文件，可换图片或常见文档试试")
        if _is_image_mime(mime) and ext not in {
            ".jpg",
            ".jpeg",
            ".png",
            ".gif",
            ".webp",
            ".bmp",
            ".heic",
            ".heif",
            "",
        }:
            if ext not in ALLOWED_EXTENSIONS:
                raise ValueError("图片格式不支持")

    def save_file(self, filename: str, mime: str, data: bytes) -> dict[str, Any]:
        self.validate_file(filename, mime, data)
        ext = _safe_ext(filename) or mimetypes.guess_extension(mime) or ""
        file_id = f"f-{_new_id()}"
        disk_name = f"{file_id}{ext}"
        path = self.uploads_dir / disk_name
        path.write_bytes(data)
        return {
            "id": file_id,
            "name": filename[:200],
            "mime": mime[:120],
            "size": len(data),
            "url": f"/api/wall/files/{file_id}",
            "createdAt": _iso_now(),
        }

    def resolve_file_path(self, file_id: str) -> Path | None:
        if not FILE_ID_RE.match(file_id):
            return None
        for path in self.uploads_dir.glob(f"{file_id}.*"):
            if path.is_file():
                try:
                    path.resolve().relative_to(self.uploads_dir)
                except ValueError:
                    return None
                return path
        direct = self.uploads_dir / file_id
        if direct.is_file():
            return direct
        return None

    def process_uploads(
        self,
        session_token: str,
        files: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        if not files:
            return []
        self.check_rate_limit(session_token, len(files))
        saved: list[dict[str, Any]] = []
        for item in files:
            meta = self.save_file(
                str(item.get("filename") or "file"),
                str(item.get("mime") or "application/octet-stream"),
                item.get("data") or b"",
            )
            saved.append(meta)
        self.record_uploads(session_token, len(saved))
        return saved
