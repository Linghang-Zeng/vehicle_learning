# MATLAB 入门 · 讲义

> 版本 v1.0　日期 2026-12-11
> **本讲义是累积台账**：每遇到一个新的 MATLAB 语法点，就追加到「第 N 课」。
> 原则（`AGENTS.md` §5 第 8 条）：**不单独开语法课，边用边学**——只教当前任务用得上的。
> 第 0 课的全部内容，都来自你刚才在命令窗口里实际看到的那几行输出。

---

## 先定位：MATLAB 在你的计划里是什么角色

你的主语言是 **Python**（建模、控制器、可视化都在那边）。MATLAB 只承担三个角色：

| 角色 | 具体用在哪 |
|---|---|
| **工具箱** | MPC 工具箱（S5 对照版）、Control System Toolbox（LQR、极点） |
| **Simulink 联合仿真** | 与 CarSim 搭 S-Function 闭环（T0.5 / T1.5） |
| **验证参照** | 用 `linearize` 自动线性化、用 Design Optimization 自动调参 |

所以目标定得很低、很清楚：**能改脚本、能看懂报错、能用 App 和库**。不需要学 MATLAB 的面向对象、App Designer、单元测试那一套。

---

## 第 0 课：读懂你刚才的屏幕

### 0.1 三样东西

| 你看到的 | 是什么 |
|---|---|
| `>>` | **命令提示符**。在这里敲一条命令、按回车，MATLAB 立刻执行 |
| `ans =` | **答案变量**。结果没赋给任何变量时，自动存进名叫 `ans` 的变量 |
| `错误使用 load_system (第 23 行)` | **报错**。格式是「错误使用 + 哪个函数 + 该函数内部第几行」，下一行才是真正原因 |

你原来的三条命令，实际发生了什么：

```matlab
optimoptions('quadprog')      % 没有赋值 → 结果进了 ans，所以屏幕打印 ans =
m = mpc(ss(-1,1,1,0), 0.1)    % 赋值给 m → 屏幕打印 m 的内容（不叫 ans）
load_system('vdynblkslib')    % 名字不存在 → 报错，什么都没生成
```

### 0.2 五个符号，够用一阵了

| 符号 | 作用 | 例子 |
|---|---|---|
| `%` | 注释，右边的内容 MATLAB 不看 | `% 这条命令是查优化选项` |
| `;` | **抑制输出**。加了分号，这条命令就不打印结果 | `a = 3;` 屏幕不显示；`a = 3` 会显示 |
| `'...'` | 字符串用**单引号**包起来 | `'vdynlib'` |
| `(...)` | 函数参数放在圆括号里 | `load_system('vdynlib')` |
| `,` | 同一行写多条命令时用逗号分隔 | `a=1, b=2, a+b` |

> `;` 是 MATLAB 里最容易误解的符号：它**不影响计算**，只影响"要不要把结果打到屏幕上"。写脚本时几乎每行末尾都加。

### 0.3 报错怎么读（你刚才就是一个标准例子）

```
错误使用 load_system (第 23 行)
找不到系统或文件 'vdynblkslib'。
```

读法：**第一行告诉你"谁出错了"，第二行告诉"为什么"**。
- 谁：`load_system` 函数，它内部第 23 行发现不对劲
- 为什么：`'vdynblkslib'` 这个名字找不到

**关键判断**：这个报错说明的是「**名字给错了**」，不是「**没装工具箱**」。两者的处理方式完全不同——这就是为什么要逼着你跑冒烟测试：`ver` 只会说"装了"，不会说"能跑"。

### 0.4 自救四件套（最重要的一节）

遇到"这个函数怎么用""这个名字存不存在"，别再问人，先自己查：

```matlab
doc load_system      % 打开官方文档（最全，带例子）
help load_system     % 命令行里看简要帮助（最快）
which vdynlib        % 这个名字在搜索路径上吗？有路径输出=存在
```

外加两个图形化入口：
- **Tab 键补全**：敲 `load_sy` 然后按 Tab，MATLAB 自动补全并提示用法
- `slLibraryBrowser`：图形化库浏览器，所有 Simulink 库在这里都能翻到

> **这次的正解就是"自救"**：不确定库名时，先 `slLibraryBrowser` 看一眼，而不是让我猜。

### 0.5 三个现在就该记住的坑（对 Python 用户尤其重要）

1. **索引从 1 开始，不是 0**。Python 的 `a[0]` 在 MATLAB 里是 `a(1)`；最后一个是 `a(end)`。
2. **变量名区分大小写**。`A` 和 `a` 是两个东西。
3. **"当前文件夹"很重要**。MATLAB 只会在「当前文件夹 + 搜索路径」里找文件。找不到文件时，第一件事是 `pwd` 看一眼自己在哪。

---

## 第 1 课：Simulink 的「库」和「模型」

触发点：`open_system('vdynlib')` 打开后画布全白。这个现象本身是最好的一课。

### 1.1 库（Library）≠ 模型（Model）

两者的文件扩展名**都是 `.slx`**，长得一模一样，但性质完全不同：

| | 库 Library | 模型 Model |
|---|---|---|
| 用途 | 存放"标准积木"供别人拖用 | 你自己搭的系统 |
| 能否直接改块 | **不能**，块是锁定的（`LockLinksToLibrary=on`） | 能随便改 |
| 例子 | `vehdynlibtire`（轮胎库） | 你以后搭的"双移线闭环"模型 |

**所以**：在库里双击一个块**改不了参数**——必须把它**按住左键拖进一个模型**（或新建模型 `Ctrl+N`）才能改。这是 Simulink 最基础的机制，也是新手最容易困惑的地方。

### 1.2 为什么 `vdynlib` 画布是空的

因为它是**容器库**：自己不装块，只把 21 个子库"挂"在一起。核实到的证据：

- `simulink/blockdiagram.xml` 只有 **1039 字节**，里面写着 `LibraryType=BlockLibrary`
- 根图 `system_root.xml` 只有 4075 字节，**没有任何 Block 定义**
- 真正的块在 `simulink/systems/*.xml` 和 21 个 `vehdynlib*.slx` 子库里

打个比方：`vdynlib` 是**一本书的目录页**，不是正文。翻正文得靠库浏览器。

### 1.3 正确的三个入口

```matlab
slLibraryBrowser                 % ① 库浏览器：左侧树里翻 "Vehicle Dynamics Blockset"
open_system('vehdynlibeom')      % ② 直接开某个子库：运动方程
open_system('vehdynlibtire')     % ③ 直接开轮胎库
```

> 记住这个方法论：**看到"空"先怀疑"是不是打开方式不对"，再怀疑"是不是装坏了"**。这次就是打开方式的问题。

### 1.4 今天要记住的一个事实

`vehdynlibeom`（运动方程）和 `vehdynlibtire`（轮胎）这两个库，是 MathWorks 官方给的、**可以打开看内部结构**的动力学参考实现。以后 T1.5 做"自建模型 vs CarSim 叠图"时，不确定某个公式怎么折算，可以进去翻它们的实现。

---

## 第 2 课：`startup.m` 到底是什么

触发点：用户问"matlab 的 setup.m 作用是什么"。

### 2.1 一句话

`startup.m` 就是**项目的"开机初始化脚本"**：把路径和环境设置一次配好，之后你的脚本互相调用就不用再管路径。

它不是什么系统级魔法，只是一个**你写了、然后手动运行一次的普通脚本**。

### 2.2 为什么需要它（解决什么实际问题）

我们的代码按模块分三个目录：

```
matlab/
├── 01_模型/     vehicle_model_2dof.m
├── 02_控制/     lqr_lateral.m
└── 03_验证/     sim_double_lane_change.m   ← 这个脚本要调用前两个
```

**MATLAB 的默认行为**：只在「当前文件夹」和「搜索路径」里找函数。

所以你在 `03_验证/` 里跑 `sim_double_lane_change.m`，它要调用 `vehicle_model_2dof` 时，MATLAB 会报：

```
未定义函数或变量 'vehicle_model_2dof'
```

**这不是代码错了，是"找不到文件"**。三种解法：

| 解法 | 评价 |
|---|---|
| 每次手动 `addpath` 三条 | 能行，但每次忘就报错 |
| 把所有文件塞进同一个目录 | 能行，但目录会乱到无法维护 |
| **写一个 `startup.m` 收编所有路径** | ✅ 一次运行，全场就绪 |

### 2.3 内容长什么样

```matlab
% matlab/startup.m —— 项目初始化：每次打开 MATLAB 先运行它
root = fileparts(mfilename('fullpath'));    % 本文件所在目录，即 matlab/
addpath(fullfile(root, '01_模型'));
addpath(fullfile(root, '02_控制'));
addpath(fullfile(root, '03_验证'));

% 共享数据目录：指向工作区根的 data/
setenv('VEH_DATA', fullfile(root, '..', 'data'));

fprintf('车辆学习项目已就绪：%s\n', root);
```

**逐条解释**（每个都是新语法点）：

| 命令 | 做什么 | 该看到什么 |
|---|---|---|
| `fileparts(p)` | 把路径拆成「目录 / 文件名 / 扩展名」三段，取第一段 | 返回 `C:\...\车辆学习\matlab` |
| `mfilename('fullpath')` | 取**当前正在运行的脚本**的完整路径 | 字符串 |
| `addpath(p)` | 把目录 p 加到搜索路径**最前面**（优先级最高） | 无输出（加分号） |
| `fullfile(a,'b')` | 拼路径，自动用正确的分隔符 | 字符串 |
| `setenv(名, 值)` | 设置一个环境变量，脚本里用 `getenv('VEH_DATA')` 读 | 无输出 |
| `fprintf(...)` | 格式化打印到命令行 | 一行「车辆学习项目已就绪：...」 |

**跑完的验证方法**：

```matlab
which vehicle_model_2dof      % 应该输出 ...\matlab\01_模型\vehicle_model_2dof.m
path                          % 应该能看到上面三个目录
```

> 若 `which` 输出 `'vehicle_model_2dof' not found`，说明 startup 没生效（检查当前文件夹是否在 `matlab/`）。

### 2.4 ⚠ 名字的坑：`setup.m` vs `startup.m`

**两者不同**，这是本节最容易踩的点：

| | `setup.m` | `startup.m` |
|---|---|---|
| 性质 | 就是一个普通脚本，名字随便起 | MATLAB 的**保留特殊文件名** |
| 自动执行 | 不会 | **只有放在「用户默认路径」(`userpath`) 里**，MATLAB 启动时才自动运行 |
| 你的情况 | 起这个名字完全可以 | 放在 `matlab/` 里**不会**自动执行 |

查一下你的 `userpath` 是什么：

```matlab
userpath        % 通常返回 C:\Users\zzw\Documents\MATLAB
```

**结论**：我们的 `matlab/startup.m` 是**手动运行**的（两种方式任选）：

```matlab
% 方式一：把当前文件夹切到 matlab/，然后直接敲名字
cd('C:\Users\zzw\Desktop\DirAndFile\车辆学习\matlab')
startup

% 方式二：从任何位置直接 run
run('C:\Users\zzw\Desktop\DirAndFile\车辆学习\matlab\startup.m')
```

> 注意方式一圈定：敲 `startup` 时不带括号、不带 `.m`，MATLAB 会执行当前文件夹里的 `startup.m`。

### 2.5 想全自动的三种做法（现在不必做）

| 做法 | 操作 | 代价 |
|---|---|---|
| MATLAB 快捷方式加启动参数 | 目标改为 `"...\matlab.exe" -r "run('C:\...\matlab\startup.m')"` | 双击即就绪，但快捷键只管这一条路径 |
| 往 `userpath\startup.m` 写一行 `run(...)` | 全自动 | 会对你**所有** MATLAB 会话生效，换项目时是幽灵路径 |
| MATLAB Project（`*.prj`） | 官方方案：开项目自动配路径、关项目自动还原 | 项目规模变大才值得 |

**现阶段建议**：手动跑（方式一），等 S5 再考虑快捷方式。

### 2.6 一个纪律

`startup.m` 里**只放路径与显示设置**，不放业务逻辑。否则哪天你忘了跑它，脚本一半能跑一半不能跑，排查会很痛苦。

---

## 第 3 课（待续）

遇到新语法点就往下追加。新知识点最多讲两遍，第三遍我会改成反问你。
