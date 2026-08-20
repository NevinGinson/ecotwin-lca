"""Phase 3/4 tests: sensitivity, Monte Carlo uncertainty, optimisation."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.sensitivity_engine import SensitivityEngine, OAT_PARAMS  # noqa: E402
from model.uncertainty_engine import UncertaintyEngine  # noqa: E402
from model.optimisation_engine import (OptimisationEngine, OBJECTIVES,  # noqa: E402
                                       repairability_score)
from model.scenario_engine import ScenarioEngine  # noqa: E402


# ---------------------------------------------------------------- sensitivity
se = SensitivityEngine()


def test_tornado_returns_all_parameters_ranked():
    rows = se.tornado("per_service_year")
    assert len(rows) >= len(OAT_PARAMS) - 2   # a couple may be skipped if invalid
    swings = [r["swing"] for r in rows]
    assert swings == sorted(swings, reverse=True), "tornado must be sorted by swing"
    assert rows[0]["rank"] == 1


def test_lifespan_and_grid_are_the_dominant_levers():
    """The two biggest levers on impact-per-service-year must be life and use grid."""
    rows = se.tornado("per_service_year")
    top2 = {rows[0]["parameter"], rows[1]["parameter"]}
    assert top2 == {"service_years", "use_grid"}, f"expected life+grid on top, got {top2}"


def test_metric_choice_changes_the_ranking():
    """
    A key insight: ranking by TOTAL vs PER SERVICE YEAR gives different answers.
    Service life barely changes the total but dominates the per-year result.
    """
    per_year = [r["parameter"] for r in se.tornado("per_service_year")]
    total = [r["parameter"] for r in se.tornado("total")]
    assert per_year != total, "the two metrics should not produce identical rankings"
    assert per_year.index("service_years") < total.index("service_years")


def test_sweeps_stay_valid_and_monotonic():
    sw = se.all_targeted_sweeps()
    # lifespan: impact per year must fall
    vals = [r["per_service_year"] for r in sw["lifespan"]]
    assert vals == sorted(vals, reverse=True)
    # air freight: more air = more carbon
    air = [r["total_kgco2e"] for r in sw["air_freight"]]
    assert air == sorted(air)
    # recycled aluminium: more recycled = less carbon
    al = [r["total_kgco2e"] for r in sw["recycled_aluminium"]]
    assert al == sorted(al, reverse=True)


def test_recycling_sweep_does_not_break_validation():
    """Regression: sweeping recycling to 1.0 must renormalise, not raise."""
    sw = se.sweep("recycling_rate", [0.0, 0.5, 1.0])
    assert len(sw) == 3


# ---------------------------------------------------------------- uncertainty
ue = UncertaintyEngine(seed=42)


def test_monte_carlo_runs_and_reports_percentiles():
    r = ue.run(n=500, metric="total")
    assert r["iterations"] == 500
    assert r["p5"] < r["median"] < r["p95"]
    assert r["std"] > 0
    assert r["min"] <= r["p5"] and r["p95"] <= r["max"]


def test_monte_carlo_is_reproducible():
    """A fixed seed must give identical results - required for a defensible model."""
    a = UncertaintyEngine(seed=7).run(n=300, metric="total")
    b = UncertaintyEngine(seed=7).run(n=300, metric="total")
    assert a["mean"] == b["mean"]
    assert a["p95"] == b["p95"]


def test_different_seeds_give_different_samples():
    a = UncertaintyEngine(seed=1).run(n=300, metric="total")
    b = UncertaintyEngine(seed=2).run(n=300, metric="total")
    assert a["mean"] != b["mean"]


def test_baseline_point_estimate_sits_inside_the_confidence_interval():
    from model.lca_engine import LCAEngine
    base = LCAEngine().run({}).total
    r = ue.run(n=1000, metric="total")
    assert r["p5"] <= base <= r["p95"], \
        f"deterministic baseline {base} outside MC 90% CI [{r['p5']}, {r['p95']}]"


def test_top_uncertainty_contributors_are_ranked():
    r = ue.run(n=800, metric="total")
    c = r["top_contributors"]
    assert len(c) >= 5
    assert abs(c[0]["rank_correlation"]) >= abs(c[-1]["rank_correlation"])


def test_use_phase_parameters_dominate_uncertainty():
    """annual_kwh and service_years should be top uncertainty drivers of the total."""
    r = ue.run(n=1000, metric="total")
    top2 = {c["parameter"] for c in r["top_contributors"][:2]}
    assert top2 == {"annual_kwh", "service_years"}, f"got {top2}"


def test_probabilistic_comparison_is_robust_for_the_best_design():
    sc = ScenarioEngine()
    cmp = ue.compare(sc.get("SC19")["overrides"], sc.get("SC01")["overrides"],
                     n=400, label_a="best", label_b="baseline")
    assert cmp["p_a_better_than_b"] > 0.95
    assert "ROBUST" in cmp["conclusion"]


# ---------------------------------------------------------------- optimisation
oe = OptimisationEngine()


def test_design_space_is_enumerated():
    d = oe.enumerate_designs()
    assert len(d) > 10000, f"expected a large design space, got {len(d)}"


def test_every_objective_optimises_and_beats_baseline():
    for obj in OBJECTIVES:
        o = oe.optimise(obj)
        assert o["best_value"] < o["baseline_value"], f"{obj} did not improve on baseline"
        assert o["reduction_pct"] > 0


def test_unknown_objective_rejected():
    with pytest.raises(ValueError):
        oe.optimise("minimise_cost")


def test_constraints_reduce_the_feasible_set():
    unc = oe.optimise("impact_per_service_year")
    con = oe.optimise("impact_per_service_year", {"min_recycled_content": 0.9})
    assert con["feasible_designs"] < unc["feasible_designs"]


def test_impossible_constraint_is_reported_not_crashed():
    o = oe.optimise("impact_per_service_year", {"max_mass_kg": 0.5})
    assert o["feasible_designs"] == 0
    assert o["best_design"] is None
    assert o["best_value"] is None
    assert "note" in o


def test_constrained_optimum_is_never_better_than_unconstrained():
    unc = oe.optimise("impact_per_service_year")["best_value"]
    con = oe.optimise("impact_per_service_year", {"max_service_years": 5})["best_value"]
    assert con >= unc - 1e-9, "a constraint cannot improve on the unconstrained optimum"


def test_recommendations_are_computed_and_ranked():
    recs = oe.recommendations(5)
    assert len(recs) == 5
    reductions = [r["absolute_reduction"] for r in recs]
    assert reductions == sorted(reductions, reverse=True), "must be ranked by reduction"
    for r in recs:
        assert r["absolute_reduction"] > 0
        assert r["practical_caution"] != ""
        assert "affected_stage" in r


def test_recommendations_carry_data_quality_warnings():
    recs = oe.recommendations(8)
    assert any(r["data_quality_warning"] != "none" for r in recs), \
        "at least one recommendation must carry a DQ warning"


def test_pareto_frontier_exists_for_genuine_tradeoffs():
    pf = oe.pareto_frontiers()
    assert len(pf["genuine_frontiers"]["carbon_vs_lifespan"]) >= 3
    assert len(pf["genuine_frontiers"]["carbon_vs_capability"]) >= 5


def test_pareto_lifespan_frontier_is_a_real_tradeoff():
    """More service years must cost MORE total carbon (while delivering more service)."""
    front = oe.pareto_frontiers()["genuine_frontiers"]["carbon_vs_lifespan"]
    yrs = [d["service_years"] for d in front]
    tot = [d["total"] for d in front]
    assert yrs == sorted(yrs)
    assert tot == sorted(tot), "a longer life should cost more in ABSOLUTE carbon"
    # ...but less per service year
    pspy = [d["per_service_year"] for d in front]
    assert pspy == sorted(pspy, reverse=True)


def test_pareto_points_are_non_dominated():
    """No point on a frontier may dominate another point on the same frontier."""
    front = oe.pareto_frontiers()["genuine_frontiers"]["carbon_vs_capability"]
    for a in front:
        for b in front:
            if a is b:
                continue
            # b must not be >= on capability AND <= on carbon (strictly better on one)
            dominates = (b["capability"] >= a["capability"] and b["total"] <= a["total"]
                         and (b["capability"] > a["capability"] or b["total"] < a["total"]))
            assert not dominates, "frontier contains a dominated point"


def test_repairability_score_bounds():
    assert 0.0 <= repairability_score({}) <= 1.0
    high = repairability_score({"repair_transport_km": 0, "repair_success_rate": 1.0,
                                "battery_replacements": 1, "service_years": 10})
    low = repairability_score({"repair_transport_km": 1000, "repair_success_rate": 0.3,
                               "battery_replacements": 0, "service_years": 3})
    assert high > low
