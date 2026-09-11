# Windows 宿主机续做手册

> 本 Linux cloud **无法**访问 `192.168.198.x`，也无 self-hosted worker。  
> 请在 **能 ping 通 .131/.132 的 Windows 宿主机**（Cursor Desktop / `cursor worker start`）打开本分支后按序执行。

## 0. 同步 kit 到 guest

```powershell
# 在宿主机 clone/pull 本分支后：
$src = '...\artifacts\haoyishi-deploy'
# 复制到两台 guest（可用 PsExec / 共享盘）
copy $src\Configure-Role.ps1 \\guest\C$\HaoYiShi\offline-auth\
robocopy $src\bundle C:\HaoYiShi\offline-auth /E
```

在每台 guest：

```powershell
cd C:\HaoYiShi\offline-auth
.\install-offline-auth.ps1
.\start-keepers.cmd
```

## 1. 再验双机同账号（回归）

```powershell
# Master / Client 各执行（交互桌面）：
PsExec \\192.168.198.131 -u Administrator -p Admin@123 -i 1 powershell -NoProfile -ExecutionPolicy Bypass -File C:\HaoYiShi\offline-auth\cb.ps1
PsExec \\192.168.198.132 -u Administrator -p Admin@123 -i 1 powershell -NoProfile -ExecutionPolicy Bypass -File C:\HaoYiShi\offline-auth\cb.ps1
```

期望：双机 `TfrmMain`；`dump2.ps1` 见 `last_login_time` 更新；TCP 无 `.255`。

## 2. 挖 `.128` 来源

在 **client 与 master** 各跑：

```powershell
.\hunt-128.ps1 -InstallRoot C:\HaoYiShi
```

把命中路径贴回对话。若仍无明文：保持 master 副 IP `.128`，继续项 3。

## 3. 多用户密文（001/003）

已知：`002` 密文不可拷给他人。优先：

1. UI 用 `002`/`123456` 登录后，在软件里把 `001`/`003` 密码改为 `123456`，再 `SELECT docid,d_password FROM doctor`。
2. 或跑 `capture-password-ciphers.ps1` 记录改密前后差分。
3. 双机分别用不同 docid 跑 `cb.ps1 -UserName 001` / `003`。

## 4. 稳定标题「已授权」

```powershell
# keepers 已含 title-fix；若仍显示未授权：
powershell -NoProfile -ExecutionPolicy Bypass -File .\title-fix.ps1 -Once
.\dump2.ps1   # TITLE_GBK_HEX 应含 d2 d1 ca da c8 a8
```

禁止二进制改标题字符串。

## 5. Triggers

```powershell
mysql -uroot -p1016 hys -e "SHOW TRIGGERS LIKE 'doctor'\G"
# 编辑 fix-doctor-triggers.sql 后，用 localhost socket 的 root 执行（避免 root@127.0.0.1 无 TRIGGER）
```

## 完成标准

- [ ] 双机不同用户 `TfrmMain` 并存
- [ ] 标题 soft「已授权」
- [ ] `.128` 有根因说明或明确「仅副 IP 权宜」
- [ ] `last_login_ip` 不被 trigger/keeper 清空
