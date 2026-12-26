# 20261224_stepsteer_20kmh_sw30deg
## 测试场景信息
- 测试时间：
- 数据库：Learning_project
- 车辆：D-Class, Sedan
- CarSim Run ID：Run_2f1a98b8-d4e3-47d8-a9b9-015dfa222c92
## 车辆参数配置
- 整车质量：$m=M_TL=1613.1kg$
- 整车z轴转动惯量：$I_Z=IZZ_TL=2966.532259(kgm^2)$
- 轴距：$L=2866mm=2.866m$
- 前轴中心到整车质心距离：$a=LX_CG_TL=1136.73mm=1.13673m$
- 后轴中心到质心距离：$b=L-a=1729.27mm=1.72927m$
- 前轴载荷：$F_{zf}=mg\frac{b}{L}=9538.37N$
- 后轴载荷：$F_{zr}=mg\frac{a}{L}=6270.01N$
- 前轮载荷：$F_{zf2}=\frac{F_zf}{2}=4769.18N$
- 后轮载荷：$F_{zr2}=\frac{F_{zr}}{2}=3135.01N$
- 以0°到0.5°的斜率求取侧偏刚度；$F_y(0°)=0$，$0.5°=0.0087266rad$
- 按实际静载在相邻$F_z$列间线性插值：前轮$F_y(0.5°)≈702.86N$，后轮$F_y(0.5°)≈475.80N$
- 前轮侧偏刚度：$C_f|_{F_z=F_{zf2}}=80541.49N/rad$
- 后轮侧偏刚度：$C_r|_{F_z=F_{zr2}}=54522.19N/rad$
- 前轴侧偏刚度：$C_f'=2C_f=161082.99N/rad$
- 后轴侧偏刚度：$C_r'=2C_r=109044.38N/rad$
- 纵向车速：$v_x=20km/h=5.56m/s$
- 前轮偏转角(5s后)：$\delta_f=0.03103rad$
## 分析目标
- 车辆的模型状态量和carsim状态量的一致性、偏差量
- 模型与carsim的状态量稳态值
- 速度对模型效果的影响
- 前轮转角对模型效果的影响
## 使用程序
- `unit_to_si.py`：从carsim原始数据中提取出目标数据，并转换为国际标准单位
- `dynamic_bicycle.py`：测试二自由度动力学模型的输出数据和carsim仿真数据的贴合度。观察 \[vy, r] 数据以及 vy(t), r(t), ay(t) 函数图像
- `analyze_data.py`：稳态偏差分析。动态特性分析。
## 数据
**dynamic_bicycle.py**
```
bias_vy = 0.560 %
bias_r = 0.454 %
bias_ay = 0.511 %
```
低速小转角场景下半径、横摆角速度、横向加速度的偏差小于 1%

## 图像
<img src="../../images/stepSteer_20kmh_sw30deg.png">

