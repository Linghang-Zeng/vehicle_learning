"""验证自行车运动学模型。低速、小转向的场景数据。

对比稳定时的指标
坐标系是车辆坐标系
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

纵向速度级别划分
低速：<40 kmh
中速：40~80 kmh
高速：>80~100 kmh

前轮转角级别划分
小转角：<3~5 deg
中转角：5~15 deg
大转角：>15 deg

"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from numpy.ma.core import shape

TARGET = ["t", "vx", "delta", "r", "ay"]# 需要读取的数据

ROOT = Path(__file__).resolve().parents[3]  # 获取项目根地址
CSV_NAME = "circleSteer_15kmh_30deg.csv"  # 目标文件名
CSV_PATH = ROOT / "data" / "si" / CSV_NAME  # 目标地址
FIG_NAME = "circleSteer_15kmh_30deg.png"
FIG_PATH = ROOT / "python" / "carsim" / "circleSteer" / "figures" / FIG_NAME

# 车辆参数数据
L = 2.866  # 前后轴距  m

# 给matplotlib加中文字体，优先使用微软雅黑
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False    # 负号别变成方块

def read_data(path: Path) -> dict:
    """读取目标文件数据，返回目标数据平均值、横摆角速度最大值、侧向加速度最大值

    Args:
        path (Path): 目标文件地址。

    Returns:
        dict: 目标数据
    """
    data = pd.read_csv(path)
    print(data.shape)

    t = data["t"]
    vx = data["vx"][500:-1]
    delta = data["delta"][500:-1]
    r = data["r"]
    ay = data["ay"]

    # 均值
    vx_mean = np.mean(vx)
    delta_mean = np.mean(delta)
    r_mean = np.mean(r[500:-1])
    ay_mean = np.mean(ay[500:-1])

    # 峰值
    r_max = np.max(r)
    ay_max = np.max(ay)

    r_num = np.shape(r)[0]
    ay_num = np.shape(ay)[0]

    # 峰值时间
    r_max_time = 0
    for i in range(r_num-1):
        if r[i] == r_max:
            r_max_time = t[i]

    ay_max_time = 0
    for i in range(ay_num - 1):
        if ay[i] == ay_max:
            ay_max_time = t[i]

    # 调节时间
    r_settle_time = 0
    for i in range(r_num-1):
        if abs(r[r_num-1-i] - r_mean) >= 0.05*r_mean:
            r_settle_time = t[r_num-1-i]
            break

    ay_settle_time = 0
    for i in range(ay_num-1):
        if abs(ay[ay_num-1-i] - ay_mean) >= 0.05*ay_mean:
            ay_settle_time = t[ay_num-1-i]
            break

    return {
        "vx": round(float(vx_mean), 6),
        "delta": round(float(delta_mean), 6),
        "r": round(float(r_mean), 6),
        "ay": round(float(ay_mean), 6),
        "r_max": round(float(r_max), 6),
        "ay_max": round(float(ay_max), 6),
        "r_max_time": round(float(r_max_time), 6),
        "ay_max_time": round(float(ay_max_time), 6),
        "r_settle_time": round(float(r_settle_time), 6),
        "ay_settle_time": round(float(ay_settle_time), 6),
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

    # 自行车运动学稳态模型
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

    # 自行车运动学稳态模型
    radius_mod = L / np.tan(delta)
    r_mod = vx / radius_mod
    ay_mod = vx**2 / radius_mod
    return {
        "radius": round(float(radius_mod), 6),
        "r": round(float(r_mod), 6),
        "ay": round(float(ay_mod), 6),
    }

def bias(sim_data: dict, model_data: dict) -> None:
    """计算仿真数据和模型数据的误差

    Args:
        sim_data (dict): 仿真数据
        model_data (dict): 模型数据

    Returns:
        None
    """
    bias_radius = (
        (model_data["radius"] - sim_data["radius"]) / sim_data["radius"]
    )
    bias_r = (
        (model_data["r"] - sim_data["r"]) / sim_data["r"]
    )
    bias_ay = (
        (model_data["ay"] - sim_data["ay"]) / sim_data["ay"]
    )
    print(f"bias_radius = {bias_radius * 100:.3f} %\n"
          f"bias_r = {bias_r * 100:.3f} %\n"
          f"bias_ay = {bias_ay * 100:.3f} %")

def define_wc(vx: float, delta: float) -> str:
    """判断场景

    Args:
        vx (float): 纵向速度 m
        delta (float): 前轮转角 rad

    Returns:
        str: 结论
    """
    vxStr, deltaStr = "", ""
    vx = vx * 3.6
    delta = delta * 180 / np.pi

    if vx <= 40:
        vxStr = "低速"
    elif 40 < vx <= 80:
        vxStr = "中速"
    else:
        vxStr = "高速"

    if delta <= 5:
        deltaStr = "小转角"
    elif 5 < delta <= 15:
        deltaStr = "中转角"
    else:
        deltaStr = "大转角"

    return f"{vxStr}  {deltaStr}"

def plot_maker(
    data: pd.DataFrame, sim_data: dict, model_data:dict, path: Path
) -> None:
    """作图。两张上下排布的图像。第一张图是r(t)，第二张图是ay(t)。
    在第一张子图中同时加入r_mod，第二张子图中同时加入ay_mod。均为虚线

    Args:
        data (pd.DataFrame): 原始csv数据
        sim_data (dict): 仿真均值
        model_data (dict): 模型均值

    Returns:
        None
    """
    # 建立图
    fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(9, 7), sharex=True)
    # 从data取出x轴的时间t
    t = data["t"]
    # 在图中建两个子图，上r(t)下ay(t)，共用一个x轴

    # 画r(t)
    # 用carsim的原始数据画r(t)
    axes[0].plot(t, data["r"], label="carsim")
    # 用模型的数据画r_mod，虚线
    axes[0].axhline(y=model_data["r"], linestyle="--", label="model")
    # 给实线和虚线分别加图例，"carsim"和"模型"
    # 设置纵轴标签：横摆角速度r/(rad/s)
    axes[0].set_ylabel("横摆角速度r/(rad/s)")
    axes[0].legend()
    # 加网格
    axes[0].grid(True, alpha=0.3)

    # 画ay(t)
    # 用carsim的原始数据画ay(t)
    axes[1].plot(t, data["ay"], label="carsim")
    # 用模型的数据画ay_mod，虚线
    axes[1].axhline(y=model_data["ay"], linestyle="--", label="model")
    # 给实线和虚线分别加图例，"carsim"和"模型"
    # 设置纵轴标签：侧向加速度ay/(m/s^2)
    axes[1].set_ylabel("侧向加速度ay/(m/s^2)")
    # 设置横轴标签，时间t/s
    axes[1].set_xlabel("时间t/s")
    axes[1].legend()
    # 加网格
    axes[1].grid(True, alpha=0.3)

    # 自动调整子图间距
    fig.tight_layout()

    # 图像保存
    # 检查目录是否存在
    FIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    # 保存为png格式
    fig.savefig(FIG_PATH, dpi=300, bbox_inches="tight")
    plt.close(fig)  # 关闭图片，释放内存
    # 终端打印信息
    print(f"carsim和模型对比图片：{path}")


def main():
    data = read_data(CSV_PATH)
    print(data)
    sim_data = analyze_sim_data(data)
    mod_data = analyze_model_data(data)
    print(f"sim_data = {sim_data}\nmodel_data = {mod_data}")
    bias(sim_data, mod_data)
    print(define_wc(data["vx"], data["delta"]))
    plot_maker(pd.read_csv(CSV_PATH), sim_data, mod_data, FIG_PATH)

if __name__ == "__main__":
    main()