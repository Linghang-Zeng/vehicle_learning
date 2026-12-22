"""用一个已知的理论圆轨迹验证运动学自行车模型

对比轨迹
坐标系是地图坐标系
本文件中可复用的部分
    step()函数：自行车模型。由当前状态得到一个步长后的状态
    run()函数：step 的循环使用。由给定初始状态得到 N 步后的状态
本文件输出的图片只是用于验证自行车模型的效果

一种适用于中、低速场景的简单车辆运动学模型
以下将后轴中心作为参考点进行分析（涉及的量少，好分析）
以下仅考虑前轮转向，后轮不可转向
以下单位采用国际标准

前提假设
1. 水平运动，忽略俯仰、侧倾
2. 左右轮转角近似相等
3. 忽略轮胎受到的侧向力
4. 忽略前后轴载荷的转移
5. 车身及悬架系统是刚性的

计算式
vX=v*cos(psi)  # 沿X向的速度
vY=v*sin(psi)  # 沿Y向的速度
r=v/R=v/L*tan(delta_f)  # 参考点（后轴中心）横摆角速度

常量定义
V: 车速  m/s
PSI: 车辆横摆角  rad
L: 车辆前后轴距  m
DELTA_F: 车辆前轮转角  rad
DT: 时间步长  s

理论车辆运动常量
R=L/tan(delta_f)  # 运动半径
T=2*pi*R/V  # 运动一圈的时长
N=T/DT  # 一圈的步数
"""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# 给matplotlib加中文字体，优先使用微软雅黑
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False    # 负号别变成方块

# 常量参数
V = 5
L = 2.7
DELTA_F = 5 * np.pi / 180
DT = 0.01

R = L/np.tan(DELTA_F)
T = 2*np.pi*R/V
N = int(T/DT)

# 坐标图保存路径
ROOT = Path(__file__).resolve().parents[0]
FIG_PATH = ROOT / "figures" / "circle_kinematic_bicycle.png"

def step(
    x: float,
    y: float,
    psi: float
) -> tuple[float, float, float]:
    """计算一个时间步长后的x、y和psi

    需要计算微分dx、dy和dpsi，再更新状态
    Args:
        x (float): 当前车辆x坐标
        y (float): 当前车辆y坐标
        psi (float): 当前车辆横摆角

    Returns:
        tuple[float, float, float]: 返回一个时间步长后的车辆x、y坐标和横摆角
    """
    # 瞬时速度
    vX = V*np.cos(psi)
    vY = V*np.sin(psi)
    r = V/L * np.tan(DELTA_F)

    # 一个时间步长内的位移
    dX = vX*DT
    dY = vY*DT
    dpsi = r*DT

    return x+dX, y+dY, psi+dpsi

def run(
    x0: float,
    y0: float,
    psi0: float,
    n_steps: int
) -> np.ndarray:
    """由原始位置持续运动n步，记录每一步的x、y坐标和横摆角。

    Args:
        x0 (float): 初始位置的x坐标。
        y0 (float): 初始位置的y坐标。
        psi0 (float): 初始位置的横摆角。
        n_steps (int): 运行步数。

    Returns:
        np.ndarray: 一个(N, 3)数组，记录每一步结果的车辆状态。
            第0列为x坐标，第1列为y坐标，第2列为横摆角。
    """

    track = np.zeros((n_steps+1, 3))
    track[0] = x0, y0, psi0
    for i in range(1, n_steps + 1):
        track[i] = step(*track[i-1])

    return track

def bias(track: np.ndarray) -> tuple[float, float, float]:
    """计算模型轨迹圆与预期轨迹圆的偏差

    偏差项目：半径偏差、圆度、闭合距离
    Args:
        track (np.ndarray): 轨迹数组(N, 3)。

    Returns:
        tuple[float, float, float]: 圆度、半径偏差、最后一点的闭合距离
    """
    x = track[:, 0]
    y = track[:, 1]
    # 每个点到圆心的距离
    r = np.sqrt(x ** 2 + (y - R) ** 2)
    mean_r = np.mean(r)  # 半径平均
    std_r = np.std(r)  # 半径标准差

    # 计算圆度
    roundness = std_r / mean_r
    # 计算半径偏差
    bias_r = abs(mean_r - R) / R
    # 闭合距离
    final_dist = np.hypot(
        track[-1][0] - track[0][0],
        track[-1][1] - track[0][1]
    )

    return float(roundness), float(bias_r), float(final_dist)

def plot_circle(
    track: np.ndarray,
    out_path: Path,
) -> None:
    """绘制理论轨迹圆和实际轨迹圆

    Args:
        track (np.ndarray): 实际圆各点数据，(N, 3)
        out_path (Path): 坐标图保存路径

    Returns:
        None
    """
    # 参数方程生成理论轨迹圆
    phi = np.linspace(0, 2 * np.pi, 400)
    x_ref = R * np.sin(phi)
    y_ref = R - R * np.cos(phi)

    # 建图
    fig, axe = plt.subplots(figsize=(8, 8))
    axe.plot(x_ref, y_ref, "r--", lw=1.5, label="理论圆")
    axe.plot(track[:, 0], track[:, 1], "b--", lw=1.0, label="track")

    # 标注起点和圆心
    axe.plot(0, 0, "ko", ms=6, label="起点/终点")
    axe.plot(0, R, "k+", ms=10, label="圆心")

    # 图中文本说明
    ratio = track[:, 1].max() / R
    axe.text(0.03, 0.95,
            f"R = {R:.2f} m\n"
            f"最大横向偏移 = {track[:, 0].max():.2f} m\n",
            transform=axe.transAxes, va="top", fontsize=9,
            bbox=dict(boxstyle="square", fc="w", lw=0.8),)

    # 格式
    axe.set_aspect("equal")          # 等比例，否则圆被压扁
    axe.set_xlabel("X 坐标 [m]")
    axe.set_ylabel("Y 坐标 [m]")
    axe.set_title("运动学单车模型：理论圆对比实际圆")
    axe.grid(True, alpha=0.3)
    axe.legend(loc="upper right", fontsize=8)

    # 保存文件
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"已保存: {out_path}")

def main():
    track = run(0.0, 0.0, 0.0, N)
    bias_list = bias(track)
    print(f"roundness: {bias_list[0]}, bias_r: {bias_list[1]}, final_dist: {bias_list[2]}")
    plot_circle(track, FIG_PATH)

if __name__ == "__main__":
    main()