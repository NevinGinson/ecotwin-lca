"""
Page 9 — Uncertainty.

A single number is a claim the model cannot support. This page propagates the parameter
uncertainty from the source register through the model with Monte Carlo sampling, and
answers the only question that matters for a decision: could the answer flip?
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from model.scenario_engine import SCENARIOS
from ui.common import (page, note, engines, run, baseline, design,
                       sidebar_design_summary, style,
                       BLUE, DARK, LIGHT, PALE, GOOD, BAD, GREY)

page("Uncertainty")
sidebar_design_summary()

ue = engines()["uncertainty"]
sc = engines()["scenario"]
params = design()


@st.cache_data(show_spinner="Sampling…")
def mc(key: str, n: int, metric: str):
    r = ue.run(n, json.loads(key), metric)
    out = dict(r)
    out["samples"] = np.asarray(r["samples"])
    return out


@st.cache_data(show_spinner="Sampling both designs…")
def mc_compare(key_a: str, key_b: str, n: int, metric: str, la: str, lb: str):
    return ue.compare(json.loads(key_a), json.loads(key_b), n=n, metric=metric,
                      label_a=la, label_b=lb)


c1, c2, c3 = st.columns(3)
n = c1.select_slider("Iterations", [500, 1000, 2000, 5000, 10000], 5000)
metric = c2.radio("Metric", ["total", "per_service_year"],
                  format_func=lambda m: {"total": "Total footprint",
                                         "per_service_year": "Per service year"}[m],
                  horizontal=True)
c3.metric("Distribution", "Triangular",
          "low / mode / high from the source register", delta_color="off")

r = mc(json.dumps(params, sort_keys=True, default=str), n, metric)
unit = "kg CO₂e" if metric == "total" else "kg CO₂e/yr"

st.markdown(
    "**Why triangular?** For most of these parameters we have a defensible minimum, a best "
    "estimate and a maximum — and nothing more. A normal or lognormal shape would imply "
    "precision the data does not support. Triangular encodes exactly what is known."
)

# ------------------------------------------------------------------ distribution
m1, m2, m3, m4 = st.columns(4)
m1.metric("Mean", f"{r['mean']:.1f} {unit}")
m2.metric("Median", f"{r['median']:.1f}")
m3.metric("90% confidence interval", f"{r['p5']:.0f} – {r['p95']:.0f}")
m4.metric("Coefficient of variation", f"{r['coefficient_of_variation']:.2f}",
          "spread relative to the mean", delta_color="off")

fig = go.Figure()
fig.add_histogram(x=r["samples"], nbinsx=60, marker_color=LIGHT,
                  marker_line=dict(color="white", width=0.5), name="iterations")
for x, lab, col, dash in ((r["p5"], "P5", DARK, "dot"),
                          (r["median"], "median", DARK, "solid"),
                          (r["p95"], "P95", DARK, "dot")):
    fig.add_vline(x=x, line_color=col, line_dash=dash,
                  annotation_text=f"{lab} {x:.0f}", annotation_position="top")
point = run(params)
pv = point.total if metric == "total" else point.per_service_year
fig.add_vline(x=pv, line_color=BAD, line_width=2,
              annotation_text=f"point estimate {pv:.0f}", annotation_position="bottom right")
st.plotly_chart(style(fig, 420, xtitle=unit, ytitle="iterations"), width="stretch")

st.info(
    f"The deterministic answer is **{pv:.1f} {unit}**. The honest answer is "
    f"**{r['mean']:.1f} {unit}, 90% CI [{r['p5']:.1f} – {r['p95']:.1f}]** across "
    f"{n:,} iterations. Quoting the first without the second overstates what this model knows."
)

# ------------------------------------------------------------------ contributors
st.markdown("---")
st.subheader("What is the uncertainty actually about?")

cdf = pd.DataFrame(r["top_contributors"])
cdf["abs"] = cdf["rank_correlation"].abs()
cdf = cdf.sort_values("abs")

fig = go.Figure(go.Bar(
    y=cdf["parameter"], x=cdf["rank_correlation"], orientation="h",
    marker_color=[BLUE if v > 0 else GOOD for v in cdf["rank_correlation"]],
    text=[f"{v:+.2f}" for v in cdf["rank_correlation"]], textposition="outside"))
fig.add_vline(x=0, line_color=GREY, line_width=1)
st.plotly_chart(style(fig, 380, xtitle="Spearman rank correlation with the output"),
                width="stretch")

top2 = r["top_contributors"][:2]
st.success(
    f"The two biggest sources of uncertainty are **{top2[0]['parameter']}** "
    f"(ρ = {top2[0]['rank_correlation']:+.2f}) and **{top2[1]['parameter']}** "
    f"(ρ = {top2[1]['rank_correlation']:+.2f}). Both are about **how the laptop is used**, "
    f"not what it is made of. Our uncertainty about this footprint is mostly uncertainty "
    f"about the user — which is a useful thing to know, because it says where better data "
    f"would actually pay off."
)

# ------------------------------------------------------------------ comparison
st.markdown("---")
st.subheader("Could the answer flip? Probabilistic comparison")
note("Both designs are sampled with **common random numbers** — the same uncertainty is "
     "applied to each — so the comparison isolates the design difference instead of noise.")

opts = {f"{s['id']} — {s['name']}": s["id"] for s in SCENARIOS}
if design():
    opts = {"Your current design": "__design__", **opts}

c1, c2 = st.columns(2)
a_lab = c1.selectbox("Design A", list(opts), index=0)
b_lab = c2.selectbox("Design B (the one to beat)", list(opts),
                     index=list(opts).index("SC01 — Baseline laptop"))


def overrides_for(label: str):
    sid = opts[label]
    return dict(design()) if sid == "__design__" else dict(sc.get(sid)["overrides"])


cmp = mc_compare(json.dumps(overrides_for(a_lab), sort_keys=True, default=str),
                 json.dumps(overrides_for(b_lab), sort_keys=True, default=str),
                 min(n, 5000), "per_service_year", a_lab, b_lab)

p = cmp["p_a_better_than_b"]
m1, m2, m3 = st.columns(3)
m1.metric(f"A: {a_lab[:28]}", f"{cmp['mean_a']:.2f} kg/yr")
m2.metric(f"B: {b_lab[:28]}", f"{cmp['mean_b']:.2f} kg/yr")
m3.metric("P(A is better than B)", f"{p*100:.1f}%")

fig = go.Figure(go.Bar(x=[p * 100, (1 - p) * 100],
                       y=["A wins", "B wins"], orientation="h",
                       marker_color=[GOOD, BAD],
                       text=[f"{p*100:.1f}%", f"{(1-p)*100:.1f}%"],
                       textposition="inside"))
st.plotly_chart(style(fig, 200, xtitle="% of paired iterations"), width="stretch")

if p > 0.95 or p < 0.05:
    st.success(f"**Robust.** {cmp['conclusion']}")
else:
    st.warning(f"**Not robust.** {cmp['conclusion']} With this much uncertainty you should "
               f"not claim one design is better than the other.")
st.caption(f"Mean difference {cmp['mean_difference']:+.2f} kg/yr, "
           f"90% of iterations fall between {cmp['diff_p5']:+.2f} and "
           f"{cmp['diff_p95']:+.2f} kg/yr (negative = A is better).")
