#!/usr/bin/env python3
"""Set or ensure memorial wall passphrases (hashed on disk; plaintext only shown here)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from wall_auth import PASSPHRASE_HER, PASSPHRASE_ME, public_love_key_slots  # noqa: E402
from wall_store import (  # noqa: E402
    WallStore,
    apply_default_love_keys,
    default_data_file,
    ensure_love_keys,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Memorial wall love keys")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Reset to initial passphrases (永远爱你小薛 / 永远爱你小杜)",
    )
    args = parser.parse_args()
    store = WallStore(default_data_file())
    if args.force:
        apply_default_love_keys(store)
        print("Reset to initial love keys (hash only on disk):")
    else:
        ensure_love_keys(store)
        print("Ensured love keys exist (unchanged if already set):")
    slots = public_love_key_slots()
    print(f"  {slots['me']['label']}: {PASSPHRASE_ME}")
    print(f"  {slots['her']['label']}: {PASSPHRASE_HER}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
