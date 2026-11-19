"""生成低变率参照序列下的指标响应合成示例。"""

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
    "Songti SC",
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
REFERENCE_COLOR = "#222222"
SCENARIO_COLORS = ["#FF8C00", "#9F252C"]
METRIC_COLORS = ["#66A662", "#1E542A", "#222222", "#17366D", "#3E73B8", "#79AED2"]
LINE_WIDTH = 1.65
GRID_COLOR = "0.86"
OUTPUT_DIR = Path(__file__).resolve().parent

mpl.rcParams.update(
    {
        "font.family": ["Times New Roman", CJK, "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "axes.unicode_minus": False,
        "font.size": FONT_SIZE,
        "axes.titlesize": FONT_SIZE,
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


def nse(simulation: np.ndarray, reference: np.ndarray) -> float:
    return 1.0 - np.sum((simulation - reference) ** 2) / np.sum(
        (reference - reference.mean()) ** 2
    )


def kge(simulation: np.ndarray, reference: np.ndarray) -> float:
    if np.ptp(simulation) == 0.0 or np.ptp(reference) == 0.0 or np.mean(reference) == 0.0:
        return np.nan
    correlation = np.corrcoef(simulation, reference)[0, 1]
    variability_ratio = np.std(simulation) / np.std(reference)
    mean_ratio = np.mean(simulation) / np.mean(reference)
    return 1.0 - np.sqrt(
        (correlation - 1.0) ** 2
        + (variability_ratio - 1.0) ** 2
        + (mean_ratio - 1.0) ** 2
    )


def accuracy_component(
    simulation: np.ndarray,
    reference: np.ndarray,
    phase_penalty: float = 1.0,
) -> float:
    """计算 MFM 精确性分量；phase_penalty=1 表示不施加相位惩罚。"""
    scale = abs(np.mean(reference))
    if np.isclose(scale, 0.0):
        raise ValueError("MFM 精确性分量要求参照均值非零。")
    nmae = np.mean(np.abs(simulation - reference)) / scale
    return phase_penalty * np.exp(-nmae)


def mfm(components: np.ndarray) -> np.ndarray:
    """由 [omega, phi, eta] 分量计算 MFM 总分。"""
    return 1.0 - np.sqrt(np.mean((components - 1.0) ** 2, axis=1))


def histogram_entropy(probabilities: np.ndarray) -> float:
    positive = probabilities[probabilities > 0.0]
    return -np.sum(positive * np.log(positive))


def mfm_components(
    simulation: np.ndarray, reference: np.ndarray, bins: int = 10
) -> np.ndarray:
    """按作者分箱定义计算三个分量，统一关闭相位惩罚，p=1。"""
    omega = accuracy_component(simulation, reference)
    lower = min(simulation.min(), reference.min())
    upper = max(simulation.max(), reference.max())
    if lower == upper:
        return np.array([omega, 1.0, 1.0])

    edges = np.linspace(lower, upper, bins + 1)
    simulation_shared = np.histogram(simulation, bins=edges)[0] / simulation.size
    reference_shared = np.histogram(reference, bins=edges)[0] / reference.size
    shared_difference = abs(
        histogram_entropy(simulation_shared) - histogram_entropy(reference_shared)
    )
    simulation_own = np.histogram(simulation, bins=bins)[0] / simulation.size
    reference_own = np.histogram(reference, bins=bins)[0] / reference.size
    own_difference = abs(
        histogram_entropy(simulation_own) - histogram_entropy(reference_own)
    )
    varphi = np.exp(-max(shared_difference, own_difference))
    eta = np.minimum(simulation_shared, reference_shared).sum()
    return np.array([omega, varphi, eta])


def main() -> None:
    months = np.arange(1, 37)
    phase = 2.0 * np.pi * (months - 1) / 12.0
    reference = 1.0 + 0.010 * np.sin(phase)
    flat_bias = np.full_like(reference, 1.006, dtype=float)
    phase_bias = 1.006 + 0.006 * np.sin(phase + np.pi / 2.0)

    simulations = (flat_bias, phase_bias)
    rmse = np.array(
        [np.sqrt(np.mean((simulation - reference) ** 2)) for simulation in simulations]
    )

    # 恒定模拟没有可识别的振荡相位，两组统一关闭相位惩罚。
    components = np.array(
        [mfm_components(simulation, reference) for simulation in simulations]
    )
    metric_values = np.column_stack(
        (
            [nse(simulation, reference) for simulation in simulations],
            [kge(simulation, reference) for simulation in simulations],
            mfm(components),
            components,
        )
    )

    fig, (ax_series, ax_scores) = plt.subplots(1, 2, figsize=(10.5, 5.3))

    ax_series.plot(
        months, reference, color=REFERENCE_COLOR, ls="-", lw=LINE_WIDTH,
        label="参照序列"
    )
    ax_series.plot(
        months, flat_bias, color=SCENARIO_COLORS[0], ls="--", lw=LINE_WIDTH,
        label="恒定小偏差"
    )
    ax_series.plot(
        months, phase_bias, color=SCENARIO_COLORS[1], ls="-.", lw=LINE_WIDTH,
        label="相位偏移并有偏差"
    )
    ax_series.set_xlabel("月份")
    ax_series.set_ylabel("数值")
    ax_series.set_xticks([1, 12, 24, 36])
    ax_series.set_ylim(0.975, 1.025)
    ax_series.grid(axis="y", color=GRID_COLOR, lw=0.55)
    ax_series.set_axisbelow(True)
    ax_series.tick_params(top=False, right=False, length=4)

    group_x = np.array([0.0, 1.55])
    labels = ["NSE", "KGE", "MFM", "ω 精确性", "φ 变异性", "η 分布相似性"]
    width = 0.18
    offsets = (np.arange(len(labels)) - (len(labels) - 1) / 2.0) * width
    for index, (label, color) in enumerate(zip(labels, METRIC_COLORS)):
        ax_scores.bar(
            group_x + offsets[index],
            metric_values[:, index],
            width=width * 0.88,
            color=color,
            edgecolor="white",
            linewidth=0.9,
            alpha=0.92,
            label=label,
        )
        for group_index in np.flatnonzero(~np.isfinite(metric_values[:, index])):
            ax_scores.text(
                group_x[group_index] + offsets[index], 0.06, "未定义",
                ha="center", va="bottom", rotation=90, fontsize=FONT_SIZE - 2,
                color=color,
            )

    ax_scores.axhline(0.0, color=REFERENCE_COLOR, lw=1.0)
    ax_scores.set_ylabel("得分")
    ax_scores.set_xticks(group_x)
    ax_scores.set_xticklabels(
        [
            f"恒定小偏差\nRMSE={rmse[0]:.3f}",
            f"相位偏移并有偏差\nRMSE={rmse[1]:.3f}",
        ]
    )
    ax_scores.set_ylim(-1.2, 1.1)
    ax_scores.set_xlim(-0.65, 2.20)
    ax_scores.grid(axis="y", color=GRID_COLOR, lw=0.55)
    ax_scores.set_axisbelow(True)
    ax_scores.tick_params(top=False, right=False, length=4)

    series_handles, series_labels = ax_series.get_legend_handles_labels()
    score_handles, score_labels = ax_scores.get_legend_handles_labels()
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.19, top=0.76, wspace=0.30)
    fig.canvas.draw()
    title_y = max(ax.get_position().y1 for ax in (ax_series, ax_scores)) + 0.135
    for axis, title in zip(
        (ax_series, ax_scores),
        ("(a) 低变率参照序列", "(b) 小绝对误差下的不同诊断结果"),
    ):
        position = axis.get_position()
        fig.text(
            position.x0, title_y, title, fontsize=FONT_SIZE,
            ha="left", va="bottom", alpha=1.0
        )

    series_position = ax_series.get_position()
    fig.legend(
        series_handles, series_labels, ncol=2, frameon=False,
        loc="upper center",
        bbox_to_anchor=(
            (series_position.x0 + series_position.x1) / 2,
            title_y - 0.012,
        ),
        bbox_transform=fig.transFigure, handlelength=1.6,
        handletextpad=LEGEND_TEXT_GAP, columnspacing=0.75,
        labelspacing=0.25, borderaxespad=0,
    )

    scores_position = ax_scores.get_position()
    fig.legend(
        score_handles, score_labels, ncol=3, frameon=False, loc="upper center",
        bbox_to_anchor=(
            (scores_position.x0 + scores_position.x1) / 2,
            title_y - 0.012,
        ),
        bbox_transform=fig.transFigure, handlelength=1.0,
        handletextpad=LEGEND_TEXT_GAP, columnspacing=0.75,
        labelspacing=0.25, borderaxespad=0,
    )

    for text_artist in fig.findobj(match=mpl.text.Text):
        text_artist.set_alpha(1.0)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        OUTPUT_DIR / "mfm_low_variability_instability.png",
        dpi=350, bbox_inches="tight", pad_inches=0.08, facecolor="white"
    )
    plt.close(fig)


if __name__ == "__main__":
    # 手算情形：常数对两点等频分布，两个分布分量均为 1/2。
    np.testing.assert_allclose(
        mfm_components(np.full(4, 1.5), np.array([1., 1., 2., 2.]), bins=2),
        [np.exp(-1.0 / 3.0), 0.5, 0.5],
    )
    main()
