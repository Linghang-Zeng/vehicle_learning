"""
将carsim获取的原始csv数据单位转化为国际标准单位

每次转换记得输入对应的文件名 TARGET

现阶段仅作11个物理量的单位转换
iso名    源参数名    原单位到iso     物理含义
t       Time        s               时间
X       Xo          m               大地纵向位置
Y       Yo          m               大地横向位置
psi     Yaw         deg->rad        航向角
vx      Vx          km/h->m/s       质心纵向速度
vy      Vy          km/h->m/s       质心横向速度
r       AVz         deg/s->rad/s    横摆角速度
ax      Ax          g->m/s^2        纵向加速度
ay      Ay          g->m/s^2        横向加速度
delta   Steer_L1    deg->rad        前轮转角
beta    Beta        deg->rad        质心侧偏角
"""

from pathlib import Path

import pandas as pd
import numpy as np

# 路径，本文件在python/carsim/中，csv文件在data/中
ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
SI = ROOT / "data" / "si"
TARGET = "circleSteer_15kmh_30deg.csv"
RAW_DATA = RAW / TARGET
SI_DATA = SI / TARGET

# 参数顺序列表
COLUMNS = ['t', 'X', 'Y', 'psi', 'vx', 'vy', 'r', 'ax', 'ay', 'delta', 'beta']
# 系数转换字典
CHANNEL_MAP = {
    'Time': ('t', 1.0),
    'Xo': ('X', 1.0),
    'Yo': ('Y', 1.0),
    'Yaw': ('psi', np.pi / 180),
    'Vx': ('vx', 1 / 3.6),
    'Vy': ('vy', 1 / 3.6),
    'AVz': ('r', np.pi / 180),
    'Ax': ('ax', 9.80665),
    'Ay': ('ay', 9.80665),
    'Steer_L1': ('delta', np.pi / 180),
    'Beta': ('beta', np.pi / 180),
}

def main() -> None:
    # 取原始数据
    df = pd.read_csv(RAW_DATA)
    sel = df[list(CHANNEL_MAP.keys())]
    print('检查数据行列数及名称' + '-'*50)
    print(sel.shape, '\n', sel.columns)

    # 单位换算
    si = {}  # 最终iso表
    print('单位换算' + '-'*50)
    for channel in sel.columns.tolist():
        si[CHANNEL_MAP[channel][0]] = sel[channel] * CHANNEL_MAP[channel][1]

    # 将iso转换为DataFrame
    si_dataframe = pd.DataFrame(si)[COLUMNS]

    # 检查数据
    print(f"vx_mean = {si_dataframe['vx'].mean()} m/s\n"
          f"vy_mean = {si_dataframe['vy'].mean()} m/s\n"
          f"|ax|_max = {si_dataframe['ax'].abs().max()} m/s^2\n"
          f"|ay|_max = {si_dataframe['ay'].abs().max()} m/s^2\n"
          f"|r|_max = {si_dataframe['r'].abs().max()} rad/s\n"
          f"psi_range = [{si_dataframe['psi'].min():.4f}, {si_dataframe['psi'].max():.4f}] rad\n")

    # 检查父目录是否存在，不存在就一起建立
    SI.mkdir(parents=True, exist_ok=True)

    # 写csv
    si_dataframe.to_csv(SI_DATA, index=False, float_format='%.6g')
    print('CSV文件已建立')


if __name__ == "__main__":
    print('start program' + '-'*50)
    main()


