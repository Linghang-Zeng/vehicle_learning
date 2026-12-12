# MATLAB / Simulink 文件与路径管理 · 讲义

> 版本 v1.0　日期 2026-12-11
> 触发问题：后续用 MATLAB/Simulink，程序文件应该怎么放？
> **落地状态：方案尚未采用。** 用户选择"暂不建目录、先保留知识，等 T0.2 之后整理"。因此 §4 的 `07_MATLAB/` 结构**目前不存在**，请勿假设它已建好；需要落地时走 `AGENTS.md` §9.2 的新建目录流程（先说明用途、登记到计划表附录 A）。

---

## 1. 先理解机制：MATLAB 只认两个「位置」

90% 的「找不到文件 / 函数」报错，根源都是下面这两件事之一：

| 机制 | 是什么 | 什么时候生效 |
|---|---|---|
| **当前文件夹**（Current Folder） | 命令行左上角显示的那个路径，`pwd` 可以查 | 永远最先被搜索 |
| **搜索路径**（MATLAB path） | 一串文件夹目录，启动时加载；`path` 可以查 | 当前文件夹找不到时按顺序找 |

**优先顺序（够用的简化版）**：`工作区变量` > `当前文件夹` > `搜索路径（按顺序）`

所以「文件管理」的本质不是"摆得整齐"，而是：**让"当前文件夹"和"搜索路径"在任何时候都是确定的、可复现的。**

---

## 2. 五条铁律

### 铁律 1：永远用 `fullfile` 拼路径，不手写分隔符

```matlab
% ❌ 错：写死反斜杠，换系统/换盘就废
dataDir = 'C:\Users\zzw\Desktop\车辆学习\车辆学习笔记\05_数据\';

% ✅ 对：让 MATLAB 自己拼
dataDir = fullfile('C:', 'Users', 'zzw', 'Desktop', '车辆学习', '车辆学习笔记', '05_数据');
```

`fullfile` 会自动用当前系统正确的分隔符（Windows `\`，Linux `/`）。你的项目是双系统，这条尤其重要。

### 铁律 2：脚本不要依赖"你打开 MATLAB 时的当前文件夹"

最专业的写法是让脚本**以自己所在位置为基准**去找数据：

```matlab
root    = fileparts(mfilename('fullpath'));        % 本文件所在目录
dataDir = fullfile(root, '..', '05_数据');          % 相对它往上/往下找
```

这样不管是谁、在哪台机器、从什么路径启动，脚本都能找到自己的数据。**这是可复现性的基础**，也让"换系统"变成零成本。

> 说明：`mfilename('fullpath')` 在脚本和函数里都能用；少数调用方式下会返回空字符串，若遇到就用 `which('脚本名')` 兜底。

### 铁律 3：不要 `addpath(genpath('D:\'))` 这种大扫荡

```matlab
% ❌ 危险
addpath(genpath('D:\'))        % 把整盘加进搜索路径：启动变慢、命名冲突、无法复现

% ❌ 更危险
savepath                        % 把当前路径"永久"写入配置：换项目时全是幽灵路径

% ✅ 正确：只加项目自己的目录，不问路
addpath(fullfile(root, 'funcs'));
addpath(fullfile(root, 'cfg'));
```

**纪律**：`addpath` 只加"我自己的代码目录"，且只加必要的几个；**永远不用 `savepath`**。

### 铁律 4：遇到怪问题，三个诊断命令先跑一遍

```matlab
which fname          % 这个函数到底从哪个文件加载的？
which -all fname     % 有多少个同名文件？（有多个 = 冲突源）
exist('data.csv')    % 0=不存在, 2=文件存在, 5=内建函数
```

**急救命令**（把路径恢复成 MATLAB 自带的干净状态）：

```matlab
restoredefaultpath
```
执行后你项目自己的 `addpath` 会全部失效，需要重新 `startup`——但这是从"路径混乱"里脱身最快的办法。

### 铁律 5：变量名不要撞函数名

```matlab
gamma = 0.5;      % 定义了一个叫 gamma 的变量
g = gamma(2);     % ❌ 报错：MATLAB 认为你在"索引变量 gamma"，而不是调用 gamma 函数
```

常见踩雷名：`gamma`、`beta`、`alpha`、`mean`、`sum`、`max`、`size`、`i`、`j`、`pi`、`eps`、`table`、`line`、`text`、`plot`。

**建议**：物理量加前缀或后缀，如 `gamma_f`（前轮侧偏刚度）、`beta_cg`（质心侧偏角）、`K_us`（不足转向梯度）。既避免冲突，也更可读。

---

## 3. Simulink 特有的三件事

| 概念 | 说明 |
|---|---|
| **库 vs 模型** | 扩展名都是 `.slx`；库的块被锁定（`LockLinksToLibrary=on`），不能直接改参数，必须拖进模型。详见 `MATLAB入门_讲义.md` 第 1 课 |
| **`open_system` vs `load_system`** | `open_system` 弹界面；`load_system` 只加载不弹窗，适合脚本/批量仿真。批量跑工况时用后者 |
| **编译缓存 `slprj/`、`*.slxc`** | Simulink 自动生成，**不属于你的代码**，不要提交、不要手工整理。可用 §4.4 的方法挪出项目目录 |

### CarSim 联合仿真的路径注意

1. CarSim 会在 MATLAB 里注册自己的 S-Function 与求解器路径，**不要在项目里 `addpath` 整个 CarSim 目录**，会互相干扰。
2. 你的 Simulink 模型必须存在**项目自己的 `models/` 目录**里，不要保存在 CarSim 安装目录下（升级/重装 CarSim 时会被清掉）。
3. 第一次联仿失败时，先查的是"模型里那个 CarSim S-Function 块指向的路径还存在吗"，而不是 MATLAB 本身。

---

## 4. 推荐的项目结构（两套方案，二选一）

### 现状（已有的目录）

```
车辆学习笔记/           ← Obsidian vault
├── ai制定的方案/
├── 01_计划/
├── 02_模型/            ← 目前规划给 Python
├── 03_控制/            ← 目前规划给 Python
├── 04_验证/            ← 目前规划给 Python
├── 05_数据/
├── 06_作品集/
└── 工具脚本/
```

### 方案 A：工具分离（推荐）

新增一个 MATLAB 专属根目录，内部按用途分。**优点：一次 `startup` 搞定路径，Python 侧完全不受影响。**

```
车辆学习笔记/
└── 07_MATLAB/
    ├── startup.m        ← 唯一的入口：运行它，所有路径就位
    ├── cfg/             ← 参数文件（params_vehicle.m 等）
    ├── funcs/           ← 函数（模型、控制器、工具）
    ├── models/          ← Simulink 模型 *.slx（含 CarSim S-Function 联仿模型）
    ├── scripts/         ← 一次性脚本、批量跑工况
    ├── results/         ← 输出：fig/、csv/、log/
    └── dep/             ← 第三方/导入的库（CarSim 生成物等）
```

用法：每次启动 MATLAB → 运行 `startup.m` → 路径全部就位 → 脚本里用 `fullfile` 找数据。

### 方案 B：按模块分语言

在每个模块目录里再分 `python/` 和 `matlab/`：

```
02_模型/
├── python/dynamic_bicycle.py
└── matlab/model_2dof.m
```

**优点**：同一功能的两种实现放在一起，便于对照（符合你"手写版 vs 工具箱版对照"的要求）。
**缺点**：要 `addpath` 三个目录；跨目录找文件更绕。

| | 方案 A | 方案 B |
|---|---|---|
| 路径配置 | 1 个 `startup.m` | 每个模块各加 |
| Python 侧影响 | 无 | 目录要重排 |
| 实现对照 | 隔两个目录 | 同目录并列 |
| 适合 | **MATLAB 是"辅助工具"** | MATLAB 与 Python 并重 |

> **我的建议是 A**：在你的计划里 MATLAB 是验证/工具箱角色（主语言是 Python），工具分离更贴合，且不会打乱已经建好的 Python 目录。

### 4.4 把 Simulink 编译缓存挪出 vault（实用技巧）

vault 会被坚果云同步，`slprj/` 里的编译中间产物会拖慢同步、产生冲突。可以在 `startup.m` 里指定缓存位置：

```matlab
Simulink.fileGenControl('set', ...
    'CacheFolder', 'C:\temp\veh_slcache', ...
    'CodeGenFolder', 'C:\temp\veh_slcodegen', ...
    'createFolders', true);
```

这样 `slprj/` 就不会出现在项目目录里。

### 4.5 `.gitignore`（以后 `git init` 时用）

```gitignore
slprj/
*.slxc
*.autosave
*.asv
*.m~
*.slx.r*
codegen/
*_slrt_rtw/
```

---

## 5. 进阶：MATLAB Project（`*.prj`）

R2024b 自带 MATLAB Projects（基础功能，不需要额外工具箱）。它官方解决的就是"路径管理"这件事：

- 打开 `.prj` 时自动设置路径，关闭时自动恢复
- 自动分析依赖（哪些文件被哪些脚本引用）
- 内置 Git 集成、启动/关闭脚本钩子

**现在要不要用？** 不需要。方案 A + `startup.m` 已经够用，且更轻。等 S5 作品集阶段、或在两台机器之间切换频繁时再上 Projects，那时收益才明显。

---

## 6. 你环境里特有的三个风险

| 风险 | 说明 | 对策 |
|---|---|---|
| **中文路径** | 你的项目路径含"车辆学习"，桌面路径还带用户目录。MATLAB 本身支持，但 **Simulink 代码生成、CarSim 联仿、部分工具箱对非 ASCII 路径有历史性 bug** | 遇到莫名其妙的 build 失败时，把工程复制到 `C:\veh_test\` 下重试，用来判断"是不是中文路径的锅" |
| **三盘分散** | MATLAB 在 `D:`、CarSim 在 `E:`、项目在 `C:` | 项目内一律用相对路径；只有 `startup.m` 里允许出现绝对路径（且集中在文件顶部） |
| **双系统** | Linux 只跑 ROS2，MATLAB/CarSim 只在 Windows | 代码用 Git 同步；数据用 CSV 交换。**绝不把绝对路径写进共享代码** |

---

## 7. 一页速查

```matlab
pwd                          % 我在哪
which fname                  % 这个函数从哪来
restoredefaultpath           % 路径乱了，急救
root = fileparts(mfilename('fullpath'));      % 以脚本自身为基准
dataDir = fullfile(root, '..', '05_数据');     % 相对定位
addpath(fullfile(root, 'funcs'));             % 只加自己的目录
open_system('model.slx')     % 弹界面
load_system('model.slx')     % 只加载（批量跑用）
```
