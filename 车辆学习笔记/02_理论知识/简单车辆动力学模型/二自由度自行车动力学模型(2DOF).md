# 二自由度自行车动力学模型(2DOF)
## 模型简介
两个自由度（状态）：车身侧向速度 vy 和横摆角速度 r\
输入：前轮转角 $\delta_f$\
包含参数：质量 m，横摆惯量 Iz，轴距几何 a、b，轮胎侧偏刚度 Cf、Cr\
\
实际的轮胎存在侧偏，横摆角速度也存在一个变化响应过程\
自行车运动学不考虑上面的参数\
二自由度自行车动力学需要考虑\
\
**建模中的假设**
1. 忽略转向系统动力学，直接以前轮转角作为输入
2. 不考虑坡度
3. 忽略悬架的作用，车身只作平行于地面的平面运动，忽略 z 轴上的位移、绕 y 轴的俯仰和绕 x 轴的侧倾角，且 $F_{Zr}=F_{Zl}$ 即左右轮受到地面的力相等。（去掉了z向的线性自由度，去掉了x、y向的旋转自由度）
4. 汽车前进速度不变。（去掉了x向的线性自由度）
5. 假定汽车 $a_y \leq 0.4g$，轮胎侧偏特性处于线性范围内；不计地面切向力 $F_X$、外倾侧向力 $F_Y$、回正力矩 $T_Z$、垂直载荷的变化对轮胎侧偏刚度的影响

在上述假设下，汽车简化为只有**侧向和横摆两个自由度**的两轮汽车模型。且同一车轴左右车轮的侧偏刚度相等。\
前（或后）轮存在一个不变的侧偏刚度，就是两侧轮胎侧偏刚度之和

<img src="../../images/Pasted image 20261219113324.png">
\
<img src="../../images/Pasted image 20261219121202.png">
## 计算式
定义

| 符号         | 定义                | 计算式                               |
| ---------- | ----------------- | --------------------------------- |
| a          | 质心到前轴距离           |                                   |
| b          | 质心到后轴距离           |                                   |
| L          | 前后轴距              | $L=a+b$                           |
| m          | 整车质量              |                                   |
| $I_z$      | 横摆惯量              |                                   |
| $v_1$      | 质心速度              |                                   |
| $v_x$      | 质心纵向速度            |                                   |
| $v_y$      | 质心横向速度            |                                   |
| r          | 横摆角速度             |                                   |
| $\beta$    | 质心侧偏角             | $\beta=\frac{v_y}{v_x}$，小角度近似     |
| $\delta_f$ | 前轮转角              |                                   |
| $\xi$      | 前轮速度方向角           |                                   |
| $\alpha_f$ | 前轮侧偏角(指向与速度方向的夹角) | $\alpha_f=\delta_f-\xi$           |
| $\alpha_r$ | 后轮侧偏角(指向与速度方向的夹角) | $\alpha_r=-\frac{v_{yr}}{v_{xr}}$ |
| $C_f$      | 前轮侧偏刚度            |                                   |
| $C_r$      | 后轮侧偏刚度            |                                   |
| $F_{yf}$   | 前轮产生的侧向力          | $F_{yf}=C_f\alpha_f$              |
| $F_{yr}$   | 后轮产生的侧向力          | $F_{yr}=C_r\alpha_r$              |

### 运动学分析
车辆坐标系下
<img src="../../images/Pasted image 20261219162816.png">
研究瞬态，即 $\Delta t$ 很小，则有 $\Delta\theta$ 很小\
则 $\cos\Delta\theta\approx1$，$\sin\Delta\theta\approx\theta$  ，忽略二阶微量\

$$
\Delta V_{OX}=\Delta v_x - v_y\Delta\theta
$$

两边对时间求导即可得到加速度\

$$
a_{x}=\frac{dv_x}{dt}-v_y\frac{d\theta}{dt}=\dot{v_x}-v_yr
$$

同理可得 $a_y=\dot{v_y}+v_xr$
### 动力学方程推导
前轮横向速度\

$$
v_{yf}=v_y+ar
$$

后轮横向速度\

$$
v_{yr}=v_y-br
$$

前轮纵向速度\

$$
v_{xf}=v_x
$$

后轮纵向速度\

$$
v_{xr}=v_x
$$

前轮速度方向角\

$$
\xi=\arctan{\frac{v_{yf}}{v_{xf}}}=\frac{v_y+ar}{v_x}
$$

在小转角场景下 $\arctan\theta\approx\theta$\
因此\

$$
\xi=\frac{v_y+ar}{v_x}
$$

则有前轮侧偏角\

$$
\begin{aligned}
\alpha_f&=\delta_f-\xi \\
&=\delta_f-\frac{v_y+ar}{v_x} \\
&=\delta_f-\beta-\frac{ar}{v_x}
\end{aligned}
$$

后轮不转向，则\

$$
\begin{aligned}
\alpha_r&=-\frac{v_{yr}}{v_{xr}} \\
&=-\frac{v_y-br}{v_x} \\
&=\frac{br}{v_x}-\beta
\end{aligned}
$$

轮胎侧向力\

$$
F_{yf}=C_f\alpha_f \\ F_{yr}=C_r\alpha_r
$$

现在轮胎有对车辆的动力学方程\

$$
\sum F_y=F_{yf}\cos\delta_f+F_{yr} \\
\sum M_Z=aF_{yf}\cos\delta_f-bF_{yr}
$$

考虑到 $\delta_f$ 较小，故\

$$
\sum F_y=F_{yf}+F_{yr}=C_f\alpha_f+C_r\alpha_r \\
\sum M_Z=aF_{yf}-bF_{yr}=aC_f\alpha_f-bC_r\alpha_r
$$

注意这里 $C_f$和$C_r$ 是**一根轴上两条轮胎的侧偏刚度之和**。这里他们取正值\

有\

$$
\sum F_y=ma_y=m(\dot{v_y}+v_xr) \\
\sum M_Z=I_Z\dot{r}
$$

详细分解\

$$
\begin{aligned}
m(\dot{v_y}+v_xr)
&=C_f(\delta_f-\beta-\frac{ar}{v_x})+C_r(\frac{br}{v_x}-\beta) \\
m(\dot{v_y}+v_xr)
&=C_f\delta_f-\beta(C_f+C_r)-\frac{r}{v_x}(aC_f-bC_r)
\end{aligned}
$$

$$
\begin{aligned}
I_Z\dot{r}
&=aC_f(\delta_f-\beta-\frac{ar}{v_x})-bC_r(\frac{br}{v_x}-\beta) \\
I_Z\dot{r}
&=aC_f\delta_f-\beta(aC_f-bC_r)-\frac{r}{v_x}(a^2C_f+b^2C_r)
\end{aligned}
$$

该方程用汽车结构参数和使用参数反映了二自由度汽车模型做曲线运动的基本关系\
此方程本身并未限定输入形式（阶跃或正弦），也不表明稳态还是瞬态。只是这一瞬间结构关系和使用参数之间的关系。\
结构参数：m、$C_f$、$C_r$、a、b、$I_Z$\
使用参数：$v_y$、$v_x$、r、$\delta_f$、$\beta$


## A/B矩阵（即状态矩阵A和控制矩阵B）
对于动力学方程有如下结果\

$$
\begin{aligned}
&m(\dot{v_y}+v_xr)
=C_f\delta_f-\beta(C_f+C_r)-\frac{r}{v_x}(aC_f-bC_r) \\
&I_Z\dot{r}
=aC_f\delta_f-\beta(aC_f-bC_r)-\frac{r}{v_x}(a^2C_f+b^2C_r)
\end{aligned}
$$

有如下假设
- 车辆纵向速度不变，即将其看作常量
\
最终的状态方程有如下形式\

$$
\begin{aligned}
&\dot{x(t)}=Ax(t)+Bu(t) \\
&
\begin{bmatrix}
\dot{\beta} \\
\dot{r}
\end{bmatrix}
=A
\begin{bmatrix}
\beta \\
r
\end{bmatrix}
+B\delta_f
\end{aligned}
$$

其中\

$$
\begin{aligned}
& 状态矩阵\,\,\,\,A=
\begin{bmatrix}
-\frac{C_f+C_r}{mv_x} & -1-\frac{aC_f-bC_r}{mv_x^2} \\
-\frac{aC_f-bC_r}{I_Z} & -\frac{a^2C_f+b^2C_r}{I_Zv_x}
\end{bmatrix} \\
& 输入矩阵\,\,\,\, B=
\begin{bmatrix}
\frac{C_f}{mv_x} \\
\frac{aC_f}{I_Z}
\end{bmatrix}
\end{aligned}
$$

状态方程、状态矩阵、输入矩阵的作用
- **状态方程：** 把二阶车辆动力学微分方程改写成一阶微分方程组。\
  可用于数值仿真、统一描述车辆动态、求稳态/瞬态响应、控制器设计、求传递函数
- **状态矩阵：** A描述系统自身内部状态如何耦合、如何演化。即描述车自己怎么动、稳不稳、晃不晃。\
  可用于判断稳定性、看响应快慢和阻尼、分析不足/过度转向趋势、求稳态和瞬态、模型降阶/模态分析、控制器设计
- **输入矩阵：** B描述外部输入如何进入系统、如何影响状态变化。即描述方向盘/执行器往哪个状态上作用、作用强度大小。\
  可用于看转向输入的灵敏度、求稳态增益、比较不同执行器、判断可控性、控制器设计、传感器/观测器配合
### 推导
二自由度动力学模型（2DOF）有状态\[vy, r\]，有输入 $\delta_f$\
对应有\

$$
\begin{aligned}
& \alpha_f=\delta_f-\beta-\frac{ar}{v_x} \\
& \alpha_r=\frac{br}{v_x}-\beta \\
& \beta=\frac{v_y}{v_x} \\
&m(\dot{v_y}+v_xr)
=C_f\delta_f-\beta(C_f+C_r)-\frac{r}{v_x}(aC_f-bC_r) \\
&I_Z\dot{r}
=aC_f\delta_f-\beta(aC_f-bC_r)-\frac{r}{v_x}(a^2C_f+b^2C_r)
\end{aligned}
$$

状态方程可以拆分为如下两条式子\

$$
\begin{aligned}
& \dot{\beta}=A_{11}\beta+A_{12}r+B_{11}\delta_f \\
& \dot{r}=A_{21}\beta+A_{22}r+B_{21}\delta_f
\end{aligned}
$$

需要消去 $v_y$\

$$
v_y=\beta v_x \\
\dot{v_y}=\dot{\beta}v_x
$$

替换 $v_y$\
看第一条动力学方程\

$$
\begin{aligned}
&
m(\dot{v_y}+v_xr)
=C_f\delta_f-\beta(C_f+C_r)-\frac{r}{v_x}(aC_f-bC_r) \\
&
m(\dot{\beta}v_x+v_xr)
=C_f\delta_f-\beta(C_f+C_r)-\frac{r}{v_x}(aC_f-bC_r) \\
&
mv_x\dot{\beta}=-(C_f+C_r)\beta-\frac{aC_f-bC_r+mv_x^2}{v_x}r+C_f\delta_f \\
&
\dot{\beta}=-\frac{C_f+C_r}{mv_x}\beta+(-1-\frac{aC_f-bC_r}{mv_x^2})r+\frac{C_f}{mv_x}\delta_f
\end{aligned}
$$

故\

$$
\begin{aligned}
& A_{11}=-\frac{C_f+C_r}{mv_x} \\
& A_{12}=-1-\frac{aC_f-bC_r}{mv_x^2} \\
& B_{11}=\frac{C_f}{mv_x}
\end{aligned}
$$

看第二条动力学方程\

$$
I_Z\dot{r}
=aC_f\delta_f-\beta(aC_f-bC_r)-\frac{r}{v_x}(a^2C_f+b^2C_r)
$$

调整可得到\

$$
\begin{aligned}
&
I_Z\dot{r}
=-(aC_f-bC_r)\beta-\frac{a^2C_f+b^2C_r}{v_x}r+aC_f\delta_f \\
&
\dot{r}=-\frac{aC_f-bC_r}{I_Z}\beta-\frac{a^2C_f+b^2C_r}{I_Zv_x}r+\frac{aC_f}{I_Z}\delta_f
\end{aligned}
$$

故\

$$
\begin{aligned}
& A_{21}=-\frac{aC_f-bC_r}{I_Z} \\
& A_{22}=-\frac{a^2C_f+b^2C_r}{I_Zv_x} \\
& B_{21}=\frac{aC_f}{I_Z}
\end{aligned}
$$

至此得到状态为 \[$\beta$, r] 的状态矩阵和输入矩阵\

$$
\begin{aligned}
&
A=
\begin{bmatrix}
-\frac{C_f+C_r}{mv_x}    & -1-\frac{aC_f-bC_r}{mv_x^2} \\
-\frac{aC_f-bC_r}{I_Z} & -\frac{a^2C_f+b^2C_r}{I_Zv_x}
\end{bmatrix} \\
&
B=
\begin{bmatrix}
\frac{C_f}{mv_x} \\
\frac{aC_f}{I_Z}
\end{bmatrix}
\end{aligned}
$$

若需要状态为 \[$v_y$, r] 的状态矩阵和输入矩阵，在推导式中将 $\beta$ 化为 $\frac{v_y}{v_x}$ 即可\

$$
\begin{aligned}
&
A=
\begin{bmatrix}
-\frac{C_f+C_r}{mv_x}    & -v_x-\frac{aC_f-bC_r}{mv_x} \\
-\frac{aC_f-bC_r}{I_Zv_x} & -\frac{a^2C_f+b^2C_r}{I_Zv_x}
\end{bmatrix} \\
&
B=
\begin{bmatrix}
\frac{C_f}{m} \\
\frac{aC_f}{I_Z}
\end{bmatrix}
\end{aligned}
$$
