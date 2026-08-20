# Data Sources

**35 sources.** Every number the model uses traces to a row here, and every row traces to a published document with a URL, a page or table reference, and a pedigree score.

## Where the data comes from

| Type | Count | What it means |
|---|---|---|
| `measured_pcf` | 19 | A published product carbon footprint or LCA from a manufacturer |
| `official_statistic` | 4 | An official statistical dataset (IEA) |
| `official_factor` | 4 | A government emission factor (DEFRA 2025) |
| `assumption` | 3 | An EcoTwin assumption with a defensible range - NEVER presented as data |
| `industry_lci` | 2 | An industry-body life-cycle inventory (International Aluminium Institute) |
| `derived` | 1 | Derived transparently from other traceable values |
| `benchmark` | 1 | A published benchmark across many products |
| `secondary_review` | 1 | A secondary/vendor-affiliated review - used as a CROSS-CHECK only, never as a primary value |

## The primary anchor

**Life Cycle Assessment: Dell Pro 14 Plus PB14250** — Dell Technologies, September 2025.
104 kg CO₂e, EU baseline, excluding end-of-life credits.
[delltechnologies.com](https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf)

This document is the backbone of the model, and it was chosen for one reason: it publishes the
**manufacturing impact split by component** — mainboard 27%, display 22%, SSD 12%, RAM 12%,
mechanicals 13%, battery 5%, PSU 5%, thermal 2%, other 1%, packaging 1%.

Most vendor PCFs publish only a headline number. Without a component-level split there is no way
to model a *redesign*, because you cannot say what changes when the mainboard or the display
changes. Finding a PCF that discloses the split is what made this project possible.

## The other pillars

| Source | Used for | Why it is credible |
|---|---|---|
| **DEFRA / DESNZ 2025** GHG conversion factors | Sea, air, road, rail freight | UK government, updated annually, the standard reference for freight |
| **IEA Emissions Factors 2024** | Electricity grids (EU, Germany, France, Poland, China, renewable) | Official statistics, life-cycle basis |
| **International Aluminium Institute** | Primary aluminium (15.1 kg CO₂e/kg) and recycled aluminium (0.52) | The industry's own life-cycle inventory; the recycled figure is why recycled content is such a strong lever |
| **Devera laptop PCF benchmark** | Cross-check only | A Monte Carlo over published laptop PCFs/EPDs. Used to sanity-check the result, never to build it |
| **Dell / PE International (2010)** | Recycling credit; corroboration that the mainboard dominates | Old, and flagged as such — but methodologically explicit, and it independently corroborates the anchor's component ranking |

## Sources by organisation

- Dell Technologies — 14
- International Energy Agency — 4
- DEFRA / DESNZ — 4
- Dell / Tech Carbon Standard — 3
- EcoTwin model assumption — 3
- International Aluminium Institute — 2
- Dell / PE International — 2
- Tech Carbon Standard — 1
- Devera (Monte Carlo over published PCFs/EPDs) — 1
- Circular Computing — 1

## The three declared assumptions in the register

`S33`, `S34`, `S35` are marked `data_type = assumption` and are **not** presented as measured data:

- **S33** — a battery replacement extends usable life by ~2 years (range 1–3)
- **S34** — repair round-trip transport of 200 km (range 0–1,000; modular self-repair ≈ 0)
- **S35** — refurbishment processing energy of 5 kWh (range 2–15)

The wider assumption register — twelve entries, each with a range and a justification — is in
[`ASSUMPTIONS.md`](ASSUMPTIONS.md).

## What was deliberately NOT used

- **Proprietary database values** (ecoinvent, GaBi licences). Reproducing them would be a licence
  breach, and a portfolio project that cannot be re-run by the person reading it is worthless.
  Where an ecoinvent-derived figure appears, it is one that a **public source has legally**
  **reproduced**, and it is cited to that public source.
- **Unsourced blog numbers.** There are many confident laptop-carbon figures on the internet with
  no provenance. None of them are here.
- **Vendor marketing claims** as primary values. One vendor-affiliated review (S31) is in the
  register, used **only** as a corroborating cross-check, and labelled `secondary_review`.

## Honest gaps

- **Plastic, steel and copper** factors are order-of-magnitude values, not PlasticsEurope or
  worldsteel eco-profiles. Flagged LOW quality. See [`LIMITATIONS.md`](LIMITATIONS.md).
- **Assembly energy** is disclosed by no vendor. It is an assumption (A-04).
- **35 sources** is enough for a defensible comparative model. It is not enough for a certified
  study.

The full register, with every column, is `data/source_register.csv` — and it is browsable inside
the app on the **Data & sources** page, with clickable links.
