# Data Quality Method

Every parameter carries a quality score. The point is not to give the model a flattering grade —
it is to make the weak numbers **findable**, so that a reviewer knows where to attack and a user
knows which conclusions to hold loosely.

## The pedigree matrix

Six criteria, scored **1 (best) to 5 (worst)**, following the pedigree approach used in
ecoinvent-style data quality assessment:

| Criterion | 1 — best | 5 — worst |
|---|---|---|
| **Reliability** | Verified measurement from the producer | Non-qualified estimate |
| **Geographical correlation** | Data from the exact region modelled | Data from an unrelated region |
| **Technological correlation** | Data for the exact technology and product class | A different technology or product class |
| **Temporal correlation** | Data less than 3 years old | More than 15 years old |
| **Method consistency** | Same LCIA method and system boundary as this model | Incompatible method |
| **Completeness** | Full inventory, all relevant flows | Fragmentary |

The overall score is the **mean of the six**, and the band follows from it:

| Band | Overall score | Reading |
|---|---|---|
| **High** | ≤ 1.75 | Safe to build a conclusion on |
| **Medium** | 1.76 – 2.75 | Usable; state the caveat |
| **Low** | > 2.75 | Do not lean on this |

## The current profile

Scored across the 35 registered sources:

| Band | Count |
|---|---|
| High | 28 |
| Medium | 4 |
| Low | 3 |

**The three Low entries are the three declared assumptions** (S33 battery-life extension,
S34 repair transport, S35 refurbishment energy). That is the correct outcome: the scoring is doing
its job when the things we *guessed* score worst, and the things we *read out of a published PCF*
score best.

## Automatic warnings

The scoring script (`scripts/build_baseline.py`) attaches a warning string to any parameter that
trips one of these conditions, and the app surfaces them:

- `old source` — published in 2015 or earlier
- `low temporal relevance` — temporal score ≥ 3
- `low source reliability` — reliability score ≥ 3
- `low geographical relevance` — geographical score ≥ 3
- `ASSUMPTION not measured data` — `data_type = assumption`
- `value derived rather than directly reported` — `data_type = derived`
- `secondary/vendor-affiliated source - cross-check only` — `data_type = secondary_review`

## Where the score actually changes behaviour

A quality score that nobody acts on is decoration. In EcoTwin it does three things:

1. **It is attached to every lever in the app.** Hover the `?` on any of the 38 sliders and you get
   the source ID and the data-quality score behind it.
2. **It triggers warnings on specific redesigns.** Choosing a plastic chassis raises a LOW
   data-quality warning, because that decision leans on an order-of-magnitude plastic factor
   rather than a proper eco-profile.
3. **It flows into the recommendations.** The optimiser's top-5 list carries a
   `data_quality_warning` field. A recommendation that depends on a weak assumption says so, on
   the same line as the number.

## The honest weakness of this method

The pedigree scores are **assigned by the person building the model** — me. They are a structured,
transparent judgement, not an objective measurement, and someone else scoring the same sources
would land slightly differently.

What the method *does* guarantee is that the judgement is **explicit and reviewable**: every score
is in `data/source_register.csv` with its reasoning in the notes column, so a reviewer can disagree
with a specific number rather than with a vague feeling about the model's quality.

## Reproducing the scores

```bash
python scripts/build_baseline.py     # rebuilds the register and rescores everything
python scripts/validate_model.py     # checks that every parameter still cites a real source
```

The scoring rules are in code, not in a spreadsheet, so they are re-runnable and auditable.
