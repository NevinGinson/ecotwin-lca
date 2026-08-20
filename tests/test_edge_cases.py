"""The model must REJECT impossible values, not silently compute nonsense."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.lca_engine import LCAEngine, ValidationError  # noqa: E402

eng = LCAEngine()


@pytest.mark.parametrize("bad", [
    {"service_years": 0},
    {"service_years": -3},
    {"service_years": 50},
])
def test_rejects_invalid_lifespan(bad):
    with pytest.raises(ValidationError):
        eng.run(bad)


@pytest.mark.parametrize("bad", [
    {"recycling_rate": 1.5},
    {"recycled_al_content": 1.2},
    {"recycled_plastic_content": -0.1},
    {"repair_success_rate": 1.4},
    {"air_share": 2.0},
    {"collection_rate": -0.2},
    {"avoided_replacement_factor": 1.1},
])
def test_rejects_fractions_outside_0_1(bad):
    with pytest.raises(ValidationError):
        eng.run(bad)


def test_rejects_eol_shares_above_100pct():
    with pytest.raises(ValidationError):
        eng.run({"recycling_rate": 0.6, "incineration_rate": 0.6, "landfill_rate": 0.2})


def test_rejects_negative_mass():
    with pytest.raises(ValidationError):
        eng.run({"chassis_mass": -0.2})


def test_rejects_negative_repair_count():
    with pytest.raises(ValidationError):
        eng.run({"battery_replacements": -1})


def test_accepts_full_valid_range_of_lifespan():
    for yrs in range(2, 11):
        r = eng.run({"service_years": yrs})
        assert r.total > 0
        assert r.per_service_year > 0


def test_zero_transport_is_valid():
    r = eng.run({"sea_km": 0, "road_km": 0, "rail_km": 0, "air_share": 0.0})
    assert r.stages["transport"] == 0.0


def test_zero_use_electricity_is_valid():
    r = eng.run({"annual_kwh": 0.0})
    assert r.stages["use"] == 0.0


def test_missing_params_fall_back_to_defaults():
    """Passing an empty dict must not crash - defaults fill in."""
    r = eng.run({})
    assert r.total > 0


def test_unknown_grid_falls_back_safely():
    r = eng.run({"use_grid": "atlantis"})
    assert r.stages["use"] > 0  # falls back to eu_average, does not crash


def test_cutoff_approach_removes_credit():
    """Disabling the recycling credit must make end-of-life less negative."""
    with_credit = eng.run({"claim_recycling_credit": 1}).stages["end_of_life"]
    cutoff = eng.run({"claim_recycling_credit": 0}).stages["end_of_life"]
    assert cutoff > with_credit, "cut-off must be higher (no credit) than substitution"
    assert cutoff >= 0, "cut-off end-of-life should be a burden, not a credit"


def test_warnings_are_raised_for_risky_assumptions():
    r = eng.run({"air_share": 0.5})
    assert any("air-freight" in w for w in r.warnings)
    r = eng.run({"claim_recycling_credit": 0})
    assert any("cut-off" in w or "Recycling credits disabled" in w for w in r.warnings)
