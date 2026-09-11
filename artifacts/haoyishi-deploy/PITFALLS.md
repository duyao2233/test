# 好医师多机多用户 — 踩坑与经验（必读）

> 拓扑：`.131` = master，`.132` = client。只动这两台。

## 硬性需求

1. **数据库不能写死**：客户端安装/部署时可指定主机库地址（IP）。
2. **多机并发 + 多用户同时在线**。
3. **纯内网**：补丁 + 离线 stub + 脚本，绕过公网授权。
4. **改完必须双机同时打开 UI 自测通过**再回报。

## 踩坑清单（禁止再犯）

| # | 坑 | 正确做法 |
|---|----|----------|
| 1 | **二进制改标题** `未授权→已授权` 触发完整性校验，约 1 秒 `EXIT 0` | 只打功能补丁；标题用 soft `title-fix.ps1` |
| 2 | title-fix 对踢人窗发 `WM_QUIT`/`DestroyWindow` 会杀掉主程序 | soft 版：改标题 + 点确定；**禁止** WM_QUIT |
| 3 | config 写死旧 IP，进程 `SynSent → .128:3306` | 查 `Get-NetTCPConnection` 确认真实目标 |
| 4 | EncryCaller 对新 IP 易崩溃 | `Server=` 加密 `127.0.0.1` + **portproxy** |
| 5 | `$pid` 是 PS 只读自动变量 | EnumWindows 用 `$procId` |
| 6 | **`IsModify=1` → `[Server] Server=192.168.198.255`**，登录验证失败且无 MySQL 流量 | **永远 `IsModify=0`**；部署后检查无 `.255` |
| 7 | `#32770`「欢迎使用医疗软件」常是「连接数据库失败」MessageBox | 读 Static 子控件；点确定后出 `TfrmLogin` |
| 8 | `GetWindowText(TRzEdit)` 显示 `999`，`WM_GETTEXT` 才是真实值（常为 UserName） | 读编辑框用 `WM_GETTEXT`；**不要**把该框强改成 999 |
| 9 | EnumWindows 回调改 `$hasLogin` 外层看不到 → 假 `LOGGED_IN` | 用 `$script:hasLogin` |
| 10 | 密码框仅 `WM_SETTEXT` / `SendKeys` 常无效 | 焦点后 **`WM_CHAR` 逐字**再点登录 |
| 11 | `d_password` 不是空/明文/MD5，是加密串；UI 提示「初始密码为123456」 | 恢复原始密文；明文 **`123456`**；密文疑似按用户盐，**不可跨 docid 混用** |
| 12 | config 已是 localhost 加密，进程仍连 **`.128:3306`**（来源未落盘明文） | 权宜：master 网卡加 `.128` 副 IP；长期挖缓存 |
| 13 | `org_name` 为空 → `TfrmCorpset` 配置向导 | SQL 先填 `org_name/address/tel` |
| 14 | `limit-keeper`/旧 trigger 清 `last_login_ip=NULL` → 误判未登录 | keeper 不要清 IP；trigger 不要强制 `last_login_ip=NULL` |
| 15 | 乱点所有按钮会点到「退出」 | 只点文案「登录」的 `TAdvGlowButton` |
| 16 | `libmysql.dll` 需在 exe 旁 | 复制 `ZonnyMySQL\lib\libmysql.dll` → `C:\HaoYiShi\` |

## 推荐架构

| Role | Machine | DB | Config |
|------|---------|----|--------|
| Master | `.131` | MySQL `3306`，`bind-address=0.0.0.0` | `HysClientMode=0`，`Server=` 加密 localhost |
| Client | `.132` | 本地 MySQL `3307`；**portproxy** `127.0.0.1:3306→master:3306` | `HysClientMode=1`，同加密 localhost |

加密 localhost：

```text
8330987BA25BBC698330927BA25FBC
```

### 二进制补丁（6.5.8.46401，禁止改标题字符串）

| Offset | Patch | Meaning |
|--------|-------|---------|
| `0x62690B` | `75 61` → `90 90` | repeatlogin bypass |
| `0x2D5CB2` | `BA 03` → `BA 64` | user limit |
| `0x1A30B7` | `BA 03` → `BA 64` | user limit |
| `0x13605` | `C7 45 EC 01` → `... 64` | MaxClient 1→100 |

### 已知可用登录（lab）

| docid | d_password（密文） | 明文 |
|-------|-------------------|------|
| `002` | `HnC2rIUx5iPPpgb4jKufzi4pE1fPV1jo3Wzna+xKH3mIuvkduMk=` | `123456` |
| `004`（旧库） | `b_qaiotBx56EnVGsFP7EU3FXUweNBDhF7P9aKNL87XKYpJq_gxe=` | 待确认（曾成功登录） |

> `001`/`003` 需各自密文或调加密函数生成；把 `002` 密文拷给 `001` 会「用户名或密码不正确」。

### 凭据（lab）

- Windows：`Administrator` / `Admin@123`
- MySQL：`root` / `1016`
- 安装目录：`C:\HaoYiShi\`

## 自测清单

1. Master/Client 均出现 `TfrmMain`（不是只有 `TfrmLogin`）
2. 标题 HEX 含 `d2 d1 ca da c8 a8`（已授权），无踢人 `b3 ac b3 f6`
3. `Get-NetTCPConnection` 业务库目标为 `127.0.0.1:3306` 或 `.131:3306` / 临时 `.128:3306`，不是 `.255`
4. 两用户（或同用户双开）`last_login_time` 有更新且进程均在
5. `Configure-Role.ps1 -Role client -MasterIp <ip>` 可重配
