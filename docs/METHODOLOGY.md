# EcoTwin LCA — Methodology

**Honest description of this model:**
> A streamlined comparative LCA and eco-design decision-support model based on publicly available data.

It is **not** a certified ISO 14040/14044 study. It follows the ISO 14040/44 *framework*
(goal & scope, inventory, impact assessment, interpretation) but has not undergone the
critical review required to claim compliance. See `LIMITATIONS.md`.

## Goal
Answer: *how should a 14-inch modular laptop be designed, manufactured, used, repaired and
recovered to minimise life-cycle climate impact while delivering the required computing service?*

## Functional unit
**Provision of one functional laptop for N years of service** (default N = 5, user-variable 2–10).

Results are additionally reported per:
- laptop (absolute)
- year of service
- operating hour (assumes 8 h/day, 365 d/yr)

When refurbishment is enabled, *delivered service years* = first life + second-user life.
Every chart states the functional unit.

## System boundary
Cradle-to-grave. Modelled stages:

| Stage | Contents |
|---|---|
| materials | Raw-material extraction + processing for material-driven parts, incl. fabrication uplift |
| manufacturing | Component manufacturing (electronics, display, battery, PSU) |
| assembly | Final assembly + test energy |
| packaging | Cardboard + film production |
| transport | Sea / air / road / rail distribution to the user |
| use | Electricity over the service life |
| repair | New component production for replacements + repair logistics + repair energy |
| refurbishment | Inspection, cleaning, testing, logistics for a second life |
| end_of_life | Collection, dismantling, recycling burden, incineration, landfill, **minus** recycling credit |

## Impact category
**Climate change, GWP100 (kg CO₂e).** Version 1 is deliberately climate-focused: the public
sources available for laptop components report GWP consistently, but do **not** report water,
acidification or resource indicators on a comparable basis. Mixing incompatible indicators from
different methods to make the tool look bigger would be dishonest. Additional categories will be
added only when consistent public data exist.

## The core modelling decision: anchored-parametric hybrid

Electronics manufacturing **cannot** be modelled as `mass × material factor`. A mainboard weighs
75 g but carries ~27% of a laptop's manufacturing impact, because semiconductor fabrication is
enormously energy-intensive per gram. A naive mass-based model underestimates it by an order of
magnitude.

EcoTwin therefore uses a **hybrid**:

1. **Anchored components** (mainboard, display, RAM, SSD, battery, PSU, small electronics)
   take their baseline impact from the **published component-level manufacturing breakdown of a
   real 14-inch laptop PCF** — Dell Pro 14 Plus PB14250 (Sept 2025), 104 kg CO₂e EU baseline.
   Design levers then scale these anchors physically:
   - display scales with **area** (size²)
   - RAM/SSD scale with capacity to the power **0.7** (sub-linear; density improvements) — *Assumption A-05*
   - battery scales **linearly** with capacity (Wh)
   - mainboard scales by an explicit user multiplier
   - all scale with the manufacturing grid via the renewable share

2. **Material-driven components** (chassis, plastic housing, keyboard, touchpad, heat pipes,
   wiring, steel) are computed **bottom-up**: `mass × blended material factor`, where the blend
   is set by the recycled-content lever. This is what makes eco-design levers *mean* something.

### Fabrication uplift (Assumption A-09)
A cradle-to-gate **material** factor (e.g. IAI aluminium, 15.1 kg CO₂e/kg) covers producing the
metal — not machining, forming, anodising, finishing and the scrap generated doing so. For a
machined aluminium unibody this is substantial.

So for each material-driven component we calibrate, once, at baseline:

```
uplift = anchored_component_impact / raw_material_impact_at_baseline
```

This makes the baseline reconcile **exactly** with the published PCF anchor, while letting
redesign levers flow through the material factor correctly. The uplift is held constant during
redesign (i.e. the fabrication route is assumed unchanged).

**This is a calibration, not an independent measurement**, and is flagged as such in the app's
Data Quality page. It is the single biggest methodological simplification in the model.

## Double-counting controls
| Risk | Control |
|---|---|
| Material production **and** component manufacturing both charged | A component is either *anchored* or *material-driven* — never both. Anchored materials have factor 0.0 in `material_factors.csv`. |
| Assembly energy inside component impacts | Assembly is a separate stage with its own energy input. |
| Repaired component charged twice | A replacement charges **new component production once**, in the `repair` stage. |
| Recycling burden and credit double-counted | Both are netted in `end_of_life` only. |
| First life and second life double-counted | Second-life years are added to **delivered service**, not to impact; refurbishment adds only its own processing impact. |
| Avoided-replacement credit baked into the baseline | The baseline footprint **never** claims an avoided-replacement credit. It is applied only, and explicitly, in the repair-vs-replace engine. |

## Core equations (all visible in `model/lca_engine.py`)
```
material impact      = mass × blended_material_factor × fabrication_uplift
blended_factor       = primary × (1 − r) + recycled × r          # r = recycled content
component impact     = anchored_impact × design_scaling × mfg_energy_scale
assembly impact      = assembly_energy_kWh × assembly_grid_factor
transport impact     = mass_t × Σ(distance_km × mode_factor)
use impact           = annual_kWh × service_years × grid_factor
repair impact        = (Σ new_component_production + logistics + energy) / repair_success_rate
end-of-life impact   = Σ (recycling burden + incineration + landfill) − recycling credit
impact per year      = total ÷ delivered_service_years
```

## End-of-life method
**Substitution (avoided burden)** by default, matching the anchor study's alternative scenario.
The user can switch the credit off to obtain a conservative **cut-off** result. Because method
choice materially changes the answer, `recycling_credit_scale` is carried as an explicit
uncertainty parameter.

## Data quality
Every parameter is scored on a 6-criterion pedigree matrix (reliability, geographical,
technological, temporal, method consistency, completeness), 1 = best … 5 = worst, and given an
overall score and band (High ≤ 1.75, Medium ≤ 2.75, Low > 2.75). Warnings (old source,
assumption, derived value, low geographic relevance) are surfaced in the app.
