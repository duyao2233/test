---
name: haoyishi-multiuser-deploy
description: >-
  Deploy 好医师 6.5.8.46401 multi-machine offline (master/client), portproxy DB,
  binary patches (no title string), soft title-fix, dual-node UI self-test.
  Use when continuing HaoYiShi .131/.132 lab work or rebuilding the offline-auth kit.
---

# 好医师多机多用户离线部署

## 何时用本 skill

- 拓扑：`.131` master + `.132` client（VMware NAT `192.168.198.x`）
- 目标：纯内网、多用户并发、客户端可指定 MasterIp、双机 UI 自测

## 硬规则（违反即失败）

1. **永远 `IsModify=0`**。`IsModify=1` 会写 `[Server] Server=192.168.198.255` → 登录失败且无 MySQL 流量。
2. **禁止**二进制改 GBK「未授权→已授权」（完整性 → ~1s EXIT 0）。标题只用 soft `title-fix.ps1`。
3. **不要**对踢人窗发 `WM_QUIT`/`DestroyWindow`（会杀主进程）。只改标题 + 点确定。
4. **不要**用 EncryCaller 加密新 IP。统一加密 `127.0.0.1` + client **portproxy**。
5. EnumWindows 进程参数用 `$procId`，**禁止** `$pid`（PS 自动变量）。
6. 状态标志用 `$script:hasLogin` 等 script scope。
7. 登录框顶部 `TRzEdit` 显示 GT=999 常是帐套；`WM_GETTEXT` 才是真实值（常为 UserName）——**不要**强写 999。
8. 密码框用 **click + EM_SETSEL + WM_CHAR 逐字**，不要依赖 `WM_SETTEXT`/`SendKeys`。
9. `d_password` 密文疑似按用户盐，**不可跨 docid 拷贝**。
10. `limit-keeper` / triggers **禁止** `last_login_ip=NULL`（会抹掉登录证据）。

## 推荐架构

| Role | Host | MySQL | Config |
|------|------|-------|--------|
| Master | `.131` | `3306`, `bind-address=0.0.0.0` | `HysClientMode=0`, encrypted localhost Server |
| Client | `.132` | local `3307`; portproxy `127.0.0.1:3306 → MasterIp:3306` | `HysClientMode=1`, same encrypted Server |

Encrypted localhost（固定）:

```text
8330987BA25BBC698330927BA25FBC
```

### `.128` 权宜

即使 config 已是 localhost 加密，进程仍可能 `SynSent/Established → 192.168.198.128:3306`（明文来源未落盘）。  
**权宜：** master 网卡加副 IP `192.168.198.128`。长期再挖缓存/注册表。

## 二进制补丁（仅功能，6.5.8.46401）

| Offset | From → To | Meaning |
|--------|-----------|---------|
| `0x62690B` | `75 61` → `90 90` | repeatlogin bypass |
| `0x2D5CB2` | `BA 03` → `BA 64` | user limit |
| `0x1A30B7` | `BA 03` → `BA 64` | user limit |
| `0x13605` | MaxClient `01` → `64` | MaxClient 1→100 |

`libmysql.dll` 必须在 exe 旁：`ZonnyMySQL\lib\libmysql.dll` → `C:\HaoYiShi\`。

## 配置

部署脚本：`artifacts/haoyishi-deploy/Configure-Role.ps1`

```powershell
# Master
.\Configure-Role.ps1 -Role master

# Client（必须指定主机库）
.\Configure-Role.ps1 -Role client -MasterIp 192.168.198.131
```

部署后检查：config **无** `.255`；`IsModify=0`；`[Server] Server=` 为加密 localhost。

## 登录（已验证）

| docid | 明文 | 密文（勿跨用户复用） |
|-------|------|----------------------|
| `002` | `123456` | `HnC2rIUx5iPPpgb4jKufzi4pE1fPV1jo3Wzna+xKH3mIuvkduMk=` |

UI 提示「初始密码为123456」。`001`/`003` 需各自密文。

自动化：guest 上 `C:\HaoYiShi\offline-auth\cb.ps1`，经 **PsExec -i 1** 启动（会话桌面）。

## Org 初始化

`sys_organization.org_name` 为空 → `TfrmCorpset`。先 SQL 填 `org_name/address/tel`，再期望 `TfrmLogin`。

## 自测通过标准

1. 双机均 `TfrmMain`（非仅 `TfrmLogin`）
2. 标题 soft-fix「已授权」（HEX `d2 d1 ca da c8 a8`）；无踢人窗
3. TCP 目标不是 `.255`（允许 `127.0.0.1` / `.131` / 临时 `.128`）
4. `last_login_time` 更新且进程仍在；理想为不同 `usr_id` 各一

## Lab 凭据

- Windows：`Administrator` / `Admin@123`
- MySQL：`root` / `1016`
- Install：`C:\HaoYiShi\`
- Hostnames：`HYS-MASTER` / `HYS-CLIENT`

## 产物路径

- 宿主机续做：`artifacts/haoyishi-deploy/WINDOWS-HANDOFF.md`
- 踩坑：`artifacts/haoyishi-deploy/PITFALLS.md`
- 状态：`artifacts/haoyishi-deploy/STATUS.md`
- 脚本包：`artifacts/haoyishi-deploy/bundle/`（含 `hunt-128.ps1`、`capture-password-ciphers.ps1`）
- 角色配置：`artifacts/haoyishi-deploy/Configure-Role.ps1`

## 环境限制

Linux cloud agent **无法** ping `192.168.198.131/132`，且常无 self-hosted worker。  
VM 操作必须在 Windows 宿主机 / `cursor worker start` 可达 NAT 的机器上执行。按 `WINDOWS-HANDOFF.md` 续做。
