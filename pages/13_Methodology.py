"""
Page 13 — Methodology & limitations.

The page that decides whether anyone should trust the other twelve. It states the
functional unit, the system boundary, the equations, the assumptions, the validation
against the anchor, and the things this model cannot do.
"""
from __future__ import annotations

import os

import streamlit as st

from ui.common import (page, note, engines, baseline, sidebar_design_summary,
                       BLUE, DARK, GREY)

page("Methodology & limitations")
sidebar_design_summary()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")


@st.cache_data
def doc(name: str) -> str:
    path = os.path.join(DOCS, name)
    if not os.path.exists(path):
        return f"*(missing: docs/{name})*"
    with open(path, encoding="utf-8") as f:
        return f.read()


b = baseline()

st.error(
    "**What this is not.** EcoTwin is a streamlined comparative LCA and eco-design "
    "decision-support model built on publicly available data. It is **not** a certified "
    "ISO 14040/14044 study, it has not been critically reviewed, and it reports **climate "
    "change (GWP100) only**. Use it to compare design options on a consistent basis. Do not "
    "use it to make a public product claim."
)

# ------------------------------------------------------------------ the basics
c1, c2, c3 = st.columns(3)
c1.markdown("""
**Functional unit**

The provision of **one functional laptop for N years of service** (default 5, adjustable
2–10).

Not "one laptop". A laptop kept three years and a laptop kept ten years do not deliver the
same function, so their totals are not comparable — only their impact per delivered service
year is.
""")
c2.markdown("""
**System boundary**

Cradle-to-grave:
materials → manufacturing → assembly → packaging → distribution → use →
repair / refurbishment / second life → end of life.

Excluded: retail, the user's own peripherals, data-centre load from the software the laptop
runs, and any non-climate impact category.
""")
c3.markdown(f"""
**Baseline result**

**{b.total:.1f} kg CO₂e** over 5 years
**{b.per_service_year:.2f} kg CO₂e** per service year

Manufacturing {b.manufacturing_share*100:.0f}% · use {b.use_share*100:.0f}%

Anchored to a published 14-inch laptop PCF (104 kg CO₂e, Dell Pro 14 Plus, 2025).
""")

st.markdown("---")

# ------------------------------------------------------------------ the one big idea
st.subheader("The one modelling decision that matters")

st.markdown("""
Most quick LCAs compute impact as **mass × material factor**. For a laptop this is badly
wrong, and the model would have been quietly useless if it had done that.

The mainboard weighs **75 g** — about 5% of the device — and carries roughly **27% of the
manufacturing impact**. Semiconductor fabrication is enormously energy-intensive per gram.
Mass is simply not a proxy for impact in electronics.

So EcoTwin uses an **anchored-parametric hybrid**:

- **Electronics components** carry an *anchored* impact taken from the published
  component-level split of a real 14-inch laptop PCF, scaled by the user's design levers
  (display area, SSD and RAM capacity, battery capacity, mainboard scale).
- **Material-driven components** (chassis, plastics, metals, packaging) are computed as
  mass × blended material factor, so redesign levers like recycled content and chassis mass
  flow through properly.
- Material production and component manufacturing are **never both charged** for the same
  part. Components with a zero material factor are anchored-only.

The cost of this approach is **assumption A-09, the fabrication uplift** — the model's
biggest simplification, and it is written down as such below.
""")

with st.expander("Double-counting controls (the rules the engine enforces)"):
    st.markdown("""
- Material production and component manufacturing are never both charged for the same part.
- Assembly energy is charged separately from component manufacturing.
- A replaced component charges **new component production once**, in the repair stage.
- Recycling burdens and credits are netted in **one place** (end of life).
- Second-life service years are added to *delivered service*, not to impact.
- The **avoided-replacement credit is never in the baseline footprint** — it appears only in
  the repair-vs-replace engine, where it is explicit and adjustable.
""")

st.markdown("---")

# ------------------------------------------------------------------ the documents
t1, t2, t3, t4, t5, t6 = st.tabs(["Methodology", "Assumptions register", "Model validation",
                                  "Limitations", "Data sources", "Data-quality method"])
with t1:
    st.markdown(doc("METHODOLOGY.md"))
with t2:
    st.markdown(doc("ASSUMPTIONS.md"))
    st.info("Every assumption has a range, a justification and a data-quality score. None of "
            "them is presented as measured data, and the ones that matter are carried through "
            "the Monte Carlo on the Uncertainty page.")
with t3:
    st.markdown(doc("MODEL_VALIDATION.md"))
with t4:
    st.markdown(doc("LIMITATIONS.md"))
with t5:
    st.markdown(doc("DATA_SOURCES.md"))
with t6:
    st.markdown(doc("DATA_QUALITY_METHOD.md"))

st.markdown("---")

# ------------------------------------------------------------------ validation summary
st.subheader("Has anyone actually checked this?")
v1, v2, v3 = st.columns(3)
v1.metric("Automated tests", "111 passing",
          "90 model + 19 app + 2 validation", delta_color="off")
v2.metric("Validation checks", "32 passed, 3 warnings, 0 failed",
          "physics, anchor, traceability, uncertainty", delta_color="off")
v3.metric("Anchor reconciliation", "-6.3%",
          "97.5 kg vs the published 104 kg", delta_color="off")
st.markdown("""
The validation harness (`scripts/validate_model.py`) is separate from the unit tests, because it
asks a different question. The tests ask *does the code do what the code intends?* The harness asks
*is the model defensible?* — it checks every lever against physical direction, reconciles the
baseline against the published anchor, verifies that every parameter cites a source that exists,
and confirms the deterministic answer sits inside the Monte Carlo confidence interval.

**It found a real gap on its first run:** five of the 38 levers shipped with no tooltip, so a user
would have seen a slider with no explanation and no source. Fixed at source. The harness is wired
into the test suite so the model cannot quietly stop being defensible.
""")

st.markdown("---")

# ------------------------------------------------------------------ limitations
st.subheader("What this model cannot do")

st.markdown("""
1. **The fabrication uplift (A-09) is a calibration, not a measurement.** It is the factor
   that makes cradle-to-gate material factors reconcile with the anchor's component impacts,
   and it stands in for machining, forming, anodising and scrap. It is held constant when you
   change materials — so a radical change of fabrication route is outside what this model can
   see.
2. **Plastic, steel and copper factors are order-of-magnitude values.** Good enough for a 0.7%
   mass share; not good enough to defend a plastic-chassis decision. The model raises a warning
   when you make that change.
3. **Climate only.** Water, acidification, eutrophication, resource depletion and toxicity are
   all absent. Public laptop-component data do not support them on a comparable basis, and
   inflating the tool with incompatible indicators would be dishonest. A plastic chassis looks
   better on carbon *partly because the model cannot see what else it costs.*
4. **Assembly energy (A-04) is not disclosed by any vendor.** It is an assumption with a wide
   range.
5. **The recycling credit source is from 2010** and describes a heavier laptop. Flagged for low
   temporal relevance.
6. **Service-life extension from a repair (A-01) is an assumption**, not measured data. No
   public LCA quantifies it directly. It is the assumption the repair-vs-replace conclusion
   leans on hardest — which is why that page lets you move it.
7. **The user is a bigger source of uncertainty than the bill of materials.** The Monte Carlo
   is clear about this: annual electricity and service life dominate the output variance. Better
   component data would not narrow the answer much; knowing how the laptop is actually used
   would.
""")

st.markdown("---")

# ------------------------------------------------------------------ engineering
st.subheader("How it is built")

c1, c2 = st.columns(2)
c1.markdown("""
**Engines** (`/model`, ~2,000 lines)
- `lca_engine.py` — cradle-to-grave, every equation visible
- `scenario_engine.py` — 20 scenarios, computed not stored
- `lifetime_engine.py` / `circularity_engine.py`
- `repair_replace_engine.py` — with the honest counter-argument
- `sensitivity_engine.py` — OAT + tornado on two metrics
- `uncertainty_engine.py` — Monte Carlo, common random numbers
- `optimisation_engine.py` — exhaustive search + Pareto

**Tests:** 90 passing (`pytest`).
""")
c2.markdown("""
**Bugs found and fixed — kept in the record on purpose**
- **SSD reference mismatch.** The anchor's 12% SSD share is for a **256 GB** unit; the code
  was scaling from 512 GB. Every SSD result was wrong until this was caught.
- **Fabrication gap.** Raw material factors gave 5.2 kg CO₂e for the mechanicals against the
  anchor's 10.9 kg — machining energy is not in a material factor. Led to A-09.
- **Invalid end-of-life mix** in the recycling sweep (shares summed above 100%). The validator
  rejected it correctly; the *caller* was wrong.
- **O(n²) Pareto** — 2.1 billion comparisons on 46,656 designs. Replaced with an O(n log n)
  sort-and-sweep.
- **Inconsistent optimiser API** — an infeasible constraint returned a different dict shape,
  which would have crashed this app.
""")

note("A model that never reports a bug has not been tested hard enough. These are in the "
     "project ledger, with the fix.")
