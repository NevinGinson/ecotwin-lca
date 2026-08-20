"""
Page 2 — Design studio.

The interactive twin: every one of the 38 redesign levers from baseline_inputs.csv,
with the footprint recalculated on every change. The design you build here is carried
to every other page.
"""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from model.lca_engine import ValidationError, _num
from model.scenario_engine import SCENARIOS
from ui.common import (page, note, ref, run, baseline, design, set_design, reset_design,
                       sidebar_design_summary, stage_bar, style, warnings_box,
                       BLUE, DARK, LIGHT, GOOD, BAD, GREY, STAGE_ORDER, STAGE_LABEL)

page("Design studio")
sidebar_design_summary()

R = ref()
b = baseline()
defaults = R.default_inputs()

GROUPS = {
    "design": "Product design",
    "manufacturing": "Manufacturing",
    "transport": "Distribution",
    "use": "Use phase",
    "repair": "Repair & reuse",
    "eol": "End of life",
}
CATEGORICAL = {
    "chassis_material": ["aluminium", "abs_plastic"],
    "assembly_country": ["china", "eu_average", "germany", "france", "poland",
                         "renewable_contract"],
    "use_grid": list(R.grids.keys()),
}
STEP = {"sea_km": 500, "road_km": 100, "rail_km": 500, "repair_transport_km": 50}
DISCRETE = {"ssd_gb": [128, 256, 512, 1024, 2048], "ram_gb": [8, 16, 32, 64]}

st.markdown(
    "Move a lever and the whole model recalculates. Every lever has a source and a "
    "data-quality score behind it — hover the **?** to see it."
)

# --------------------------------------------------------------- starting point
c1, c2 = st.columns([3, 1])
with c1:
    start = st.selectbox(
        "Start from a scenario (optional)",
        ["— keep what I have —"] + [f"{s['id']} — {s['name']}" for s in SCENARIOS],
        help="Loads that scenario's overrides into the levers below, so you can modify it.",
    )
with c2:
    st.write("")
    st.write("")
    if st.button("Load scenario", width="stretch",
                 disabled=start.startswith("—")):
        sid = start.split(" — ")[0]
        sc = next(s for s in SCENARIOS if s["id"] == sid)
        set_design(dict(sc["overrides"]))
        st.rerun()

d = dict(design())
overrides = {}

# --------------------------------------------------------------------- the levers
levers, results = st.columns([3, 2], gap="large")

with levers:
    tabs = st.tabs(list(GROUPS.values()))
    for tab, gkey in zip(tabs, GROUPS.keys()):
        with tab:
            rows = [r for r in R.inputs.values() if r["group"] == gkey]
            for row in rows:
                iid = row["input_id"]
                unit = row["unit"]
                label = row["name"] + (f"  ({unit})" if unit not in ("-", "boolean") else "")
                tip = (f"{row['tooltip']}\n\nSource: {row['source_id']} · "
                       f"data quality {row['data_quality_score']}")
                cur = d.get(iid, defaults[iid])

                if iid in CATEGORICAL:
                    opts = CATEGORICAL[iid]
                    val = st.selectbox(label, opts,
                                       index=opts.index(cur) if cur in opts else 0,
                                       help=tip, key=f"w_{iid}")
                elif unit == "boolean":
                    val = int(st.checkbox(row["name"], value=bool(_num(cur)),
                                          help=tip, key=f"w_{iid}"))
                elif iid in DISCRETE:
                    opts = DISCRETE[iid]
                    val = st.select_slider(label, opts,
                                           value=int(cur) if int(cur) in opts else opts[2],
                                           help=tip, key=f"w_{iid}")
                elif unit in ("count", "years", "Wh", "inch", "km"):
                    val = st.slider(label, int(_num(row["min"])), int(_num(row["max"])),
                                    int(_num(cur)), step=STEP.get(iid, 1),
                                    help=tip, key=f"w_{iid}")
                else:  # kg, fraction, multiplier, kWh
                    lo, hi = _num(row["min"]), _num(row["max"])
                    step = 0.05 if unit == "fraction" else (0.01 if hi <= 2 else 0.5)
                    val = st.slider(label, lo, hi, float(_num(cur)), step=step,
                                    help=tip, key=f"w_{iid}")

                if val != defaults[iid]:
                    overrides[iid] = val

    st.markdown("")
    a, bb = st.columns(2)
    if a.button("Apply this design", type="primary", width="stretch"):
        set_design(overrides)
        st.rerun()
    if bb.button("Reset to baseline", width="stretch"):
        for k in list(st.session_state.keys()):
            if k.startswith("w_"):
                del st.session_state[k]
        reset_design()
        st.rerun()
    note("The levers apply live to the panel on the right. **Apply** carries the design "
         "to the other 12 pages.")

# --------------------------------------------------------------------- live result
with results:
    st.subheader("Live result")

    eol_sum = sum(_num(overrides.get(k, defaults[k]))
                  for k in ("recycling_rate", "incineration_rate", "landfill_rate"))
    if eol_sum > 1.0 + 1e-9:
        st.error(
            f"Recycling + incineration + landfill = {eol_sum:.2f}. These are shares of the "
            f"**collected** stream and cannot exceed 1.00. The validator rejects this design "
            f"— fix the End-of-life tab.")
        st.stop()

    try:
        r = run(overrides)
    except ValidationError as exc:
        st.error(f"Not a physically valid design: {exc}")
        st.stop()

    m1, m2 = st.columns(2)
    dl = r.per_service_year - b.per_service_year
    m1.metric("Per service year", f"{r.per_service_year:.2f} kg/yr",
              f"{dl / b.per_service_year * 100:+.1f}%", delta_color="inverse")
    m2.metric("Total footprint", f"{r.total:.1f} kg CO₂e",
              f"{(r.total - b.total) / b.total * 100:+.1f}%", delta_color="inverse")
    st.caption(f"Delivered service: **{r.delivered_service_years:.0f} years** · "
               f"manufacturing {r.manufacturing_share*100:.0f}% · use {r.use_share*100:.0f}%")

    st.plotly_chart(stage_bar({"Baseline": b, "Your design": r}, height=330),
                    width="stretch")

    # ---- what moved, stage by stage
    st.markdown("**What moved, and by how much**")
    deltas = [(s, r.stages.get(s, 0) - b.stages.get(s, 0)) for s in STAGE_ORDER]
    deltas = [(s, v) for s, v in deltas if abs(v) > 0.01]
    if not deltas:
        note("Nothing has changed yet — this is the baseline.")
    else:
        deltas.sort(key=lambda kv: kv[1])
        fig = go.Figure(go.Bar(
            x=[v for _, v in deltas],
            y=[STAGE_LABEL[s] for s, _ in deltas],
            orientation="h",
            marker_color=[GOOD if v < 0 else BAD for _, v in deltas],
            text=[f"{v:+.1f}" for _, v in deltas],
            textposition="outside",
        ))
        fig.add_vline(x=0, line_color=GREY, line_width=1)
        st.plotly_chart(style(fig, 260, xtitle="change vs baseline (kg CO₂e)"),
                        width="stretch")
        net = sum(v for _, v in deltas)
        st.markdown(
            f"Net change: **{net:+.1f} kg CO₂e** over the life, "
            f"**{dl:+.2f} kg CO₂e per delivered service year**."
        )

    warnings_box(r)
