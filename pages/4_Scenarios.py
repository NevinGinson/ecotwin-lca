"""
Page 4 — Scenarios.

The 20 scenarios are parameter overlays on the baseline, not stored results. Every number
on this page is recomputed by the LCA engine when the page loads.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from model.scenario_engine import SCENARIOS
from ui.common import (page, note, engines, run, baseline, design, set_design,
                       sidebar_design_summary, style, stage_bar,
                       BLUE, DARK, LIGHT, GOOD, BAD, GREY, STAGE_ORDER, STAGE_LABEL)

page("Scenarios")
sidebar_design_summary()

b = baseline()
rows = engines()["scenario"].run_all()
df = pd.DataFrame(rows)

metric = st.radio(
    "Compare on",
    ["per_service_year", "total_kgco2e"],
    format_func=lambda m: {"per_service_year": "Impact per delivered service year (kg CO₂e/yr)",
                           "total_kgco2e": "Total footprint (kg CO₂e)"}[m],
    horizontal=True,
)
note("These give different rankings, and that is the point. A 10-year laptop has a *higher* "
     "total footprint than a 3-year one — it just delivers far more service for it. Only the "
     "per-year metric compares like with like.")

base_val = b.per_service_year if metric == "per_service_year" else b.total
d = df.sort_values(metric)

fig = go.Figure(go.Bar(
    x=d[metric],
    y=d["scenario_id"] + " · " + d["scenario"],
    orientation="h",
    marker_color=[GOOD if v < base_val else (DARK if abs(v - base_val) < 1e-6 else BAD)
                  for v in d[metric]],
    text=[f"{v:.1f}" for v in d[metric]],
    textposition="outside",
    hovertext=d["description"],
))
fig.add_vline(x=base_val, line_dash="dot", line_color=GREY,
              annotation_text="baseline", annotation_position="top")
st.plotly_chart(style(fig, 640, xtitle="kg CO₂e" + ("/yr" if metric == "per_service_year" else "")),
                width="stretch")

best = d.iloc[0]
worst = d.iloc[-1]
c1, c2, c3 = st.columns(3)
c1.metric("Best", f"{best[metric]:.1f}", best["scenario"])
c2.metric("Worst", f"{worst[metric]:.1f}", worst["scenario"])
c3.metric("Spread", f"{worst[metric] / best[metric]:.1f}×",
          "between best and worst", delta_color="off")

st.markdown("---")

# ------------------------------------------------------------------ side by side
st.subheader("Put two scenarios side by side")
opts = {f"{r['scenario_id']} — {r['scenario']}": r["scenario_id"] for r in rows}
c1, c2 = st.columns(2)
a_id = opts[c1.selectbox("Scenario A", list(opts), index=0)]
b_id = opts[c2.selectbox("Scenario B", list(opts), index=18)]

sc = engines()["scenario"]
ra, rb = sc.run_one(a_id), sc.run_one(b_id)
na = sc.get(a_id)["name"]
nb = sc.get(b_id)["name"]

left, right = st.columns([3, 2])
with left:
    st.plotly_chart(stage_bar({na: ra, nb: rb}, height=400), width="stretch")
with right:
    comp = pd.DataFrame([
        {"Metric": "Total (kg CO₂e)", na: f"{ra.total:.1f}", nb: f"{rb.total:.1f}"},
        {"Metric": "Delivered years", na: f"{ra.delivered_service_years:.0f}",
         nb: f"{rb.delivered_service_years:.0f}"},
        {"Metric": "Per service year", na: f"{ra.per_service_year:.2f}",
         nb: f"{rb.per_service_year:.2f}"},
        {"Metric": "Manufacturing %", na: f"{ra.manufacturing_share*100:.0f}",
         nb: f"{rb.manufacturing_share*100:.0f}"},
        {"Metric": "Use %", na: f"{ra.use_share*100:.0f}", nb: f"{rb.use_share*100:.0f}"},
    ])
    st.dataframe(comp, hide_index=True, width="stretch")
    diff = (rb.per_service_year - ra.per_service_year) / ra.per_service_year * 100
    st.markdown(f"**{nb}** is **{abs(diff):.0f}% "
                f"{'higher' if diff > 0 else 'lower'}** per service year than **{na}**.")
    if st.button(f"Load {a_id} into the design studio", width="stretch"):
        set_design(dict(sc.get(a_id)["overrides"]))
        st.rerun()

for sid, name, res in ((a_id, na, ra), (b_id, nb, rb)):
    with st.expander(f"{sid} — {name}: definition and warnings"):
        st.write(sc.get(sid)["desc"])
        st.write("**Overrides applied:**")
        ov = sc.get(sid)["overrides"]
        st.write(ov if ov else "None — this is the baseline.")
        for w in res.warnings:
            st.warning(w)

st.markdown("---")
st.subheader("All 20 scenarios")
show = df[["scenario_id", "scenario", "total_kgco2e", "per_service_year", "delivered_years",
           "per_year_vs_baseline_pct", "manufacturing_share_pct", "use_share_pct", "top_stage"]]
show.columns = ["ID", "Scenario", "Total kg CO₂e", "Per year", "Years",
                "% vs baseline (per yr)", "Mfg %", "Use %", "Top stage"]
st.dataframe(show, hide_index=True, width="stretch", height=500)
st.download_button("Download the scenario table (CSV)", df.to_csv(index=False),
                   "ecotwin_scenarios.csv", "text/csv")
