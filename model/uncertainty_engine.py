"""
EcoTwin LCA - Monte Carlo uncertainty engine.

Propagates parameter uncertainty through the model to answer the question a single
point estimate cannot: "how confident are we, and could the answer flip?"

DISTRIBUTIONS
  Triangular(low, mode, high) is used throughout. Rationale: for most LCA parameters we
  have a defensible minimum, a best estimate and a maximum from the source register, but
  NOT enough information to justify a normal or lognormal shape. Triangular encodes exactly
  what we know and nothing more - claiming a normal distribution here would imply precision
  we do not have.

REPRODUCIBILITY
  A fixed seed is used by default so results are reproducible (tested).

OUTPUTS
  mean, median, std, P5, P50, P95, 90% confidence interval,
  P(scenario A < scenario B), and the top uncertainty contributors (rank correlation).
"""
from __future__ import annotations

import csv
import os
from typing import Dict, Any, List

import numpy as np

from .lca_engine import LCAEngine

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")


def _load_ranges() -> List[Dict[str, str]]:
    with open(os.path.join(DATA, "uncertainty_ranges.csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# uncertainty_ranges.csv parameters that map directly onto engine INPUTS
INPUT_PARAMS = {
    "chassis_mass": "chassis_mass",
    "assembly_energy_kwh": "assembly_energy_kwh",
    "annual_kwh": "annual_kwh",
    "sea_km": "sea_km",
    "air_share": "air_share",
    "service_years": "service_years",
    "repair_success_rate": "repair_success_rate",
    "recycling_rate": "recycling_rate",
    "mainboard_impact": "mainboard_impact_scale",  # handled as a multiplier below
}


class UncertaintyEngine:
    def __init__(self, engine: LCAEngine | None = None, seed: int = 42):
        self.engine = engine or LCAEngine()
        self.seed = seed
        self.ranges = {r["parameter"]: r for r in _load_ranges()}

    # ---------------------------------------------------------------- sampling
    def _tri(self, rng, param: str) -> float:
        r = self.ranges[param]
        lo, mode, hi = float(r["p_low"]), float(r["p_mode"]), float(r["p_high"])
        if hi <= lo:
            return mode
        mode = min(max(mode, lo), hi)
        return float(rng.triangular(lo, mode, hi))

    def _sample_params(self, rng, base: Dict[str, Any]) -> Dict[str, Any]:
        p = dict(base)
        # direct input parameters
        p["chassis_mass"] = self._tri(rng, "chassis_mass")
        p["assembly_energy_kwh"] = self._tri(rng, "assembly_energy_kwh")
        p["annual_kwh"] = self._tri(rng, "annual_kwh")
        p["sea_km"] = self._tri(rng, "sea_km")
        p["air_share"] = min(1.0, max(0.0, self._tri(rng, "air_share")))
        p["service_years"] = self._tri(rng, "service_years")
        p["repair_success_rate"] = min(1.0, max(0.01, self._tri(rng, "repair_success_rate")))
        rec = min(1.0, max(0.0, self._tri(rng, "recycling_rate")))
        p["recycling_rate"] = rec
        rem = max(0.0, 1.0 - rec)
        p["incineration_rate"] = rem * (5.0 / 6.0)
        p["landfill_rate"] = rem * (1.0 / 6.0)

        # mainboard impact uncertainty expressed as a multiplier around its mode
        mb = self.ranges["mainboard_impact"]
        mode = float(mb["p_mode"])
        p["mainboard_impact_scale"] = base.get("mainboard_impact_scale", 1.0) * (
            self._tri(rng, "mainboard_impact") / mode)
        return p

    # ---------------------------------------------------------------- run
    def run(self, n: int = 5000, base_params: Dict[str, Any] | None = None,
            metric: str = "total") -> Dict[str, Any]:
        rng = np.random.default_rng(self.seed)
        base = dict(base_params or {})

        vals = np.empty(n)
        # record sampled inputs so we can rank uncertainty contributors
        tracked = ["chassis_mass", "assembly_energy_kwh", "annual_kwh", "sea_km",
                   "air_share", "service_years", "recycling_rate", "mainboard_impact_scale"]
        samples = {k: np.empty(n) for k in tracked}

        for i in range(n):
            p = self._sample_params(rng, base)
            r = self.engine.run(p)
            vals[i] = r.total if metric == "total" else r.per_service_year
            for k in tracked:
                samples[k][i] = float(p[k])

        # rank (Spearman) correlation between each input and the output = contribution
        contrib = []
        out_rank = np.argsort(np.argsort(vals))
        for k in tracked:
            in_rank = np.argsort(np.argsort(samples[k]))
            if np.std(in_rank) == 0:
                rho = 0.0
            else:
                rho = float(np.corrcoef(in_rank, out_rank)[0, 1])
            contrib.append({"parameter": k, "rank_correlation": round(rho, 3),
                            "abs": abs(rho)})
        contrib.sort(key=lambda c: -c["abs"])
        for c in contrib:
            c.pop("abs")

        return {
            "iterations": n,
            "metric": metric,
            "mean": round(float(np.mean(vals)), 2),
            "median": round(float(np.median(vals)), 2),
            "std": round(float(np.std(vals)), 2),
            "p5": round(float(np.percentile(vals, 5)), 2),
            "p50": round(float(np.percentile(vals, 50)), 2),
            "p95": round(float(np.percentile(vals, 95)), 2),
            "ci90": [round(float(np.percentile(vals, 5)), 2),
                     round(float(np.percentile(vals, 95)), 2)],
            "coefficient_of_variation": round(float(np.std(vals) / np.mean(vals)), 3),
            "min": round(float(np.min(vals)), 2),
            "max": round(float(np.max(vals)), 2),
            "top_contributors": contrib,
            "samples": vals,
        }

    def compare(self, params_a: Dict[str, Any], params_b: Dict[str, Any],
                n: int = 5000, metric: str = "per_service_year",
                label_a: str = "A", label_b: str = "B") -> Dict[str, Any]:
        """
        Probability that scenario A is genuinely better than B, given the uncertainty.
        Uses COMMON RANDOM NUMBERS (the same seed and the same sampled uncertainty for
        both), so the comparison isolates the design difference rather than noise.
        """
        rng_a = np.random.default_rng(self.seed)
        rng_b = np.random.default_rng(self.seed)   # identical stream = paired sampling

        a = np.empty(n)
        b = np.empty(n)
        for i in range(n):
            pa = self._sample_params(rng_a, dict(params_a))
            pb = self._sample_params(rng_b, dict(params_b))
            ra = self.engine.run(pa)
            rb = self.engine.run(pb)
            a[i] = ra.total if metric == "total" else ra.per_service_year
            b[i] = rb.total if metric == "total" else rb.per_service_year

        p_better = float(np.mean(a < b))
        diff = a - b
        return {
            "label_a": label_a, "label_b": label_b, "metric": metric, "iterations": n,
            "mean_a": round(float(np.mean(a)), 2),
            "mean_b": round(float(np.mean(b)), 2),
            "p_a_better_than_b": round(p_better, 3),
            "mean_difference": round(float(np.mean(diff)), 2),
            "diff_p5": round(float(np.percentile(diff, 5)), 2),
            "diff_p95": round(float(np.percentile(diff, 95)), 2),
            "conclusion": (
                f"{label_a} is better than {label_b} in {p_better*100:.1f}% of iterations."
                + ("  This is a ROBUST conclusion." if p_better > 0.95 or p_better < 0.05
                   else "  NOT robust - the uncertainty means the ranking can flip.")),
        }


if __name__ == "__main__":
    ue = UncertaintyEngine()
    N = 5000

    print(f"MONTE CARLO - baseline, {N} iterations, triangular distributions")
    r = ue.run(N, metric="total")
    print(f"  mean   {r['mean']:8.1f} kg CO2e")
    print(f"  median {r['median']:8.1f}")
    print(f"  std    {r['std']:8.1f}   (CV {r['coefficient_of_variation']:.2f})")
    print(f"  90% CI [{r['p5']:.1f} .. {r['p95']:.1f}] kg CO2e")
    print(f"  range  [{r['min']:.1f} .. {r['max']:.1f}]")
    print("\n  Top uncertainty contributors (Spearman rank correlation with output):")
    for c in r["top_contributors"][:6]:
        bar = "#" * int(abs(c["rank_correlation"]) * 40)
        print(f"    {c['parameter']:24s} {c['rank_correlation']:+.3f}  {bar}")

    print(f"\nPROBABILISTIC COMPARISON ({N} iterations, paired sampling)")
    from .scenario_engine import ScenarioEngine
    se = ScenarioEngine()
    cmp = ue.compare(se.get("SC19")["overrides"], se.get("SC01")["overrides"],
                     n=N, label_a="Best eco-design", label_b="Baseline")
    print(f"  {cmp['label_a']}: {cmp['mean_a']} kg/yr")
    print(f"  {cmp['label_b']}: {cmp['mean_b']} kg/yr")
    print(f"  {cmp['conclusion']}")

    cmp2 = ue.compare(se.get("SC03")["overrides"], se.get("SC01")["overrides"],
                      n=N, label_a="High recycled Al", label_b="Baseline")
    print(f"\n  {cmp2['label_a']} vs {cmp2['label_b']}: "
          f"P(better) = {cmp2['p_a_better_than_b']:.3f}")
    print(f"  {cmp2['conclusion']}")
