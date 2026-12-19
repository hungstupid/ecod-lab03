"""Vector panels drawn from the experiments and fitted explanations."""

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from generate_tables import read, GEN
from ecod_lab.data.preprocessing import preprocess
from ecod_lab.models import ECODBackgroundPCA
from experiments.snapshots import load, simulate

teal = "#00766c"
navy = "#224975"
red = "#ba4521"
mpl.rcParams.update(
    {
        "font.size": 8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": navy,
        "text.color": navy,
        "pdf.fonttype": 42,
        "axes.linewidth": 0.6,
        "lines.linewidth": 1.3,
    }
)


def save(fig, name):
    fig.savefig(
        GEN / (name + ".pdf"),
        bbox_inches="tight",
        pad_inches=0.035,
        metadata={"CreationDate": None},
    )
    plt.close(fig)


def mechanisms():
    fig, axes = plt.subplots(1, 4, figsize=(7.1, 1.65), layout="constrained")
    ax = axes[0]
    ax.step([1, 2, 4, 5], [0.2, 0.6, 0.8, 1], where="post", color=navy, label="Left")
    ax.step([1, 2, 4, 5], [1, 0.8, 0.4, 0.2], where="pre", color=red, label="Right")
    ax.scatter([2, 2], [0.6, 0.8], c=[navy, red], s=13)
    ax.set(
        xticks=[1, 2, 4, 5],
        ylim=(0, 1.07),
        title="Inclusive tails",
        xlabel="Observed value",
    )
    ax.legend(
        frameon=False,
        fontsize=7,
        loc="lower center",
        ncol=2,
        columnspacing=0.5,
        handlelength=1,
    )
    b = ECODBackgroundPCA().fit(preprocess(load("ai4i")[0])[0]).original_model_
    ax = axes[1]
    e = np.sort(b.seed_scores_)
    ax.plot(np.arange(1, len(e) + 1) / len(e), e, color=navy)
    ax.axhline(b.seed_threshold_, linestyle="--", color=red)
    ax.text(0.1, b.seed_threshold_ + 0.6, "90th percentile", fontsize=7)
    ax.fill_between([0.9, 1], 0, e.max(), color=red, alpha=0.18)
    ax.set(title="AI4I seed", xlabel="Fraction of rows", xlim=(0, 1))
    ax = axes[2]
    ax.barh(range(5), b.weights_left_, color=navy)
    ax.barh(range(5), b.weights_right_, left=b.weights_left_, color=red)
    ax.set(
        yticks=range(5),
        yticklabels=["Air", "Process", "Speed", "Torque", "Wear"],
        xlim=(0, 1),
        xlabel="Left  /  Right",
        title="AI4I weights",
    )
    X, y = simulate("break", 0)
    ax = axes[3]
    for k, c in [(0, navy), (1, red)]:
        ax.scatter(
            *X[y == k].T, s=2, alpha=0.75 if k else 0.2, color=c, rasterized=True
        )
    ax.plot([-2, 2], [2, -2], color=teal)
    ax.set(
        title="Dependence", xlabel="First feature", xticks=[-2, 0, 2], yticks=[-2, 0, 2]
    )
    save(fig, "mechanisms")


def results():
    fig, axes = plt.subplots(1, 3, figsize=(7.05, 2.35), layout="constrained")
    macro = read("macro")
    a = macro[(macro.metric == "ap") & (macro.suite == "Extended30")]
    names = a.model.tolist()
    axes[0].barh(
        names, a["mean"], color=[teal if n == "Background" else navy for n in names]
    )
    axes[0].invert_yaxis()
    axes[0].set(xlim=(0, 0.6), title="Extended30", xlabel="Macro AP")
    d = read("deltas")
    d = (
        d[(d.model == "Background") & (d.vs == "Paper") & (d.suite == "Extended30")]
        .pivot(index="dataset", columns="metric", values="delta")
        .sort_values("ap")
    )
    for metric, color, marker in [("ap", navy, "o"), ("auc", red, "x")]:
        axes[1].scatter(
            d[metric], range(30), color=color, marker=marker, s=11, label=metric.upper()
        )
    axes[1].axvline(0, color="gray", lw=0.6)
    axes[1].legend(frameon=False, loc="center right", fontsize=7)
    axes[1].set(
        title="Background − Paper",
        xlabel="Paired difference",
        yticks=[0, 14, 29],
        yticklabels=["1", "15", "30"],
    )
    axes[2].barh(names, a.median_total_ms, color=teal)
    axes[2].invert_yaxis()
    axes[2].set(
        title="Median full batch",
        xlabel="Milliseconds (log)",
        xscale="log",
        xlim=(1, 100),
    )
    save(fig, "results")
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7, 1.8), layout="constrained")
    p = read("paired")
    g = read("sensitivity")
    for suite, c, m, offset in [
        ("Main6", navy, "o", -0.12),
        ("Extended30", red, "s", 0.12),
    ]:
        data = p[(p.suite == suite) & (p.metric == "ap")].iloc[[0, 1, 2, 6, 7]]
        ax.barh(np.arange(5) + offset, data["mean"], height=0.24, color=c, label=suite)
        a = g[g.suite == suite]
        bx.plot(a.q, a.ap, marker=m, color=c, label=suite, ms=4)
    ax.set(
        yticks=range(5),
        yticklabels=[
            "Equal − Paper",
            "A-only − Equal",
            "A/N − A-only",
            "PC − A/N",
            "Fusion − A/N",
        ],
        xlabel="Mean AP difference",
    )
    ax.invert_yaxis()
    ax.axvline(0, color="gray", lw=0.6)
    bx.axvline(0.90, color="gray", ls="--", lw=0.7)
    bx.set(xticks=a.q, xlabel="Seed quantile", ylabel="Macro AP")
    bx.legend(loc="center", frameon=False, ncol=2, fontsize=7)
    save(fig, "sensitivity")


if __name__ == "__main__":
    mechanisms()
    results()
