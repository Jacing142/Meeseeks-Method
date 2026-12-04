"""Manuscript figures made exclusively from reproduce.py's calculated results."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

INK = "#183044"
TEAL = "#08676b"
ORANGE = "#a04c22"
GRID = "#dce3e7"
MUTED = "#495b65"


def frame(axis):
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.spines["bottom"].set_color(GRID)
    axis.grid(axis="x", color=GRID, linewidth=.75, zorder=0)
    axis.tick_params(axis="y", length=0, pad=10, colors=INK)
    axis.tick_params(axis="x", color=GRID, labelcolor=MUTED)
    axis.axvline(0, color=INK, linewidth=1, zorder=1)
    axis.set_axisbelow(True)


def interval(axis, row, point, lo, hi, color):
    axis.errorbar(point, row, xerr=[[point - lo], [hi - point]], fmt="o", color=color,
                  capsize=4, capthick=1.25, markersize=6, elinewidth=1.7, zorder=3)


def plot_routing(data, destination):
    fig, ax = plt.subplots(figsize=(7.2, 3.25))
    fig.subplots_adjust(left=.32, right=.94, top=.76, bottom=.24)
    frame(ax)
    for i, arm in enumerate(["O", "X"]):
        estimate = data["routing"]["M_vs_control"][arm]["efficiency"]
        interval(ax, 1 - i, estimate["saving_pct"], *estimate["bootstrap_ci95_pct"], TEAL)
    ax.axvline(20, color=ORANGE, linestyle="--", linewidth=1.4)
    ax.text(19.5, 1.57, "20% threshold", ha="right", va="center", fontsize=9, color=ORANGE)
    ax.set_ylim(-.52, 1.85)
    ax.set_xlim(-22, 23)
    ax.set_xticks([-20, -10, 0, 10, 20], ["−20%", "−10%", "0%", "+10%", "+20%"])
    ax.set_yticks([1, 0], ["Ordinary goal (O)", "Meeseeks identity,\nordinary goal (X)"])
    ax.set_xlabel("Token saving for the termination goal (M) versus each control", color=INK, labelpad=8)
    fig.text(.07, .88, "Routing efficiency on clean-guide solvable tasks", color=INK,
             fontsize=14, fontweight="bold")
    fig.text(.07, .81, "36 paired tasks · 95% paired bootstrap intervals", fontsize=9, color=MUTED)
    fig.savefig(destination, dpi=190, facecolor="white", metadata={"Software": "Matplotlib"})
    plt.close(fig)


def plot_guides(data, destination):
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    fig.subplots_adjust(left=.37, right=.94, top=.85, bottom=.19)
    frame(ax)
    estimates = data["held_out_guides"]["pooled_fixed_guides_vs_S"]
    names = [("C", "Manually corrected"), ("M", "Meeseeks"), ("O", "Ordinary"),
             ("D", "Direct evaluation"), ("P", "Persistent"),
             ("R1", "Document optimiser"), ("R2", "Trace-informed optimiser")]
    for index, (arm, name) in enumerate(names):
        row = len(names) - 1 - index
        entry = estimates[arm]
        interval(ax, row, entry["difference_pp"], *entry["paired_score_ci95_pp"],
                 ORANGE if arm == "C" else TEAL)
    ax.set_yticks(range(len(names) - 1, -1, -1), [f"{name} ({arm})" for arm, name in names])
    ax.set_ylim(-.6, len(names) - .42)
    ax.set_xlim(-24, 62)
    ax.set_xticks([-20, 0, 20, 40, 60])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"+{x:.0f}" if x > 0 else f"{x:.0f}".replace("-", "−")))
    ax.set_xlabel("Held-out first-plan accuracy difference vs flawed start (percentage points)",
                  color=INK, labelpad=8, fontsize=9)
    fig.text(.07, .91, "Held-out performance of the frozen guides", color=INK,
             fontsize=14, fontweight="bold")
    fig.text(.07, .86, "48 paired cases across two fixed trajectories · 95% paired-score intervals",
             fontsize=9, color=MUTED)
    fig.savefig(destination, dpi=190, facecolor="white", metadata={"Software": "Matplotlib"})
    plt.close(fig)


def render(data, directory):
    directory.mkdir(exist_ok=True, parents=True)
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 10}):
        plot_routing(data, directory / "routing-efficiency.png")
        plot_guides(data, directory / "held-out-guides.png")
