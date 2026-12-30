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
from numpy.typing import NDArray
import pandas as pd
from pandas import DataFrame
from pandas.io.parsers import TextFileReader
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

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

# 目标文件相关参数
TARGET = "stepSteer_20kmh_sw30deg"  # 目标文件名

# csv文件参数
ROOT = Path(__file__).resolve().parents[2]  # 项目根目录
CSV_NAME = TARGET + ".csv"  # 待分析文件
CSV_PATH = ROOT / "data" / "si" / CSV_NAME  # 文件绝对地址

# 图像文件参数
FIG_NAME = TARGET + ".png"
FIG_PATH = ROOT / "python" / "models" / "figures" / FIG_NAME

# 给matplotlib加中文字体，优先使用微软雅黑
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False    # 负号别变成方块

# 计算参数
DT = None  # 积分步长

def read_data(path: Path) -> TextFileReader | DataFrame:
    """读取csv文件数据，转为DataFrame类型

    Args:
        path (Path): 目标文件地址

    Returns:
        pd.DataFrame: csv文件数据
    """
    print(f"csv path<{path}>")
    data = pd.read_csv(path)
    return data

def compute_dt(data: DataFrame) -> float:
    """计算时间步长

    Args:
        data (Path): csv数据

    Returns:
        float: 时间步长
    """
    if data.shape[0] >= 2:
        return data["t"].iloc[1] - data["t"].iloc[0]
    else:
        raise ValueError(f"数据不足，csv文件内数据量{data.shape[0]}")

def get_matrix(
    v: float,
    m: float=M_TL,
    iz: float=IZZ_TL,
    a: float=A,
    b: float=B,
    cf: float=CFF,
    cr: float=CRR,
) -> tuple[np.ndarray, np.ndarray]:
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
        tuple(np.array, np.array): A、B矩阵
    """
    a11 = -(cf+cr)/(m * v)
    a12 = -v - (a*cf - b*cr)/(m * v)
    a21 = -(a*cf - b*cr)/(iz * v)
    a22 = -(a**2*cf + b**2*cr)/(iz * v)

    b11 = cf/m
    b21 = a*cf/iz
    return (
        np.array([[a11, a12], [a21, a22]], dtype=np.float64),
        np.array([b11, b21], dtype=np.float64)
    )

def step(
    x: NDArray[np.float64],
    delta: float,
    matrix_a: NDArray[np.float64],
    matrix_b: NDArray[np.float64],
    dt: float
) -> NDArray[np.float64]:
    """根据当前状态，计算出下一刻状态

    Args:
        x (NDArray[np.float64]): 当前车辆状态量[vy, r]
        delta (float): 当前车辆前轮转角
        matrix_a (NDArray[np.float64]): 状态矩阵A
        matrix_b (NDArray[np.float64]): 输入矩阵B
        dt (float): 时间步长

    Returns:
        NDArray[np.float64]: 返回下一刻的横向速度和横摆角速度
    """
    assert matrix_a.shape == (2, 2), f"A 应为 (2, 2)，实际{matrix_a.shape}"
    assert matrix_b.shape == (2, ), f"B 应为 (2, )，实际{matrix_b.shape}"
    assert x.shape == (2, ), f"x 应为 (2, )，实际{x.shape}"
    assert dt is not None, f"DT 值为{dt}，没有合理积分步长"

    dot = matrix_a @ x + matrix_b * delta

    return x + dot * dt

def run(data: DataFrame, n_steps: int) -> DataFrame:
    """逐步积分，根据初始状态和输入数据，推算出 N 步后的状态

    Args:
        data (DataFrame): carsim的csv数据，
            从中获取时间步长、纵向速度、输入delta和初始状态量
        n_steps (int): 需要积分计算的次数，即看n_steps步后的状态

    Returns:
        DataFrame: n_steps步后的车辆状态量
    """
    if n_steps >= data.shape[0]:
        raise ValueError(f"n_steps={n_steps}， 超出数据长度：{data.shape[0]}")

    # 计算时间步长
    dt = compute_dt(data)

    # 定义状态量及输入存储表
    T_COL, VY_COL, R_COL = 0, 1, 2
    x = np.zeros((n_steps+1, 3))
    x[0] = data['t'].iloc[0], data['vy'].iloc[0], data['r'].iloc[0]
    # 积分
    for i in range(0, n_steps):
        # 当前的状态量
        state = np.array([x[i][VY_COL], x[i][R_COL]])
        # 计算当前的AB矩阵
        matrix_a, matrix_b = get_matrix(
            data['vx'][i], M_TL, IZZ_TL, A, B, CFF, CRR
        )
        # 计算下一步的车辆状态量[vy, r]
        x[i+1][T_COL] = data['t'][i+1]
        x[i+1][VY_COL], x[i+1][R_COL] = (
            step(state, data['delta'].iloc[i], matrix_a, matrix_b, dt)
        )

    x = pd.DataFrame(x, columns=['t', 'vy', 'r'])
    return x

def plot_maker(
    carsim_data: DataFrame,
    model_data: DataFrame,
    steady_time: float
):
    """作图，函数图。vy(t)、r(t)、ay(t)

    Args:
        carsim_data (DataFrame): carsim仿真数据
        model_data (DataFrame): 模型数据
        steady_time (float): 稳态开始时间。是多个系统选择的
    """
    fig, axes = plt.subplots(nrows=3, ncols=1, figsize=(10, 10), sharex=True)
    # 提取横轴数据
    t = carsim_data['t']

    # 加入表示稳态开始时间的竖直虚线
    if steady_time is not None:
        for ax in axes:
            ax.axvline(
                steady_time,
                color="red",
                linestyle=":",
                linewidth=1,
                label="稳态起点",
                alpha=0.8
            )

    axes[0].xaxis.set_major_locator(MultipleLocator(1))
    # 图一，vy(t)
    axes[0].plot(t, carsim_data['vy'], linewidth=1, label="carsim")
    axes[0].plot(
        t, model_data['vy'], linestyle='--', linewidth=1, label="model"
    )
    axes[0].set_ylabel("横向速度vy/[m/s]")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # 图二，r(t)
    axes[1].plot(t, carsim_data['r'], linewidth=1, label="carsim")
    axes[1].plot(
        t, model_data['r'], linestyle='--', linewidth=1, label="model"
    )
    axes[1].set_ylabel("横摆角速度r/[rad/s]")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    # 图三，ay(t)
    axes[2].plot(t, carsim_data['ay'], linewidth=1, label="carsim")
    model_ay2 = get_ay(carsim_data, model_data)  # 计算模型横向加速度
    axes[2].plot(
        t, model_ay2['ay'], linestyle='--', linewidth=1, label="model"
    )
    axes[2].set_xlabel("时间t/[s]")
    axes[2].set_ylabel("横向加速度ay/[m/s^2]")
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)

    fig.tight_layout()

    FIG_PATH.parent.mkdir(exist_ok=True, parents=True)  # 检查图像文件父目录是否存在
    fig.savefig(FIG_PATH, dpi=300, bbox_inches="tight")  # 保存图片
    plt.close(fig)
    print(f"图像已保存，位置<{FIG_PATH}>")

def get_ay(
    carsim_data: DataFrame,
    model_data: DataFrame,
):
    """计算模型横向加速度

    计算式：
        ay = dot_vy + vx * r
    根据车辆状态方程
        dot_vy = A11*vy + A12*r + B11*delta
    将ay带入状态方程得到
        ay = A11*vy + (A12 + vx)*r + B11*delta

    需要提供每一时刻的横向速度微分、纵向加速度、横摆角速度

    Args:
        carsim_data (DataFram): carsim数据，这里提供纵向速度、前轮转角
        model_data (DataFrame): 模型数据，这里提供横向速度、横摆角速度

    Returns:
        DataFrame: 模型横向加速度
    """
    n = model_data.shape[0]
    ay = np.zeros([n, 2])
    T_COL, AY_COL = 0, 1

    for i in range(0, n):
        # 计算AB矩阵
        matrix_a, matrix_b = get_matrix(
            carsim_data['vx'][i], M_TL, IZZ_TL, A, B, CFF, CRR
        )

        ay[i][T_COL] = model_data['t'].iloc[i]
        ay[i][AY_COL] = (
            matrix_a[0][0]*model_data['vy'].iloc[i] +
            (matrix_a[0][1]+carsim_data['vx'].iloc[i])*model_data['r'].iloc[i] +
            matrix_b[0] * carsim_data['delta'].iloc[i]
        )

    ay = pd.DataFrame(ay, columns=['t', 'ay'])
    return ay

def bias(
    carsim_data: DataFrame,
    model_data: DataFrame,
    start_time: float,
) -> float:
    """计算carsim和模型的横向速度、横摆角速度、横向加速度的稳态值，并计算稳态值的偏差

    稳态值的计算：在稳态时间后视为进入稳态，取这段时间之后的平均值
    进入稳态的判断：响应进入最终的 2% 误差带
    误差带估算：从角阶跃开始的数据段到结束，用最后 25% 的数据平均值做估计稳态值
        随后用这个估计稳态值计算 2% 的误差带。

    Args:
        carsim_data (DataFrame): carsim的原始数据
        model_data (DataFrame): 模型数据
        start_time (float): 系统稳定后开始输入delta的时间，单位(s)

    Returns:
        None
    """
    # 计算后 25% 数据的开始索引
    est_index = int((
        0.75*( carsim_data.shape[0] - start_time*100 )
        +(start_time*100-1)))

    # 计算带有ay的模型数据
    ay_model_data = get_ay(carsim_data, model_data)

    # carsim数据的估计稳态平均值
    est_vy_carsim = carsim_data['vy'][est_index:-1].mean()
    est_r_carsim = carsim_data['r'][est_index:-1].mean()
    est_ay_carsim = carsim_data['ay'][est_index:-1].mean()
    # 模型数据的估计稳态平均值
    est_vy_model = model_data['vy'][est_index:-1].mean()
    est_r_model = model_data['r'][est_index:-1].mean()
    est_ay_model = ay_model_data['ay'][est_index:-1].mean()

    def get_steady_point(
        data: DataFrame, target: str, est_mean: float) -> int:
        """获取稳态起始时间点

        稳态起始时间：最后一个超出误差带的时刻之后的下一个时刻，这一刻开始，到数据结束，所有
            点都在误差带内

        Args:
            data (DataFrame): 待处理数据，应包含t字段和目标字段
            target (str): 目标
            est_mean (float): 估计稳态值

        Returns:
            int: 稳态时间的索引
        """
        for i in range(0, data.shape[0]-int(start_time*100)):
            if abs(data[target][data.shape[0]-1-i] - est_mean)/ est_mean >= 0.02:
                return data.shape[0]-i
        raise ValueError("can't get steady point")

    # carsim、模型数据没有较大扰动，因此可以从后往前找稳态时间点
    # carsim
    steady_index_vy_carsim = get_steady_point(carsim_data, 'vy', est_vy_carsim)
    steady_index_r_carsim = get_steady_point(carsim_data, 'r', est_r_carsim)
    steady_index_ay_carsim = get_steady_point(carsim_data, 'ay', est_ay_carsim)
    # model
    steady_index_vy_model = get_steady_point(model_data, 'vy', est_vy_model)
    steady_index_r_model = get_steady_point(model_data, 'r', est_r_model)
    steady_index_ay_model = get_steady_point(ay_model_data, 'ay', est_ay_model)
    # 选取稳态开始时间索引的最大值，后续使用同一段窗口
    steady_index = max(
        [steady_index_vy_carsim, steady_index_r_carsim, steady_index_ay_carsim,
         steady_index_vy_model, steady_index_r_model, steady_index_ay_model]
    )

    def steady(data: DataFrame, target: str, index: int) -> float:
        """计算稳态值

        Args:
            data (DataFrame): 待处理数据
            target (str): 目标
            index (int): 目标索引
        """
        return data[target][index:].mean()

    # 计算稳态值
    # carsim
    steady_vy_carsim = steady(carsim_data, "vy", steady_index)
    steady_r_carsim = steady(carsim_data, "r", steady_index)
    steady_ay_carsim = steady(carsim_data, "ay", steady_index)
    #
    steady_vy_model = steady(model_data, 'vy', steady_index)
    steady_r_model = steady(model_data, 'r', steady_index)
    steady_ay_model = steady(ay_model_data, 'ay', steady_index)

    # 计算稳态偏差
    bias_vy = (steady_vy_model - steady_vy_carsim) / steady_vy_carsim
    bias_r = (steady_r_model - steady_r_carsim) / steady_r_carsim
    bias_ay = (steady_ay_model - steady_ay_carsim) / steady_ay_carsim

    # 输出分析结果，后续考虑改为日志输出
    print(f"carsim vy 稳态起点: {steady_index_vy_carsim / 100.0} s\n"
          f"carsim r 稳态起点: {steady_index_r_carsim / 100.0} s\n"
          f"carsim ay 稳态起点: {steady_index_ay_carsim / 100.0} s\n"
          f"model vy 稳态起点: {steady_index_vy_model / 100.0} s\n"
          f"model r 稳态起点: {steady_index_r_model / 100.0} s\n"
          f"model ay 稳态起点: {steady_index_ay_model / 100.0} s\n"
          f"选取稳态起点: {steady_index / 100.0} s\n"
          f"bias_vy = {bias_vy * 100:.3f} %\n"
          f"bias_r = {bias_r * 100:.3f} %\n"
          f"bias_ay = {bias_ay * 100:.3f} %")
    return steady_index / 100.0

def main():
    carsim_data = read_data(CSV_PATH)
    model_data = run(carsim_data, 1000)
    steady_time = bias(carsim_data, model_data, 5)
    plot_maker(carsim_data, model_data, steady_time)

if __name__ == "__main__":
    main()
