from pathlib import Path
import numpy as np
from numpy.typing import NDArray
import pandas as pd
from pandas import DataFrame
from pandas.io.parsers import TextFileReader
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from dataclasses import dataclass


# 车型'D-Class, Sedan'的参数
M_TL = 1613.1         # 整车质量 kg
IZZ_TL = 2966.532259  # 整车绕z轴转动惯量 kgm^2
L = 2.866             # 轴距 m
A = 1.13673           # 前轴到整车质心轴距 m
B = L - A             # 后轴到整车质心轴距 m

# 轮胎'Touring Tires' / '215/55 R17'的参数
CF = 80541.49  # 前轮侧偏刚度 N/rad
CR = 54522.19  # 后轮侧偏刚度 N/rad
CFF = 2*CF     # 前轴侧偏刚度 N/rad
CRR = 2*CR     # 后轴侧偏刚度 N/rad

# 目标文件相关参数
TARGET = "stepSteer_20kmh_sw30deg"  # 目标文件名

# csv文件参数
ROOT = Path(__file__).resolve().parents[2]  # 项目根目录
CSV_NAME = TARGET + ".csv"                  # 待分析文件
CSV_PATH = ROOT / "data" / "si" / CSV_NAME  # 文件绝对地址

# 图像文件参数
FIG_NAME = TARGET + ".png"
FIG_PATH = ROOT / "python" / "models" / "figures" / FIG_NAME

# MATLAB 全时程对比用的逐点结果
EXPORT_PATH = ROOT / "matlab" / "03_验证" / "py_2dof_20kmh.csv"

# 给matplotlib加中文字体，优先使用微软雅黑
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False    # 负号别变成方块


@dataclass(frozen=True)
class VehicleParams:
    """车辆属性类。保存车辆基础参数

    参数一旦定义就不可修改
    """
    m: float=M_TL       # 整车质量 kg
    Iz: float=IZZ_TL    # 整车质心绕 z 轴转动惯量 kg/m^2
    a: float=A          # 前轴中心到质心距离 m
    b: float=B          # 后轴中心到质心距离 m
    cf_axle: float=CFF  # 前轴侧偏刚度 N/rad
    cr_axle: float=CRR  # 后轴侧偏刚度 N/rad

class DynamicBicycleModel:
    """二自由度动力学模型

    get_matrix: 计算AB矩阵。
    step: 推算下一步状态。
    run: 推算 N 步后状态。
    get_ay: 算出模型ay数据。
    """
    def __init__(self, params, data):
        self.params = params
        self.data = data

    def get_matrix(self, vx: float):
        """计算当前状态下的AB矩阵

        Args:
            vx (float): 车辆纵向速度。

        Returns:
            tuple[NDArray[np.float64], NDArray[np.float64]]: AB矩阵
        """
        a11 = (
            -(
                self.params.cf_axle + self.params.cr_axle
            )
               / (self.params.m * vx))
        a12 = (
            -vx -
            (
                self.params.a * self.params.cf_axle
                - self.params.b * self.params.cr_axle
            )
            / (self.params.m * vx)
        )
        a21 = (
            -(
                self.params.a * self.params.cf_axle
                - self.params.b * self.params.cr_axle
              )
            / (self.params.Iz * vx)
        )
        a22 = (
            -(
                self.params.a ** 2 * self.params.cf_axle
                + self.params.b ** 2 * self.params.cr_axle
            )
            / (self.params.Iz * vx)
        )

        b11 = self.params.cf_axle / self.params.m
        b21 = (
            self.params.a * self.params.cf_axle
            / self.params.Iz
        )

        return (
            np.array([[a11, a12], [a21, a22]], dtype=np.float64),
            np.array([b11, b21], dtype=np.float64)
        )

    def step(
        self,
        x: NDArray[np.float64],
        vx: float,
        delta: float,
        dt: float
    ) -> NDArray[np.float64]:
        """根据当前状态计算下一步的状态量。

        计算式：dot_x = A @ x + B * delta。

        Args:
            x (tuple[NDArray[np.float64, NDArray[np.float64]]]): 当前状态量
                [vy, r]。
            vx (float): 纵向速度。
            delta (float): 当前车辆前轮转角。
            dt (float): 时间步长。

        Returns:
            tuple[NDArray[np.float64], NDArray[np.float64]]: 下一状态量
        """
        matrix_a, matrix_b = self.get_matrix(vx)
        dot_x = matrix_a @ x + matrix_b * delta
        return x + dot_x * dt

    def run(
        self,
        n_steps: int | None=None
    ) -> DataFrame:
        """计算由初始状态 N 后的状态

        输出数据行数：n_steps + 1

        Args:
            n_steps (int): 积分次数。默认None表示取整个区间数据计算

        Returns:
            DataFrame: 获取模型数据
        """
        if n_steps is None:
            """表示没有填写执行步数。此时计算所有数据"""
            n_steps = self.data.shape[0] - 1

        if n_steps >= self.data.shape[0]:
            raise ValueError(f"n_steps={n_steps}， 超出数据长度：{self.data.shape[0]}")

        if n_steps <= 0:
            raise ValueError(f"n_steps={n_steps}，错误的执行步数，应大于等于1")

        # 计算时间步长
        dt = compute_dt(self.data)

        # 定义状态量及输入存储表
        T_COL, VY_COL, R_COL = 0, 1, 2
        x = np.zeros((n_steps + 1, 3))
        x[0] = (
            self.data['t'].iloc[0],
            self.data['vy'].iloc[0],
            self.data['r'].iloc[0]
        )
        # 积分
        for i in range(0, n_steps):
            # 当前的状态量
            state = np.array([x[i][VY_COL], x[i][R_COL]])
            # 计算下一步的车辆状态量[vy, r]
            x[i + 1][T_COL] = self.data['t'].iloc[i + 1]
            x[i + 1][VY_COL], x[i + 1][R_COL] = (
                self.step(
                    state, self.data['vx'].iloc[i], self.data['delta'].iloc[i], dt
                )
            )

        x = pd.DataFrame(x, columns=['t', 'vy', 'r'])
        return x

    def get_ay(
        self,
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
            DataFrame: 模型横向加速度数据
        """
        n = model_data.shape[0]
        ay = np.zeros([n, 2])
        T_COL, AY_COL = 0, 1

        for i in range(0, n):
            # 计算AB矩阵
            matrix_a, matrix_b = self.get_matrix(carsim_data['vx'].iloc[i])

            ay[i][T_COL] = model_data['t'].iloc[i]
            ay[i][AY_COL] = (
                matrix_a[0][0] * model_data['vy'].iloc[i]
                +(matrix_a[0][1] + carsim_data['vx'].iloc[i])
                * model_data['r'].iloc[i]
                + matrix_b[0] * carsim_data['delta'].iloc[i]
            )

        ay = pd.DataFrame(ay, columns=['t', 'ay'])
        return ay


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

def plot_maker(
    ay_data: DataFrame,
    carsim_data: DataFrame,
    model_data: DataFrame,
    steady_time: float
):
    """作图，函数图。vy(t)、r(t)、ay(t)

    Args:
        ay_data (DataFrame): 模型ay数据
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
    axes[2].plot(
        t, ay_data['ay'], linestyle='--', linewidth=1, label="model"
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

def bias(
    ay_data: DataFrame,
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
        ay_data (DataFrame): 模型ay数据
        carsim_data (DataFrame): carsim的原始数据
        model_data (DataFrame): 模型数据
        start_time (float): 系统稳定后开始输入delta的时间，单位(s)

    Returns:
        float: 稳态开始时间
    """
    # 计算后 25% 数据的开始索引
    n_times = 1.0 / compute_dt(carsim_data)
    est_index = int((
        0.75*( carsim_data.shape[0] - start_time*n_times )
        +(start_time*n_times-1)))

    # carsim数据的估计稳态平均值
    est_vy_carsim = carsim_data['vy'][est_index:-1].mean()
    est_r_carsim = carsim_data['r'][est_index:-1].mean()
    est_ay_carsim = carsim_data['ay'][est_index:-1].mean()
    # 模型数据的估计稳态平均值
    est_vy_model = model_data['vy'][est_index:-1].mean()
    est_r_model = model_data['r'][est_index:-1].mean()
    est_ay_model = ay_data['ay'][est_index:-1].mean()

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
        for i in range(0, data.shape[0]-int(start_time*n_times)):
            if (abs(data[target].iloc[data.shape[0]-1-i] - est_mean)
                > 0.02 * abs(est_mean)):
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
    steady_index_ay_model = get_steady_point(ay_data, 'ay', est_ay_model)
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
        return data[target].iloc[index:].mean()

    # 计算稳态值
    # carsim
    steady_vy_carsim = steady(carsim_data, "vy", steady_index)
    steady_r_carsim = steady(carsim_data, "r", steady_index)
    steady_ay_carsim = steady(carsim_data, "ay", steady_index)
    #
    steady_vy_model = steady(model_data, 'vy', steady_index)
    steady_r_model = steady(model_data, 'r', steady_index)
    steady_ay_model = steady(ay_data, 'ay', steady_index)

    # 计算稳态偏差
    bias_vy = (steady_vy_model - steady_vy_carsim) / steady_vy_carsim
    bias_r = (steady_r_model - steady_r_carsim) / steady_r_carsim
    bias_ay = (steady_ay_model - steady_ay_carsim) / steady_ay_carsim

    # 输出分析结果，后续考虑改为日志输出
    print(f"<稳态时间>\n"
          f"carsim vy 稳态起点: {steady_index_vy_carsim / n_times} s\n"
          f"carsim r 稳态起点: {steady_index_r_carsim / n_times} s\n"
          f"carsim ay 稳态起点: {steady_index_ay_carsim / n_times} s\n"
          f"model vy 稳态起点: {steady_index_vy_model / n_times} s\n"
          f"model r 稳态起点: {steady_index_r_model / n_times} s\n"
          f"model ay 稳态起点: {steady_index_ay_model / n_times} s\n"
          f"选取稳态时间起点: {steady_index / n_times} s\n"
          f"<稳态值>\n"
          f"carsim vy steady: {steady_vy_carsim:.6f} m/s\n"
          f"carsim r steady: {steady_r_carsim:.6f} rad/s\n"
          f"carsim ay steady: {steady_ay_carsim:.6f} m/s^2\n"
          f"model vy steady: {steady_vy_model:.6f} m/s\n"
          f"model r steady: {steady_r_model:.6f} rad/s\n"
          f"model ay steady: {steady_ay_model:.6f} m/s^2\n"
          f"<仿真与模型偏差>\n"
          f"bias_vy = {bias_vy * 100:.3f} %\n"
          f"bias_r = {bias_r * 100:.3f} %\n"
          f"bias_ay = {bias_ay * 100:.3f} %")
    return steady_index / n_times

def export_model_results(
    model_data: DataFrame,
    ay_data: DataFrame,
    path: Path
) -> None:
    """导出 MATLAB 全时程对比使用的 Python 逐点结果。

    实际就是把之前求得的 vy、r、ay 存储到包含时间的 csv 中了，便于和carsim的csv与Simulink
    的csv对比。

    Args:
        model_data (DataFrame): 模型状态数据，含 t、vy、r。
        ay_data (DataFrame): 模型横向加速度数据，含 t、ay。
        path (Path): 输出 CSV 路径。
    """
    if not (
        len(model_data) == len(ay_data)
        and np.allclose(model_data["t"].to_numpy(), ay_data["t"].to_numpy())
    ):
        raise ValueError("model_data 与 ay_data 长度或时间轴不一致")

    result = pd.DataFrame({
        "t": model_data["t"].to_numpy(),
        "vy_py": model_data["vy"].to_numpy(),
        "r_py": model_data["r"].to_numpy(),
        "ay_py": ay_data["ay"].to_numpy(),
    })
    path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(path, index=False, float_format="%.15g")
    print(f"Python 逐点结果已保存，位置<{path}>，行数={len(result)}")

def main():
    params = VehicleParams()
    carsim_data = read_data(CSV_PATH)

    model = DynamicBicycleModel(params, carsim_data)
    model_data = model.run()

    model_ay = model.get_ay(carsim_data, model_data)
    export_model_results(model_data, model_ay, EXPORT_PATH)

    steady_time = bias(model_ay, carsim_data, model_data, 5)

    plot_maker(model_ay, carsim_data, model_data, steady_time)

    # print("\n<AB矩阵测试>")
    # matrix = model.get_matrix(20/3.6)
    # print(f"A=\n{matrix[0]}\n"
    #       f"\n"
    #       f"B=\n{matrix[1]}")
    # # 求解AB矩阵的特征值和特征向量
    # values_a, vectors_a = np.linalg.eig(matrix[0])
    # print(f"A特征值:\n{values_a}\n"
    #       f"A特征向量:\n{vectors_a}\n")
    #
    # print(f"<测试数据>\n"
    #       f"{model_data['vy'].iloc[900:912]}\n")
    pass

if __name__ == "__main__":
    main()
