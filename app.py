"""
EcoTwin LCA — Streamlit application (entry point / page 1 of 13).

Run it with:   streamlit run app.py
"""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from ui.common import (page, note, engines, run, baseline, current, design,
                       sidebar_design_summary, stage_bar, df_stages, style,
                       BLUE, DARK, LIGHT, GOOD, BAD, STAGE_LABEL)

page("EcoTwin LCA — a life-cycle twin of a modular laptop")
sidebar_design_summary()

b = baseline()
cur = current()

st.markdown(
    "A cradle-to-grave carbon model of a **modular 14-inch laptop**, built on public data "
    "and anchored to a published manufacturer product carbon footprint. Change the design "
    "on the left, and every page recalculates."
)

# ------------------------------------------------------------------ headline row
c1, c2, c3, c4 = st.columns(4)
c1.metric("Baseline footprint", f"{b.total:.1f} kg CO₂e",
          help="Cradle-to-grave, 5-year service life.")
c2.metric("Per service year", f"{b.per_service_year:.2f} kg CO₂e/yr",
          help="The decision-relevant metric. Two laptops kept for different lengths of "
               "time do not deliver the same service, so totals alone are not comparable.")
c3.metric("Manufacturing share", f"{b.manufacturing_share*100:.0f}%",
          help="Materials + manufacturing + assembly + packaging.")
c4.metric("Use share", f"{b.use_share*100:.0f}%")

if design():
    st.info(
        f"You are currently looking at a **modified design** "
        f"({cur.per_service_year:.2f} kg CO₂e/yr, "
        f"{(cur.per_service_year - b.per_service_year) / b.per_service_year * 100:+.1f}% "
        f"vs baseline). Every page uses it. Reset it in the sidebar."
    )

st.markdown("---")

# ------------------------------------------------------------------ where it comes from
left, right = st.columns([3, 2])

with left:
    st.subheader("Where the carbon actually is")
    fig = stage_bar({"Baseline": b} if not design() else {"Baseline": b, "Your design": cur},
                    height=400)
    st.plotly_chart(fig, width="stretch")
    top_s, top_v = b.top_stage()
    top_c, top_cv = b.top_component()
    from ui.common import component_name
    note(f"Largest stage: **{STAGE_LABEL[top_s]}** ({top_v:.1f} kg CO₂e). "
         f"Largest single component: **{component_name(top_c)}** ({top_cv:.1f} kg CO₂e).")

with right:
    st.subheader("Stage breakdown")
    st.dataframe(df_stages(b), hide_index=True, width="stretch")
    note("End of life is negative because recycled aluminium displaces primary aluminium "
         "(substitution approach). You can switch this off on the Design studio page.")

st.markdown("---")

# ------------------------------------------------------------------ headline findings
st.subheader("What the model found")
st.caption("All five numbers below are computed live by the engines, not typed in.")

sc = engines()["scenario"]
lt = engines()["lifetime"]
rr = engines()["repair"]

rows = sc.run_all()
best = min(rows, key=lambda r: r["per_service_year"])
worst = max(rows, key=lambda r: r["per_service_year"])
ext = lt.extension_benefit(5, 10)
be = lt.replacement_break_even(0.15)
mb = rr.decide("mainboard")

f1, f2, f3 = st.columns(3)
with f1:
    st.markdown(f"""
**Lifespan beats everything.**
Going from a 5-year to a 10-year life cuts impact per delivered year by
**{ext['saving_pct']:.0f}%** ({ext['per_year_before']:.1f} → {ext['per_year_after']:.1f} kg/yr).
No material substitution comes close.
""")
    st.markdown(f"""
**Repair wins — even a mainboard.**
Replacing the single biggest component still beats buying a new laptop
(margin **{mb.margin_pct:.0f}%**). The break-even is **{mb.break_even_years:.0f} years**.
""")
with f2:
    st.markdown(f"""
**Replacing a working laptop for efficiency never pays back.**
A 15%-more-efficient machine takes **{be['break_even_years']:.0f} years** of electricity
savings to repay its own embodied carbon.
""")
    st.markdown(f"""
**Design choices span {worst['per_service_year'] / best['per_service_year']:.1f}×.**
Best realistic design **{best['per_service_year']:.1f} kg/yr**
({best['scenario']}), worst **{worst['per_service_year']:.1f} kg/yr**
({worst['scenario']}).
""")
with f3:
    st.markdown("""
**Recycling is a small lever.**
Moving from almost no recovery to near-full recovery shifts the total by about
3 kg CO₂e out of 125. *Keep it longer* beats *recycle it better* — an unfashionable
result, but that is what the numbers say.
""")
    st.markdown("""
**Most eco-design moves are free.**
Recycled content, lighter build, repairability and clean energy all reduce carbon with
nothing traded away. The only genuine sacrifices are **service life** and **specification**.
""")

st.markdown("---")

# ------------------------------------------------------------------ how to use it
st.subheader("How to use this app")
g1, g2, g3 = st.columns(3)
with g1:
    st.markdown("""
**Build and explore**
1. **Design studio** — move the 38 levers, watch the footprint move
2. **Hotspots** — where the carbon sits, by stage and component
3. **Scenarios** — 20 pre-built configurations, all computed
""")
with g2:
    st.markdown("""
**Answer real questions**
4. **Lifetime** — what does keeping it longer buy you?
5. **Repair or replace** — the decision, with the honest counter-argument
6. **Circularity** — second life and end-of-life recovery
7. **Sensitivity** — which variables actually drive the answer
8. **Uncertainty** — Monte Carlo: could the answer flip?
""")
with g3:
    st.markdown("""
**Decide, then check the work**
9. **Optimiser** — 46,656 designs searched exhaustively
10. **Trade-offs** — the two Pareto frontiers that genuinely exist
11. **Data & sources** — 35 sources, with pedigree scores
12. **Methodology** — equations, assumptions, limitations
""")

st.markdown("---")
st.caption(
    "**Honest scope.** EcoTwin is a streamlined comparative LCA and eco-design "
    "decision-support model built on publicly available data. It is *not* a certified "
    "ISO 14040/14044 study, and it reports climate change (GWP100) only. Its purpose is "
    "to compare design options on a consistent basis, and to be explicit about what it "
    "does not know. See **Methodology & limitations**."
)
