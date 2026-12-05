"""Manuscript figures. The two result figures use only reproduce.py's calculated results. The learning-loop
diagram is drawn from the implemented rules in experiments/meeseeks_run2/run2 (pool.py, publish.py, runner.py)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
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
    fig.subplots_adjust(left=.43, right=.95, top=.85, bottom=.19)
    frame(ax)
    estimates = data["held_out_guides"]["pooled_fixed_guides_vs_S"]
    names = [("C", "Manually corrected (C)"), ("M", "Termination goal, 2 supporters (M)"),
             ("O", "Ordinary goal, 2 supporters (O)"), ("D", "Ordinary goal, 1 supporter (D)"),
             ("P", "Persistent agent (P)"), ("R1", "Guide-only optimiser"), ("R2", "Trace-informed optimiser")]
    for index, (arm, name) in enumerate(names):
        row = len(names) - 1 - index
        entry = estimates[arm]
        interval(ax, row, entry["difference_pp"], *entry["paired_score_ci95_pp"],
                 ORANGE if arm == "C" else TEAL)
    ax.set_yticks(range(len(names) - 1, -1, -1), [name for _, name in names])
    ax.set_ylim(-.6, len(names) - .42)
    ax.set_xlim(-24, 62)
    ax.set_xticks([-20, 0, 20, 40, 60])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"+{x:.0f}" if x > 0 else f"{x:.0f}".replace("-", "−")))
    ax.set_xlabel("Correct first plans: difference from the flawed start (percentage points)",
                  color=INK, labelpad=8, fontsize=8.5)
    fig.text(.07, .91, "Held-out performance of the frozen guides", color=INK,
             fontsize=14, fontweight="bold")
    fig.text(.07, .86, "48 paired cases across two fixed trajectories · 95% paired-score intervals",
             fontsize=9, color=MUTED)
    fig.savefig(destination, dpi=190, facecolor="white", metadata={"Software": "Matplotlib"})
    plt.close(fig)


STEPS = [
    ("1  Episode", "A fresh agent reads the guide\nand acts. It ends after a\nverified answer or a second,\naccepted inability report."),
    ("2  Proposal", "One edit or NOTHING, after\nsuccess or failure."),
    ("3  Grouping", "Exact match, else a model\ncomparator. Support counts\ndistinct episodes."),
    ("4  Selection", "One check per arm after\neach group of 4 tasks.\nEligible at support 2 (M, O)\nor 1 (D). Rank: support,\nfewer checks, earlier\nfounding, shorter guide."),
    ("5  Paired check", "Shortest member vs current\nguide on 8 fresh cases.\nAdmit: 2+ wins, at most\n1 loss, net 1+; or 15%\nshorter. Reject: net -2 or\nworse. Else unresolved."),
    ("6  Publication", "8 more cases (net 0+) and a\nrestricted-link veto. Then a\nnew guide version."),
    ("7  Inheritance", "Later agents in that arm\nread the new version."),
]


def plot_loop(destination):
    fig = plt.figure(figsize=(7.6, 4.3))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 58); ax.axis("off")
    w, h = 22.0, 15.5
    xs = [1.5, 26.0, 50.5, 75.0]
    top, bottom = 30.5, 3.5
    pos = [(xs[0], top), (xs[1], top), (xs[2], top), (xs[3], top), (xs[3], bottom), (xs[2], bottom), (xs[1], bottom)]
    for (title, body), (x, y) in zip(STEPS, pos):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=1.2",
                                    facecolor="#f3f7f8", edgecolor=TEAL, linewidth=1.2))
        ax.text(x + 1.2, y + h - 1.0, title, fontsize=9.2, fontweight="bold", color=INK, va="top")
        ax.text(x + 1.2, y + h - 4.4, body, fontsize=7.4, color=INK, va="top", linespacing=1.22)
    ax.add_patch(FancyBboxPatch((xs[0], bottom), w, h, boxstyle="round,pad=0.25,rounding_size=1.2",
                                facecolor="white", edgecolor=ORANGE, linewidth=1.1, linestyle="--"))
    ax.text(xs[0] + 1.2, bottom + h - 1.0, "After a check", fontsize=9.2, fontweight="bold", color=ORANGE, va="top")
    ax.text(xs[0] + 1.2, bottom + h - 4.4, "Unresolved twice: retired.\nEvidence is not pooled.\nClosed clusters are not\nmatched, so a repeated\nproposal starts afresh.",
            fontsize=7.4, color=INK, va="top", linespacing=1.22)
    def arrow(a, b, rad=0.0):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=10, color=INK, linewidth=1.1,
                                     shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}"))
    mid_top, mid_bottom = top + h / 2, bottom + h / 2
    for i in range(3):
        arrow((xs[i] + w + .6, mid_top), (xs[i + 1] - .6, mid_top))
    arrow((xs[3] + w / 2, top - .9), (xs[3] + w / 2, bottom + h + .9))
    arrow((xs[3] - .6, mid_bottom), (xs[2] + w + .6, mid_bottom))
    arrow((xs[2] - .6, mid_bottom), (xs[1] + w + .6, mid_bottom))
    arrow((xs[1] + 4, bottom + h + .9), (xs[0] + w - 4, top - .9))
    fig.text(.025, .965, "The implemented learning loop (Run 2)", fontsize=12.5, fontweight="bold", color=INK, va="top")
    fig.text(.025, .91, "Six check opportunities per arm and replication; publication creates the guide later agents inherit",
             fontsize=8, color=MUTED, va="top")
    fig.savefig(destination, dpi=190, facecolor="white", metadata={"Software": "Matplotlib"})
    plt.close(fig)

def render(data, directory):
    directory.mkdir(exist_ok=True, parents=True)
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 10}):
        plot_routing(data, directory / "routing-efficiency.png")
        plot_guides(data, directory / "held-out-guides.png")
        plot_loop(directory / "learning-loop.png")
