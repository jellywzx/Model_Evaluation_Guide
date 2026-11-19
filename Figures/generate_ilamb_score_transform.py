"""生成指数评分映射曲线及示例点。"""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np


mpl.rcParams.update(
    {
        "font.family": ["Times New Roman", "Songti SC", "DejaVu Serif"],
        "font.size": 17,
        "axes.labelsize": 18,
        "axes.unicode_minus": False,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "0.45",
        "pdf.fonttype": 42,
        "savefig.facecolor": "white",
    }
)


def main() -> None:
    normalized_error = np.linspace(0, 3, 400)
    score = np.exp(-normalized_error)
    example_errors = np.array([0.5, 1.0, 2.0])
    example_scores = np.exp(-example_errors)
    np.testing.assert_allclose(
        example_scores, [0.6065306597, 0.3678794412, 0.1353352832], atol=1e-10
    )

    fig, axis = plt.subplots(figsize=(7.0, 4.8), facecolor="white")
    fig.subplots_adjust(left=0.13, right=0.97, bottom=0.18, top=0.96)
    for error, value in zip(example_errors, example_scores):
        axis.plot([0, error, error], [value, value, 0], color="0.48",
                  linestyle="--", linewidth=1.0, zorder=1)
    axis.plot(normalized_error, score, color="#165C39", linewidth=2.8, zorder=2)
    axis.scatter(example_errors, example_scores, color="#C68C14", s=65, zorder=3)
    axis.set_xlim(0, 3)
    axis.set_ylim(0, 1.05)
    axis.set_xticks(np.arange(0, 3.1, 0.5))
    axis.set_yticks(np.arange(0, 1.01, 0.2))
    axis.set_xlabel("归一化误差")
    axis.set_ylabel("评分")

    output = Path(__file__).resolve().parent / "metrics" / "ilamb_score_transform"
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output.with_suffix(".pdf"), bbox_inches="tight")
    fig.savefig(output.with_suffix(".png"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Example scores:", example_scores.round(8).tolist())


if __name__ == "__main__":
    main()
