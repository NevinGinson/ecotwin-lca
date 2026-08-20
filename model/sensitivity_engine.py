"""
EcoTwin LCA - sensitivity analysis engine.

One-at-a-time (OAT) sensitivity + tornado ranking + targeted sweeps.

Method: each parameter is moved to its LOW and HIGH bound (from uncertainty_ranges.csv
or its allowed range in baseline_inputs.csv) while everything else is held at baseline.
The resulting swing in the output identifies which variables actually drive the answer.

Two output metrics are supported, and they give DIFFERENT rankings - which is the point:
  * total  kg CO2e            (absolute footprint)
  * per_service_year          (the decision-relevant metric)
Lifespan barely changes the total but dominates the per-year result.
"""
from __future__ import annotations

import csv
import os
from typing import Dict, Any, List

from .lca_engine import LCAEngine, _num

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")

# (param, low, high, label) - bounds are the defensible ranges from the source register
OAT_PARAMS: List[tuple] = [
    ("service_years", 3, 10, "Service life (yr)"),
    ("annual_kwh", 16.1, 45.0, "Annual electricity (kWh/yr)"),
    ("use_grid", "renewable_contract", "poland", "Use-phase grid"),
    ("mainboard_impact_scale", 0.60, 1.60, "Mainboard impact"),
    ("recycled_al_content", 0.0, 1.0, "Recycled aluminium content"),
    ("renewable_share_mfg", 0.0, 1.0, "Renewable share (manufacturing)"),
    ("air_share", 0.0, 1.0, "Air-freight share"),
    ("chassis_mass", 0.15, 0.60, "Chassis mass (kg)"),
    ("display_size_in", 11, 17, "Display size (in)"),
    ("ssd_gb", 128, 2048, "SSD capacity (GB)"),
    ("ram_gb", 8, 64, "RAM capacity (GB)"),
    ("battery_capacity_wh", 30, 99, "Battery capacity (Wh)"),
    ("assembly_energy_kwh", 2.0, 25.0, "Assembly energy (kWh)"),
    ("battery_replacements", 0, 3, "Battery replacements"),
    ("repair_success_rate", 0.30, 1.0, "Repair success rate"),
    ("collection_rate", 0.0, 1.0, "Collection rate"),
    ("recycling_rate", 0.0, 1.0, "Recycling rate"),
    ("sea_km", 0, 25000, "Sea distance (km)"),
    ("packaging_mass", 0.10, 0.90, "Packaging mass (kg)"),
    ("claim_recycling_credit", 0, 1, "Recycling credit claimed"),
]


class SensitivityEngine:
    def __init__(self, engine: LCAEngine | None = None):
        self.engine = engine or LCAEngine()

    def _metric(self, params: Dict[str, Any], metric: str) -> float:
        r = self.engine.run(params)
        return r.total if metric == "total" else r.per_service_year

    def tornado(self, metric: str = "per_service_year",
                base_params: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
        """
        Rank parameters by the swing they cause. Returns rows sorted by |swing| desc.
        This is the tornado chart data.
        """
        base_params = dict(base_params or {})
        base_val = self._metric(base_params, metric)

        rows = []
        for param, lo, hi, label in OAT_PARAMS:
            p_lo = dict(base_params); p_lo[param] = lo
            p_hi = dict(base_params); p_hi[param] = hi
            # keep the end-of-life split valid when sweeping the recycling rate
            if param == "recycling_rate":
                for p, v in ((p_lo, lo), (p_hi, hi)):
                    rem = max(0.0, 1.0 - float(v))
                    p["incineration_rate"] = round(rem * (5.0 / 6.0), 4)
                    p["landfill_rate"] = round(rem * (1.0 / 6.0), 4)
            try:
                v_lo = self._metric(p_lo, metric)
                v_hi = self._metric(p_hi, metric)
            except Exception:
                continue
            low_val, high_val = min(v_lo, v_hi), max(v_lo, v_hi)
            swing = high_val - low_val
            rows.append({
                "parameter": param,
                "label": label,
                "low_setting": lo,
                "high_setting": hi,
                "value_at_low": round(v_lo, 2),
                "value_at_high": round(v_hi, 2),
                "baseline": round(base_val, 2),
                "swing": round(swing, 2),
                "swing_pct_of_baseline": round(swing / base_val * 100, 1) if base_val else 0.0,
                "direction": "increases" if v_hi > v_lo else "decreases",
            })
        rows.sort(key=lambda r: -r["swing"])
        for i, r in enumerate(rows, 1):
            r["rank"] = i
        return rows

    def sweep(self, param: str, values: list,
              base_params: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
        """One-parameter sweep, for the targeted sensitivity charts."""
        out = []
        for v in values:
            p = dict(base_params or {})
            p[param] = v
            # The end-of-life shares must always sum to <= 1.0. When sweeping the
            # recycling rate we therefore rebalance the remainder across incineration
            # and landfill (keeping their 5:1 ratio) instead of producing an invalid mix.
            if param == "recycling_rate":
                remainder = max(0.0, 1.0 - float(v))
                p["incineration_rate"] = round(remainder * (5.0 / 6.0), 4)
                p["landfill_rate"] = round(remainder * (1.0 / 6.0), 4)
            r = self.engine.run(p)
            out.append({
                param: v,
                "total_kgco2e": round(r.total, 2),
                "per_service_year": round(r.per_service_year, 2),
            })
        return out

    def all_targeted_sweeps(self) -> Dict[str, List[Dict[str, Any]]]:
        """The specific sweeps required by the project brief."""
        return {
            "lifespan": self.sweep("service_years", list(range(2, 11))),
            "grid": self.sweep("use_grid", ["renewable_contract", "france", "eu_average",
                                            "germany", "global_average", "poland"]),
            "air_freight": self.sweep("air_share", [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]),
            "recycled_aluminium": self.sweep("recycled_al_content",
                                             [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]),
            "battery_replacement": self.sweep("battery_replacements", [0, 1, 2, 3]),
            "repair_success": self.sweep("repair_success_rate",
                                         [0.3, 0.5, 0.7, 0.9, 1.0],
                                         {"battery_replacements": 1}),
            "recycling": self.sweep("recycling_rate", [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]),
        }

    def to_csv(self, path: str | None = None, metric: str = "per_service_year") -> str:
        rows = self.tornado(metric)
        path = path or os.path.join(DATA, "sensitivity_results.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        return path


if __name__ == "__main__":
    se = SensitivityEngine()

    for metric in ("per_service_year", "total"):
        print(f"\nTORNADO - metric: {metric}")
        print(f"{'#':>2s} {'Parameter':32s} {'low':>8s} {'high':>8s} {'swing':>8s} {'% of base':>10s}")
        print("-" * 74)
        for r in se.tornado(metric)[:12]:
            print(f"{r['rank']:2d} {r['label'][:32]:32s} {r['value_at_low']:8.1f} "
                  f"{r['value_at_high']:8.1f} {r['swing']:8.1f} {r['swing_pct_of_baseline']:9.1f}%")

    print("\nKEY TARGETED SWEEPS")
    sweeps = se.all_targeted_sweeps()
    print("\n  Lifespan (per service year):")
    for r in sweeps["lifespan"]:
        print(f"    {r['service_years']:2d} yr -> {r['per_service_year']:6.1f} kg/yr")
    print("\n  Use-phase grid (total):")
    for r in sweeps["grid"]:
        print(f"    {r['use_grid']:20s} -> {r['total_kgco2e']:7.1f} kg")
    print("\n  Air-freight share (total):")
    for r in sweeps["air_freight"]:
        print(f"    {r['air_share']*100:5.0f}% air -> {r['total_kgco2e']:7.1f} kg")

    p = se.to_csv()
    print(f"\nwrote {p}")
