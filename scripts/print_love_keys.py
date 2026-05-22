#!/usr/bin/env python3
"""Print love wall passphrases to terminal only (never for UI or API)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wall_auth import PASSPHRASE_HER, PASSPHRASE_ME, public_love_key_slots  # noqa: E402


def main() -> int:
    slots = public_love_key_slots()
    print()
    print("=" * 52)
    print("  思念纪念墙 · 爱情密码（仅终端，勿贴到网页）")
    print("=" * 52)
    print(f"  {slots['me']['label']}")
    print(f"    密钥: {PASSPHRASE_ME}")
    print(f"    说明: {slots['me']['hint']}")
    print()
    print(f"  {slots['her']['label']}")
    print(f"    密钥: {PASSPHRASE_HER}")
    print(f"    说明: {slots['her']['hint']}")
    print()
    print("=" * 52)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
