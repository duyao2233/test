# 好医师多机离线部署 Kit

面向 **6.5.8.46401**，拓扑 **`.131` master / `.132` client**。

## 快速路径（Windows 宿主机 / guest）

```powershell
# 1) 功能补丁（禁止改标题字符串）
cd artifacts\haoyishi-deploy\bundle
.\apply-patches.ps1 -ExePath C:\HaoYiShi\HysClient.exe

# 2) 角色配置（客户端必须 -MasterIp）
cd ..
.\Configure-Role.ps1 -Role master
.\Configure-Role.ps1 -Role client -MasterIp 192.168.198.131

# 3) 安装 offline-auth 并启动 keepers
cd bundle
.\install-offline-auth.ps1 -InstallRoot C:\HaoYiShi
C:\HaoYiShi\offline-auth\start-keepers.cmd

# 4) Org 初始化（避免配置向导）
.\ensure-org.ps1

# 5) 会话桌面登录（交互桌面）
PsExec -i 1 -d powershell -NoProfile -ExecutionPolicy Bypass -File C:\HaoYiShi\offline-auth\cb.ps1
```

## 文档

| 文件 | 内容 |
|------|------|
| [WINDOWS-HANDOFF.md](./WINDOWS-HANDOFF.md) | **宿主机续做步骤（优先读）** |
| [PITFALLS.md](./PITFALLS.md) | 踩坑与硬规则 |
| [STATUS.md](./STATUS.md) | 已证明 / 未完成 |
| [Configure-Role.ps1](./Configure-Role.ps1) | master/client + portproxy + `.128` 权宜 |
| [bundle/](./bundle/) | title-fix / cb / patches / dump / hunt-128 |

## 已知可用账号

- `002` / `123456`（密文见 PITFALLS；不可拷给其他 docid）

## 自测门槛

双机 `TfrmMain` + 非 `.255` 库连接 +（理想）不同用户同时在线。

> Linux cloud **连不上** `192.168.198.x`；续测请在 Windows/VMware NAT 环境。
