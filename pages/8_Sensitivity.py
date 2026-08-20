"""
Page 8 — Sensitivity.

Which variables actually drive the answer? Each parameter is moved to its low and high
bound while everything else is held at baseline (one-at-a-time), and the resulting swing
is ranked.

The important finding lives on this page: the ranking CHANGES depending on which metric
you rank on. Pick the wrong metric and you send a design team after the wrong lever.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ui.common import (page, note, engines, run, baseline, design,
                       sidebar_design_summary, style,
                       BLUE, DARK, LIGHT, GOOD, BAD, GREY)

page("Sensitivity")
sidebar_design_summary()

se = engines()["sensitivity"]
params = design()
b = run(params)

metric = st.radio(
    "Rank parameters by their effect on",
    ["per_service_year", "total"],
    format_func=lambda m: {"per_service_year": "Impact per delivered service year",
                           "total": "Total footprint"}[m],
    horizontal=True,
)
n = st.slider("How many parameters to show", 5, 20, 12)

rows = se.tornado(metric, params)
df = pd.DataFrame(rows).head(n).iloc[::-1]   # reverse so the biggest sits at the top
base_val = df["baseline"].iloc[0]

# ------------------------------------------------------------------ tornado
fig = go.Figure()
fig.add_bar(
    y=df["label"],
    x=[min(l, h) - base_val for l, h in zip(df["value_at_low"], df["value_at_high"])],
    base=base_val,
    orientation="h", marker_color=GOOD, name="at the low setting",
    hovertemplate="%{y}<extra></extra>", showlegend=True,
)
fig.add_bar(
    y=df["label"],
    x=[max(l, h) - base_val for l, h in zip(df["value_at_low"], df["value_at_high"])],
    base=base_val,
    orientation="h", marker_color=BAD, name="at the high setting",
    hovertemplate="%{y}<extra></extra>", showlegend=True,
)
fig.update_layout(barmode="overlay")
fig.add_vline(x=base_val, line_color=DARK, line_width=2,
              annotation_text=f"baseline {base_val:.1f}", annotation_position="top")
unit = "kg CO₂e/yr" if metric == "per_service_year" else "kg CO₂e"
st.plotly_chart(style(fig, 30 * len(df) + 140, xtitle=unit), width="stretch")

st.dataframe(
    pd.DataFrame(rows).head(n)[["rank", "label", "low_setting", "high_setting",
                                "value_at_low", "value_at_high", "swing",
                                "swing_pct_of_baseline"]].rename(columns={
        "rank": "#", "label": "Parameter", "low_setting": "Low", "high_setting": "High",
        "value_at_low": f"Result at low ({unit})", "value_at_high": f"Result at high ({unit})",
        "swing": "Swing", "swing_pct_of_baseline": "Swing % of baseline"}),
    hide_index=True, width="stretch")

# ------------------------------------------------------------------ the finding
st.markdown("---")
st.subheader("The ranking changes with the metric — and that matters")

t_year = se.tornado("per_service_year", params)
t_total = se.tornado("total", params)
comp = pd.DataFrame([
    {"Rank": i + 1,
     "Ranked on impact per service year": t_year[i]["label"],
     "Ranked on total footprint": t_total[i]["label"]}
    for i in range(5)
])
c1, c2 = st.columns([3, 2])
with c1:
    st.dataframe(comp, hide_index=True, width="stretch")
with c2:
    st.info(
        f"On **total carbon**, the top lever is **{t_total[0]['label']}**.\n\n"
        f"On **impact per delivered service year** — the decision-relevant metric — it is "
        f"**{t_year[0]['label']}**.\n\n"
        f"A design team optimising the wrong number would chase the wrong lever."
    )

# ------------------------------------------------------------------ sweeps
st.markdown("---")
st.subheader("Targeted sweeps")
note("A tornado only tests the endpoints. A sweep shows the shape in between — and the "
     "shape is often not a straight line.")

sweeps = se.all_targeted_sweeps()
NAMES = {
    "lifespan": ("Service life", "service_years", "years"),
    "grid": ("Use-phase electricity grid", "use_grid", "grid"),
    "air_freight": ("Air-freight share", "air_share", "share of the long-haul leg"),
    "recycled_aluminium": ("Recycled aluminium content", "recycled_al_content", "fraction"),
    "battery_replacement": ("Battery replacements", "battery_replacements", "count"),
    "repair_success": ("Repair success rate", "repair_success_rate", "rate"),
    "recycling": ("Material recycling rate", "recycling_rate", "fraction of collected"),
}
pick = st.selectbox("Sweep", list(NAMES), format_func=lambda k: NAMES[k][0])
title, xkey, xlabel = NAMES[pick]
d = pd.DataFrame(sweeps[pick])

c1, c2 = st.columns([3, 2])
with c1:
    categorical = d[xkey].dtype == object
    fig = go.Figure()
    if categorical:
        fig.add_bar(x=d[xkey], y=d["total_kgco2e"], marker_color=BLUE,
                    text=[f"{v:.0f}" for v in d["total_kgco2e"]], textposition="outside")
    else:
        fig.add_scatter(x=d[xkey], y=d["total_kgco2e"], mode="lines+markers",
                        line=dict(color=BLUE, width=2), name="Total")
        fig.add_scatter(x=d[xkey], y=d["per_service_year"], mode="lines+markers",
                        line=dict(color=DARK, width=2, dash="dash"),
                        name="Per service year", yaxis="y2")
        fig.update_layout(yaxis2=dict(overlaying="y", side="right",
                                      title="kg CO₂e/yr", showgrid=False))
    st.plotly_chart(style(fig, 400, ytitle="kg CO₂e (total)", xtitle=xlabel),
                    width="stretch")
with c2:
    st.dataframe(d, hide_index=True, width="stretch", height=400)

lo, hi = d["total_kgco2e"].min(), d["total_kgco2e"].max()
st.markdown(f"Across this sweep the total footprint moves between **{lo:.1f}** and "
            f"**{hi:.1f} kg CO₂e** — a spread of **{hi - lo:.1f} kg** "
            f"({(hi - lo) / b.total * 100:.0f}% of the baseline).")

if pick == "recycling":
    note("The recycling sweep renormalises incineration and landfill so the end-of-life "
         "shares always sum to 1.0. An earlier version did not, and the validator correctly "
         "rejected it — the guard was right, the caller was wrong. That bug is documented.")
