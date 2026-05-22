#!/usr/bin/env python3
"""Clear memorial wall test entries and 「不会」 click stats (keeps keys & login log)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wall_store import WallStore, default_data_file, _normalize_analytics  # noqa: E402


def clear_upload_orphans(upload_dir: Path, kept_ids: set[str]) -> int:
    if not upload_dir.is_dir():
        return 0
    removed = 0
    for path in upload_dir.iterdir():
        if path.name == ".gitkeep":
            continue
        fid = path.name.split(".", 1)[0]
        if fid.startswith("f-") and fid not in kept_ids:
            path.unlink(missing_ok=True)
            removed += 1
    return removed


def main() -> int:
    data_file = default_data_file()
    store = WallStore(data_file)
    payload = store._load_payload()

    old_entries = len(payload.get("entries") or [])
    analytics = _normalize_analytics(payload.get("analytics"))
    old_no_total = sum(analytics.get("noByDay", {}).values())
    old_no_events = len(analytics.get("noEvents") or [])

    payload["entries"] = []
    analytics["noByDay"] = {}
    analytics["noEvents"] = []
    payload["analytics"] = analytics
    store._save_payload(payload)

    upload_dir = data_file.parent / "wall_uploads"
    if data_file.parent.name == "data" and not (Path("/root/data").is_dir() and data_file.is_relative_to(Path("/root/data"))):
        upload_dir = ROOT / "data" / "wall_uploads"
    if str(data_file).startswith("/root/data"):
        upload_dir = Path("/root/data/wall_uploads")

    removed_files = clear_upload_orphans(upload_dir, set())

    print(f"Data file: {data_file}")
    print(f"Removed {old_entries} wall entries")
    print(f"Cleared 「不会」 stats: {old_no_total} day-count total, {old_no_events} events")
    print(f"Removed {removed_files} orphan upload file(s) from {upload_dir}")
    print("Kept: loveKeys, login log, active sessions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
