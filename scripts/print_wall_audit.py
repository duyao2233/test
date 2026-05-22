#!/usr/bin/env python3
"""Print memorial wall login IPs and 「不会」 clicks (terminal only)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wall_store import WallStore, _today_date, default_data_file  # noqa: E402


def main() -> int:
    store = WallStore(default_data_file())
    payload = store._load_payload()
    analytics = payload.get("analytics") or {}
    today = _today_date()
    no_by_day = analytics.get("noByDay") or {}
    print()
    print("=" * 52)
    print("  纪念墙审计 · 仅终端查看")
    print("=" * 52)
    print(f"  今日（{today}）点「不会」：{no_by_day.get(today, 0)} 次")
    print()
    print("  近期「不会」点击（时间 / IP）")
    for item in reversed(analytics.get("noEvents") or []):
        if isinstance(item, dict):
            print(f"    {item.get('at', '?')}  {item.get('ip', '?')}")
    print()
    print("  近期登录（时间 / IP / 身份）")
    for item in reversed(analytics.get("logins") or []):
        if isinstance(item, dict):
            print(
                f"    {item.get('at', '?')}  {item.get('ip', '?')}  "
                f"{item.get('label', item.get('author', '?'))}"
            )
    print("=" * 52)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
