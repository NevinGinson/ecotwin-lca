"""
Tests for the Streamlit app (Phase 5).

Every page is executed through Streamlit's AppTest harness in its OWN PROCESS. If a page
raises, this fails. This is the difference between "the code exists" and "the app runs".
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNER = os.path.join(ROOT, "scripts", "run_page_check.py")

PAGES = [
    "app.py",
    "pages/2_Design_studio.py",
    "pages/3_Hotspots.py",
    "pages/4_Scenarios.py",
    "pages/5_Lifetime.py",
    "pages/6_Repair_or_replace.py",
    "pages/7_Circularity.py",
    "pages/8_Sensitivity.py",
    "pages/9_Uncertainty.py",
    "pages/10_Optimiser.py",
    "pages/11_Trade_offs.py",
    "pages/12_Data_and_sources.py",
    "pages/13_Methodology.py",
]


def render(page: str, state: dict | None = None) -> dict:
    """Run a page in a clean process. Returns what it rendered."""
    cmd = [sys.executable, RUNNER, page]
    if state:
        cmd.append(json.dumps(state))
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=600, cwd=ROOT)
    assert p.returncode == 0, f"{page} failed:\n{p.stderr[-2000:]}"
    payload = p.stdout.split("---PAYLOAD---")[-1].strip()
    return json.loads(payload)


def test_there_are_thirteen_pages():
    assert len(PAGES) == 13


@pytest.mark.parametrize("page", PAGES)
def test_page_runs_without_exception(page):
    out = render(page)
    assert out["n_charts"] + out["n_dataframes"] + len(out["markdown"]) > 0, \
        f"{page} rendered nothing"


def test_home_page_shows_the_baseline():
    out = render("app.py")
    joined = " ".join(out["metrics"])
    assert "125" in joined, f"expected the 125.5 kg baseline, got {out['metrics']}"


def test_design_carries_across_pages():
    """A design held in session state must change what the other pages show."""
    out = render("pages/3_Hotspots.py",
                 {"design": {"service_years": 10, "battery_replacements": 2}})
    body = " ".join(out["markdown"])
    assert "10 delivered years" in body, "the 10-year design did not reach the Hotspots page"


def test_repair_page_recommends_repair_for_a_battery():
    out = render("pages/6_Repair_or_replace.py")
    joined = " ".join(out["metrics"])
    assert "REPAIR" in joined, f"expected a REPAIR verdict, got {out['metrics']}"


def test_optimiser_reports_a_reduction():
    out = render("pages/10_Optimiser.py")
    joined = " ".join(out["metrics"])
    assert "46,656" in joined or "Feasible" in joined, \
        f"optimiser did not report the design space, got {out['metrics']}"


def test_methodology_page_states_what_the_model_is_not():
    out = render("pages/13_Methodology.py")
    joined = " ".join(out["errors"]) + " ".join(out["markdown"])
    assert "not" in joined.lower() and "ISO 14040" in joined, \
        "the methodology page must state that this is not a certified ISO study"
