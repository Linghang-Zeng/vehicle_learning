"""
T0.3 —— 读 CarSim 导出的 CSV，画通道时程图 + 俯视轨迹图。

用法（在项目根目录 `车辆学习/` 下）：
    python python/plot_carsim.py

输入：data/20261212_dlc120.csv        CarSim `Output: Excel CSV` 导出，691 列
输出：python/figures/fig_carsim_dlc120_overview.png   四通道时程（2×2）
      python/figures/fig_carsim_dlc120_path.png       双移线俯视轨迹

注意：CarSim 的 CSV 用的是「显示单位」（km/h、g、deg/s、deg），
      不是 SI。这里先按显示单位画，方便与 CarSim 的 Plot 窗口对照；
      统一换算到 SI 是下一步 T0.4 的事。
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 不弹窗，直接存文件（批量出图更稳）
import matplotlib.pyplot as plt
import pandas as pd

# ---------- 路径：以本脚本所在位置为基准，不依赖"当前文件夹" ----------
ROOT = Path(__file__).resolve().parents[2]  # visualize/ -> python/ -> 车辆学习/
CSV_PATH = ROOT / "data" / "20261212_dlc120.csv"
FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)

# ---------- 中文字体（不设的话中文全是方块） ----------
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False  # 负号正常显示

# ---------- 想看哪些通道，就改这张表 ----------
# 键 = CarSim 通道名（CSV 表头里的名字）
# 值 = (中文标签, 缩放系数, 单位)
CHANNELS = {
    "Vx":       ("车速 vx",        1.0, "km/h"),
    "Ay":       ("侧向加速度 ay",   1.0, "g"),
    "AVz":      ("横摆角速度 r",    1.0, "deg/s"),
    "Steer_L1": ("前轮转角 δ",      1.0, "deg"),
}


def plot_channels(df: pd.DataFrame, t) -> Path:
    """把 CHANNELS 里的每个通道画一张子图，自动排布。"""
    n = len(CHANNELS)
    ncols = 2
    nrows = (n + ncols - 1) // ncols

    fig, axes = plt.subplots(nrows, ncols, figsize=(6 * ncols, 3.2 * nrows))
    axes = axes.ravel()

    for ax, (ch, (label, scale, unit)) in zip(axes, CHANNELS.items()):
        ax.plot(t, df[ch] * scale, lw=1.2, color="tab:blue")
        ax.set_xlabel("时间 t (s)")
        ax.set_ylabel(f"{label} ({unit})")
        ax.set_title(f"{ch} → {label}")
        ax.grid(True, alpha=0.3)

    # 格子多出来的就隐藏掉
    for ax in axes[n:]:
        ax.set_visible(False)

    fig.suptitle("CarSim DLC @ 120 km/h ● C-Class Hatchback ● 四通道时程", y=0.995)
    fig.tight_layout()
    out = FIG_DIR / "fig_carsim_dlc120_overview.png"
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


def plot_path(df: pd.DataFrame) -> Path:
    """俯视轨迹。注意纵向 210 m、横向只有 3.6 m，等比例会压成一条线。"""
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.plot(df["Xo"], df["Yo"], lw=1.8, color="tab:red")
    ax.set_xlabel("纵向位置 X (m)")
    ax.set_ylabel("横向位置 Y (m)")
    ax.set_title("双移线俯视轨迹（纵向:横向 ≈ 58:1，Y 轴已放大，非等比例）")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    out = FIG_DIR / "fig_carsim_dlc120_path.png"
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


def main() -> None:
    if not CSV_PATH.exists():
        raise SystemExit(f"找不到输入文件：{CSV_PATH}")

    df = pd.read_csv(CSV_PATH)
    print(f"读入 {CSV_PATH.name}: {df.shape[0]} 行 × {df.shape[1]} 列")

    t = df["Time"].to_numpy()

    # 自检：打印几个关键峰值，确认读数和 CarSim Plot 一致
    print("\n--- 关键峰值自检 ---")
    for ch in ("Vx", "Ay", "AVz", "Beta", "Steer_SW", "Steer_L1"):
        if ch in df.columns:
            col = df[ch]
            print(f"{ch:9s} 峰值={col.abs().max():10.4f}   范围=[{col.min():.4f}, {col.max():.4f}]")

    out1 = plot_channels(df, t)
    out2 = plot_path(df)
    print(f"\n已保存: {out1.name}")
    print(f"已保存: {out2.name}")


if __name__ == "__main__":
    main()
