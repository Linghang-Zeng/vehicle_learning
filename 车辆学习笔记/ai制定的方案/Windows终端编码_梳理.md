# Windows 终端编码 · 梳理

> 版本 v1.0　日期 2026-12-12
> 背景：在 PyCharm 内置终端里 `cat .gitignore` 中文乱码，排查 4 轮后解决。本文件记录**可复用的诊断路径**，便于以后换机器/重装时一次搞定。

---

## 1. 五层模型：乱码可能发生在任何一层

| 层 | 由谁决定 | 出问题的表现 | 怎么查 |
|---|---|---|---|
| ① 文件字节 | 编辑器保存方式 | — | `Format-Hex file \| Select -First 1` |
| ② git 仓库内部 | git（默认 UTF-8） | — | `git config --get i18n.commitEncoding` |
| ③ git 显示转义 | `core.quotepath` | 文件名显示成 `\346\226\207` | `git config --get core.quotepath` |
| ④ 控制台代码页 | Windows ANSI 代码页 | `cat` 出 `鐜`、`绯荤粺` | `chcp` |
| ⑤ 控制台字体 | 字体是否含 CJK 字形 | 显示成方块 □ | 换字体 |

**判别口诀**：
- 看到 `鐜`、`绯荤粺` 这种"看着像汉字但不认识"的 → **文件是 UTF-8，读取时按 GBK 解码了**（问题在 ④）
- 看到 `\346\226\207` → **git 的 quotepath 没关**（问题在 ③）
- 看到 `□□□` → **字体问题**（问题在 ⑤）

> 关键认知：`鐜` 这些字**都是真实存在的汉字**，是 UTF-8 字节被 GBK 解码的产物。所以**改字体、改显示设置都治不好**——必须让"读取时按 UTF-8 解码"。

---

## 2. 本次问题的真正根因（PyCharm 特有）

**现象**：在 PyCharm 的 Shell path 里填了
`powershell.exe -NoExit -Command "chcp 65001 ..."`，重开终端仍乱码。

**根因**：查进程命令行才看清——

```powershell
Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Select-Object ProcessId, CommandLine | Format-List
```

输出：

```
powershell.exe -NoExit -ExecutionPolicy Bypass -File
  "E:\pycharm\...\plugins\terminal\shell-integrations\powershell\powershell-integration.ps1"
```

**PyCharm 为了注入自己的 `powershell-integration.ps1`，重建了整条命令行，把用户添加的 `-Command` 参数丢弃了。** 所以 Shell path 里加参数这条路在 PyCharm 里走不通。

**转机**：这条命令行里**没有 `-NoProfile`** → 说明 **profile 会正常加载** → 改用 profile 方案即可。

---

## 3. 最终生效的方案

### 3.1 创建并写入 profile

```powershell
New-Item -ItemType Directory -Force -Path (Split-Path $PROFILE) | Out-Null
New-Item -ItemType File -Force -Path $PROFILE | Out-Null
notepad $PROFILE
```

文件路径（PS 5.1）：`C:\Users\<用户>\Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1`

内容：

```powershell
# ===== 统一 UTF-8 终端环境 =====
chcp 65001 > $null
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$PSDefaultParameterValues['Get-Content:Encoding'] = 'utf8'
$PSDefaultParameterValues['Out-File:Encoding']    = 'utf8'
```

### 3.2 把 PyCharm 的 Shell path 改回默认

`Settings → Tools → Terminal → Shell path` = `powershell.exe`

> 留着 `-Command` 只会让人**误以为它生效了**（实际被丢弃），必须清掉。

### 3.3 三个前提条件（缺一不可）

| 条件 | 怎么查 | 本次结果 |
|---|---|---|
| 命令行里**没有** `-NoProfile` | `Get-CimInstance Win32_Process ...` | ✅ 没有 |
| ExecutionPolicy 允许脚本 | `Get-ExecutionPolicy` | ✅ `Bypass` |
| profile 文件**存在** | `Test-Path $PROFILE` | ❌ 原先不存在 → 建了 |

### 3.4 分层验证（不要只测一条）

```powershell
chcp                    # 期望：Active code page: 65001   ← 证明 profile 加载
echo 中文测试            # 期望：中文测试                   ← 证明输出链路
cat .gitignore          # 期望：中文注释正常                ← 证明读取链路
```

---

## 4. 兜底方案（profile 失效时）

| 方案 | 操作 | 代价 |
|---|---|---|
| **A. 系统级 UTF-8** | 设置 → 语言和区域 → 管理语言设置 → 更改系统区域设置 → 勾 "Beta: 使用 Unicode UTF-8 提供全球语言支持" → 重启 | 部分国产老软件/安装程序可能乱码；**可撤回** |
| **B. 换 Git Bash** | PyCharm Shell path 填 `C:\Program Files\Git\bin\bash.exe` | mintty 天生 UTF-8，**零配置零风险**；路径显示成 `/c/Users/...` |

> 工程上 **B 才是成本最低的永久方案**：不依赖 profile 机制、不依赖 PyCharm 版本行为、不受系统设置影响。

---

## 5. 三条纪律

1. **不要为了"消除乱码"去把文件转成 GBK** —— 会把 `.gitignore` 的中文路径规则静默弄失效，比乱码严重得多。
2. **乱码不影响 git 功能** —— `git add/commit/push` 不看显示。仓库里若没有中文文件名，`git status` 根本不会乱码。
3. **commit message 第一行用英文**（如 `feat(lateral): add stanley controller`），正文可中文。这样任何终端下 `git log --oneline` 都可读。

---

## 变更记录

| 版本 | 日期 | 变更 |
|---|---|---|
| v1.0 | 2026-12-12 | 建立：五层模型、PyCharm 丢弃 `-Command` 的根因、profile 方案、兜底方案 |
