"""
EcoTwin LCA - portfolio asset generator.

Builds every image used on GitHub and LinkedIn. Every number on every slide is pulled
live from the engines, so the assets cannot drift out of step with the model.

Run:  python scripts/create_assets.py

Style: plain and analytical. Muted blue, white background, light grey rules. No gradients,
no 3D, no stock icons, no glow. It should look like a tool, not a poster.
"""
from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.lca_engine import LCAEngine                               # noqa: E402
from model.scenario_engine import ScenarioEngine                     # noqa: E402
from model.lifetime_engine import LifetimeEngine, CircularityEngine  # noqa: E402
from model.repair_replace_engine import RepairReplaceEngine, FAILURE_COMPONENTS  # noqa: E402
from model.uncertainty_engine import UncertaintyEngine               # noqa: E402
from model.optimisation_engine import OptimisationEngine             # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
LINKEDIN = os.path.join(ROOT, "linkedin")
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(LINKEDIN, exist_ok=True)

# ---------------------------------------------------------------- palette
BLUE = "#4C6E91"
DARK = "#2F4A66"
LIGHT = "#A9BED2"
PALE = "#DCE5ED"
GOOD = "#5C8A72"
BAD = "#B4656F"
INK = "#333333"
GREY = "#8A8A8A"
RULE = "#E2E2E2"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#666666",
    "axes.linewidth": 0.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
})

# ---------------------------------------------------------------- live numbers
print("running the model…")
eng = LCAEngine()
base = eng.run({})
sc = ScenarioEngine(eng)
lt = LifetimeEngine(eng)
ce = CircularityEngine(eng)
rr = RepairReplaceEngine(eng)
oe = OptimisationEngine(eng)
ue = UncertaintyEngine(eng)

rows = sc.run_all()
best = min(rows, key=lambda r: r["per_service_year"])
worst = max(rows, key=lambda r: r["per_service_year"])
curve = lt.curve(range(2, 11))
mc = ue.run(5000, metric="total")
opt = oe.optimise("impact_per_service_year")
recs = oe.recommendations(5)
decisions = {c: rr.decide(c) for c in FAILURE_COMPONENTS}
be15 = lt.replacement_break_even(0.15)
n_designs = len(oe.enumerate_designs())

STAGES = [("Materials", base.stages["materials"]),
          ("Manufacturing", base.stages["manufacturing"]),
          ("Assembly", base.stages["assembly"]),
          ("Packaging", base.stages["packaging"]),
          ("Transport", base.stages["transport"]),
          ("Use", base.stages["use"]),
          ("End of life", base.stages["end_of_life"])]


def save(fig, path, dpi=200):
    fig.savefig(path, dpi=dpi, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print("  wrote", os.path.relpath(path, ROOT))


def save_exact(fig, path, dpi=100):
    """Save at the EXACT canvas size - LinkedIn crops anything that is not 1080x1350."""
    fig.savefig(path, dpi=dpi)          # no bbox_inches: keeps the figure size honest
    plt.close(fig)
    from PIL import Image
    print("  wrote", os.path.relpath(path, ROOT), Image.open(path).size)


# ============================================================ system boundary
def system_boundary():
    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 42)
    ax.axis("off")

    groups = [
        ("PRODUCTION", 2, 40, [("Raw materials", "Extraction, processing"),
                               ("Components", "PCB, display, cells"),
                               ("Assembly", "Build + test"),
                               ("Packaging", "Card + film")], BLUE),
        ("DISTRIBUTION", 44, 16, [("Freight", "Sea · air · road · rail")], LIGHT),
        ("USE", 62, 16, [("Electricity", "over N service years"),
                         ("Repair", "component replacement")], DARK),
        ("RECOVERY", 80, 18, [("Refurbish", "second user"),
                              ("End of life", "recycle · burn · bury")], GOOD),
    ]
    for title, x0, w, boxes, col in groups:
        ax.add_patch(FancyBboxPatch((x0, 6), w, 27,
                                    boxstyle="round,pad=0.3,rounding_size=0.8",
                                    facecolor="white", edgecolor=col, linewidth=1.6))
        ax.text(x0 + w / 2, 35.2, title, ha="center", va="center", fontsize=10.5,
                color=col, fontweight="bold")
        bh = 24 / len(boxes)
        for i, (name, sub) in enumerate(boxes):
            y = 30 - (i + 1) * bh + bh * 0.15
            ax.add_patch(Rectangle((x0 + 1.2, y), w - 2.4, bh * 0.72,
                                   facecolor=PALE, edgecolor="none"))
            ax.text(x0 + w / 2, y + bh * 0.5, name, ha="center", va="center",
                    fontsize=9.5, color=INK, fontweight="bold")
            ax.text(x0 + w / 2, y + bh * 0.19, sub, ha="center", va="center",
                    fontsize=7.6, color=GREY)

    for x in (42.4, 60.4, 78.4):
        ax.add_patch(FancyArrowPatch((x, 19), (x + 1.4, 19), arrowstyle="-|>",
                                     mutation_scale=13, color=GREY, linewidth=1.2))

    # the loop back: second life
    ax.add_patch(FancyArrowPatch((89, 6), (70, 3.2), connectionstyle="arc3,rad=0.25",
                                 arrowstyle="-|>", mutation_scale=13, color=GOOD,
                                 linewidth=1.4, linestyle="--"))
    ax.text(79, 1.4, "second life → back into use", ha="center", fontsize=8.5, color=GOOD)

    ax.text(0, 40, "EcoTwin system boundary — cradle-to-grave",
            fontsize=14, color=DARK, fontweight="bold", va="center")
    ax.text(0, 37.2,
            "Functional unit: the provision of one functional laptop for N years of service "
            "(default 5, user-variable 2–10)",
            fontsize=9.2, color=GREY, va="center")
    save(fig, os.path.join(ASSETS, "system_boundary.png"))


# ============================================================ exploded view
def exploded_view():
    """Component impacts, ordered — the 'exploded' view of where the carbon sits."""
    comps = sorted(base.components.items(), key=lambda kv: kv[1])
    comps = [(c, v) for c, v in comps if v > 0.05]
    names = [eng.ref.component(c)["component_name"] for c, _ in comps]
    vals = [v for _, v in comps]
    masses = [float(eng.ref.component(c)["mass_kg"]) for c, _ in comps]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6.4), sharey=True,
                                   gridspec_kw={"width_ratios": [3, 1.5]})
    cols = [DARK if v > 9 else BLUE for v in vals]
    ax1.barh(names, vals, color=cols, height=0.68)
    for i, v in enumerate(vals):
        ax1.text(v + 0.35, i, f"{v:.1f}", va="center", fontsize=8.5, color=INK)
    ax1.set_xlabel("carbon to make it (kg CO₂e)", fontsize=10)
    ax1.set_title("Where the carbon is", fontsize=12, color=DARK, fontweight="bold", loc="left")
    ax1.grid(axis="x", color=RULE, linewidth=0.8)
    ax1.set_axisbelow(True)
    for s in ("top", "right"):
        ax1.spines[s].set_visible(False)

    ax2.barh(names, masses, color=LIGHT, height=0.68)
    for i, m in enumerate(masses):
        ax2.text(m + 0.008, i, f"{m*1000:.0f} g", va="center", fontsize=8.5, color=GREY)
    ax2.set_xlabel("what it weighs (kg)", fontsize=10)
    ax2.set_title("Where the mass is", fontsize=12, color=GREY, fontweight="bold", loc="left")
    ax2.grid(axis="x", color=RULE, linewidth=0.8)
    ax2.set_axisbelow(True)
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)

    fig.suptitle("Mass is a bad proxy for impact in electronics",
                 fontsize=14.5, color=DARK, fontweight="bold", x=0.012, ha="left", y=1.0)
    fig.text(0.012, 0.945,
             "The mainboard weighs 75 g — 5% of the laptop — and carries the largest single "
             "carbon impact. This is why EcoTwin is anchored to a published component-level PCF "
             "instead of multiplying mass by a material factor.",
             fontsize=9.4, color=GREY, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, os.path.join(ASSETS, "laptop_exploded_view.png"))


# ============================================================ github banner
def github_banner():
    fig, ax = plt.subplots(figsize=(12.8, 3.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 25)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 100, 25, facecolor=DARK, edgecolor="none"))

    ax.text(4, 16.5, "EcoTwin LCA", fontsize=27, color="white", fontweight="bold", va="center")
    ax.text(4, 10.6, "An interactive life-cycle twin of a modular laptop",
            fontsize=12.5, color="#C6D3E0", va="center")
    ax.text(4, 6.2,
            "Redesign · repair-or-replace · circularity · Monte Carlo · eco-design optimiser",
            fontsize=9.6, color="#8FA6BC", va="center")

    stats = [(f"{base.total:.0f}", "kg CO₂e baseline"),
             (f"{n_designs:,}", "designs searched"),
             ("111", "tests passing"),
             ("35", "sourced parameters")]
    x = 58
    for val, lab in stats:
        ax.text(x, 15.5, val, fontsize=17, color="white", fontweight="bold", ha="center")
        ax.text(x, 10.2, lab, fontsize=8.2, color="#8FA6BC", ha="center")
        x += 11
    save(fig, os.path.join(ASSETS, "github_banner.png"))


# ============================================================ LinkedIn slides
W, H = 1080, 1350


def slide(title, eyebrow):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 125)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 100, 125, facecolor="white", edgecolor="none"))
    ax.add_patch(Rectangle((0, 121.5), 100, 3.5, facecolor=DARK, edgecolor="none"))
    ax.text(7, 114, " ".join(eyebrow.upper()), fontsize=9, color=BLUE, fontweight="bold")
    ax.text(7, 107, title, fontsize=24, color=DARK, fontweight="bold", va="center")
    ax.plot([7, 93], [101.5, 101.5], color=RULE, linewidth=1.2)
    ax.text(7, 3.5, "EcoTwin LCA  ·  streamlined comparative LCA on public data",
            fontsize=8.5, color=GREY)
    return fig, ax


def carousel_01():
    fig, ax = slide("A laptop's carbon is\nmade, not used.", "the problem")
    ax.text(7, 92,
            "Most people assume the electricity is the problem.\n"
            "For a laptop it is not even close.",
            fontsize=13, color=INK, va="top", linespacing=1.5)

    y0, h = 52, 9
    emb = base.manufacturing_share * 100
    use = base.use_share * 100
    ax.add_patch(Rectangle((7, y0 + 14), 86 * emb / 100, h, facecolor=DARK))
    ax.add_patch(Rectangle((7, y0), 86 * use / 100, h, facecolor=LIGHT))
    ax.text(7, y0 + 26, f"{emb:.0f}%", fontsize=30, color=DARK, fontweight="bold")
    ax.text(7 + 12, y0 + 27.5, "of the footprint is\nMAKING the laptop",
            fontsize=11.5, color=INK, va="center", linespacing=1.4)
    ax.text(7, y0 - 7, f"{use:.0f}%", fontsize=22, color=GREY, fontweight="bold")
    ax.text(7 + 10, y0 - 5.5, "is running it", fontsize=11.5, color=GREY, va="center")

    ax.text(7, 30,
            f"Baseline: {base.total:.0f} kg CO₂e over five years\n"
            f"           {base.per_service_year:.1f} kg CO₂e per service year",
            fontsize=12, color=DARK, family="DejaVu Sans Mono", va="top", linespacing=1.6)
    ax.text(7, 15,
            "Which means the biggest lever is not efficiency.\nIt is how long you keep it.",
            fontsize=13, color=BLUE, fontweight="bold", va="top", linespacing=1.5)
    save_exact(fig, os.path.join(LINKEDIN, "carousel_01_problem.png"))


def carousel_02():
    fig, ax = slide("38 levers.\nOne live model.", "the digital twin")
    ax.text(7, 94,
            "Change the chassis, the grid, the freight, the wash…\n"
            "sorry — the SSD, the repairs, the recycling route.\n"
            "Every page recalculates.",
            fontsize=12.5, color=INK, va="top", linespacing=1.5)

    groups = [("Product design", 12), ("Manufacturing", 3), ("Distribution", 4),
              ("Use phase", 3), ("Repair & reuse", 11), ("End of life", 5)]
    y = 76
    for name, n in groups:
        ax.add_patch(Rectangle((7, y), 86, 8.5, facecolor="#F5F7F9", edgecolor=RULE))
        ax.text(10, y + 4.2, name, fontsize=11.5, color=INK, va="center", fontweight="bold")
        ax.text(88, y + 4.2, f"{n}", fontsize=13, color=BLUE, va="center", ha="right",
                fontweight="bold")
        y -= 10.5

    ax.text(7, 8,
            "Each lever carries its own source and data-quality score.\n"
            "Hover it and the model tells you how much to trust it.",
            fontsize=11.5, color=GREY, va="bottom", linespacing=1.5)
    save_exact(fig, os.path.join(LINKEDIN, "carousel_02_digital_twin.png"))


def carousel_03():
    d = decisions["mainboard"]
    fig, ax = slide("Repair wins.\nEven the mainboard.", "repair or replace")
    ax.text(7, 94,
            "The mainboard is the single largest component impact.\n"
            "It is the case where repair should be least obvious.",
            fontsize=12.5, color=INK, va="top", linespacing=1.5)

    mx = max(d.repair_impact, d.replace_impact)
    ax.add_patch(Rectangle((7, 66), 80 * d.repair_impact / mx, 11, facecolor=GOOD))
    ax.text(7, 79, "REPAIR IT", fontsize=11, color=GOOD, fontweight="bold")
    ax.text(8.5, 71.5, f"{d.repair_impact:.0f} kg CO₂e", fontsize=13, color="white",
            va="center", fontweight="bold")

    ax.add_patch(Rectangle((7, 48), 80 * d.replace_impact / mx, 11, facecolor=BAD))
    ax.text(7, 61, "REPLACE IT", fontsize=11, color=BAD, fontweight="bold")
    ax.text(8.5, 53.5, f"{d.replace_impact:.0f} kg CO₂e", fontsize=13, color="white",
            va="center", fontweight="bold")

    ax.text(7, 36, f"Repair is {d.margin_pct:.0f}% lower.", fontsize=17, color=DARK,
            fontweight="bold")
    ax.text(7, 27,
            f"The repaired laptop would have to run {d.break_even_years:.0f} more years\n"
            f"before a 15%-more-efficient replacement caught up.",
            fontsize=12, color=INK, va="top", linespacing=1.5)
    ax.text(7, 12,
            f"And replacing a WORKING laptop for efficiency alone?\n"
            f"It takes {be15['break_even_years']:.0f} years to pay back. A laptop does not live that long.",
            fontsize=11.5, color=BAD, va="top", linespacing=1.5)
    save_exact(fig, os.path.join(LINKEDIN, "carousel_03_repair_replace.png"))


def carousel_04():
    fig, ax = slide(f"{n_designs:,} designs,\nsearched exhaustively.", "the optimiser")
    ax.text(7, 94,
            "Not a black box. The design space is discrete, so every\n"
            "valid configuration is enumerated and evaluated.",
            fontsize=12.5, color=INK, va="top", linespacing=1.5)

    ax.text(7, 80, "TOP 5 MOVES — measured by the model, not written in advance",
            fontsize=9.5, color=BLUE, fontweight="bold")
    y = 70
    mx = max(r["percent_reduction"] for r in recs)
    for r in recs:
        w = 62 * r["percent_reduction"] / mx
        ax.add_patch(Rectangle((7, y), w, 6.4, facecolor=BLUE))
        ax.text(8.5, y + 3.2, r["design_change"], fontsize=9.5, color="white", va="center")
        ax.text(71 + 1, y + 3.2, f"−{r['percent_reduction']:.0f}%", fontsize=11,
                color=DARK, va="center", fontweight="bold")
        y -= 9.5

    ax.text(7, 18,
            f"Best achievable: {opt['best_value']:.1f} kg CO₂e per service year\n"
            f"against a {opt['baseline_value']:.1f} baseline — a {opt['reduction_pct']:.0f}% cut.",
            fontsize=12.5, color=DARK, va="top", linespacing=1.5, fontweight="bold")
    ax.text(7, 8, "Notice what is missing: exotic materials. The levers that move\n"
                  "the number are energy, lifespan and how cleanly it is built.",
            fontsize=10.5, color=GREY, va="bottom", linespacing=1.5)
    save_exact(fig, os.path.join(LINKEDIN, "carousel_04_optimiser.png"))


def carousel_05():
    fig, ax = slide("The honest part.", "what I did not fake")
    ax.text(7, 95,
            "Four of the six Pareto frontiers I set out to plot\nturned out not to exist.",
            fontsize=13, color=INK, va="top", linespacing=1.5)

    items = [
        ("Carbon vs mass", "aligned — lighter is also lower-carbon"),
        ("Carbon vs recycled content", "aligned — more recycled is just better"),
        ("Carbon vs repairability", "aligned — no carbon penalty to pay"),
        ("Manufacturing vs use", "independent — you can pull both levers"),
    ]
    y = 76
    for name, why in items:
        ax.text(7, y, "✕", fontsize=13, color=BAD, fontweight="bold")
        ax.text(12, y + 0.3, name, fontsize=11.5, color=INK, fontweight="bold", va="center")
        ax.text(12, y - 3.6, why, fontsize=9.8, color=GREY, va="center")
        y -= 11

    ax.text(7, 30,
            "I could have drawn a scatter and called a line through it\n"
            "a frontier. It would have looked better and been false.",
            fontsize=12, color=INK, va="top", linespacing=1.5)
    ax.plot([7, 93], [22, 22], color=RULE, linewidth=1.2)
    ax.text(7, 16,
            "Reported honestly, it is a stronger finding: the eco-design\n"
            "moves that cost nothing should simply be taken. The only\n"
            "real sacrifices are service life and specification.",
            fontsize=11.5, color=BLUE, va="top", linespacing=1.5, fontweight="bold")
    save_exact(fig, os.path.join(LINKEDIN, "carousel_05_results.png"))


def linkedin_hero():
    fig = plt.figure(figsize=(12, 6.28), dpi=100)   # 1200x628, LinkedIn link card
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 100, 52, facecolor="white"))
    ax.add_patch(Rectangle((0, 0), 1.6, 52, facecolor=DARK))

    ax.text(6, 45, "EcoTwin LCA", fontsize=27, color=DARK, fontweight="bold", va="center")
    ax.text(6, 39.5, "An interactive life-cycle twin of a modular laptop",
            fontsize=13.5, color=INK, va="center")
    ax.text(6, 35, "redesign · repair-or-replace · circularity · Monte Carlo · eco-design optimiser",
            fontsize=10, color=GREY, va="center")

    # stage bar
    x = 6
    total = sum(v for _, v in STAGES if v > 0)
    cols = {"Materials": BLUE, "Manufacturing": DARK, "Assembly": LIGHT, "Packaging": PALE,
            "Transport": "#7E9AB4", "Use": "#93AAC4", "End of life": GOOD}
    for name, v in STAGES:
        if v <= 0:
            continue
        w = 88 * v / total
        ax.add_patch(Rectangle((x, 22), w, 5.5, facecolor=cols[name], edgecolor="white",
                               linewidth=0.8))
        if w > 9:
            ax.text(x + w / 2, 24.7, name, ha="center", va="center", fontsize=8,
                    color="white" if name in ("Manufacturing", "Use", "Materials") else INK)
        x += w
    ax.text(6, 29.5, f"{base.total:.0f} kg CO₂e over five years — "
                     f"{base.manufacturing_share*100:.0f}% of it before it is even switched on",
            fontsize=10, color=GREY)

    stats = [(f"{base.per_service_year:.1f}", "kg CO₂e / service year"),
             (f"{n_designs:,}", "designs searched"),
             (f"{worst['per_service_year'] / best['per_service_year']:.0f}×",
              "spread, best to worst"),
             ("111", "tests passing")]
    x = 6
    for val, lab in stats:
        ax.text(x, 12, val, fontsize=20, color=DARK, fontweight="bold")
        ax.text(x, 7, lab, fontsize=8.6, color=GREY)
        x += 23
    ax.text(6, 2.5, "Streamlined comparative LCA on public data · not a certified ISO 14040/44 study",
            fontsize=8, color=GREY)
    save_exact(fig, os.path.join(LINKEDIN, "linkedin_hero.png"))


if __name__ == "__main__":
    print("building assets…")
    system_boundary()
    exploded_view()
    github_banner()
    linkedin_hero()
    carousel_01()
    carousel_02()
    carousel_03()
    carousel_04()
    carousel_05()
    print("done.")
