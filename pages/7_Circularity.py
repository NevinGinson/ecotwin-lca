"""
Page 7 — Circularity.

Two circular moves, measured against each other: giving the laptop a second user, and
recovering materials at end of life. They are not the same size, and the popular one is
the smaller one.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ui.common import (page, note, engines, baseline, design,
                       sidebar_design_summary, style,
                       BLUE, DARK, LIGHT, PALE, GOOD, BAD, GREY)

page("Circularity")
sidebar_design_summary()

ce = engines()["circularity"]
b = baseline()
params = design()

# ------------------------------------------------------------------ second life
st.subheader("Second life: pass it on to a second user")

c1, c2 = st.columns(2)
first = c1.slider("First life (years)", 2, 8, 5)
second = c2.slider("Second life with a new user (years)", 1, 6, 3)

s = ce.second_life(first, second, params)

m1, m2, m3 = st.columns(3)
m1.metric("Linear (one owner)", f"{s['linear_per_year']:.1f} kg/yr",
          f"{s['linear_total']:.0f} kg over {s['linear_years']:.0f} yr", delta_color="off")
m2.metric("Circular (two owners)", f"{s['circular_per_year']:.1f} kg/yr",
          f"{s['circular_total']:.0f} kg over {s['circular_years']:.0f} yr", delta_color="off")
m3.metric("Saving", f"{s['saving_per_service_year']:.1f} kg/yr",
          f"-{s['saving_pct']:.0f}% per delivered year", delta_color="inverse")

left, right = st.columns([3, 2])
with left:
    fig = go.Figure()
    fig.add_bar(name="Total footprint (kg CO₂e)", x=["Linear", "Circular"],
                y=[s["linear_total"], s["circular_total"]], marker_color=LIGHT,
                text=[f"{s['linear_total']:.0f}", f"{s['circular_total']:.0f}"],
                textposition="outside")
    fig.add_scatter(name="Per delivered service year", x=["Linear", "Circular"],
                    y=[s["linear_per_year"], s["circular_per_year"]],
                    mode="lines+markers+text", line=dict(color=DARK, width=3),
                    text=[f"{s['linear_per_year']:.1f}", f"{s['circular_per_year']:.1f}"],
                    textposition="top center", yaxis="y2")
    fig.update_layout(yaxis2=dict(overlaying="y", side="right",
                                  title="kg CO₂e per year", showgrid=False,
                                  range=[0, s["linear_per_year"] * 1.4]))
    st.plotly_chart(style(fig, 380, ytitle="kg CO₂e (whole life)"), width="stretch")
    note("The total goes UP (a refurbishment and a new battery cost something) while the "
         "impact per delivered year goes DOWN. Only the second number compares like with like.")
with right:
    st.dataframe(pd.DataFrame([
        {"Item": "Refurbishment", "Value": f"{s['refurbishment_impact']:.2f} kg CO₂e"},
        {"Item": "New battery (repair)", "Value": f"{s['repair_impact']:.2f} kg CO₂e"},
        {"Item": "Extra impact of the circular route",
         "Value": f"{s['circular_total'] - s['linear_total']:+.1f} kg CO₂e"},
        {"Item": "Extra delivered service",
         "Value": f"+{s['circular_years'] - s['linear_years']:.0f} years"},
    ]), hide_index=True, width="stretch")
    st.success(s["interpretation"])

# ------------------------------------------------------------------ end of life
st.markdown("---")
st.subheader("End of life: how much does recovery actually move the needle?")

rows = ce.recovery_sweep(params)
df = pd.DataFrame(rows)

left, right = st.columns([3, 2])
with left:
    fig = go.Figure()
    fig.add_bar(x=df["label"], y=df["end_of_life_kgco2e"],
                marker_color=[GOOD if v < 0 else BAD for v in df["end_of_life_kgco2e"]],
                text=[f"{v:+.2f}" for v in df["end_of_life_kgco2e"]], textposition="outside")
    fig.add_hline(y=0, line_color=GREY, line_width=1)
    st.plotly_chart(style(fig, 380, ytitle="end-of-life stage (kg CO₂e)"),
                    width="stretch")
with right:
    st.dataframe(df.rename(columns={
        "label": "Recovery scenario", "collection_rate": "Collection",
        "recycling_rate": "Recycling", "end_of_life_kgco2e": "EoL kg CO₂e",
        "total_kgco2e": "Total", "per_service_year": "Per year"}),
        hide_index=True, width="stretch")

span = df["total_kgco2e"].max() - df["total_kgco2e"].min()
st.warning(
    f"**Recycling is a small lever.** Going from almost no recovery to near-full recovery "
    f"moves the whole-life footprint by only **{span:.1f} kg CO₂e** — about "
    f"**{span / b.total * 100:.0f}%** of the total. For comparison, keeping the laptop two "
    f"years longer saves several times that. Material recovery is worth doing; it is not "
    f"where the carbon is."
)
note("This is a substitution-approach credit: recycled aluminium is assumed to displace "
     "primary aluminium. Turn the credit off in the Design studio (cut-off approach) and "
     "the end-of-life stage becomes a pure burden — a modelling choice, not a fact.")

# ------------------------------------------------------------------ ranking
st.markdown("---")
st.subheader("The circular moves, ranked")

lt = engines()["lifetime"]
ext_5_8 = lt.extension_benefit(5, 8, params)
best_eol = min(rows, key=lambda r: r["per_service_year"])
base_eol = next(r for r in rows if "Baseline" in r["label"])

ranked = pd.DataFrame([
    {"Circular move": "Second life with a new user (5 + 3 yr)",
     "Saving (kg CO₂e per delivered year)": s["saving_per_service_year"],
     "Saving %": s["saving_pct"]},
    {"Circular move": "Keep it three years longer yourself (5 → 8 yr)",
     "Saving (kg CO₂e per delivered year)": ext_5_8["saving_per_service_year"],
     "Saving %": ext_5_8["saving_pct"]},
    {"Circular move": "Best-case material recovery vs today's WEEE",
     "Saving (kg CO₂e per delivered year)":
        round(base_eol["per_service_year"] - best_eol["per_service_year"], 2),
     "Saving %": round((base_eol["per_service_year"] - best_eol["per_service_year"])
                       / base_eol["per_service_year"] * 100, 1)},
]).sort_values("Saving (kg CO₂e per delivered year)", ascending=False)

fig = go.Figure(go.Bar(
    x=ranked["Saving (kg CO₂e per delivered year)"], y=ranked["Circular move"],
    orientation="h", marker_color=[DARK, BLUE, PALE],
    text=[f"{v:.2f} kg/yr" for v in ranked["Saving (kg CO₂e per delivered year)"]],
    textposition="outside"))
st.plotly_chart(style(fig, 300, xtitle="kg CO₂e saved per delivered service year"),
                width="stretch")
st.dataframe(ranked, hide_index=True, width="stretch")
st.info("**Use it longer** and **pass it on** are the two big circular moves. "
        "**Recycle it better** is the small one — even though it is the one that gets the "
        "poster.")
