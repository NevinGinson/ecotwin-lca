"""Phase 2 engine tests: scenarios, repair-vs-replace, lifetime, circularity."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.scenario_engine import ScenarioEngine, SCENARIOS  # noqa: E402
from model.repair_replace_engine import RepairReplaceEngine, FAILURE_COMPONENTS  # noqa: E402
from model.lifetime_engine import LifetimeEngine, CircularityEngine  # noqa: E402


# ------------------------------------------------------------------ scenarios
def test_all_20_scenarios_exist_and_run():
    assert len(SCENARIOS) == 20, f"expected 20 scenarios, found {len(SCENARIOS)}"
    rows = ScenarioEngine().run_all()
    assert len(rows) == 20
    for r in rows:
        assert r["total_kgco2e"] > 0, f"{r['scenario_id']} produced a non-positive total"


def test_scenario_ids_are_unique():
    ids = [s["id"] for s in SCENARIOS]
    assert len(ids) == len(set(ids))


def test_best_ecodesign_beats_baseline_and_worst():
    rows = {r["scenario_id"]: r for r in ScenarioEngine().run_all()}
    best, base, worst = rows["SC19"], rows["SC01"], rows["SC20"]
    assert best["per_service_year"] < base["per_service_year"]
    assert base["per_service_year"] < worst["per_service_year"]


def test_air_freight_is_worse_than_sea():
    rows = {r["scenario_id"]: r for r in ScenarioEngine().run_all()}
    assert rows["SC13"]["total_kgco2e"] > rows["SC14"]["total_kgco2e"]


def test_renewable_use_phase_beats_coal_grid():
    rows = {r["scenario_id"]: r for r in ScenarioEngine().run_all()}
    assert rows["SC15"]["total_kgco2e"] < rows["SC16"]["total_kgco2e"]


def test_short_life_is_worse_per_service_year():
    """The central LCA lesson: a 3-year life is worse PER YEAR than 5 or 10."""
    rows = {r["scenario_id"]: r for r in ScenarioEngine().run_all()}
    assert rows["SC06"]["per_service_year"] > rows["SC01"]["per_service_year"]
    assert rows["SC08"]["per_service_year"] < rows["SC01"]["per_service_year"]


def test_recycled_aluminium_reduces_impact():
    rows = {r["scenario_id"]: r for r in ScenarioEngine().run_all()}
    assert rows["SC03"]["total_kgco2e"] < rows["SC01"]["total_kgco2e"]


def test_scenario_totals_equal_sum_of_stages():
    """Internal consistency: stages must sum to the reported total."""
    for r in ScenarioEngine().run_all():
        s = (r["materials"] + r["manufacturing"] + r["assembly"] + r["packaging"]
             + r["transport"] + r["use"] + r["repair"] + r["refurbishment"] + r["end_of_life"])
        assert abs(s - r["total_kgco2e"]) < 0.05, \
            f"{r['scenario_id']}: stages sum {s:.2f} != total {r['total_kgco2e']:.2f}"


# ------------------------------------------------- repair vs replace
rr = RepairReplaceEngine()


@pytest.mark.parametrize("failure", list(FAILURE_COMPONENTS))
def test_all_five_failure_modes_decide(failure):
    d = rr.decide(failure)
    assert d.recommendation in ("REPAIR", "REPLACE")
    assert d.repair_impact > 0
    assert d.replace_impact > 0
    assert d.warnings, "every decision must carry at least one assumption warning"


def test_repair_beats_replace_for_a_battery():
    """A battery is ~4 kg CO2e; a new laptop is ~83 kg embodied. Repair must win."""
    d = rr.decide("battery")
    assert d.recommendation == "REPAIR"
    assert d.repair_impact < d.replace_impact


def test_mainboard_is_the_closest_call():
    """The mainboard is the largest component, so its margin must be the smallest."""
    margins = {c: rr.decide(c).margin_pct for c in FAILURE_COMPONENTS}
    assert margins["mainboard"] == min(margins.values()), \
        f"mainboard should be the closest call, got {margins}"


def test_mainboard_raises_a_warning():
    d = rr.decide("mainboard")
    assert any("mainboard" in w.lower() for w in d.warnings)


def test_replacement_wins_if_new_device_is_absurdly_efficient():
    """Model must be honest: a huge efficiency gain over a long horizon can flip the answer."""
    d = rr.decide("mainboard", extension_years=10.0, new_laptop_efficiency_gain=0.90,
                  avoided_replacement_factor=0.2)
    assert d.recommendation == "REPLACE", \
        "with a tiny avoided-replacement credit and a 90% efficiency gain, replace should win"


def test_unknown_component_rejected():
    with pytest.raises(ValueError):
        rr.decide("flux_capacitor")


def test_uncertainty_band_is_reported():
    d = rr.decide("display")
    assert d.uncertainty_low < d.uncertainty_high


# ------------------------------------------------- lifetime
le = LifetimeEngine()


def test_impact_per_year_falls_monotonically_with_lifespan():
    rows = le.curve(range(2, 11))
    vals = [r["per_service_year"] for r in rows]
    assert vals == sorted(vals, reverse=True), \
        f"impact per service year must fall as life extends, got {vals}"


def test_total_impact_rises_with_lifespan():
    """Totals rise (more electricity, more repairs) even though per-year falls."""
    rows = le.curve(range(2, 11))
    assert rows[-1]["total_kgco2e"] > rows[0]["total_kgco2e"]


def test_embodied_amortisation():
    rows = {r["service_years"]: r for r in le.curve(range(2, 11))}
    assert rows[10]["embodied_per_year"] < rows[5]["embodied_per_year"] < rows[2]["embodied_per_year"]


def test_extension_benefit_is_positive():
    for a, b in [(3, 5), (5, 7), (5, 10)]:
        e = le.extension_benefit(a, b)
        assert e["saving_per_service_year"] > 0
        assert e["saving_pct"] > 0


def test_replacing_for_efficiency_alone_does_not_pay_back():
    """Headline finding: embodied impact dwarfs achievable efficiency gains."""
    b = le.replacement_break_even(0.15)
    assert b["break_even_years"] > 20, \
        f"break-even {b['break_even_years']} yr - expected far longer than a laptop's life"


# ------------------------------------------------- circularity
ce = CircularityEngine()


def test_second_life_lowers_impact_per_service_year():
    s = ce.second_life(5, 3)
    assert s["circular_per_year"] < s["linear_per_year"]
    assert s["saving_pct"] > 0
    assert s["circular_years"] == 8


def test_second_life_raises_absolute_total():
    """Honest: a second life costs MORE in total, but delivers more service."""
    s = ce.second_life(5, 3)
    assert s["circular_total"] > s["linear_total"]


def test_recovery_sweep_is_monotonic():
    rows = ce.recovery_sweep()
    eols = [r["end_of_life_kgco2e"] for r in rows]
    assert eols == sorted(eols, reverse=True), "better recovery must lower end-of-life impact"


def test_recycling_is_a_small_lever_compared_with_lifetime():
    """
    Important, unfashionable finding: going from near-zero to near-full recovery
    saves less than extending the life by a couple of years.
    """
    rows = ce.recovery_sweep()
    recycling_saving = rows[0]["total_kgco2e"] - rows[-1]["total_kgco2e"]
    lifetime_saving = (le.curve(range(5, 6))[0]["total_kgco2e"]
                       - le.curve(range(5, 6))[0]["total_kgco2e"])  # same year -> 0
    ext = le.extension_benefit(5, 7)
    # compare on a per-service-year basis
    assert ext["saving_per_service_year"] > recycling_saving / 5.0, \
        "extending life should beat maximising recycling"
