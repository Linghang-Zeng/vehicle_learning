# 20261217_circlesteer_15kmh_30deg.md
## 测试场景信息
- 测试时间：2026.12.17
- 场景与工况：
- 数据库：Learning_project
- 车辆：D-Class Sedan
- CarSim Run ID：Run_b58f5f38-6be6-452f-84b7-a514ad79a320
- 原始文件：data/raw/circleSteer_15kmh_30deg.csv
- 转换文件：data/si/circleSteer_15kmh_30deg.csv
- 用途：分析低速转向场景下的自行车运动学模型
## 关键输入参数
- 车速：15km/h
- 方向盘转角：30度
- 转向输入形式：从0s很快转到30度
- 场景最大时间：15s
- 文件输出时间步长：0.01s
## 分析输出
- 前轮转角：$\delta_f$
- 纵向速度：$v_x$
- 横向速度：$v_y$
- 横摆角速度：$r$



## 状态
- 已有转换后的 csv 文件
- 数据偏差已计算并分析，偏差小于 0.5%
- 已经做好图像
- 下一步可以作图可以对中高速、中大转角场景进行测试验证，也可以直接进入下一个模型的验证

## 数据提取
提取稳定状态的数据均值（5s~倒数第二个数据）和横摆角与侧向加速度最大值
```
vx = data["vx"][500:-1]
delta = data["delta"][500:-1]
r = data["r"][500:-1]
ay = data["ay"][500:-1]

vx_mean = np.mean(vx)
delta_mean = np.mean(delta)
r_mean = np.mean(r)
ay_mean = np.mean(ay)

r_max = np.max(data["r"])
ay_max = np.max(data["ay"])

{
'vx': 4.166701, 'delta': 0.031267, 'r': 0.045266, 
'ay': 0.188607, 'r_max': 0.061801, 'ay_max': 0.879833, 'r_max_time': 0.16, 'ay_max_time': 0.05, 'r_settle_time': 0.68, 'ay_settle_time': 1.12
}
```
可以看到，方向盘输入转角30度，但是前轮实际转角约为 0.031267 rad，即 1.791 度

## 计算式
仿真
```
vx = mean_data["vx"]
r = mean_data["r"]
ay = mean_data["ay"]

radius_sim = vx / r
r_sim = r
ay_sim = ay
```
模型
```
vx = mean_data["vx"]
delta = mean_data["delta"]

radius_mod = L / np.tan(delta)
r_mod = vx / radius_mod
ay_mod = vx**2 / radius_mod
```

## 数据对比
得到仿真数据和模型数据的行驶半径radius、横摆角速度r、侧向加速度ay
计算偏差bias\
结果如下
```
{
'vx': 4.166701, 'delta': 0.031267, 'r': 0.045266, 
'ay': 0.188607, 'r_max': 0.061801, 'ay_max': 0.879833, 'r_max_time': 0.16, 'ay_max_time': 0.05, 'r_settle_time': 0.68, 'ay_settle_time': 1.12
}
sim_data = {'radius': 92.049242, 'r': 0.045266, 'ay': 0.188607}
model_data = {'radius': 91.632263, 'r': 0.045472, 'ay': 0.189468}
bias_radius = -0.453 %
bias_r = 0.455 %
bias_ay = 0.457 %
```
误差小于 0.5%

## 图像
![低速定圆与运动学模型对比](../../images/circleSteer_15kmh_30deg.png)
发现仿真数据图像形似欠阻尼二阶系统
```
分析数据
r_sim_max = 0.061801
r_sim_steady = 0.045266
ay_sim_max = 0.879833
ay_sim_steady = 0.188607

超调量
Delta_r = (
	(r_sim_max - r_sim_steady) / r_sim_steady*100%
	) = 36.53 %
Delta_ay = (
	(ay_sim_max - ay_sim_steady) / ay_sim_steady*100%
	) = 366.49 %

峰值时间
r_max_time = 0.16 s
ay_max_time = 0.05 s

调节时间（5%带宽）
r_settle_time = 0.68 s
ay_settle_time = 1.12 s
```

## 结论
在15kmh低速、1.791度小前轮转角的场景下仿真数据和模型数据的偏差小于 0.5%。\
低速小转角场景下自行车运动学模型对稳态的预测较为准确。\
初始时因纵向速度为15kmh、前轮转角未到达目标值（仍处于0，在0.1s才到达0.0354）、车身未达到稳定状态而产生振荡，但是很快进入稳态。\
自行车运动学模型无法解释起步的峰值和振荡。\
\
下一步可以尝试对中高速、中大转角场景进行测试与验证。