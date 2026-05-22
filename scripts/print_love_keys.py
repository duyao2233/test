#!/usr/bin/env python3
"""Print love wall passphrases to terminal only (never for UI)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wall_store import WallStore, default_data_file  # noqa: E402


def main() -> int:
    store = WallStore(default_data_file())
    keys = store.get_love_keys()
    print()
    print("=" * 52)
    print("  思念纪念墙 · 爱情密码（仅终端，勿贴到网页）")
    print("=" * 52)
    for role in ("me", "her"):
        slot = keys.get(role) or {}
        label = slot.get("label", role)
        phrase = slot.get("passphrase", "")
        hint = slot.get("hint", "")
        print(f"  {label}")
        print(f"    密钥: {phrase}")
        if hint:
            print(f"    说明: {hint}")
        print()
    print("=" * 52)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
