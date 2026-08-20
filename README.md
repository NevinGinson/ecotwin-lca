# EcoTwin LCA
https://ecotwin-lca-iar9bmxp93yfhnhwbqczec.streamlit.app/

**An interactive life-cycle twin of a modular 14-inch laptop.**
Redesign it, decide whether to repair or replace it, and see what the numbers actually support.

![EcoTwin LCA](assets/github_banner.png)

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## The question

> *How should a laptop be designed, made, used, repaired and recovered to minimise its
> life-cycle impact — while still doing the job it exists to do?*

Most carbon calculators answer a smaller question: *how much?* EcoTwin is built to answer
*what should I do about it?* — which means scenarios, a repair-or-replace decision engine,
uncertainty, and an optimiser that searches the design space instead of guessing.

## What it does

| | |
|---|---|
| 🔧 **Digital twin** | 38 redesign levers — chassis, recycled content, grid, freight, SSD, repairs, recycling route. Change one and the whole model recalculates. |
| 🔍 **Hotspots** | Stage and component breakdown. The mainboard weighs 75 g and carries the largest single impact. |
| 📊 **20 scenarios** | Computed, not stored. A **12× spread** between the best and worst realistic design. |
| ♻️ **Repair or replace** | A decision engine with the honest counter-argument built in. |
| ⏳ **Lifetime & circularity** | What does keeping it longer actually buy? |
| 🎲 **Monte Carlo** | 5,000 iterations. Could the answer flip? |
| 🎯 **Eco-design optimiser** | **46,656 designs** enumerated exhaustively, with constraints. |
| 📉 **Sensitivity** | Tornado on two metrics — and they rank differently. |
| 📚 **Data quality** | 35 sources, each with a pedigree score. The weak numbers are named. |

![The app](assets/app_home.png)

---

## Five findings the model produced

**1. A laptop's carbon is made, not used.**
65% of the footprint is spent before it is switched on. That inverts
the usual advice: efficiency is not the lever, **lifespan** is.

**2. Extending the life beats every material substitution.**
5 → 10 years cuts impact per delivered year by **32%**
(25.9 → 17.6 kg CO₂e/yr). Nothing else comes close.

**3. Repair wins — even for the mainboard.**
The largest component in the machine, and repairing it still beats replacement by
**47%**. The repaired laptop would need to run **36 more years**
before a 15%-more-efficient replacement caught up.

**4. Replacing a working laptop "for efficiency" never pays back.**
Break-even is **67 years**. A laptop does not live that long.

**5. Recycling is a small lever.**
Going from near-zero to near-full material recovery moves the total by ~3 kg CO₂e out of
126. *Keep it longer* beats *recycle it better* — unfashionable, but that is what the
numbers say.

---

## The one modelling decision that matters

Most quick LCAs compute impact as **mass × material factor**. For a laptop that is badly wrong.

![Mass is a bad proxy](assets/laptop_exploded_view.png)

The **mainboard weighs 75 g** — 5% of the device — and carries roughly **27% of the manufacturing
impact**, because semiconductor fabrication is enormously energy-intensive per gram.

So EcoTwin uses an **anchored-parametric hybrid**: electronics take their impact from the published
**component-level breakdown of a real 14-inch laptop PCF** (Dell Pro 14 Plus, Sept 2025 — 104 kg
CO₂e), scaled by the design levers; material-driven parts (chassis, plastics, packaging) are
computed bottom-up from material factors, so recycled content and mass levers still mean something.

Finding a vendor PCF that publishes the split **by component** — not just a headline number — is
what made a redesign tool possible at all.

## Functional unit and system boundary

![System boundary](assets/system_boundary.png)

**The provision of one functional laptop for N years of service** (default 5, adjustable 2–10).

Not "one laptop" — a laptop kept three years and one kept ten do not deliver the same service, so
their totals are not comparable. Only **impact per delivered service year** compares like with like.
Every chart in the app states which it is showing.

---

## Repair or replace

![Repair or replace](assets/app_repair_replace.png)

Both paths are compared **over the same service horizon** (ISO 14044 functional equivalence), and
the replacement path is given **every advantage the evidence allows**: the new laptop is more
efficient, and repairing does not perfectly prevent a new one being built (avoided-replacement
factor, default 0.80).

Repair still wins in all five failure modes. A test asserts the model *will* recommend REPLACE when
the numbers genuinely justify it — otherwise the conclusion would be an artefact, not a finding.

## Uncertainty

**135.6 ± 14.2 kg CO₂e, 90% CI [114.2 – 161.8]** across
5,000 iterations, triangular distributions, fixed seed.

The two dominant uncertainty contributors are **annual electricity** and **service life** — i.e.
our uncertainty about a laptop's footprint is mostly uncertainty about **how it gets used**, not
about its bill of materials. That has a practical implication: the effort usually spent chasing a
more precise emission factor would be better spent measuring the use phase.

The headline eco-design conclusion survives: it beats the baseline in **100% of 5,000 paired
iterations** (common random numbers).

## The optimiser

![Optimiser](assets/app_optimiser.png)

**46,656 valid designs enumerated exhaustively** — not a black-box solver. Best achievable is
**4.64 kg CO₂e/service-year** against a 25.11 baseline
(**−82%**), and it works under constraints (mass, recycled content,
repairability, max service life), reporting *infeasible* honestly when nothing satisfies them.

The top-5 recommendations are **measured** — each lever moved alone, everything else held at
baseline — not written in advance.

---

## The honest part

**Four of the six Pareto frontiers I set out to plot turned out not to exist.** A lighter chassis,
more recycled content and better repairability all simply *reduce* carbon — there is nothing to
trade off. Manufacturing and use-phase levers turned out to be independent (you can pull both).

I could have drawn a scatter and called a line through it a frontier. It would have looked more
impressive and been false. Reported honestly it is a **stronger** finding:

> The eco-design moves that cost nothing should simply be taken. The only genuine sacrifices in
> this product are **service life** and **specification**.

## Validation

`python scripts/validate_model.py` → **32 passed, 3 warnings, 0 failed**

Separate from the test suite on purpose. The tests ask *does the code do what the code intends?*
The harness asks *is the model defensible?* — physical direction of all 10 levers, anchor
reconciliation, traceability, uncertainty coverage, reproducibility.

**Reconfigured to the anchor's own spec** (4-year life, 16.1 kWh/a, 256 GB SSD), EcoTwin reproduces
the published figure: **97.5 kg against 104 kg, −6.3%**.

The harness **failed on its first run** and it was right: five of the 38 levers shipped with no
tooltip, so a user would have seen a slider with no explanation and no source. The 109 passing tests
did not catch it, because the code was doing exactly what it was told.

```
pytest -q          # 111 tests: 90 model + 19 app + 2 validation
```

The 19 app tests do not merely import the pages — each of the 13 pages is **executed** through
Streamlit's `AppTest` harness and the test fails if it raises.

---

## Limitations — read these

This is **a streamlined comparative LCA and eco-design decision-support model based on publicly
available data.** It follows the ISO 14040/44 *framework*. It does **not** claim ISO
*compliance*: it has had no critical review, and parts of the inventory are assumptions.

- **The fabrication uplift (A-09) is a calibration, not a measurement.** It makes the baseline
  reconcile with the anchor — which means the baseline cannot *independently* validate the anchor.
  The biggest simplification in the project.
- **Climate only.** No water, toxicity, resource depletion. Be clear what that costs: *a plastic
  chassis looks better here partly because the model cannot see what else it costs.*
- **Plastic, steel and copper factors are order-of-magnitude values.** Flagged LOW quality, and the
  app raises a warning when a redesign leans on them.
- **Service-life extension from a repair (A-01) is an assumption.** It is the assumption the
  repair-vs-replace conclusion leans on hardest — which is why the app exposes it as a slider
  rather than hiding it in a constant.

Full detail: [`docs/LIMITATIONS.md`](docs/LIMITATIONS.md).

## Repository

```
model/       9 engines (~2,000 lines): LCA, scenarios, repair/replace, lifetime,
             circularity, sensitivity, uncertainty, optimisation
pages/       the 12 Streamlit pages (+ app.py)
data/        source register, BOM, factor tables, uncertainty ranges, DQ scores
scripts/     build_baseline · validate_model · create_assets · run_page_check
tests/       111 tests
docs/        methodology · assumptions · validation · limitations · data sources ·
             data-quality method · how to run
```

## Data sources

Anchored to **Dell Pro 14 Plus PB14250 PCF (2025)**, with **DEFRA 2025** freight factors, **IEA
2024** grid factors and **International Aluminium Institute** metal factors. 35 sources, each with a
URL, a page reference and a pedigree score. Nothing from an unsourced blog; nothing from a
proprietary database.

Full register: [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md) — and browsable inside the app.

---

*Built as a portfolio project for sustainability / LCA / ESG roles. Not for product claims.*
