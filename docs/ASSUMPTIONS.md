# EcoTwin LCA — Assumptions Register

Every assumption is listed here with a defensible range and a data-quality score.
Assumptions are **never** presented as measured data. They are flagged in the app.

| ID | Assumption | Value | Range | Basis / justification | DQ |
|----|------------|-------|-------|----------------------|----|
| A-01 | A battery replacement extends usable service life | 2 years | 1–3 | Li-ion packs typically degrade to ~80% health at 3–5 yr; a fresh pack restores runtime. No public LCA quantifies the extension directly — flagged. | 3.17 (Low) |
| A-02 | Repair round-trip transport | 200 km | 0–1000 | Parcel to/from a repair centre. A modular self-repair (the EcoTwin baseline is modular) can be ~0 km. | 3.17 (Low) |
| A-03 | Refurbishment processing energy | 5 kWh/unit | 2–15 | Inspection, cleaning, testing, reimaging. Small vs. manufacturing (~66 kg CO₂e). | 3.17 (Low) |
| A-04 | Final assembly + test energy | 8 kWh/unit | 2–25 | Not disclosed in vendor PCFs. Deliberately small relative to component manufacturing, consistent with assembly being a minor stage in ICT LCAs. | 3.17 (Low) |
| A-05 | Semiconductor impact scales with capacity^0.7 | 0.7 | 0.5–1.0 | Sub-linear: memory/storage density improves per unit of silicon. Linear (1.0) would overstate large-capacity parts; 0.5 would understate. Carried in the Monte Carlo. | 3.17 (Low) |
| A-06 | Repair success rate | 0.90 | 0.30–1.0 | A failed repair still incurs impact but delivers no service extension, so expected impact is divided by the success rate. | 3.17 (Low) |
| A-07 | Avoided-replacement credit | 0.80 | 0.0–1.0 | Keeping/reusing a laptop does **not** perfectly avoid one new laptop being made (rebound and market effects). 1.0 is optimistic and triggers a warning. | 3.17 (Low) |
| A-08 | Electronics manufacturing is ~60% electricity-driven | 0.60 | 0.4–0.8 | Determines how much a renewable manufacturing grid can reduce component impact. Semiconductor fabs are highly electricity-intensive. | 3.17 (Low) |
| A-09 | **Fabrication uplift** for material-driven components | calibrated | — | A cradle-to-gate *material* factor excludes machining/forming/anodising/scrap. Calibrated so the baseline reconciles with the published PCF anchor. **This is the model's biggest simplification.** See METHODOLOGY.md. | 3.0 (Low) |
| A-10 | Baseline device mass 1.40 kg + 0.30 kg PSU | 1.40 kg | 1.0–1.8 | The anchor product (Dell Pro 14 Plus) is quoted at 2.39 kg, which appears to include PSU/packaging. EcoTwin models a lighter modular 14-inch device. Component masses are engineering estimates for a modular 14-inch laptop, tested to sum exactly to 1.40 kg. | 2.0 (Medium) |
| A-11 | Baseline annual electricity 28 kWh/yr | 28 | 16.1–45 | ENERGY STAR TEC for this class is 16.1 kWh/a (S12), but that reflects light/household use. Business use at 8 h/day and ~15 W gives ~26 kWh/a (S13). EcoTwin uses 28 kWh/a as a business-use default. | 1.50 (High) |
| A-12 | Collection rate 55% | 0.55 | 0–1 | Formal WEEE collection is far from universal; the uncollected fraction is treated as landfill/informal. | 2.50 (Medium) |

## Baseline product definition (modular 14-inch laptop)
- 14-inch display, aluminium chassis, 16 GB RAM, 512 GB SSD, 55 Wh Li-ion battery
- **Replaceable** battery, SSD, RAM, keyboard, display (this is a *modular* design)
- Manufactured and assembled in China; distributed to Europe by sea (5% air) + road
- Used on the EU average grid; 5-year first service life
- Conventional WEEE recycling at end of life

## Known weak points (also in LIMITATIONS.md)
1. **Fabrication uplift (A-09)** is a calibration, not a measurement.
2. **Plastic, steel and copper material factors** are order-of-magnitude values, not citations
   from PlasticsEurope/worldsteel eco-profiles. They drive a small mass share, but the plastic-chassis
   scenario depends on them — the app raises a LOW data-quality warning when that scenario is used.
3. **The recycling credit (S20)** comes from a 2010 Dell study for a heavier laptop. It is scaled
   by mass and flagged with low temporal relevance. Method choice (substitution vs cut-off) changes
   the end-of-life result sign.
4. Version 1 covers **climate change only**.
