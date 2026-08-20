"""
Page 12 — Data & sources.

Everything the model runs on, with a source and a pedigree score against it. The point of
this page is that nothing in EcoTwin is unattributed: if a number is weak, it says so.
"""
from __future__ import annotations

import csv
import os

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ui.common import (page, note, ref, sidebar_design_summary, style,
                       BLUE, DARK, LIGHT, PALE, GOOD, BAD, GREY)

page("Data & sources")
sidebar_design_summary()

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


@st.cache_data
def load(name: str) -> pd.DataFrame:
    return pd.read_csv(os.path.join(DATA, name))


sources = load("source_register.csv")
dq = load("data_quality_scores.csv")
bom = load("bill_of_materials.csv")

st.markdown(
    "**35 sources**, each scored on the six pedigree criteria used in ecoinvent-style data "
    "quality assessment: reliability, geographical correlation, technological correlation, "
    "temporal correlation, method consistency and completeness. **1 is best, 5 is worst.**"
)

# ------------------------------------------------------------------ the anchor
anchor = sources[sources["source_id"] == "S01"].iloc[0]
st.subheader("The anchor")
c1, c2 = st.columns([3, 2])
with c1:
    st.markdown(f"""
**{anchor['source_title']}** — {anchor['author_or_organisation']}, {anchor['publication_year']}

{anchor['value']} {anchor['unit']} · {anchor['geography']} · {anchor['technology']}

The whole model is calibrated to this document: a **real 14-inch laptop** with a
**published component-level manufacturing breakdown**. Finding a PCF that discloses the split
by component — not just a headline number — is what made the anchored-parametric approach
possible. [Read the source]({anchor['url']})
""")
with c2:
    st.dataframe(pd.DataFrame([
        {"Pedigree criterion": "Reliability", "Score": anchor["reliability_score"]},
        {"Pedigree criterion": "Geographical", "Score": anchor["geographical_score"]},
        {"Pedigree criterion": "Technological", "Score": anchor["technological_score"]},
        {"Pedigree criterion": "Temporal", "Score": anchor["temporal_score"]},
        {"Pedigree criterion": "Method consistency", "Score": anchor["method_consistency_score"]},
        {"Pedigree criterion": "Completeness", "Score": anchor["completeness_score"]},
        {"Pedigree criterion": "**Overall**", "Score": anchor["overall_data_quality_score"]},
    ]), hide_index=True, width="stretch")

# ------------------------------------------------------------------ quality profile
st.markdown("---")
st.subheader("How good is the data, honestly?")

bands = dq["band"].value_counts().reindex(["High", "Medium", "Low"]).fillna(0)
c1, c2 = st.columns([2, 3])
with c1:
    fig = go.Figure(go.Bar(
        x=bands.index, y=bands.values,
        marker_color=[GOOD, BLUE, BAD],
        text=[f"{int(v)}" for v in bands.values], textposition="outside"))
    st.plotly_chart(style(fig, 320, ytitle="number of parameters"), width="stretch")
with c2:
    fig = go.Figure(go.Histogram(x=dq["overall_score"], nbinsx=20, marker_color=LIGHT,
                                 marker_line=dict(color="white", width=0.5)))
    fig.add_vline(x=dq["overall_score"].mean(), line_color=DARK,
                  annotation_text=f"mean {dq['overall_score'].mean():.2f}")
    st.plotly_chart(style(fig, 320, xtitle="overall pedigree score (1 = best, 5 = worst)",
                          ytitle="parameters"), width="stretch")

weak = dq[dq["band"] == "Low"]
if len(weak):
    with st.expander(f"The {len(weak)} weakest parameters — and what is wrong with them",
                     expanded=True):
        st.dataframe(weak[["parameter", "overall_score", "band", "warnings"]].rename(
            columns={"parameter": "Parameter", "overall_score": "Score",
                     "band": "Band", "warnings": "Why it is weak"}),
            hide_index=True, width="stretch")
        st.caption("These are the numbers a reviewer should attack first. Listing them is the "
                   "point — a model that claims uniformly good data is not being honest.")

# ------------------------------------------------------------------ registers
st.markdown("---")
st.subheader("The reference tables")

t1, t2, t3, t4, t5, t6 = st.tabs(["Bill of materials", "Materials", "Electricity grids",
                                  "Transport", "Recycling routes", "Source register"])

with t1:
    st.dataframe(bom[["component_id", "component_name", "mass_kg", "material",
                      "manufacturing_impact", "source_id", "replaceable", "repairable",
                      "recycling_route", "data_quality_score", "notes"]],
                 hide_index=True, width="stretch", height=520)
    st.metric("Total device mass", f"{bom[~bom['component_id'].isin(['C19','C20'])]['mass_kg'].sum():.3f} kg",
              "mass-balanced and tested", delta_color="off")
    note("The bill of materials is tested to sum to exactly 1.400 kg excluding packaging "
         "(tests/test_mass_balance.py). Look at C04: 75 g of mainboard carries more carbon "
         "than 330 g of aluminium chassis.")

with t2:
    st.dataframe(load("material_factors.csv"), hide_index=True, width="stretch")
    st.warning("Plastic, steel and copper factors are order-of-magnitude values, not "
               "PlasticsEurope or worldsteel citations. They are flagged Low quality and only "
               "carry a small mass share — but a plastic-chassis redesign leans on them, and "
               "the model raises a warning when you do that.")

with t3:
    st.dataframe(load("electricity_factors.csv"), hide_index=True, width="stretch")
    note("The spread from a renewable contract (0.03) to Poland (0.70) is a factor of 23. "
         "This is why the use-phase grid dominates the tornado on total carbon.")

with t4:
    st.dataframe(load("transport_factors.csv"), hide_index=True, width="stretch")
    note("DEFRA 2025 conversion factors. Air freight is roughly 37× sea per tonne-km — which "
         "is why a single logistics decision can outweigh a material substitution.")

with t5:
    st.dataframe(load("recycling_factors.csv"), hide_index=True, width="stretch")
    st.warning("The recycling credit source (S20) dates from 2010 and describes a heavier "
               "laptop. Flagged for low temporal relevance — treat end-of-life credits as "
               "indicative, and note the model lets you switch them off entirely.")

with t6:
    show = sources[["source_id", "parameter", "value", "unit", "source_title",
                    "author_or_organisation", "publication_year", "geography",
                    "data_type", "overall_data_quality_score", "url"]]
    st.dataframe(show, hide_index=True, width="stretch", height=520,
                 column_config={"url": st.column_config.LinkColumn("Source link")})
    st.download_button("Download the source register (CSV)", sources.to_csv(index=False),
                       "ecotwin_source_register.csv", "text/csv")

st.markdown("---")
st.caption(
    "Every number in this app traces back to a row in one of these tables, and every row "
    "traces back to a published document. Where a number is an assumption rather than a "
    "measurement, it is in the assumptions register on the next page — never dressed up as data."
)
