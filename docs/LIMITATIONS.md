# Limitations

Written before anyone asks. A model that lists no limitations has not been examined hard enough.

## What this is

> A streamlined comparative LCA and eco-design decision-support model based on publicly
> available data.

That sentence is chosen carefully. EcoTwin follows the **ISO 14040/44 framework** — goal and
scope, inventory, impact assessment, interpretation — but it does **not** claim ISO 14040/44
**compliance**, because it has not undergone the critical review that compliance requires, and
because parts of the inventory are assumptions rather than measurements.

Use it to **compare options on a consistent basis**. Do not use it to make a public product
claim, and do not put its numbers on a datasheet.

---

## The five things most likely to be wrong

### 1. The fabrication uplift (A-09) is a calibration, not a measurement
A cradle-to-gate *material* factor (IAI aluminium: 15.1 kg CO₂e/kg) covers producing the metal.
It does **not** cover turning that metal into a laptop part — CNC machining, forming, anodising,
surface finish, and the scrap generated doing it. For a machined unibody that is substantial.

EcoTwin calibrates an uplift so the material-driven components reconcile with the anchor's
published component impacts. **The consequence: the baseline agrees with the anchor by
construction, so it cannot independently validate it.** And because the uplift is held constant
when you change material, a *radical* change of fabrication route is outside what this model can
see.

This is the single biggest simplification in the project.

### 2. Climate only — and that flatters some designs
Water, acidification, eutrophication, resource depletion, toxicity and e-waste toxicity are all
absent. Public laptop-component data do not report them on a comparable basis, and combining
incompatible indicators from different methods to make the tool look bigger would be dishonest.

But be clear about what that costs: **a plastic chassis looks better in this model partly because
the model cannot see what else it costs.** Microplastics, fossil feedstock and end-of-life
toxicity are simply invisible here. Any recommendation the optimiser makes that involves plastic
should be treated as *incomplete*, not as *supported*.

### 3. The plastic, steel and copper factors are order-of-magnitude values
They are not PlasticsEurope or worldsteel citations. They carry a small mass share, so they
barely move the baseline — but the **plastic-chassis scenario leans on them directly**. The model
raises a LOW data-quality warning whenever you make that change, and it should be believed.

### 4. Service-life extension from a repair (A-01) is an assumption
No public LCA quantifies how many years a battery replacement actually buys. EcoTwin assumes
~2 years (range 1–3). **This is the assumption the repair-vs-replace conclusion leans on hardest**,
which is why that page exposes it as a slider instead of hiding it in a constant. Move it to
0.5 years and watch what happens.

### 5. The user is a bigger unknown than the bill of materials
The Monte Carlo is unambiguous: **annual electricity (ρ ≈ +0.68)** and **service life (ρ ≈ +0.66)**
dominate the output variance. Better component data would barely narrow the answer. Knowing how
the laptop is *actually used* would.

That has a practical implication for anyone doing this professionally: the effort usually spent
chasing a more precise emission factor would be better spent measuring the use phase.

---

## Scope exclusions (deliberate)

| Excluded | Why |
|---|---|
| Retail, warehousing, the shop | Small, and not a design lever |
| Peripherals, docks, monitors | Different products with their own footprints |
| Data-centre load of the software the laptop runs | Real, sometimes larger than the laptop — but a property of the *service*, not the device |
| Cost | No credible public cost data; optimising an unreliable cost model would be worse than not optimising cost at all |
| Non-climate impact categories | See point 2 |

## Data limitations

- **Assembly energy (A-04)** is not disclosed by any vendor. It is an assumption with a wide range
  (2–25 kWh), and it is carried in the Monte Carlo.
- **The recycling credit (S20)** comes from a 2010 study of a heavier laptop, scaled by mass.
  Flagged for low temporal relevance. The app lets you switch the credit off entirely (cut-off
  approach) — worth doing, because the end-of-life stage changes sign.
- **The end-of-life method choice matters more than the end-of-life data.** Substitution vs cut-off
  moves the answer more than any recycling-rate assumption within it.
- **Only 35 sources.** A commercial study would use hundreds.

## Modelling limitations

- **The design grid is discrete.** The optimiser searches 46,656 combinations exhaustively, which
  is exact *within that grid* — but a value between two grid points is not explored.
- **The repairability score is a proxy**, not a measured index (it is not iFixit). It is used as a
  *constraint*, never as an impact.
- **No rebound effects.** The avoided-replacement factor (A-07, default 0.80) is a crude stand-in
  for the fact that repairing your laptop does not perfectly prevent another one being built.
  Setting it to 1.0 is optimistic and the model says so.
- **Second-hand market dynamics are not modelled.** A refurbished laptop is assumed to displace
  a new one; in reality it may partly expand the market instead.

## What would make this a real LCA

1. Primary supplier data for the bill of materials, replacing the anchored split.
2. A bottom-up fabrication inventory, retiring assumption A-09.
3. Additional impact categories from a consistent method (EF 3.1 or ReCiPe), not stitched together.
4. Measured use-phase data from a real fleet, replacing the single biggest uncertainty.
5. Critical review by an independent LCA practitioner.

Until then the honest description stands, and it is the one used everywhere in this project.
