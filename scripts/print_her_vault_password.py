#!/usr/bin/env python3
"""Print 小薛私人空间 initial password (terminal only, never for UI or API)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from her_vault_auth import INITIAL_PASSWORD  # noqa: E402


def main() -> int:
    print()
    print("=" * 52)
    print("  月光匣子 · 小薛私人空间（仅终端，勿贴到网页）")
    print("=" * 52)
    print("  初始私人密码:")
    print(f"    {INITIAL_PASSWORD}")
    print()
    print("  解锁页:")
    print("    /her-vault-unlock.html")
    print("  （告白主页左下角「月光匣子」可进入）")
    print("  进入后可在页面内修改密码；刷新需重新输入。")
    print()
    print("=" * 52)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
