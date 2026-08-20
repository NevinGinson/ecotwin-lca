"""
Page 5 — Lifetime.

The single strongest finding in the model: how long you keep the laptop matters more
than what it is made of. This page also answers the harder question — is it ever worth
replacing a working laptop with a more efficient one? (Short answer: no.)
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ui.common import (page, note, engines, baseline, design, current,
                       sidebar_design_summary, style,
                       BLUE, DARK, LIGHT, GOOD, BAD, GREY)

page("Lifetime")
sidebar_design_summary()

lt = engines()["lifetime"]
b = baseline()
params = design()

curve = lt.curve(range(2, 11), params)
df = pd.DataFrame(curve)

st.markdown(
    "The manufacturing burden is paid **once**. Every extra year of service spreads it "
    "further. The use phase and the odd repair add far less than the embodied impact saved."
)

# ------------------------------------------------------------------ the curve
left, right = st.columns([3, 2])
with left:
    fig = go.Figure()
    fig.add_scatter(x=df["service_years"], y=df["per_service_year"], mode="lines+markers",
                    name="Total per service year", line=dict(color=DARK, width=3))
    fig.add_scatter(x=df["service_years"], y=df["embodied_per_year"], mode="lines+markers",
                    name="Embodied per year (amortised)", line=dict(color=BLUE, dash="dash"))
    fig.add_scatter(x=df["service_years"], y=df["use"] / df["service_years"],
                    mode="lines+markers", name="Use per year",
                    line=dict(color=LIGHT, dash="dot"))
    fig.add_vline(x=5, line_dash="dot", line_color=GREY,
                  annotation_text="baseline life", annotation_position="top")
    st.plotly_chart(style(fig, 420, ytitle="kg CO₂e per delivered year",
                          xtitle="service life (years)"), width="stretch")
    note("The dashed line is the whole argument: amortised embodied impact collapses as the "
         "life extends, while use-phase impact per year stays flat.")

with right:
    st.dataframe(
        df[["service_years", "total_kgco2e", "per_service_year", "embodied_per_year",
            "use", "repair", "battery_replacements"]].rename(columns={
                "service_years": "Years", "total_kgco2e": "Total",
                "per_service_year": "Per year", "embodied_per_year": "Embodied/yr",
                "use": "Use", "repair": "Repair", "battery_replacements": "Batteries"}),
        hide_index=True, width="stretch", height=420)
    note("Battery replacements are added realistically: roughly one every four years.")

# ------------------------------------------------------------------ extension calc
st.markdown("---")
st.subheader("What does extending the life actually buy?")

c1, c2, c3 = st.columns([1, 1, 3])
a = c1.number_input("From (years)", 2, 9, 5)
z = c2.number_input("To (years)", int(a) + 1, 10, max(int(a) + 1, 10))
e = lt.extension_benefit(int(a), int(z), params)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Before", f"{e['per_year_before']:.1f} kg/yr")
m2.metric("After", f"{e['per_year_after']:.1f} kg/yr")
m3.metric("Saving", f"{e['saving_per_service_year']:.1f} kg/yr",
          f"-{e['saving_pct']:.0f}%", delta_color="inverse")
m4.metric("Extra repair burden", f"{e['extra_repair_burden']:+.1f} kg")

st.markdown(
    f"Amortised embodied impact goes from **{e['embodied_amortisation']}**. "
    f"The extra use-phase burden over those years is **{e['extra_use_burden']:+.1f} kg CO₂e** "
    f"and the extra repair burden is **{e['extra_repair_burden']:+.1f} kg CO₂e** — both far "
    f"smaller than the embodied impact you avoid by not building a second laptop."
)
note(e["note"])

# ------------------------------------------------------------------ replace-for-efficiency
st.markdown("---")
st.subheader("Should you replace a working laptop with a more efficient one?")

gain = st.slider("How much less electricity would the new laptop use?",
                 0.05, 0.60, 0.15, 0.05, format="%.0f%%",
                 help="Recent laptop generations improve by far less than 30%. "
                      "Anything above that is an aggressive assumption.")
be = lt.replacement_break_even(gain, params)

c1, c2, c3 = st.columns(3)
c1.metric("Embodied impact of the new laptop", f"{be['new_laptop_embodied']:.0f} kg CO₂e")
c2.metric("Annual electricity saving", f"{be['annual_electricity_saving_kgco2e']:.2f} kg CO₂e/yr")
c3.metric("Break-even", f"{be['break_even_years']:.0f} years",
          "far longer than a laptop lasts" if be["break_even_years"] > 10 else "check assumptions",
          delta_color="off")

# a small chart of the payback across efficiency gains
gains = [0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
bes = [lt.replacement_break_even(g, params)["break_even_years"] for g in gains]
fig = go.Figure(go.Bar(x=[f"{g*100:.0f}%" for g in gains], y=bes,
                       marker_color=[BAD if v > 10 else GOOD for v in bes],
                       text=[f"{v:.0f} yr" for v in bes], textposition="outside"))
fig.add_hline(y=10, line_dash="dot", line_color=GREY,
              annotation_text="a laptop rarely lasts longer than this",
              annotation_position="top left")
st.plotly_chart(style(fig, 340, ytitle="years to pay back the new laptop",
                      xtitle="efficiency gain of the new device"), width="stretch")

st.error(be["verdict"])
st.caption(f"**Caveat.** {be['caveat']}")
