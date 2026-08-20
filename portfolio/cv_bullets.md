# CV bullets — EcoTwin LCA

Pick the version that fits the space. All numbers are real and defensible in an interview.

---

## German (for the Lebenslauf, matching your existing "Projekte" format)

**EcoTwin LCA – Interaktiver Produkt-LCA- und Ökodesign-Optimierer** *(Python, Streamlit, LCA)*
- Cradle-to-Grave-LCA-Modell eines modularen 14-Zoll-Laptops gebaut; an eine publizierte
  Hersteller-PCF (Dell Pro 14 Plus, 2025) verankert, 35 Quellen mit Datenqualitäts-Bewertung
- Streamlit-App mit 13 Seiten: 38 Design-Hebel, 20 Szenarien, Reparatur-vs-Ersatz-Engine,
  Monte-Carlo (5.000 Iterationen) und Ökodesign-Optimierer (46.656 Designs); 111 Tests

## English — one line

Built an interactive cradle-to-grave LCA and eco-design optimiser for a modular laptop
(Python/Streamlit): 38 design levers, 20 scenarios, a repair-vs-replace decision engine, Monte
Carlo uncertainty and an exhaustive 46,656-design search — anchored to a published manufacturer
PCF, 111 tests, fully sourced.

## English — two lines

- **EcoTwin LCA** — an interactive life-cycle twin of a modular 14-inch laptop (Python, Streamlit,
  Plotly). Cradle-to-grave model anchored to a published manufacturer PCF, with 35 sourced
  parameters and a pedigree-scored data-quality register.
- Built a repair-vs-replace decision engine, a 5,000-iteration Monte Carlo, and an eco-design
  optimiser that exhaustively searches 46,656 designs. **Key finding:** repair beats replacement in
  every failure mode, and replacing a working laptop for efficiency alone never pays back
  (67-year break-even). 111 automated tests; a separate validation harness reconciles the model to
  the anchor within 6%.

## The line that gets asked about in interviews

> "Four of the six Pareto frontiers I set out to plot turned out not to exist — so I reported that,
> instead of drawing a line through a scatter and calling it a frontier."

---

## Skills this project evidences

| Claim | Where it is demonstrable |
|---|---|
| LCA methodology | Functional unit, system boundary, double-counting controls, substitution vs cut-off, ISO 14040/44 *framework* without over-claiming compliance |
| Data quality | 6-criterion pedigree matrix, 35 sources, warnings that change app behaviour |
| Python | 9 engines, ~2,000 lines, 111 tests, no notebooks-as-deliverable |
| Uncertainty & sensitivity | Monte Carlo with common random numbers; tornado on two metrics |
| Optimisation | Exhaustive discrete search, constraints, Pareto analysis |
| Product thinking | It answers *what should I do*, not just *how much* |
| Intellectual honesty | Documented bugs, kept warnings, dropped the frontiers that did not exist |
