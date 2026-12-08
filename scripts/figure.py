"""Render a presentation brief from the published pandas outputs."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter, PercentFormatter
import pandas as pd

from clean import ANALYSIS
from report import BLUE, CANVAS, CYAN, GRAY, INK, LINE, MUTED, ORANGE, PANEL


def main():
    kpi = json.loads((ANALYSIS / "kpi_reference.json").read_text(encoding="utf-8"))
    annual = pd.read_csv(ANALYSIS / "by_year.csv").query("year >= 2017")
    reasons = pd.read_csv(ANALYSIS / "barrier_pareto.csv")
    ages = pd.read_csv(ANALYSIS / "by_age_band.csv").set_index("age_band").loc[
        ["0–2", ">2–5", ">5–10", ">10–20", ">20"]]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    fig = plt.figure(figsize=(14.4, 9), dpi=140, facecolor=CANVAS)

    def text(x, y, content, size, color=INK, weight="normal"):
        fig.text(x, y, content, color=color, fontsize=size, fontweight=weight, va="top")

    def panel(x, y, w, h):
        fig.add_artist(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.005,rounding_size=0.013",
                                    facecolor=PANEL, edgecolor=LINE, linewidth=0.7,
                                    transform=fig.transFigure, zorder=-1))

    def axis(x, y, w, h):
        ax = fig.add_axes((x, y, w, h), facecolor=PANEL)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(colors=MUTED, length=0, pad=7, labelsize=9)
        ax.set_axisbelow(True)
        return ax

    text(.043, .954, "RepairIQ", 19, CYAN, "bold")
    text(.043, .912, "Electronics repair in the community", 33, INK, "bold")
    text(.045, .849, "Open Repair Alliance  /  October 2026 electronics release  /  34 countries and territories",
         10, MUTED)
    cards = [
        ("Repair attempts", f"{kpi['attempts']:,}", BLUE),
        ("Fixed at the event", f"{kpi['fixed']:,}", CYAN),
        ("Repair success rate", f"{kpi['success_rate']:.1%}", CYAN),
        ("End of life", f"{kpi['end_of_life']:,}", ORANGE),
    ]
    for i, (label, value, accent) in enumerate(cards):
        left = .045 + i * .231
        panel(left, .703, .216, .104)
        text(left + .015, .785, label, 10.5, MUTED, "bold")
        text(left + .015, .751, value, 26, accent, "bold")

    panel(.045, .383, .535, .285)
    text(.06, .646, "Reported repair activity", 15, INK, "bold")
    text(.06, .612, "Annual attempts and fixed outcomes. 2026 covers January–July.", 9, MUTED)
    ax = axis(.092, .425, .456, .166)
    colors = [BLUE] * (len(annual) - 1) + [GRAY]
    ax.bar(annual.year, annual.attempts, color=colors, width=.67, alpha=.82)
    ax.plot(annual.year, annual.fixed, color=CYAN, marker="o", linewidth=2, markersize=3.8)
    ax.set_xticks(annual.year)
    ax.set_yticks([0, 25000, 50000, 75000, 100000])
    ax.set_ylim(0, 106000)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v / 1000)}K" if v else "0"))
    ax.yaxis.grid(color=LINE, linewidth=.7)
    text(.44, .644, "Attempts", 8, BLUE, "bold")
    text(.511, .644, "Fixed", 8, CYAN, "bold")

    panel(.601, .383, .354, .285)
    text(.616, .646, "What blocks repair?", 15, INK, "bold")
    text(.616, .612, f"{kpi['barrier_logged']:,} end-of-life attempts had a reason ({kpi['barrier_coverage']:.1%} coverage).",
         8.8, MUTED)
    bx = axis(.759, .42, .16, .17)
    short = ["Parts unavailable", "Too worn out", "Info unavailable", "No way to open", "Parts too expensive", "Lack of equipment"]
    bx.barh(short, reasons.attempts, height=.66,
            color=[ORANGE, BLUE, BLUE, BLUE, ORANGE, BLUE])
    bx.invert_yaxis()
    bx.set_xlim(0, 15300)
    bx.set_xticks([])
    for i, value in enumerate(reasons.attempts):
        bx.text(value + 260, i, f"{value:,}", va="center", ha="left", fontsize=8, color=INK)

    panel(.045, .103, .535, .242)
    text(.06, .323, "Success by known age band", 15, INK, "bold")
    text(.06, .287, f"Known age on {kpi['age_coverage']:.1%} of records. Older cohorts are subject to survivorship bias.",
         8.8, MUTED)
    cx = axis(.093, .151, .454, .11)
    cx.bar(list(ages.index), ages.success_rate, color=[BLUE]*4 + [CYAN], width=.57)
    cx.set_yticks([0, .25, .5])
    cx.set_ylim(0, .71)
    cx.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    cx.yaxis.grid(color=LINE, linewidth=.7)
    for i, v in enumerate(ages.success_rate):
        cx.text(i, v + .022, f"{v:.1%}", ha="center", color=INK, fontsize=8.5, weight="bold")

    panel(.601, .103, .354, .242)
    text(.616, .323, "Where to act first", 15, INK, "bold")
    text(.616, .28,
         f"{kpi['parts_barrier']:,} cases cite unavailable or costly spare parts.\n"
         "Pilot shared spares for vacuums, power tools and coffee\n"
         "makers, the categories with the most end-of-life attempts.", 9.5, INK)
    text(.616, .175, "Track same-day fixes and follow-up completion.", 9.5, CYAN, "bold")
    text(.045, .061, "Unit is one reported community repair attempt. No sales or installed-base denominator.  •  Data CC BY-SA 4.0.",
         8.5, MUTED)
    file = ANALYSIS / "Executive-brief.png"
    fig.savefig(file, dpi=fig.dpi, facecolor=CANVAS)
    plt.close(fig)
    print(file)


if __name__ == "__main__":
    main()
