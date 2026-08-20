"""
EcoTwin LCA - shared helpers for every page of the Streamlit app.

Keeps three things in one place so the pages stay short and readable:
  1. the engines (cached, built once per session)
  2. the CURRENT DESIGN (one dict of overrides, shared across all 13 pages)
  3. the chart style (plain academic: white background, muted blue, light grey grid)

Everything the app shows is computed by the engines in /model. No numbers are
hard-coded in the UI.
"""
from __future__ import annotations

import json
from typing import Any, Dict

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from model.lca_engine import LCAEngine, LCAResult, ValidationError
from model.scenario_engine import ScenarioEngine, SCENARIOS
from model.sensitivity_engine import SensitivityEngine
from model.uncertainty_engine import UncertaintyEngine
from model.optimisation_engine import OptimisationEngine
from model.repair_replace_engine import RepairReplaceEngine
from model.lifetime_engine import LifetimeEngine, CircularityEngine

# --------------------------------------------------------------------- palette
BLUE = "#4C6E91"        # primary
DARK = "#2F4A66"        # emphasis / baseline
LIGHT = "#A9BED2"       # secondary series
PALE = "#DCE5ED"        # fills
GOOD = "#5C8A72"        # better than baseline
BAD = "#B4656F"         # worse than baseline
GREY = "#8A8A8A"
GRID = "#E6E6E6"
INK = "#333333"

STAGE_ORDER = ["materials", "manufacturing", "assembly", "packaging", "transport",
               "use", "repair", "refurbishment", "end_of_life"]
STAGE_LABEL = {
    "materials": "Materials",
    "manufacturing": "Manufacturing",
    "assembly": "Assembly",
    "packaging": "Packaging",
    "transport": "Transport",
    "use": "Use",
    "repair": "Repair",
    "refurbishment": "Refurbishment",
    "end_of_life": "End of life",
}


# ------------------------------------------------------------------- page setup
def page(title: str, icon: str = "•") -> None:
    """Standard page config + title. Called first on every page."""
    st.set_page_config(page_title=f"EcoTwin — {title}", page_icon="🔧", layout="wide")
    st.markdown(
        f"""
        <style>
          .block-container {{ padding-top: 2.2rem; max-width: 1250px; }}
          h1, h2, h3 {{ color: {DARK}; font-weight: 600; }}
          [data-testid="stMetricValue"] {{ color: {DARK}; }}
          .caption {{ color: {GREY}; font-size: 0.85rem; }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title(title)


def note(text: str) -> None:
    st.markdown(f"<p class='caption'>{text}</p>", unsafe_allow_html=True)


# ----------------------------------------------------------------- cached engines
@st.cache_resource(show_spinner=False)
def engines() -> Dict[str, Any]:
    e = LCAEngine()
    return {
        "lca": e,
        "scenario": ScenarioEngine(e),
        "sensitivity": SensitivityEngine(e),
        "uncertainty": UncertaintyEngine(e),
        "optimisation": OptimisationEngine(e),
        "repair": RepairReplaceEngine(e),
        "lifetime": LifetimeEngine(e),
        "circularity": CircularityEngine(e),
    }


def ref():
    return engines()["lca"].ref


# --------------------------------------------------------------- the design state
# ONE dict of overrides, shared by every page. Empty = the baseline.
def design() -> Dict[str, Any]:
    if "design" not in st.session_state:
        st.session_state["design"] = {}
    return st.session_state["design"]


def set_design(d: Dict[str, Any]) -> None:
    st.session_state["design"] = dict(d)


def reset_design() -> None:
    st.session_state["design"] = {}


def _key(d: Dict[str, Any]) -> str:
    """Hashable key for caching (dicts are not hashable)."""
    return json.dumps(d, sort_keys=True, default=str)


@st.cache_data(show_spinner=False)
def _run(key: str) -> LCAResult:
    return engines()["lca"].run(json.loads(key))


def run(params: Dict[str, Any] | None = None) -> LCAResult:
    """Run the LCA engine on a set of overrides. Cached."""
    return _run(_key(params or {}))


def baseline() -> LCAResult:
    return run({})


def current() -> LCAResult:
    """Run the design the user is currently holding (falls back to baseline)."""
    try:
        return run(design())
    except ValidationError as exc:
        st.error(f"This design is not physically valid: {exc}")
        st.stop()


# ---------------------------------------------------------------------- sidebar
def sidebar_design_summary() -> None:
    """Shown on every page: what design am I looking at, and how does it compare?"""
    d = design()
    b = baseline()
    with st.sidebar:
        st.markdown("### Current design")
        if not d:
            st.caption("Baseline (no changes). Edit it on the **Design studio** page.")
            st.metric("Impact per service year", f"{b.per_service_year:.2f} kg CO₂e/yr")
        else:
            try:
                r = run(d)
            except ValidationError as exc:
                st.error(str(exc))
                return
            delta = r.per_service_year - b.per_service_year
            pct = delta / b.per_service_year * 100
            st.metric("Impact per service year",
                      f"{r.per_service_year:.2f} kg CO₂e/yr",
                      f"{pct:+.1f}% vs baseline",
                      delta_color="inverse")
            st.caption(f"{len(d)} lever(s) changed · total {r.total:.1f} kg CO₂e "
                       f"over {r.delivered_service_years:.0f} yr")
            with st.expander("Changed levers"):
                for k, v in sorted(d.items()):
                    st.write(f"`{k}` = **{v}**")
            if st.button("Reset to baseline", width="stretch"):
                reset_design()
                st.rerun()
        st.markdown("---")
        st.caption("Streamlined comparative LCA on public data. "
                   "Not a certified ISO 14040/44 study.")


def warnings_box(r: LCAResult) -> None:
    if r.warnings:
        with st.expander(f"⚠︎ {len(r.warnings)} model warning(s) for this configuration",
                         expanded=False):
            for w in r.warnings:
                st.warning(w)


# ----------------------------------------------------------------------- charts
def style(fig: go.Figure, height: int = 420, ytitle: str = "", xtitle: str = "") -> go.Figure:
    """Plain academic style: white, muted, light grey gridlines. No chart junk."""
    fig.update_layout(
        template="simple_white",
        height=height,
        margin=dict(l=10, r=10, t=40, b=10),
        font=dict(family="Helvetica, Arial, sans-serif", size=13, color=INK),
        plot_bgcolor="white",
        paper_bgcolor="white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hoverlabel=dict(bgcolor="white", font_size=12),
    )
    fig.update_xaxes(showgrid=False, gridcolor=GRID, linecolor=GRID,
                     ticks="outside", tickcolor=GRID, title_text=xtitle)
    fig.update_yaxes(showgrid=True, gridcolor=GRID, linecolor=GRID,
                     ticks="outside", tickcolor=GRID, title_text=ytitle, zeroline=False)
    return fig


def stage_bar(results: Dict[str, LCAResult], height: int = 420) -> go.Figure:
    """Stacked stage breakdown for one or more results. {label: LCAResult}"""
    colours = [DARK, BLUE, LIGHT, PALE, "#7E9AB4", "#6382A3", "#93AAC4", "#C3D0DC", GREY]
    fig = go.Figure()
    labels = list(results.keys())
    for i, s in enumerate(STAGE_ORDER):
        vals = [results[l].stages.get(s, 0.0) for l in labels]
        if all(abs(v) < 1e-6 for v in vals):
            continue
        fig.add_bar(name=STAGE_LABEL[s], x=labels, y=vals,
                    marker_color=colours[i % len(colours)])
    fig.update_layout(barmode="relative")
    return style(fig, height, ytitle="kg CO₂e")


def df_stages(r: LCAResult) -> pd.DataFrame:
    rows = [{"Stage": STAGE_LABEL[s], "kg CO₂e": round(r.stages.get(s, 0.0), 2),
             "% of total": round(r.stages.get(s, 0.0) / r.total * 100, 1)}
            for s in STAGE_ORDER if abs(r.stages.get(s, 0.0)) > 1e-6]
    return pd.DataFrame(rows)


def component_name(cid: str) -> str:
    try:
        return ref().component(cid)["component_name"]
    except KeyError:
        return cid


def download_design_button() -> None:
    st.download_button(
        "Download this design (JSON)",
        data=json.dumps(design(), indent=2),
        file_name="ecotwin_design.json",
        mime="application/json",
        width="stretch",
    )


SCENARIO_OPTIONS = {f"{s['id']} — {s['name']}": s["id"] for s in SCENARIOS}
