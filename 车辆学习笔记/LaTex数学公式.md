在 Markdown 中编写数学公式，**最主流、最标准**的方式是使用 **LaTeX 数学语法**，并结合渲染引擎（如 MathJax、KaTeX）进行解析。

需要注意的是，**原生 GitHub/GitLab 的 Markdown 不支持 `$$` 块级渲染**，需要使用 ` ```math ` 代码块；而在 Typora、Obsidian、Jupyter Notebook 等支持 MathJax 的环境中，则直接使用 `$...$` 和 `$$...$$`。

以下是按照数学逻辑分类的**常用 LaTeX 数学格式速查表**，你可以直接复制使用：

---

### 1. 基础语法与定界符
| 作用           | 行内公式 (Inline)                                        | 独立行公式 (Display/Block)                                       |
| :----------- | :--------------------------------------------------- | :---------------------------------------------------------- |
| **写法**       | `$...$`                                              | `$$...$$` 或 `\[...\]`                                       |
| **示例**       | 质能方程 $E = mc^2$                                      | $$E = mc^2$$                                                |
| **手动调整大小括号** | `\left( \right)`、`\left[ \right]`、`\left\{ \right\}` | `\left( \frac{a}{b} \right)` → $\left( \frac{a}{b} \right)$ |

---

### 2. 希腊字母 (Greek Letters)
|        | 语法        |            | 语法                 |
| :----- | :-------- | :--------- | :----------------- |
| Α      | `A`       | α          | `\alpha`           |
| Β      | `B`       | β          | `\beta`            |
| Γ      | `\Gamma`  | γ          | `\gamma`           |
| Δ      | `\Delta`  | δ          | `\delta`           |
| Ε      | `E`       | ε          | `\varepsilon`      |
| Ζ      | `Z`       | ζ          | `\zeta`            |
| Η      | `H`       | η          | `\eta`             |
| Θ      | `\Theta`  | θ          | `\theta`           |
| Λ      | `\Lambda` | λ          | `\lambda`          |
| Μ      | `M`       | μ          | `\mu`              |
| Ξ      | `\Xi`     | ξ          | `\xi`              |
| Π      | `\Pi`     | π          | `\pi`              |
| Σ      | `\Sigma`  | σ          | `\sigma`           |
| Φ      | `\Phi`    | φ          | `\phi` 或 `\varphi` |
| Ψ      | `\Psi`    | ψ          | `\psi`             |
| Ω      | `\Omega`  | ω          | `\omega`           |
| ρ      | `\rho`    | $\nu$      | `\nu`              |
| $\tau$ | `\tau`    | $\epsilon$ | `\epsilon`         |

---

### 3. 上标、下标与导数 (Superscript, Subscript & Derivatives)
| 效果      | 语法                                                                |
| :------ | :---------------------------------------------------------------- |
| 平方 / 上标 | `x^2` → $x^2$ ， `x^{a+b}` → $x^{a+b}$                             |
| 下标      | `x_i` → $x_i$ ， `x_{i+j}` → $x_{i+j}$                             |
| 组合上下标   | `\sum_{i=1}^{n}` → $\sum_{i=1}^{n}$                               |
| 一阶导数    | `f'(x)` → $f'(x)$ 或 `\dot{x}` → $\dot{x}$                         |
| 二阶导数    | `f''(x)` → $f''(x)$ 或 `\ddot{x}` → $\ddot{x}$                     |
| 偏导数     | `\frac{\partial f}{\partial x}` → $\frac{\partial f}{\partial x}$ |

---

### 4. 分式、根式与向量 (Fractions, Roots & Vectors)
| 效果 | 语法 |
| :--- | :--- |
| 分数 (小) | `\frac{分子}{分母}` → $\frac{a}{b}$ |
| 分数 (大/嵌套) | `\dfrac{分子}{分母}` → $\dfrac{a}{b}$ |
| 平方根 | `\sqrt{x}` → $\sqrt{x}$ |
| n次方根 | `\sqrt[n]{x}` → $\sqrt[n]{x}$ |
| 向量 (箭头) | `\vec{v}` → $\vec{v}$ |
| 向量 (粗体) | `\mathbf{v}` → $\mathbf{v}$ |
| 单位向量 | `\hat{v}` → $\hat{v}$ 或 `\widehat{ABC}$` → $\widehat{ABC}$ |

---

### 5. 常用运算符 (Operators)
| 效果 | 语法 |
| :--- | :--- |
| 累加 (求和) | `\sum_{i=1}^{n} a_i` → $\sum_{i=1}^{n} a_i$ |
| 累乘 (求积) | `\prod_{i=1}^{n} a_i` → $\prod_{i=1}^{n} a_i$ |
| 积分 | `\int_{a}^{b} f(x) dx` → $\int_{a}^{b} f(x) dx$ |
| 二重积分 | `\iint` → $\iint$ |
| 极限 | `\lim_{x \to \infty} f(x)` → $\lim_{x \to \infty} f(x)$ |
| 点乘 | `\cdot` → $\cdot$ |
| 叉乘 | `\times` → $\times$ |
| 除以 | `\div` → $\div$ |
| 正负 / 负正 | `\pm` → $\pm$ ， `\mp` → $\mp$ |

---

### 6. 关系运算与集合 (Relations & Sets)
| 效果          | 语法                                          |
| :---------- | :------------------------------------------ |
| 不等于         | `\neq` 或 `\ne` → $\neq$                     |
| 约等于         | `\approx` → $\approx$                       |
| 恒等于 / 定义    | `\equiv` → $\equiv$                         |
| 大于等于 / 小于等于 | `\geq` (≥)， `\leq` (≤)                      |
| 远大于 / 远小于   | `\gg`， `\ll`                                |
| 属于 / 不属于    | `\in`， `\notin`                             |
| 子集 / 真子集    | `\subset`， `\subseteq`                      |
| 空集          | `\emptyset` 或 `\varnothing` → $\varnothing$ |
| 存在 / 任意     | `\exists`， `\forall` → $\forall$            |
| 相似于/服从分布    | `\sim`  $\sim$                              |

---

### 7. 箭头与逻辑 (Arrows & Logic)
| 效果 | 语法 |
| :--- | :--- |
| 左/右箭头 | `\leftarrow`， `\rightarrow` |
| 左右箭头 | `\leftrightarrow` |
| 左/右 双线箭头 (推出) | `\Leftarrow`， `\Rightarrow`， `\Leftrightarrow` |
| 上/下箭头 | `\uparrow`， `\downarrow` |
| 因为 / 所以 | `\because`， `\therefore` |
| 与 / 或 | `\land` (∧)， `\lor` (∨) |
| 非 | `\lnot` 或 `\neg` |

---

### 8. 特殊函数与符号 (Special Functions)
| 效果        | 语法                                                           |
| :-------- | :----------------------------------------------------------- |
| 三角函数      | `\sin`， `\cos`， `\tan`， `\cot`， `\sec`， `\csc`               |
| 对数        | `\log`， `\ln`， `\lg`                                         |
| 最大值 / 最小值 | `\max`， `\min`                                               |
| 范数        | `\|x\|` → $\|x\|$                                            |
| 期望 / 方差   | `\mathbb{E}` → $\mathbb{E}$， `\mathrm{Var}` → $\mathrm{Var}$ |
| 转置 (T)    | `\top` 或 `^\mathsf{T}` → $A^\mathsf{T}$                      |
| 无穷        | `\in`                                                        |
| 角         | `\angle{A}`                                                  |

---

### 9. 矩阵与多行公式 (Matrices & Align)
**矩阵写法（使用 `matrix` / `pmatrix` / `bmatrix`）：**
```latex
$$
\begin{bmatrix}
a & b \\
c & d
\end{bmatrix}
$$
```
显示：$\begin{bmatrix} a & b \\ c & d \end{bmatrix}$

| 环境        | 外观             | 用途       |
| --------- | -------------- | -------- |
| `matrix`  | 无括号            | 普通矩阵     |
| `pmatrix` | 圆括号 `( )`      | 最常用      |
| `bmatrix` | 方括号 `[ ]`      | 也很常用     |
| `Bmatrix` | 花括号 `{ }`      | 集合、特殊矩阵  |
| `vmatrix` | 单竖线 \|  \|     | 行列式      |
| `Vmatrix` | 双竖线 \|\|  \|\| | 范数、特殊行列式 |

**多行等式对齐（使用 `align` 或 `aligned`）：**
```latex
$$
\begin{aligned}
f(x) &= (x+1)^2 \\
     &= x^2 + 2x + 1
\end{aligned}
$$
```
显示：$\begin{aligned} f(x) &= (x+1)^2 \\ &= x^2 + 2x + 1 \end{aligned}$

**带省略号的矩阵**
```markdown
$$
\begin{pmatrix}
a_{11} & a_{12} & \cdots & a_{1n} \\
a_{21} & a_{22} & \cdots & a_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
a_{m1} & a_{m2} & \cdots & a_{mn}
\end{pmatrix}
$$
```

效果：
$$
\begin{pmatrix}
a_{11} & a_{12} & \cdots & a_{1n} \\
a_{21} & a_{22} & \cdots & a_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
a_{m1} & a_{m2} & \cdots & a_{mn}
\end{pmatrix}
$$​常用省略号：
- `\cdots`：横向 ⋯
- `\vdots`：纵向 ⋮
- `\ddots`：斜向 ⋱

### 10. 分段函数 / 大括号 (Cases)
```latex
$$
f(x) = 
\begin{cases}
x^2, & \text{if } x > 0 \\
0, & \text{if } x = 0 \\
-x^2, & \text{if } x < 0
\end{cases}
$$
```

### 11. 拉普拉斯变换
| 含义      | 写法                         | 效果                         |
| ------- | -------------------------- | -------------------------- |
| 拉普拉斯变换  | `\mathcal{L}`              | $\mathcal{L}$              |
| 拉普拉斯逆变换 | `\mathcal{L}^{-1}`         | $\mathcal{L}^{-1}$         |
| 作用在函数上  | `\mathcal{L}\{f(t)\}`      | $\mathcal{L}\{f(t)\}$      |
| 逆变换作用   | `\mathcal{L}^{-1}\{F(s)\}` | $\mathcal{L}^{-1}\{f(t)\}$ |

> 注意：花括号要写成 `\{` 和 `\}`，因为 `{ }` 在 LaTeX 中是分组符号
---

### ⚠️ 特别提示（针对不同平台）
| 平台 | 注意事项 |
| :--- | :--- |
| **GitHub / GitLab** | **不支持** `$$` 行间公式渲染，必须使用 ` ```math ` 代码块包裹（但仅限部分主题）。最稳妥的办法是使用图片或浏览器插件。 |
| **Typora / Obsidian** | 直接支持 `$...$` 和 `$$...$$`，请在设置中确保开启“内联公式”和“数学块”。 |
| **Jupyter Notebook** | 支持 `$...$` 和 `$$...$$`（Markdown单元格内）。 |
| **VuePress / Hexo** | 需要额外安装 `hexo-math` 或 `vuepress-plugin-mathjax` 插件。 |
| **知乎 / 简书** | 直接支持 `$...$` 行内和 `$$...$$` 块级公式。 |

如果你需要更复杂的符号（如化学式、交换图），或者希望我帮你整理成可直接复制的 **`.md` 文件源码**，请告诉我。祝编写顺利！