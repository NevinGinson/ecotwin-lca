"""
Page 10 — Optimiser.

The design space is discrete, so it is enumerated exhaustively: 46,656 valid
configurations, each evaluated with the full LCA engine. No black-box solver, no
guessing — the answer is exact and auditable.

The recommendations at the bottom are MEASURED (each lever moved alone, everything else
held at baseline), not written in advance.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from model.optimisation_engine import OBJECTIVES, DESIGN_GRID
from ui.common import (page, note, engines, run, baseline, design, set_design,
                       sidebar_design_summary, style,
                       BLUE, DARK, LIGHT, PALE, GOOD, BAD, GREY)

page("Optimiser")
sidebar_design_summary()

oe = engines()["optimisation"]
b = baseline()


@st.cache_data(show_spinner="Enumerating the design space (46,656 configurations)…")
def all_designs():
    return pd.DataFrame([{k: v for k, v in d.items() if k != "params"}
                         | {"params": str(d["params"])}
                         for d in oe.enumerate_designs()])


@st.cache_data(show_spinner="Searching…")
def optimise(objective: str, constraints: tuple):
    return oe.optimise(objective, dict(constraints))


@st.cache_data(show_spinner="Measuring each lever…")
def recs(n: int):
    return oe.recommendations(n)


df = all_designs()
st.markdown(f"**{len(df):,} valid configurations** enumerated and evaluated. "
            f"The grid covers {len(DESIGN_GRID)} levers; combinations that are physically "
            f"inconsistent (a plastic chassis with a recycled-*aluminium* setting) are skipped.")

# ------------------------------------------------------------------ objective + constraints
st.subheader("What are you optimising, and what can you not give up?")

c1, c2 = st.columns([2, 3])
with c1:
    obj = st.selectbox(
        "Objective (minimise)", list(OBJECTIVES),
        format_func=lambda o: {
            "impact_per_service_year": "Impact per delivered service year",
            "climate_total": "Total footprint",
            "manufacturing_impact": "Manufacturing impact",
            "use_phase_impact": "Use-phase impact"}[o])
with c2:
    cc1, cc2 = st.columns(2)
    use_mass = cc1.checkbox("Cap the shipped mass")
    max_mass = cc1.slider("Max shipped mass (kg)", 1.5, 2.6, 2.1, 0.05,
                          disabled=not use_mass)
    use_rec = cc1.checkbox("Require recycled content")
    min_rec = cc1.slider("Min recycled content", 0.0, 1.0, 0.9, 0.1, disabled=not use_rec)
    use_rep = cc2.checkbox("Require repairability")
    min_rep = cc2.slider("Min repairability score", 0.0, 1.0, 0.7, 0.05,
                         disabled=not use_rep)
    use_life = cc2.checkbox("Cap the service life")
    max_life = cc2.slider("Max service life (years)", 3, 10, 5, disabled=not use_life)

cons = {}
if use_mass:
    cons["max_mass_kg"] = max_mass
if use_rec:
    cons["min_recycled_content"] = min_rec
if use_rep:
    cons["min_repairability"] = min_rep
if use_life:
    cons["max_service_years"] = max_life

o = optimise(obj, tuple(sorted(cons.items())))

if o["feasible_designs"] == 0:
    st.error(
        f"**Infeasible.** No design in the search space satisfies these constraints. "
        f"{o['note']} That is a real answer, not an error — the constraint is asking for "
        f"something this product cannot do."
    )
    st.stop()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Best achievable", f"{o['best_value']:.2f}")
m2.metric("Baseline", f"{o['baseline_value']:.2f}")
m3.metric("Reduction", f"{o['reduction_pct']:.1f}%", delta_color="off")
m4.metric("Feasible designs", f"{o['feasible_designs']:,}",
          f"of {o['designs_evaluated']:,}", delta_color="off")

left, right = st.columns([2, 3])
with left:
    st.markdown("**The winning configuration**")
    # every cell is rendered as text: these columns legitimately hold both numbers
    # and category names, and a mixed-type column is not safely renderable
    best = pd.DataFrame(
        [{"Lever": k,
          "Baseline": str(b.inputs.get(k)),
          "Best": str(v),
          "Changed": "yes" if str(b.inputs.get(k)) != str(v) else ""}
         for k, v in o["best_design"].items()])
    st.dataframe(best, hide_index=True, width="stretch", height=430)
    if st.button("Load this design into the studio", type="primary", width="stretch"):
        set_design(dict(o["best_design"]))
        st.rerun()

with right:
    st.markdown("**Baseline vs optimum, stage by stage**")
    r_best = run(o["best_design"])
    from ui.common import stage_bar
    st.plotly_chart(stage_bar({"Baseline": b, "Optimum": r_best}, height=380),
                    width="stretch")
    st.dataframe(pd.DataFrame([
        {"Metric": "Total (kg CO₂e)", "Baseline": f"{b.total:.1f}",
         "Optimum": f"{r_best.total:.1f}"},
        {"Metric": "Delivered years", "Baseline": f"{b.delivered_service_years:.0f}",
         "Optimum": f"{r_best.delivered_service_years:.0f}"},
        {"Metric": "Per service year", "Baseline": f"{b.per_service_year:.2f}",
         "Optimum": f"{r_best.per_service_year:.2f}"},
        {"Metric": "Shipped mass (kg)",
         "Baseline": f"{engines()['lca'].shipped_mass(b.inputs):.2f}",
         "Optimum": f"{o['best_metrics']['mass_kg']:.2f}"},
        {"Metric": "Repairability score", "Baseline": "—",
         "Optimum": f"{o['best_metrics']['repairability']:.2f}"},
    ]), hide_index=True, width="stretch")

# ------------------------------------------------------------------ the design space
st.markdown("---")
st.subheader("The whole design space")
note("Every dot is one of the 46,656 evaluated configurations. The baseline is one dot "
     "among many — the point of the chart is how much room there is on either side of it.")

fig = go.Figure()
fig.add_scatter(x=df["total"], y=df["per_service_year"], mode="markers",
                marker=dict(color=PALE, size=3), name="all designs",
                hoverinfo="skip")
fig.add_scatter(x=[b.total], y=[b.per_service_year], mode="markers+text",
                marker=dict(color=DARK, size=12, symbol="diamond"),
                text=["baseline"], textposition="top center", name="baseline")
fig.add_scatter(x=[o["best_metrics"]["total"]], y=[o["best_metrics"]["per_service_year"]],
                mode="markers+text", marker=dict(color=GOOD, size=12, symbol="star"),
                text=["optimum"], textposition="top center", name="optimum for your objective")
st.plotly_chart(style(fig, 440, xtitle="total footprint (kg CO₂e)",
                      ytitle="impact per delivered service year (kg CO₂e/yr)"),
                width="stretch")

# ------------------------------------------------------------------ recommendations
st.markdown("---")
st.subheader("Top eco-design moves — measured, not asserted")
note("Each lever is moved alone, from its baseline value to the best value available in "
     "the grid, with everything else held at baseline. The ranking falls out of the model.")

n = st.slider("How many recommendations", 3, 8, 5)
rr = recs(n)

rdf = pd.DataFrame(rr)
fig = go.Figure(go.Bar(
    y=[r["design_change"] for r in rr][::-1],
    x=[r["absolute_reduction"] for r in rr][::-1],
    orientation="h", marker_color=BLUE,
    text=[f"−{r['percent_reduction']:.1f}%" for r in rr][::-1], textposition="outside"))
st.plotly_chart(style(fig, 60 * len(rr) + 120,
                      xtitle="reduction in kg CO₂e per delivered service year"),
                width="stretch")

for i, r in enumerate(rr, 1):
    with st.expander(
            f"{i}. **{r['design_change']}**: {r['baseline_value']} → {r['recommended_value']}  "
            f"({r['baseline_impact_per_year']} → {r['new_impact_per_year']} kg/yr, "
            f"−{r['percent_reduction']}%)"):
        st.write(f"**Stage affected:** {r['affected_stage']}")
        st.write(f"**Practical caution:** {r['practical_caution']}")
        st.write(f"**Uncertainty:** {r['uncertainty']}")
        if r["data_quality_warning"] != "none":
            st.warning(f"Data quality: {r['data_quality_warning']}")

st.info(
    "Notice what is **not** in the list: the exotic material substitutions. The levers that "
    "actually move the number are how the laptop is powered, how long it is kept, and how "
    "cleanly it is built."
)
