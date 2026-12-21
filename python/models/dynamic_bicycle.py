"""二自由度动力学模型

给定状态矩阵和输入矩阵，计算车辆在随时间变化的转向输入delta_f下，
侧向速度v_y和横摆角速度r随时间的变化规律

即研究输入为delta_f(t)时，输出[v_y(t); r(t)]的变化规律

状态矩阵参数：整车质量、轮胎侧偏刚度、整车绕z轴转动惯量、纵向速度、前后轴到整车质心距离
输入参数：delta_f(t)

这是一个开环仿真，转向输入由carsim分析后csv数据提供，模型根据输入计算响应。
不包含驾驶员、控制器或路径跟踪，也不调用carsim。最终把模型输出与carsim分析后csv数据进行对比，
验证模型良好度

"""

from pathlib import Path

import numpy as np
import pandas as pd
from pandas import DataFrame
from pandas.io.parsers import TextFileReader

# 车型'D-Class, Sedan'的参数
M_TL = 1613.1  # 整车质量 kg
IZZ_TL = 2966.532259  # 整车绕z轴转动惯量 kgm^2
L = 2.866  # 轴距 m
A = 1.13673  # 前轴到整车质心轴距 m
B = L - A  # 后轴到整车质心轴距 m

# 轮胎'Touring Tires' / '215/55 R17'的参数
CF = 80541.49  # 前轮侧偏刚度 N/rad
CR = 54522.19  # 后轮侧偏刚度 N/rad
CFF = 2*CF  # 前轴侧偏刚度 N/rad
CRR = 2*CR  # 后轴侧偏刚度 N/rad

# csv文件参数
ROOT = Path(__file__).resolve().parents[2]  # 项目根目录
NAME = "stepSteer_60kmh_30deg.csv"  # 待分析文件
PATH = ROOT / "data" / "si" / NAME  # 文件绝对地址

# 计算参数
DT = 0.01  # 积分步长

def read_data(path: Path) -> TextFileReader | DataFrame:
    """读取csv文件数据，转为DataFrame类型

    Args:
        path (Path): 目标文件地址

    Returns:
        pd.DataFrame: csv文件数据
    """
    data = pd.read_csv(path)
    return data

def get_matrix(
    v: float,
    m: float=M_TL,
    iz: float=IZZ_TL,
    a: float=A,
    b: float=B,
    cf: float=CFF,
    cr: float=CRR,
) -> dict:
    """根据车辆参数计算状态矩阵和输入矩阵

    Args:
        m (float): 整车质量
        iz (float): 整车绕z轴转动惯量
        a (float): 前轴到整车质量中心轴距
        b (float): 后轴到整车质量中心轴距
        cf (float): 前轴总侧偏刚度
        cr (float): 后轴总侧偏刚度
        v (float): 车辆纵向速度

    Returns:
        dict: A、B矩阵
    """
    a11 = -(cf+cr)/(m * v)
    a12 = -v - (a*cf - b*cr)/(m * v)
    a21 = -(a*cf - b*cr)/(iz * v)
    a22 = -(a**2*cf + b**2*cr)/(iz * v)

    b11 = cf/m
    b21 = a*cf/iz
    return {
        "a": ((a11, a12), (a21, a22)),
        "b": (b11, b21),
    }

def step():
    """根据当前状态，计算出下一刻状态"""
    pass

def main():
    data = read_data(PATH)
    print(data.head())

if __name__ == "__main__":
    main()
