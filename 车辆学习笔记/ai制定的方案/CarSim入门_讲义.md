# CarSim 入门 · 讲义

> 版本 v1.0　日期 2026-12-11
> 本讲义按「实测截图 + 官方文档」推进，**不凭记忆写操作步骤**。
> 当前进度：第 1 课完成（界面三区已实测确认），第 2 课待执行。

---

## 第 0 课 · 启动顺序（两步，不能反）

```
第 1 步  E:\carsim2024.1\CarSim2024.1_Prog\Programs\cslm.exe   ← 授权管理器，先启动
第 2 步  E:\carsim2024.1\CarSim2024.1_Prog\CarSim.exe          ← 主程序
```

先开 CarSim 会报授权错误。细节见 `CarSim安装结构_梳理.md` §4。

---

## 第 1 课 · 界面三区（基于实测截图）

打开后默认停在 **`CarSim Run Control`** 屏幕。标题栏写着：

```
[CarSim2024.1_Data] CarSim Run Control: (* - Quick Start Guide Example) : Baseline
   ↑数据根目录              ↑当前屏幕              ↑Run 集合名        ↑当前 Run
```

### 1.1 界面分区（从左到右）

| 区域 | 屏幕上的样子 | 管什么 |
|---|---|---|
| **左栏 · 引用清单** | `Animator: Camera Setup: ...`<br>`Vehicle: Assembly: C-Class, Hatchback`<br>`Procedures: DLC @ 120 km/h (Quick Start)`<br>`Multiple Moving Objects: 1 Driver Preview Point` | **当前 Run 引用了哪些子数据集**。每一行是一个可点击的跳转入口 |
| **中间 · 测试规格**<br>`Simulated Test Specifications` | `Math Model: Ind_Ind`<br>数据集名 `C-Class, Hatchback`<br>`Procedure: DLC @ 120 km/h (Quick Start)` | **决定"用什么车、什么模型、做什么动作"** |
| **中右 · 执行**<br>`Run Control` | `Run Math Model` 按钮<br>`Models:` 下拉<br>`Write all outputs` 勾选框 | **跑仿真**。`Write all outputs` 勾上 = 把所有输出变量都写出来（导出数据的前提） |
| **右 · 结果处理**<br>`Analyze Results (Post Processing)` | `Video` / `Video + Plot` / `Plot` 三个按钮<br>相机 `13 Azm, 9 El, 18 m, No Yaw` | **看结果**：Video=三维动画，Plot=曲线 |
| **底部** | `View: All data for math model & visualizer` | 切换"看到哪些参数"（这个视图只显示 Run Control 相关，不是全部） |

### 1.2 左栏那份"引用清单"很重要

它其实就是 CarSim 的数据结构：**一个 Run = 车 + 轮胎 + 道路 + 工况 + 相机 + 动画对象**。

点清单里的任意一行，就会跳到对应的数据屏幕（`Vehicle` / `Tire_Models` / `roads` / `procedures_and_events`…）。这是 CarSim 里最常用的导航方式——**顺着引用往下钻**。

### 1.3 修正一个我之前的错误假设

我原先以为 **Stop time（仿真时长）在 Run Control 屏幕上**。实测：**没有**。

`Run Control` 屏幕只管"跑哪个模型、写不写输出"；**仿真时长由 `Procedure` 数据集决定**（在 `procedures_and_events` 屏幕里）。这就是为什么这个界面看不到 Stop time——它藏在 `DLC @ 120 km/h (Quick Start)` 这个工况里。

---

## 第 2 课 · 当前这个例子是什么（意外的好消息）

| 项 | 值 |
|---|---|
| Math Model | `Ind_Ind` |
| Vehicle | **C-Class Hatchback**（C 级两厢车） |
| Procedure | **`DLC @ 120 km/h (Quick Start)`** |
| 输出 | `Write all outputs` 已勾选 |

**DLC = Double Lane Change，双移线工况，120 km/h。**

这正是计划里 T2.3 / P1 要用的标准横向操稳工况（对应 ISO 3888-2 双移线）。也就是说：

> 你现在打开的这个默认例子，就是未来「Pure Pursuit / Stanley / LQR 对比」的同一个工况。

**它对我们的价值**：
1. 先看清楚"标准答案"长什么样（官方整车模型在 120 km/h 双移线下怎么走）
2. 以后用自建 2DOF 模型 + 自己的控制器去复现它
3. 两条曲线叠图，误差 <5% 就算 T1.5 过关

---

## 第 3 课 · 第一跑（已完成 ✅）

**实测结果**：`Run Math Model` → `Video + Plot`，三维动画 + 8 张曲线同时出，跑通。

### 3.1 从运行日志里挖到的三条硬事实

日志位置：`E:\carsim2024.1\CarSim2024.1_Data\Results\Run_6cb07365-…\LastRun_log.txt`（每次跑完都会更新）

| 日志原文 | 含义 |
|---|---|
| `Run stopped at t = 6.313. Station limit reached: driver station = 210.009` | **仿真在 t = 6.313 s 结束**；触发条件是"驾驶员走完 210 m"，**不是时间到，而是距离到** |
| `Run started: VS output file = Results\Run_6cb07365-…\LastRun.vsb` | 结果写入 **`LastRun.vsb`**（二进制 VS 格式） |
| `Computational time ratio: RTIME = 0.0415926` | 实耗时间 / 仿真时间 ≈ 0.042 → **比实时快约 24 倍** |

> 动画时间轴上那个 `2.36 / 6.3`，就是「当前播放到 2.36 s，全程 6.313 s」。

### 3.2 曲线读数方法（别靠猜）

1. **鼠标悬停**在曲线上任意一点 → 显示该点数值（最准）
2. 看坐标轴刻度（次之）

> 看截图只能判断**形状与量级**，具体数值以悬停读到的为准。

### 3.3 现象 ↔ 曲线 对照

| 用户观察到的现象 | 曲线上的证据（对应图块） |
|---|---|
| 车身没有明显打滑甩尾、姿态稳 | `Slip Angles` 侧偏角只有约 ±1~2°，轮胎在线性区，未饱和 |
| 车身有一定倾斜 | `Roll Angle of Spring Masses` 约 3° 量级——轿车 0.8 g 侧向加速度下的正常侧倾 |
| 车速稳定 | `Longitudinal Speed (Vxz_Fwd)` 全程约 120 km/h，几乎不变（工况是匀速双移线） |
| 车"走得很准" | `Lateral distance to path` 里 Target 与 Vehicle 两条线几乎重合 → 跟踪误差很小 |

### 3.4 怎么读方向盘转角（本轮补课）

**方向盘转角 → 前轮转角 → 轮胎侧向力 → 侧向加速度 → 横摆角速度 → 轨迹**

这是一条串联的因果链，每一环都在曲线上：

| 图块 | 含义 | 在这条链上的位置 |
|---|---|---|
| `Steering wheel angle` | 方向盘转角 | **最上游**，驾驶员的输入 |
| `Road Wheel Steer Angle; Front` | 前轮转角 | 经转向系统减速，幅值小得多 |
| `Lat. accel. inst. CG. vehicle` | 质心侧向加速度 | 轮胎力产生的结果 |
| `Yaw rate (body-fixed)` | 横摆角速度 | 车身转动的结果 |
| `Lateral distance to path` | 相对路径的横向偏差 | 最终表现 |

**判断控制好坏的三条标准**：
1. **形状相似、时序同步**——后来者跟着前面走、不滞后 → 跟随性好
2. **没有来回震荡**——有超调说明阻尼不足
3. **曲线光滑**——有毛刺说明数值问题或轮胎进入非线性区

**双移线工况下方向盘转角的典型形状**：一个方向的大峰 → 反方向的大峰 → 回到零附近。因为要"向右变道 + 向左变回来"，本质是两次方向相反的转向动作。

### 3.5 一个对后面很重要的判断

侧偏角只有约 ±1~2°（小角度）→ **轮胎工作在线性区、未饱和**。

这意味着：**这个 DLC 120 km/h 工况正好落在 2 自由度线性模型的适用范围内**。所以 T1.5 拿自建 2DOF 模型来叠这个工况，是**能对上的**——如果选了极限工况（比如 0.9 g 以上或低附着路面），线性模型就会对不上，那时才需要魔术公式或 CarSim 整车模型。

---

## 第 4 课 · 导出数据（进行中）

### 4.1 先纠正一个错误（AI 自己的）

我原先说"用 `Programs\VS_TableTool` 把结果导成 CSV"——**方向反了**。扒它的命令行字符串，用法是：

```
-file [file]    Input CSV file used to create the binary table (vsb) output file
```

它是**把 CSV 变成二进制表（.vsb）**，用于自定义轮胎表/查表数据之类的**输入**，不是把仿真结果导成 CSV。

### 4.2 已确认存在的导出功能（来自 `VsVisualizer.exe` 界面字符串）

| 字符串 | 含义 |
|---|---|
| **`Save Output As`** | **导出输出的入口**（名字已确认） |
| `CSV formatted text file (*.csv)\|*.csv` | 文件对话框**原生支持 .csv** |
| `Export to Parsfile` / `Save to Parsfile` | 另存为 CarSim 参数文件 |
| `Save plot image as:` | 把曲线图存成图片 |
| `&Copy` | 复制曲线数据 |
| `Enable/disable including header label to CSV/text data copied via Drag-and-Drop or the system clipboard` | **支持把数据拖到 Excel、或复制成 CSV 文本到剪贴板** |
| `Export Video...` | 导出视频（已在 File 菜单里亲眼看到） |

> **仍未确定**：`Save Output As` 挂在哪个菜单下。`File` 菜单里没有（已实测：Open / New program instance / Reload data / Save as VSRAP package / Export Video / Exit）。最可能在 `Tools`、`Plot`，或 `Data Manager` 窗口里。

### 4.3 三条候选路线（按推荐顺序）

| 路线 | 操作 | 状态 |
|---|---|---|
| **A** | 菜单 `Tools` 或 `Plot` → **`Save Output As`** → 存成 `.csv` | 功能已确认，菜单位置待实测 |
| **B** | 在曲线图上**右键 → Copy**，或直接把曲线数据**拖到 Excel** | 功能已确认（字符串支持），操作待实测 |
| **C** | 菜单里 `Export to Parsfile` | 功能已确认，格式是 CarSim 参数文本，非标准 CSV |

### 4.4 目标格式

最终要落到计划表附录 C 的列名（`t, X, Y, psi, vx, vy, r, ax, ay, delta, beta`）。CarSim 导出的通道名不是这套，需要一步重命名 —— 这就是 **T0.4「统一数据格式」**要干的事，放在拿到 CSV 之后做。

### 4.5 三个菜单已排查完毕（结论：VS Visualizer 没有 CSV 导出）

| 菜单 | 实测内容 | 结论 |
|---|---|---|
| `File` | Open… / New program instance / Reload data / Save as VSRAP package… / **Export Video…** / Exit | 只有视频导出 |
| `Tools` | Multiple Monitor Setup… / Preferences… | 无 |
| `Plot` | Create new Plot / View Predefined Plot >（通道列表） | 无 |
| 曲线右键 | 缩放、十字光标、网格、**Copy plot image to clipboard**、**Save plot image as…**、Add data to plot… | **只导图，不导数据** |

字符串里那个 `Save Output As`，上下文是 `Select Parsfile to process` + `Mechanical Simulation Pars files (*.par)` —— 说明它是**另存为 .par 参数文件**，不是导 CSV。

### 4.6 真正的导出路线（两条）

#### 路线 A：Run Control 的「输出文件类型」——**已实测确认，这才是正解**

勾选 Run Control 上的 **`Show more options on this screen`** 后，下面会多出一个**输出文件类型**下拉框，实测选项为：

| 选项 | 含义 | 何时用 |
|---|---|---|
| `Output: VS 64-bit` | 原生 VS 二进制（64 位求解器） | 默认；做 Simulink 联仿时用这个 |
| `Output: VS 32-bit` | 原生 VS 二进制（32 位） | 一般不用 |
| `Output: ERD 32-bit` | ERD 二进制（Engineering Results Data） | 需要用 ERDConverter 转 CSV/MAT 时 |
| **`Output: Excel CSV`** | **直接写 CSV 文件** | **我们要的** |
| `No output file` | 不写结果文件 | 只做动画预览时 |

**关键认知**：CarSim 没有"导出按钮"，是因为它**在跑仿真的时候就直接把结果写成指定格式的文件**。这解释了前面为什么翻遍 File / Tools / Plot / 右键菜单都找不到导出——**方向从一开始就错了**。

**未知（待验证）**：CSV 具体落在哪个目录（大概率仍是 `Data\Results\Run_<GUID>\`），以及是逗号分隔还是制表符分隔、表头长什么样。

#### 路线 B：ERDConverter 命令行（备用，已确认用法）

### 4.7 导出结果（已成功）

选择 `Output: Excel CSV` 后重跑，结果目录里出现：

| 文件 | 大小 | 内容 |
|---|---|---|
| **`LastRun.csv`** | **2.001 MB** | **691 列 × 253 行 + 1 行表头**（逗号分隔，`Time` 为第一列） |
| `LastRun.vs` | 0.158 MB | 690 通道元数据（JSON） |
| `LastRun.vsb` | — | 本次已不再生成（改为 CSV 输出） |
| `LastRun_log.txt` | 0.02 MB | 运行日志 |

已归档到工作区：**`data/20261212_dlc120.csv`**（2.0 MB）

### 4.8 ⚠ 最大的陷阱：CSV 用的是「显示单位」，不是 SI

CSV 里**没有单位信息**，单位只能从 `LastRun.vs` 的 JSON 元数据里查。实测结果：

| 目标列 | CarSim 通道 | Long Name | CSV 里的单位 | 换算到 SI |
|---|---|---|---|---|
| `t` | `Time` | — | s | ×1 |
| `X` | `Xo` | X coordinate, vehicle origin | m | ×1 |
| `Y` | `Yo` | Y coordinate, vehicle origin | m | ×1 |
| `psi` | `Yaw` | Yaw, vehicle | **deg** | ×π/180 |
| `vx` | `Vx` | Long. speed, inst. CG | **km/h** | **÷3.6** |
| `vy` | `Vy` | Lat. speed, inst. CG | **km/h** | **÷3.6** |
| `r` | `AVz` | Yaw rate (body-fixed), vehicle | **deg/s** | ×π/180 |
| `ax` | `Ax` | Long. accel., inst. CG | **g** | **×9.80665** |
| `ay` | `Ay` | Lat. accel., inst. CG | **g** | **×9.80665** |
| `delta` | `Steer_L1` | Wheel steer L1 | **deg** | ×π/180 |
| `beta` | `Beta` | Slip angle, vehicle | **deg** | ×π/180 |

**这张表就是 T0.4「统一数据格式」的全部内容**：选 11 列 + 按上表换算单位。

### 4.9 本次工况实测数值（DLC @ 120 km/h，C-Class Hatchback）

| 量 | 峰值 / 范围 | 换算 |
|---|---|---|
| 车速 `Vx` | 119.5 ~ 120.3 km/h | ≈ 33.2 m/s 基本恒定 |
| 侧向加速度 `Ay` | **0.787 g** | **7.72 m/s²** |
| 横摆角速度 `AVz` | **25.6 deg/s** | 0.447 rad/s |
| 质心侧偏角 `Beta` | **3.73 deg** | 0.065 rad |
| 方向盘转角 `Steer_SW` | **104.5 deg** | — |
| 前轮转角 `Steer_L1` | **5.39 deg** | 0.094 rad |
| **转向比** | **19.4 : 1** | 104.5 / 5.39（典型乘用车 16~20:1 ✓） |
| 航向角 `Yaw` | −10.6° ~ +10.1° | — |
| 横向位移 `Yo` | −0.21 ~ **3.63 m** | 一个车道宽（3.5 m）✓ |
| 纵向行程 `Xo` | 0 ~ 209.6 m | 与日志"station 210 m"一致 ✓ |
| 采样 | 0.025 s × 253 点 | = 6.300 s |

**物理自洽性抽查**：

- 用 `R = v²/ay` 反推瞬时曲率半径 ≈ (33.2)²/7.72 ≈ **143 m**
- 等速圆周对应横摆角速度 `v/R` ≈ 13.3 deg/s
- 实测峰值 25.6 deg/s ≈ 其 **1.9 倍** → 说明双移线是**强瞬态工况**，峰值不能代替稳态值

### 4.10 修正 AI 早前两处目测错误

| 早前说法（看低分辨率截图） | 实测值 | 差异 |
|---|---|---|
| 方向盘转角峰值"约 8°" | **104.5°** | 差 13 倍——把坐标轴"0"刻度误当成 8 |
| 侧偏角"约 ±1~2°" | **±3.73°** | 大致同量级，但偏小一半 |

> 教训：**图上读数值必须悬停或对照刻度，不能凭形状估**。这也是为什么 T0.4 要写脚本处理，而不是靠眼睛看。

`Programs\ERDConverter.exe` 是格式转换器，从它内部扒出的完整用法：

```
ERDConverter.exe -h -v -b <input filename> -i <config filename>
ERDConverter.exe -s <suffix string> -c -m -a <ALL .par filename>

-h : 打印帮助
-v : 详细输出
-b : 后面跟输入文件名
-i : 后面跟配置文件
-a : 后面跟 "ALL .par" 文件
-s : 给输出文件名加后缀
-c : 从 .par 生成 CSV 输出      ← 我们要的
-m : 从 .par 生成 MAT 输出
```

**前提**：字符串里明确要求 —— `You need a running copy of an MSC simulation package (CarSim, TruckSim, etc.) to use ERD Converter.`，即 **CarSim 必须正在运行**。

**候选命令**（CarSim 打开着，在 cmd 里执行）：

```cmd
cd /d E:\carsim2024.1\CarSim2024.1_Prog\Programs
ERDConverter.exe -v -c -a "E:\carsim2024.1\CarSim2024.1_Data\Results\Run_6cb07365-85a3-4a3b-95f9-c5c844687601\Run_all.par"
```

官方手册：`Help\Manuals\erd_converter.pdf`。

> 说明：`-h` 我在本机试探时超时了（它可能弹 GUI 窗口而非打印到控制台），所以**实际执行需要你在本机试**。

---

## 第 5 课 · 数据集、锁定、以及 Delete 的真实破坏范围

> 触发：2026-12-12 用户在主窗口误点工具栏红色 ✕ `Delete`，导致 Run Control 变灰不可编辑。

### 5.1 发生了什么（磁盘实测）

点 `Delete` 之后，磁盘上的实际变化：

| 对象 | 状态 |
|---|---|
| `Data\Runs\Run_6cb07365-….par`（run 数据集记录） | **已删除** |
| `Data\Results\Run_6cb07365-…\` **整个文件夹**（含 `LastRun.csv`、`LastRun_log.txt`、`LastRun.vs`、各 `.par` 回显） | **已删除** |
| `data\20261212_dlc120.csv`（事前归档的副本） | **完好** ✓ |

**结论**：`Delete` 不是"清空界面"，而是**把当前 run 的数据集记录连同它整个 Results 结果文件夹一起从本地数据库删掉**。破坏面比按钮名字暗示的大得多。

> 唯一没丢数据的原因：**跑完立刻把 CSV 归档到了工作区 `data/`**。这条纪律值得固定下来。

### 5.2 为什么 Run Control 变成灰的（**结论已修正**）

屏幕提示 `Some buttons are dimmed because the dataset is locked`。

我最初判断"界面回退到了只读的库数据集"，**这个判断不准确**。实测：**点工具栏的 `Lock` 按钮后，控件立刻恢复可编辑**。所以更准确的描述是：

> 控件变灰是因为**当前数据集处于「锁定」状态**，而 `Lock` 就是这个状态的开关。

> 📌 修正记录：本讲义 v1.0 的 §5.2 原文写的是"库数据集只读、必须 Duplicate 才能改"，并把它类比成 Simulink 的库锁定。**实测推翻了这个解释**（`Lock` 一按就解锁）。类比本身没错，但不适用于这次的现象。

### 5.3 恢复办法（两种）

| 办法 | 操作 | 状态 |
|---|---|---|
| **点 `Lock`** | 工具栏右侧锁形图标 | **用户实测有效** ✓ |
| `Duplicate` | 工具栏复印纸图标（`Undo` 左边） | 未实测。标准做法是"复制成自己的可写副本"，**想保留库原版时更稳妥** |

> 推测（未验证）：点 `Lock` 解锁后改的是**当前这份数据集**；若想保留原始库版本不受影响，用 `Duplicate` 更保险。

### 5.4 三条纪律（来自这次事故）

1. **看到 "dataset is locked" 先找 `Lock` 按钮**，别急着以为软件坏了。
2. **跑出结果立刻归档**到工作区 `data/` —— CarSim 的 `Results` 目录不是安全存放地，一次误点就没了。
3. **`Delete` 是危险按钮**（红色 ✕ 不是装饰），点之前先确认结果已归档。

### 5.5 场景为什么会变成「跟车」（日志实测）

查 GUI 日志 `Data\Log\log.txt`，完整时间线：

| 时间 | 事件 |
|---|---|
| 11:44 / 11:50 / 11:52 | 三次跑 `{ * * Quick Start Guide Example } Baseline`（第三次即导出 Excel CSV 那次） |
| **11:52:28** | `Dataset deleted: Runs\Run_6cb07365-….par { * * Quick Start Guide Example } Baseline` ← **误点的 Delete** |
| 11:52:41 | 重新装配动画，出现 `TMotion_*.par (undefined symbol "i")` 警告 |
| **12:30:21** | `Running math model for: { ACC: Euro NCAP Tests } ACC: CCRb -2 m/s2, 12 m` |

**结论**：run 数据集被删掉后，当前选中的数据集落到了**同一个库里的另一个 run**，最终停在：

```
分类：ACC: Euro NCAP Tests
Run ：ACC: CCRb -2 m/s2, 12 m
工况：{ ACC: Automatic Cruise Control } ACC Single Test: CCRb, 12m
终止：t = 8.2285 s（STOP_RUN_NOW 事件触发）
```

`CCRb` = **Car-to-Car Rear braking**（车对车后部制动），Euro NCAP 标准的**跟车/自动紧急制动测试**：本车接近一辆"以 −2 m/s² 减速、初始间距 12 m"的前车。

**所以你看到的"跟车场景"是真的，不是错觉，也不是软件故障。**

### 5.6 三个副产品

1. **数据没丢**：DLC 的 CSV 已归档在 `data/20261212_dlc120.csv`，不受影响。
2. **意外发现有用素材**：库里有个 `ACC: Euro NCAP Tests` 分类，含 CCRb / CCRs / CCRm 等标准测试工况 —— **这正是计划里 P2（纵向 ACC/AEB）与 T5.2 要用的东西**，以后不用自己造场景。
3. **输出格式是数据集属性，不是全局设置**：这次跑出来的是 `.vsb` 而不是 `.csv`，因为 `Output: Excel CSV` 是**跟着那个被删的数据集走的**，换数据集就回到默认的 VS 二进制。

> 另有一处待观察：日志里反复出现 `Symbol Stack Error: "Sensors_Traffic\Traffic\TMotion_*.par" (undefined symbol "i")`。出现在装配 traffic 动画对象时。**是否影响仿真结果未知**，暂不深挖。

### 5.7 场景能不能切回去？（能，已核实）

**被删掉的只是两样东西**：本地 run 记录 `Data\Runs\Run_<GUID>.par` 与它的 `Data\Results\Run_<GUID>\` 文件夹。

**产品自带的库数据集完好无损**：

| 证据 | 说明 |
|---|---|
| `Programs\Resources\CPAR_Archives\-_-_Quick_Start_Guide_Example.cpar`（3.18 MB） | Quick Start 库的原始压缩包还在 |
| `Data\Runs` 里仍有 **576** 个 `.par`（删前 577） | 只少了 1 个；其中多个文件内含 `Quick Start Guide Example` 字样 |

**切回去的方向**（具体点击**未实测**，如与实际不符请截图）：

```
工具栏 `Lib Tool`（库工具）→ 从库列表里选 `- - Quick Start Guide Example`
→ 左侧 Runs 树里出现该库的 run → 选 `Baseline`
```

> 官方文档：`Help\Screens\library_tool.pdf`。工具栏上那个 `Lib Tool` 按钮就是库选择器。

**但请注意**：切回去**不是必须的**。DLC 的数据已经归档在 `data/20261212_dlc120.csv`，场景定义也一直在库里。切回去的意义是让 GUI 恢复到一个你熟悉、可复现的状态。

### 5.8 意外收获：`CPAR_Archives` 是一张「能力地图」

`Programs\Resources\CPAR_Archives\` 下有 **73 个 `.cpar`**，每个对应一个库分类。其中与本计划直接相关的：

| 库文件 | 内容 | 对应计划任务 |
|---|---|---|
| `-_-_Quick_Start_Guide_Example.cpar` | 本次用的 DLC 120 例子 | T0.2 / T2.3 |
| **`Handling_and_Stability_Tests.cpar`** | 操纵稳定性标准试验 | **P1 / T2.3**（双移线、角阶跃） |
| **`Simulink_Models.cpar`**（23 MB）<br>**`Simulink_Models_Multi_S-Function.cpar`** | **现成的 Simulink 联仿模型** | **T0.5 / T1.5**（省掉自己搭闭环） |
| **`ACC_Euro_NCAP_Tests.cpar`**、`AEB_Euro_NCAP_Tests.cpar` | 纵向 ACC / AEB 标准测试（CCRb/CCRs/CCRm） | **P2 / T5.2** |
| `Embedded_Python.cpar` | 内嵌 Python 接口示例 | P3 工具链 |
| `External_Control_Wrappers.cpar` | 外部控制器接入封装 | T5.3 |
| `Driver_Model.cpar` | 驾驶员模型（预瞄、跟车） | P2 |
| `Output_Options.cpar` / `Echo_File_Options.cpar` | 输出格式与回显选项 | T0.2 导出 |
| `K__C_Tests_-_Complete_sequence.cpar` | K&C 特性试验序列 | S1 模型标定参考 |
| `Steering_Tests.cpar`、`Suspension_and_Ride_Tests.cpar`、`Brake_Tests.cpar` | 转向 / 悬架 / 制动专项 | S5 / S6 |

> **结论：我们几乎不需要从零造场景。** 尤其 `Simulink_Models.cpar` 对 T0.5（联仿风险验证）是现成的——到时候优先用它，比自己搭省几个小时。

---

## 名词表（先记这几条）

| 名词 | 含义 |
|---|---|
| **Run** | 一次"数据集组合"：车 + 轮胎 + 道路 + 工况 + 输出设置 |
| **Dataset** | 一份数据，如某辆车、某条路、某个工况 |
| **Math Model** | 求解用的数学模型。`Ind_Ind` 是「前悬架\_后悬架」式的组合命名，`Ind` = independent（独立悬架）。**⚠ 该命名含义为推测，未查证官方文档**，可在 `Vehicle` 屏幕里核对实际悬架类型 |
| **Procedure** | 工况/操纵程序：什么时候转向、什么时候踩刹车、仿真多长时间 |
| **Output** | 仿真输出变量（速度、加速度、横摆角速度……） |
| **Animator / VsVisualizer** | 三维动画窗口 |
