"""生成基于线性回归的 MSE 三项分解示例图。"""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np


CJK = "Microsoft YaHei"
for candidate in [
    "SimSun",
    "Noto Serif CJK SC",
    "Source Han Serif SC",
    "Noto Serif CJK JP",
    "Microsoft YaHei",
]:
    try:
        mpl.font_manager.findfont(candidate, fallback_to_default=False)
        CJK = candidate
        break
    except ValueError:
        continue

FONT_SIZE = 15
LEGEND_TEXT_GAP = 0.35
LINE_WIDTH = 1.65
ONE_TO_ONE_COLOR = "#6F6F6F"
SERIES_COLORS = ("#EE7733", "#AA3377", "#4477AA")
POINT_ALPHAS = (0.70, 0.70, 0.70)
GRID_COLOR = "0.86"
OUTPUT_DIR = Path(__file__).resolve().parent / "metrics"

mpl.rcParams.update(
    {
        "font.family": ["Times New Roman", CJK, "DejaVu Serif"],
        "axes.unicode_minus": False,
        "font.size": FONT_SIZE,
        "axes.labelsize": FONT_SIZE,
        "axes.linewidth": 1.0,
        "legend.fontsize": FONT_SIZE,
        "xtick.labelsize": FONT_SIZE,
        "ytick.labelsize": FONT_SIZE,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.width": 0.9,
        "ytick.major.width": 0.9,
        "axes.spines.top": True,
        "axes.spines.right": True,
    }
)


def standardize(values: np.ndarray, mean: float, std: float) -> np.ndarray:
    """按总体标准差将序列变换到指定均值和标准差。"""
    centered = values - values.mean()
    return mean + std * centered / centered.std()


def orthogonal_residual(
    reference: np.ndarray,
    rng: np.random.Generator,
    variance: float,
) -> np.ndarray:
    """生成均值为零、与参照序列正交且方差给定的残差。"""
    centered_reference = reference - reference.mean()
    residual = rng.normal(size=reference.size)
    residual -= residual.mean()
    residual -= (
        np.dot(residual, centered_reference)
        / np.dot(centered_reference, centered_reference)
    ) * centered_reference
    residual -= residual.mean()
    return residual * np.sqrt(variance) / residual.std()


def decomposition(
    simulation: np.ndarray,
    reference: np.ndarray,
) -> dict[str, float]:
    """计算 Gauch 线性回归形式的 MSE 分解。"""
    centered_reference = reference - reference.mean()
    centered_simulation = simulation - simulation.mean()
    variance_reference = np.mean(centered_reference**2)
    variance_simulation = np.mean(centered_simulation**2)
    covariance = np.mean(centered_reference * centered_simulation)
    slope = covariance / variance_reference
    correlation_squared = covariance**2 / (
        variance_reference * variance_simulation
    )

    squared_bias = (simulation.mean() - reference.mean()) ** 2
    nonunity_slope = (slope - 1.0) ** 2 * variance_reference
    lack_of_correlation = max(
        0.0, (1.0 - correlation_squared) * variance_simulation
    )
    mse = np.mean((simulation - reference) ** 2)
    if not np.isclose(
        mse,
        squared_bias + nonunity_slope + lack_of_correlation,
        rtol=1e-10,
        atol=1e-12,
    ):
        raise RuntimeError("MSE 三项分解未通过数值一致性检查。")

    return {
        "SB": squared_bias,
        "NU": nonunity_slope,
        "LC": lack_of_correlation,
        "R2": correlation_squared,
        "slope": slope,
    }


def main() -> None:
    rng = np.random.default_rng(17)
    sample_size = 180

    # 参照序列的总体方差固定为 2.25，使模拟 F 的 NU 恰为 0.36。
    reference = standardize(rng.normal(size=sample_size), mean=5.0, std=1.5)
    simulation_e = reference + 2.0
    simulation_f = reference.mean() + 0.6 * (reference - reference.mean())

    # 不能直接叠加普通随机噪声：有限样本下它会同时改变均值和回归斜率。
    # 经去均值、正交投影和缩放后，模拟 G 只有 LC=1.10 非零。
    residual_g = orthogonal_residual(reference, rng, variance=1.10)
    simulation_g = reference + residual_g

    simulations = (simulation_e, simulation_f, simulation_g)
    titles = ("(a) 模拟 E：仅有偏差项", "(b) 模拟 F：仅有斜率项", "(c) 模拟 G：仅有离散项")
    statistics = [decomposition(simulation, reference) for simulation in simulations]

    fig, axes = plt.subplots(1, 3, figsize=(12.8, 4.8), facecolor="white")
    fig.subplots_adjust(left=0.07, right=0.89, bottom=0.15, top=0.74, wspace=0.16)

    plot_min = min(reference.min(), *(simulation.min() for simulation in simulations))
    plot_max = max(reference.max(), *(simulation.max() for simulation in simulations))
    margin = 0.05 * (plot_max - plot_min)
    limits = (plot_min - margin, plot_max + margin)
    line_x = np.array(limits)

    for axis, simulation, color, point_alpha, stat in zip(
        axes, simulations, SERIES_COLORS, POINT_ALPHAS, statistics
    ):
        axis.set_box_aspect(1)
        axis.plot(
            line_x,
            line_x,
            color=ONE_TO_ONE_COLOR,
            ls="--",
            lw=LINE_WIDTH,
            alpha=0.8,
            zorder=4,
        )
        axis.scatter(
            reference,
            simulation,
            s=28,
            color=color,
            edgecolors="none",
            alpha=point_alpha,
            label="配对点",
            zorder=2,
        )
        fitted = simulation.mean() + stat["slope"] * (
            line_x - reference.mean()
        )
        axis.plot(
            line_x,
            fitted,
            color=color,
            lw=LINE_WIDTH,
            label=f"回归线（斜率 = {stat['slope']:.2f}）",
            zorder=3,
        )
        axis.set_xlim(limits)
        axis.set_ylim(limits)
        axis.set_xlabel("参照值 O")
        axis.grid(axis="y", color=GRID_COLOR, lw=0.55)
        axis.set_axisbelow(True)
        axis.tick_params(top=False, right=False, length=4)
        axis.text(
            0.035,
            0.965,
            (
                f"SB = {stat['SB']:.2f}\n"
                f"NU = {stat['NU']:.2f}\n"
                f"LC = {stat['LC']:.2f}\n"
                f"R² = {stat['R2']:.2f}"
            ),
            transform=axis.transAxes,
            ha="left",
            va="top",
            fontsize=FONT_SIZE,
            color="0.15",
            bbox={
                "facecolor": "white",
                "edgecolor": "none",
                "alpha": 0.88,
                "pad": 1.5,
            },
        )

    axes[0].set_ylabel("模拟值 S")

    fig.canvas.draw()
    title_y = max(axis.get_position().y1 for axis in axes) + 0.075
    for axis, title in zip(axes, titles):
        position = axis.get_position()
        fig.text(
            position.x0,
            title_y,
            title,
            fontsize=FONT_SIZE,
            ha="left",
            va="bottom",
            alpha=1.0,
        )
        handles, labels = axis.get_legend_handles_labels()
        fig.legend(
            handles,
            labels,
            ncol=2,
            frameon=False,
            loc="upper center",
            bbox_to_anchor=(
                (position.x0 + position.x1) / 2,
                title_y - 0.012,
            ),
            bbox_transform=fig.transFigure,
            handlelength=1.25,
            handletextpad=LEGEND_TEXT_GAP,
            columnspacing=0.75,
            labelspacing=0.25,
            borderaxespad=0,
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "variance_decomposition.png"
    fig.savefig(
        output_path,
        dpi=350,
        bbox_inches="tight",
        pad_inches=0.08,
        facecolor="white",
    )
    plt.close(fig)

    for label, stat in zip("EFG", statistics):
        print(
            f"{label}: SB={stat['SB']:.2f}, NU={stat['NU']:.2f}, "
            f"LC={stat['LC']:.2f}, R2={stat['R2']:.2f}, "
            f"slope={stat['slope']:.2f}"
        )
    print(f"saved: {output_path}")


if __name__ == "__main__":
    main()
