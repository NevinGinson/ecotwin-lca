# How to run EcoTwin LCA

## The app (13 pages)

```bash
python -m venv .venv
source .venv/bin/activate          # macOS / Linux
pip install -r requirements.txt
streamlit run app.py
```

It opens at <http://localhost:8501>. No data files to download — everything the model needs
is in `/data`, and every number in the app is computed live by the engines in `/model`.

## The tests

```bash
pytest -q                 # 109 tests: 90 model + 19 app
pytest tests/test_app_pages.py -q     # runs all 13 Streamlit pages and asserts none of them raise
```

## The engines on their own (no app needed)

Each engine runs standalone and prints its results, which is the quickest way to see the
model working:

```bash
python -m model.lca_engine             # the baseline footprint, stage by stage
python -m model.scenario_engine        # all 20 scenarios
python -m model.repair_replace_engine  # repair vs replace, 5 failure modes
python -m model.lifetime_engine        # lifetime curve + circularity
python -m model.sensitivity_engine     # tornado + targeted sweeps
python -m model.uncertainty_engine     # Monte Carlo, 5,000 iterations
python -m model.optimisation_engine    # exhaustive search of 46,656 designs
```

To rebuild the reference data tables from the source register:

```bash
python scripts/build_baseline.py
```

## A note on pandas

`requirements.txt` pins `pandas<3.0`. pandas 3.x switched to a pyarrow-backed string dtype
which crashes Streamlit's table rendering. This is not a hypothetical: it segfaulted during
development, which is how the pin got there.
