# CarSim 安装结构 · 梳理

> **版本 v1.1**　日期 2026-12-11　性质：**只读分析**，未修改任何文件。
> 目的：厘清 E 盘两份 CarSim 文件夹各自的作用，以及"为什么启动方式不一样"。
> **v1.1 更正**：按安装说明补正启动流程——必须先启动授权管理器 `cslm.exe`，再启动 `CarSim.exe`。v1.0 只写了 `VSLauncher.exe`，是**不完整**的。

---

## 1. 结论：一个是安装介质，一个是实际安装

| | `E:\carsim_2024_1` | `E:\carsim2024.1` |
|---|---|---|
| 体积 | **5.45 GB**（282 个文件） | **10.6 GB**（22,066 个文件） |
| 性质 | **安装源 / 安装包** | **实际安装目录（正在使用的那套）** |
| 子结构 | `carsim2024.1\Carsim2024.1_r222616\`（安装程序）+ `carsim2024.1\CarSim24_Prog\`（补丁文件） | `CarSim2024.1_Prog\`（程序本体 8.22 GB）+ `CarSim2024.1_Data\`（数据库 2.37 GB） |
| 是否被系统认作"已安装" | 否 | **是**（注册表 `InstallLocation` 指向 `...\CarSim2024.1_Prog`） |
| 平时要不要用 | 不需要（一次性） | **每天用的就是它** |

---

## 2. `E:\carsim_2024_1` 内部

```
carsim_2024_1\carsim2024.1\
├── Carsim2024.1_r222616\            ← 官方安装程序
│   ├── Setup_CarSim_2024.1_r222616.exe   456 MB
│   ├── 0.cab ~ 9.cab                     约 4.75 GB
│   └── 3rdParty\
├── CarSim24_Prog\                   ← 补丁（覆盖用）
│   ├── netapi32.dll                      220,672 字节
│   └── Programs\solvers\
└── 请先看文档（十分重要！！！）.txt    ← 安装说明
```

**作用**：这是一套**一次性安装介质**。装完系统就能跑，之后平时不需要它；但重装、换机、修复时要靠它，所以**建议保留，不要删**。

补丁部分：`CarSim24_Prog` 里的 `netapi32.dll` 与已安装目录里的那份**字节数完全相同（220,672 B）、时间戳完全相同（2023-12-13 16:49:12）**，说明补丁**已经打上**，不需要再覆盖一次。

---

## 3. `E:\carsim2024.1` 内部

### 3.1 `CarSim2024.1_Prog\`（程序本体，8.22 GB）

| 文件/目录 | 说明 |
|---|---|
| `VSLauncher.exe` + `VSLauncher.ini` | **官方启动器**。ini 里写着：先检查 LabWindows/CVI 运行时（`Resources\RTE\CVI_RTE.msi`、`cvi rte.dll` ≥ 15.0.1.240），再拉起 `LAUNCH_APP=CarSim.exe` |
| `CarSim.exe`（7.47 MB） | 32 位 GUI 主程序 |
| `CarSim_64.exe`（8.16 MB） | 64 位 GUI 主程序 |
| `MSCLIC_SSQ.lic` | license 文件（node-lock，绑定本机） |
| `version.txt` | `Version=2024.1 Build=222616` ← **判断版本以这个为准** |
| `Help\` | 官方文档：`Guides\CarSim_Quick_Start.pdf`、`Screens\`（50 份界面说明）、`Manuals\`（VS_Math_Models、VehicleSim_Browser 等） |
| `Programs\` | 求解器（`solvers\`）、Python API（`vs.py`）、`VsVisualizer`、`ConTEXT`、`HIL` |
| `Resources\` | 运行时、扩展（TameTire / MFTyre）、示例模板（`.cpar` 数据库压缩包） |
| `SGUI_LIB\` | GUI 库资源 |

> `CarSim.exe` 的 FileVersion 显示 `2022.0`，这是 GUI 内核的版本戳，**不代表装的不是 2024.1**；以 `version.txt` 的 `2024.1 / 222616` 为准。

### 3.2 `CarSim2024.1_Data\`（数据库，2.37 GB）

这是 CarSim 的「工程数据仓库」，共 30 个分类目录：

```
Vehicles  Tires  Roads  Procedures  Events  Control  Brakes  Steering
Suspensions  Powertrain  Engine_Mounts  Hitches  Payloads  Aerodynamics  Wind
Animator  Plot  IO_Channels  Calculator  Models  Generic  Extensions
Sensors_Traffic  Scene_Import  Tire_Tester  Configuration  Preferences
Runs  Results  Output  Log  Batch
```

其中 **`Runs` / `Results` / `Output` / `Log` / `Batch` 是运行期会写入的目录**——你以后每跑一次仿真，结果都落在 `Results`/`Output` 下，运行记录落在 `Runs`/`Log` 下。这也解释了为什么 `_Data` 的最后修改时间（2026-07-20）晚于 `_Prog`（2026-07-18）。

---

## 4. 启动方式（**按安装说明更正**）

> ⚠ 本节 v1.1 更正：初版（v1.0）只写了 `VSLauncher.exe`，**漏掉了必须先启动的授权管理器 `cslm.exe`**。以下以安装说明为准。

### 4.1 正确的启动顺序：两步

```
第 1 步：E:\carsim2024.1\CarSim2024.1_Prog\Programs\cslm.exe      ← 授权管理器，必须先启动
第 2 步：E:\carsim2024.1\CarSim2024.1_Prog\CarSim.exe             ← 主程序
```

**依据**：安装说明明确要求先启动 `cslm.exe` 再启动 `CarSim.exe`。`cslm.exe` 实测存在：

| 文件 | 大小 | 日期 |
|---|---|---|
| `Programs\cslm.exe` | 8.65 MB | 2024-03-11 |

**要点**：`cslm.exe` 是**授权管理程序**，CarSim 启动时要向它取 license。所以**顺序不能反**——先 CarSim 后 cslm，会直接报授权错误。

> **我不确定的部分**：`cslm.exe` 启动后是"常驻窗口"还是"后台进程"、有没有"启动服务"按钮，这些我没有实测，**请以你实际看到的为准**；如果它需要保持运行，那就别关。

### 4.2 `CarSim.exe` 与 `CarSim_64.exe` 的关系

| 文件 | 大小 | 位数 |
|---|---|---|
| `CarSim.exe` | 7.47 MB | 32 位 |
| `CarSim_64.exe` | 8.16 MB | 64 位 |

单独跑仿真：两者结果一致，用哪个都行。
**与 Simulink 联仿**：必须用 64 位（详见 §4.4）。

### 4.3 `VSLauncher.exe` 是什么（补充说明，不是必需入口）

`VSLauncher.ini` 内容：

```
LAUNCH_APP=CarSim.exe                    ← 最终拉起的主程序
CVIDLL=cvirte.dll                        ← 先检查 CVI 运行时
CVIDLL_VERSION_MIN=15.0.1.240
CVIDLL_SOURCE_MSI=Resources\RTE\CVI_RTE.msi
```

它的职责是「检查 LabWindows/CVI 运行时 → 缺了就就地修复 → 再拉起 CarSim.exe」。

> **推测（未验证）**：`VSLauncher.exe` **不会**替你启动 `cslm.exe`。所以即使从它进，前面那一步 license 管理器仍然要自己先开。遇到"运行时检查通过但进不去主程序"时，先回头确认 `cslm.exe` 在不在运行。

### 4.4 ⚠ 位数问题（联仿 Simulink 时的硬门槛）

你的 MATLAB R2024b 是 **64 位**，而 64 位 MATLAB **只能加载 64 位 DLL**。所以：

- 单独跑 CarSim：32/64 位都行
- **与 Simulink 联合仿真（T0.5 / T1.5）**：必须走 64 位那一套，否则 S-Function 报类型/位宽错误
- 排错顺序：**先查位数，再查路径**

### 4.5 `Programs\` 里其他 exe 是干什么的（备查）

| 文件 | 作用 |
|---|---|
| `cslm.exe` | 授权管理器（启动第 1 步） |
| `cs-lm-cli.exe`、`HostID.exe`、`LicUtility.exe`、`lmstat.exe`、`lmborrow.exe`、`lmremove.exe` | 授权工具链（查看 host ID、查询授权状态等）。**平时不用碰** |
| `VS_SolverWrapper_CLI_32.exe` / `_64.exe` | 命令行求解器包装器，批量跑工况时可能用到 |
| `VsVisualizer\VsVisualizer.exe` | 三维动画窗口（结果区） |
| `VsSceneBuilder\VsSceneBuilder.exe` | 三维场景构建工具 |
| `ConTEXT\ConTEXT.exe` | 自带文本编辑器 |
| `unzip.exe` / `unrar.exe` / `zip.exe` | 解压/压缩小工具，CarSim 内部调用 |

---

## 5. 三条操作纪律（避免踩坑）

| # | 纪律 | 原因 |
|---|---|---|
| 1 | **不要移动或重命名 `E:\carsim2024.1`** | `MSCLIC_SSQ.lic` 是 node-lock（绑定本机与路径），注册表里的安装位置也指向这里；挪动后可能直接启动失败 |
| 2 | **不要把 `CarSim2024.1_Data` 在两个目录之间互拷** | 里面存着你的 `Runs`/`Results`/`Output`，互拷会把结果与配置搞混 |
| 3 | **`_Prog` 里的文件不要手改** | 那 8.22 GB 是程序本体；要改配置应通过 GUI 的 Preferences / 数据屏幕，而不是编辑文件 |

---

## 6. 关于来源（一句话，不展开）

`E:\carsim_2024_1` 里带有非官方的补丁文件，说明这套软件不是从 MathWorks 官方渠道授权获取的。按项目规则 `AGENTS.md` R7，**我不会协助任何绕过授权的操作**，这条不讨论。

实际层面的两点提醒：

1. **学习与研究本身不受影响**——你现在只是用它跑仿真、产出来做理解。
2. **但凡涉及成果署名**（课程报告、毕设、复试材料、论文），建议使用**学校正版授权**的软件；研究生阶段学校通常有正版。这不是道德说教，而是"作品集里说不清工具来源"确实会被扣分。
