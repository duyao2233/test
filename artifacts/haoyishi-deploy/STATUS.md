# 好与诚实状态

> 更新：2026-09-11（Linux cloud 续写 kit；VM 不可达）

## 已在 Windows/VM 上证明

| 项 | 状态 |
|----|------|
| Master `.131` / Client `.132` 角色与 portproxy | 完成 |
| 功能补丁（repeatlogin / limit / MaxClient） | 完成 |
| 离线 stub + soft title-fix（bundle） | 已部署；标题「已授权」仍不稳定 |
| `IsModify=0` + 加密 localhost Server | 完成 |
| Master 副 IP `.128` 权宜 | 完成（根因未清） |
| Org 字段填好 → 可到 `TfrmLogin` | 完成 |
| 双机同账号 `002`/`123456` → 双 `TfrmMain`，未互踢 | **通过** |
| `Configure-Role -MasterIp` 路径 | 可用 |

## 未完成（需 Windows 宿主机 agent）

1. **挖掉 `.128` 连接来源**（非副 IP 权宜）
2. **`001`/`003` 各自可用密文**，双机不同用户自测
3. **稳定**双机标题 soft-fix「已授权」
4. Doctor triggers：去掉强制 `last_login_ip=NULL`（需 SUPER/正确账号）
5. 将 guest `offline-auth` 与本仓库 bundle 对齐

## 本仓库本轮交付

- `PITFALLS.md` / `STATUS.md` / `README.md` / `WINDOWS-HANDOFF.md`
- `Configure-Role.ps1`
- `.cursor/skills/haoyishi-multiuser-deploy/SKILL.md`
- `bundle/`：title-fix、limit-keeper、cb、dump、apply-patches、install-offline-auth、ensure-org、hunt-128、capture-password-ciphers

## 阻塞

当前 cloud VM **无法**访问 `192.168.198.x`，且无 connected self-hosted worker。  
续做请按 [WINDOWS-HANDOFF.md](./WINDOWS-HANDOFF.md) 在 Windows 宿主机执行，或启动 `cursor worker start` 指向可达 NAT 的机器。
