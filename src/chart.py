"""One simple chart: top countries by total cases.

Pink-rose palette, because that's the theme I use across my projects --
and a single clear bar chart beats five confusing ones.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed; we only save PNG files
import matplotlib.pyplot as plt
import pandas as pd

# Light-to-deep rose shades, cycled across the bars.
ROSE_PALETTE = ["#f7a8b8", "#f2789f", "#e75480", "#d6336c", "#c2185b"]


def make_top_countries_chart(df: pd.DataFrame, output_path: str | Path, top_n: int = 10) -> Path:
    """Save a horizontal bar chart of the top `top_n` countries by cases."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    top = df.dropna(subset=["cases"]).nlargest(top_n, "cases").iloc[::-1]
    colors = [ROSE_PALETTE[i % len(ROSE_PALETTE)] for i in range(len(top))]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top["country"], top["cases"] / 1_000_000, color=colors)
    ax.set_xlabel("Total cases (millions)")
    ax.set_ylabel("Country")
    ax.set_title(f"Top {len(top)} countries by total COVID-19 cases")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)

    # Label each bar with its value so the chart is readable without
    # squinting at the axis.
    for bar, value in zip(ax.patches, top["cases"]):
        ax.text(
            bar.get_width() + 0.5,
            bar.get_y() + bar.get_height() / 2,
            f"{value / 1_000_000:.1f}M",
            va="center",
            fontsize=9,
        )

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path
