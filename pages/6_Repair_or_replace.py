"""
Page 6 — Repair or replace.

A decision page, not a reporting page. Something has broken: what should you do?

The model deliberately builds the STRONGEST case for replacement (a new laptop is more
efficient, and repairing does not perfectly avoid a new one being built), and then asks
whether repair still wins.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from model.repair_replace_engine import FAILURE_COMPONENTS, DEFAULT_EXTENSION_YEARS
from ui.common import (page, note, engines, baseline, design,
                       sidebar_design_summary, style,
                       BLUE, DARK, LIGHT, GOOD, BAD, GREY)

page("Repair or replace")
sidebar_design_summary()

rr = engines()["repair"]
params = design()

st.markdown(
    "Both paths are compared **over the same service horizon**, so they deliver the same "
    "function (ISO 14044 functional equivalence). The replacement path gets every "
    "advantage the evidence allows."
)

# ------------------------------------------------------------------ inputs
c1, c2, c3 = st.columns(3)
comp = c1.selectbox("What failed?", list(FAILURE_COMPONENTS),
                    format_func=lambda c: c.capitalize())
age = c1.slider("How old is the laptop? (years)", 1.0, 9.0, 4.0, 0.5)
ext = c2.slider("How much more life does the repair buy? (years)", 0.5, 6.0,
                float(DEFAULT_EXTENSION_YEARS[comp]), 0.5,
                help="This is model ASSUMPTION A-01, not measured data.")
gain = c2.slider("The new laptop is this much more efficient", 0.0, 0.60, 0.15, 0.05,
                 format="%.0f%%",
                 help="The honest argument FOR replacement. Real generational gains are small.")
avoided = c3.slider("Avoided-replacement credit", 0.0, 1.0, 0.80, 0.05,
                    help="How much of a new laptop's production is genuinely avoided by "
                         "repairing. Rebound and market effects mean it is below 1.0 (A-07).")
succ = c3.slider("Repair success rate", 0.3, 1.0, 0.90, 0.05,
                 help="A failed repair still costs impact but delivers no extra service.")
km = c3.slider("Repair transport, round trip (km)", 0, 2000, 200, 50,
               help="A modular self-repair is ~0 km.")

d = rr.decide(comp, current_age_years=age, extension_years=ext,
              new_laptop_efficiency_gain=gain, repair_success_rate=succ,
              repair_transport_km=float(km), avoided_replacement_factor=avoided,
              params=params)

# ------------------------------------------------------------------ verdict
st.markdown("---")
v1, v2, v3, v4 = st.columns(4)
v1.metric("Verdict", d.recommendation, f"by {d.margin_pct:.0f}%", delta_color="off")
v2.metric("Repair", f"{d.repair_impact:.1f} kg CO₂e")
v3.metric("Replace", f"{d.replace_impact:.1f} kg CO₂e")
be = "never" if d.break_even_years == float("inf") else f"{d.break_even_years:.0f} yr"
v4.metric("Break-even", be,
          "the repaired laptop would have to run this long before replacement caught up",
          delta_color="off")

# decompose both paths from the engine's own outputs (no re-derivation of the maths)
replace_use = d.replace_impact - d.avoided_manufacturing      # electricity of the new laptop
repair_use = replace_use + d.additional_use_impact            # electricity of the old laptop
repair_parts = d.repair_impact - repair_use                   # component + logistics + bench

left, right = st.columns([3, 2])
with left:
    fig = go.Figure()
    fig.add_bar(name="New component, logistics, bench energy", x=["Repair"],
                y=[repair_parts], marker_color=DARK)
    fig.add_bar(name="Electricity of the old laptop", x=["Repair"],
                y=[repair_use], marker_color=LIGHT)
    fig.add_bar(name="Embodied impact of a new laptop (× avoided credit)", x=["Replace"],
                y=[d.avoided_manufacturing], marker_color=BAD)
    fig.add_bar(name="Electricity of the new laptop", x=["Replace"],
                y=[replace_use], marker_color=BLUE)
    fig.update_layout(barmode="stack")
    st.plotly_chart(style(fig, 400, ytitle=f"kg CO₂e over the next {ext:.1f} years"),
                    width="stretch")
    note("The tall red block is the whole story: building a replacement costs more carbon "
         "up front than any plausible efficiency gain saves back.")

with right:
    st.markdown("**How the two paths are built**")
    st.dataframe(pd.DataFrame([
        {"Path": "Repair", "Item": "New component + logistics + bench energy",
         "kg CO₂e": f"{repair_parts:.2f}"},
        {"Path": "Repair", "Item": f"Electricity of the old laptop, {ext:.1f} yr",
         "kg CO₂e": f"{repair_use:.2f}"},
        {"Path": "Replace", "Item": f"Embodied impact of a new laptop × {avoided:.2f}",
         "kg CO₂e": f"{d.avoided_manufacturing:.2f}"},
        {"Path": "Replace", "Item": f"Electricity of the new laptop, {ext:.1f} yr",
         "kg CO₂e": f"{replace_use:.2f}"},
    ]), hide_index=True, width="stretch")
    st.metric("Extra electricity of keeping the older machine",
              f"{d.additional_use_impact:+.1f} kg CO₂e",
              "this is the real cost of repairing", delta_color="off")
    st.caption(f"Uncertainty on the component impact (±25%) puts the repair–replace gap "
               f"between **{d.uncertainty_low:+.1f}** and **{d.uncertainty_high:+.1f}** kg CO₂e "
               f"(negative = repair wins).")

for w in d.warnings:
    st.warning(w)

# ------------------------------------------------------------------ all five failures
st.markdown("---")
st.subheader("Every failure mode, same settings")

rows = []
for c in FAILURE_COMPONENTS:
    dd = rr.decide(c, current_age_years=age, new_laptop_efficiency_gain=gain,
                   repair_success_rate=succ, repair_transport_km=float(km),
                   avoided_replacement_factor=avoided, params=params)
    rows.append({
        "Failed component": c.capitalize(),
        "Repair (kg CO₂e)": dd.repair_impact,
        "Replace (kg CO₂e)": dd.replace_impact,
        # kept as text: this column mixes a number with "never", and a mixed-type
        # column is not safely convertible for the table renderer
        "Break-even (yr)": ("never" if dd.break_even_years == float("inf")
                            else f"{dd.break_even_years:.1f}"),
        "Verdict": dd.recommendation,
        "Margin %": dd.margin_pct,
    })
df = pd.DataFrame(rows)

c1, c2 = st.columns([3, 2])
with c1:
    fig = go.Figure()
    fig.add_bar(name="Repair", x=df["Failed component"], y=df["Repair (kg CO₂e)"],
                marker_color=BLUE)
    fig.add_bar(name="Replace", x=df["Failed component"], y=df["Replace (kg CO₂e)"],
                marker_color=LIGHT)
    fig.update_layout(barmode="group")
    st.plotly_chart(style(fig, 360, ytitle="kg CO₂e"), width="stretch")
with c2:
    st.dataframe(df, hide_index=True, width="stretch")

if all(r["Verdict"] == "REPAIR" for r in rows):
    st.success(
        "**Repair wins in every failure mode — including the mainboard**, the single largest "
        "component impact in the laptop. That is the strongest version of this claim: the "
        "case where repair *should* be least obvious still favours repair."
    )
else:
    flips = [r["Failed component"] for r in rows if r["Verdict"] == "REPLACE"]
    st.warning(f"Under these settings the recommendation flips to REPLACE for: "
               f"{', '.join(flips)}. Check which assumption did it.")
