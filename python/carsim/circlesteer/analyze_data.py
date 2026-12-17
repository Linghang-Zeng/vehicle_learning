"""验证二自由度自行车运动学模型。低速、小转向的场景数据。

分析仿真数据和模型数据的差异，验证模型效果。
可以试着多做几组不同条件（车速、转角）下的数据对比验证

读取数据
    纵向速度  vx
    前轮转角  delta
    横摆角速度  r
    侧向加速度  ay

carsim仿真数据（大部分数据直接从carsim的csv数据中读取）
    radius = vx_mean / r_mean
    r = r_mean
    ay = ay_mean
运动学模型（需要按照运动学稳定模型计算式进行推导）
    radius = L / tan(delta)
    r = vx / radius
    ay = vx^2 / radius


"""
from pathlib import Path
import numpy as np
import pandas as pd

TARGET = ["t", "vx", "delta", "r", "ay"]# 需要读取的数据

ROOT = Path(__file__).resolve().parents[3]
NAME = "circleSteer_15kmh_30deg.csv"  # 目标文件名
PATH = ROOT / "data" / "si" / NAME  # 目标地址

# 车辆参数数据
L = 2.866  # 前后轴距  m

def read_data(path: Path) -> dict:
    """读取目标文件数据，返回目标数据平均值

    Args:
        path (Path): 目标文件地址。

    Returns:
        dict: 目标数据
    """
    data = pd.read_csv(path)
    # print(data.head(3))
    print(data.shape)
    vx = data["vx"][500:-1]
    delta = data["delta"][500:-1]
    r = data["r"][500:-1]
    ay = data["ay"][500:-1]

    vx_mean = np.mean(vx)
    delta_mean = np.mean(delta)
    r_mean = np.mean(r)
    ay_mean = np.mean(ay)

    return {
        "vx": round(float(vx_mean), 6),
        "delta": round(float(delta_mean), 6),
        "r": round(float(r_mean), 6),
        "ay": round(float(ay_mean), 6),
    }

def analyze_sim_data(mean_data: dict) -> dict:
    """通过平均值分析仿真自行车动力学参数。以后轴中心为参考点

    Args:
        mean_data (dict): 平均值字典

    Returns:
        dict: 返回行驶半径、横摆角速度、侧向加速度
    """
    vx = mean_data["vx"]
    r = mean_data["r"]
    ay = mean_data["ay"]

    # 二自由度自行车运动学稳态模型
    radius_sim = vx / r
    r_sim = r
    ay_sim = ay

    return {
        "radius": round(float(radius_sim), 6),
        "r": round(float(r_sim), 6),
        "ay": round(float(ay_sim), 6),
    }

def analyze_model_data(mean_data: dict) -> dict:
    """给定仿真的纵向速度、前轮转角、车轴，计算模型行驶半径、横摆角速度、侧向加速度

    Args:
        mean_data (dict): 提供仿真平均纵向速度（即预定纵向速度）

    Returns:
        dict: 模型行驶半径、横摆角速度、侧向加速度
    """
    vx = mean_data["vx"]
    delta = mean_data["delta"]

    # 二自由度自行车运动学稳态模型
    radius_mod = L / np.tan(delta)
    r_mod = vx / radius_mod
    ay_mod = vx**2 / radius_mod
    return {
        "radius": round(float(radius_mod), 6),
        "r": round(float(r_mod), 6),
        "ay": round(float(ay_mod), 6),
    }

def main():
    data = read_data(PATH)
    print(data)
    sim_data = analyze_sim_data(data)
    mod_data = analyze_model_data(data)
    print(f"{sim_data}\n{mod_data}")

if __name__ == "__main__":
    main()