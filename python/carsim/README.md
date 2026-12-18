# CarSim数据处理模块
用以处理carsim的原始数据，将其转换或分析
## unit_to_si.py
`unit_to_si.py`用以转换单位。将原始csv数据中 11 个重要参数的单位转换为国际单位\
11 个重要参数

| iso名  | 源参数名     | 原单位到iso      | 物理含义   |
|-------|----------|--------------|--------|
| t     | Time     | s            | 时间     |
| X     | Xo       | m            | 大地纵向位置 |
| Y     | Yo       | m            | 大地横向位置 |
| psi   | Yaw      | deg->rad     | 航向角    |
| vx    | Vx       | km/h->m/s    | 质心纵向速度 |
| vy    | Vy       | km/h->m/s    | 质心横向速度 |
| r     | AVz      | deg/s->rad/s | 横摆角速度  |
| ax    | Ax       | g->m/s^2     | 纵向加速度  |
| ay    | Ay       | g->m/s^2     | 横向加速度  |
| delta | Steer_L1 | deg->rad     | 前轮转角   |
| beta  | Beta     | deg->rad     | 质心侧偏角  |

## circleSteer
低速、小转向场景的自行车运动学模型验证\
分析仿真数据和模型数据的差异以及仿真数据呈现的图像结果\
关注横摆角速度r和侧向加速度ay
