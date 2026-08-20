"""
Page 11 — Trade-offs.

A Pareto frontier only means something when two objectives genuinely compete. Testing the
design space showed that most of the pairings you would expect to plot do NOT compete —
so this page reports the two that do, and says plainly why the others were dropped.

Manufacturing a rich-looking frontier for objectives that do not conflict would be a
fabrication. The honest result is more interesting anyway.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ui.common import (page, note, engines, baseline, set_design,
                       sidebar_design_summary, style,
                       BLUE, DARK, LIGHT, PALE, GOOD, BAD, GREY)

page("Trade-offs")
sidebar_design_summary()

oe = engines()["optimisation"]
b = baseline()


@st.cache_data(show_spinner="Computing the frontiers…")
def frontiers(years: int):
    pf = oe.pareto_frontiers(years)
    return {
        "genuine": {k: [{kk: vv for kk, vv in d.items() if kk != "params"}
                        | {"params": d["params"]} for d in v]
                    for k, v in pf["genuine_frontiers"].items()},
        "aligned": {k: len(v) for k, v in pf["aligned_or_independent"].items()},
        "cloud": [{kk: vv for kk, vv in d.items() if kk != "params"}
                  for d in pf["all_designs_fixed_life"]],
        "note": pf["note"],
    }


years = st.select_slider("Hold the service life at (for the capability frontier)",
                         [3, 5, 7, 10], 5)
pf = frontiers(years)

# ------------------------------------------------------------------ frontier 1
st.subheader("Carbon vs lifespan — the core LCA tension")

f1 = pd.DataFrame(pf["genuine"]["carbon_vs_lifespan"])
fig = go.Figure()
fig.add_scatter(x=f1["service_years"], y=f1["total"], mode="lines+markers",
                line=dict(color=DARK, width=3), marker=dict(size=10),
                name="non-dominated designs",
                customdata=f1["per_service_year"],
                hovertemplate="%{x:.0f} years · %{y:.1f} kg total · "
                              "%{customdata:.2f} kg/yr<extra></extra>")
fig.add_bar(x=f1["service_years"], y=f1["per_service_year"], marker_color=PALE,
            name="per delivered service year", yaxis="y2", opacity=0.7)
fig.update_layout(yaxis2=dict(overlaying="y", side="right",
                              title="kg CO₂e per delivered year", showgrid=False))
st.plotly_chart(style(fig, 420, xtitle="service life (years)",
                      ytitle="total footprint (kg CO₂e)"), width="stretch")

st.dataframe(f1[["service_years", "total", "per_service_year", "manufacturing", "use",
                 "mass_kg", "repairability"]].rename(columns={
    "service_years": "Years", "total": "Total kg CO₂e", "per_service_year": "Per year",
    "manufacturing": "Manufacturing", "use": "Use", "mass_kg": "Shipped mass",
    "repairability": "Repairability"}), hide_index=True, width="stretch")

st.info(
    f"**{len(f1)} non-dominated designs.** A longer life costs more carbon in absolute terms "
    f"— you run the machine for longer and you replace a battery or two — but it delivers "
    f"far more service for it. This is the trade-off, and it is only visible if you insist "
    f"on the per-delivered-year metric. On totals alone, the shortest life would look best, "
    f"which is exactly backwards."
)

# ------------------------------------------------------------------ frontier 2
st.markdown("---")
st.subheader("Carbon vs capability — the trade-off a product team actually faces")
note("Capability = a normalised blend of RAM, storage and battery runtime. More spec, more "
     "silicon, more carbon. You cannot have a maximum-spec laptop AND minimum carbon.")

f2 = pd.DataFrame(pf["genuine"]["carbon_vs_capability"])
cloud = pd.DataFrame(pf["cloud"])

fig = go.Figure()
fig.add_scatter(x=cloud["capability"], y=cloud["total"], mode="markers",
                marker=dict(color=PALE, size=4), name="all designs (dominated)",
                hoverinfo="skip")
fig.add_scatter(x=f2["capability"], y=f2["total"], mode="lines+markers",
                line=dict(color=DARK, width=3), marker=dict(size=9),
                name="Pareto frontier",
                hovertemplate="capability %{x:.2f} · %{y:.1f} kg CO₂e<extra></extra>")
st.plotly_chart(style(fig, 440, xtitle="capability score (higher = more RAM/storage/battery)",
                      ytitle="total footprint (kg CO₂e)"), width="stretch")

st.dataframe(f2[["capability", "total", "per_service_year", "manufacturing"]].rename(
    columns={"capability": "Capability", "total": "Total kg CO₂e",
             "per_service_year": "Per year", "manufacturing": "Manufacturing"}),
    hide_index=True, width="stretch")

st.info(
    f"**{len(f2)} non-dominated designs** at a {years}-year life. Every point on this line is "
    f"a defensible product; everything above it is simply wasteful. If a product manager wants "
    f"more capability, this curve tells them exactly what it costs in carbon — which is the "
    f"conversation an eco-design tool is supposed to enable."
)

# ------------------------------------------------------------------ the honest part
st.markdown("---")
st.subheader("The frontiers that do not exist — and why that is a result")

rows = [
    {"Pairing": "Carbon vs mass", "Verdict": "Aligned",
     "What the design space says": "A lighter chassis and a smaller battery both REDUCE carbon. "
                                   "There is nothing to trade."},
    {"Pairing": "Carbon vs recycled content", "Verdict": "Aligned",
     "What the design space says": "More recycled content simply lowers carbon."},
    {"Pairing": "Carbon vs repairability", "Verdict": "Aligned",
     "What the design space says": "This model charges no carbon penalty for making a design "
                                   "repairable, so repairability is free."},
    {"Pairing": "Manufacturing vs use", "Verdict": "Independent",
     "What the design space says": "A renewable manufacturing grid and a renewable use grid are "
                                   "separate levers. You can pull both."},
]
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

st.warning(
    "Four of the six pairings we set out to plot turned out **not to be trade-offs at all**. "
    "Their 'frontier' collapses to a single efficient point. We could have drawn a scatter and "
    "called a line through it a frontier — that would have looked more impressive and been "
    "false. Reported honestly, it is a stronger finding:"
)
st.success(
    "**The eco-design moves that cost nothing should simply be taken** — recycled content, "
    "lighter build, repairability, clean energy. The only genuine sacrifices in this product "
    "are **service life** and **specification**. Everything else is a free win that someone "
    "has just not taken yet."
)
note(pf["note"])
