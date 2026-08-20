"""
Page 3 — Hotspots.

Where the carbon actually sits: by life-cycle stage, and by component. The component
view is the one that matters for design, and it is the reason the model is anchored to
a published PCF instead of multiplying mass by a material factor.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ui.common import (page, note, ref, run, baseline, current, design,
                       sidebar_design_summary, style, df_stages, component_name,
                       warnings_box, BLUE, DARK, LIGHT, PALE, GREY, GOOD,
                       STAGE_ORDER, STAGE_LABEL)

page("Hotspots")
sidebar_design_summary()

b = baseline()
r = current()
label = "your design" if design() else "the baseline"

st.markdown(f"Showing **{label}**: {r.total:.1f} kg CO₂e over "
            f"{r.delivered_service_years:.0f} delivered years.")

# ------------------------------------------------------------------ stage waterfall
st.subheader("Life-cycle stages")
stages = [(s, r.stages.get(s, 0.0)) for s in STAGE_ORDER if abs(r.stages.get(s, 0.0)) > 1e-6]

fig = go.Figure(go.Waterfall(
    orientation="v",
    measure=["relative"] * len(stages) + ["total"],
    x=[STAGE_LABEL[s] for s, _ in stages] + ["Total"],
    y=[v for _, v in stages] + [0],
    text=[f"{v:+.1f}" for _, v in stages] + [f"{r.total:.1f}"],
    textposition="outside",
    connector=dict(line=dict(color=GREY, width=1)),
    increasing=dict(marker=dict(color=BLUE)),
    decreasing=dict(marker=dict(color=GOOD)),
    totals=dict(marker=dict(color=DARK)),
))
st.plotly_chart(style(fig, 430, ytitle="kg CO₂e"), width="stretch")
note("End of life is a credit here because recycled aluminium displaces primary aluminium "
     "(substitution). Switch to a cut-off approach on the Design studio page and it becomes "
     "a burden.")

c1, c2 = st.columns([2, 3])
with c1:
    st.dataframe(df_stages(r), hide_index=True, width="stretch")
    emb = r.manufacturing_share * 100
    st.metric("Embodied (make it) vs use (run it)",
              f"{emb:.0f}% / {r.use_share*100:.0f}%")
    note("For a laptop, making it costs more carbon than running it — the opposite of a "
         "fridge or a car. That is why lifespan, not efficiency, is the biggest lever.")

# ------------------------------------------------------------------ components
with c2:
    st.subheader("Components")
    comps = sorted(r.components.items(), key=lambda kv: -kv[1])
    comps = [(cid, v) for cid, v in comps if v > 0.01]
    fig = go.Figure(go.Bar(
        x=[v for _, v in comps][::-1],
        y=[component_name(cid) for cid, _ in comps][::-1],
        orientation="h",
        marker_color=[DARK if i < 3 else BLUE for i in range(len(comps))][::-1],
        text=[f"{v:.1f}" for _, v in comps][::-1],
        textposition="outside",
    ))
    st.plotly_chart(style(fig, 430, xtitle="kg CO₂e (manufacturing + materials)"),
                    width="stretch")

# ------------------------------------------------------------------ the 80/20
st.markdown("---")
st.subheader("The 80/20 of this laptop")

total_c = sum(v for _, v in comps)
cum, rows = 0.0, []
for cid, v in comps:
    cum += v
    rows.append({
        "Component": component_name(cid),
        "kg CO₂e": round(v, 2),
        "Share": round(v / total_c * 100, 1),
        "Cumulative %": round(cum / total_c * 100, 1),
        "Mass (kg)": float(ref().component(cid)["mass_kg"]),
    })
df = pd.DataFrame(rows)
df["kg CO₂e per kg of mass"] = (df["kg CO₂e"] / df["Mass (kg)"]).round(0)

n80 = int((df["Cumulative %"] <= 80).sum()) + 1

left, right = st.columns([3, 2])
with left:
    fig = go.Figure()
    fig.add_bar(x=df["Component"], y=df["Share"], marker_color=LIGHT, name="Share of make-impact")
    fig.add_scatter(x=df["Component"], y=df["Cumulative %"], mode="lines+markers",
                    line=dict(color=DARK, width=2), name="Cumulative", yaxis="y2")
    fig.add_hline(y=80, line_dash="dot", line_color=GREY, yref="y2")
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 105],
                                  title="cumulative %", showgrid=False))
    st.plotly_chart(style(fig, 400, ytitle="% of make-impact"), width="stretch")
with right:
    st.dataframe(df, hide_index=True, width="stretch", height=400)

st.info(
    f"**{n80} of {len(df)} components** carry 80% of the manufacturing impact. "
    "Look at the last column: the mainboard weighs 75 g and carries more carbon than the "
    "330 g aluminium chassis. **Mass is a bad proxy for impact in electronics** — which is "
    "exactly why this model is anchored to a published component-level PCF rather than "
    "multiplying mass by a material factor."
)

warnings_box(r)
