"""
EcoTwin LCA - scenario engine.

Defines the 20 required scenarios as parameter overlays on the baseline, runs them,
and produces comparison tables. Scenarios are DATA, not hard-coded results: each is a
dict of input overrides, and every number is computed by the LCA engine.
"""
from __future__ import annotations

import csv
import os
from typing import Dict, Any, List

from .lca_engine import LCAEngine, LCAResult

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")


# ---------------------------------------------------------------------------
# The 20 scenarios. Each entry: (id, name, description, overrides)
# ---------------------------------------------------------------------------
SCENARIOS: List[Dict[str, Any]] = [
    dict(id="SC01", name="Baseline laptop",
         desc="Modular 14in laptop, aluminium chassis (20% recycled), China assembly, "
              "sea freight, EU grid, 5-year life, conventional recycling.",
         overrides={}),

    dict(id="SC02", name="Low-carbon manufacturing",
         desc="Component and assembly electricity from a 90% renewable supply.",
         overrides={"renewable_share_mfg": 0.90}),

    dict(id="SC03", name="High recycled aluminium",
         desc="Chassis at 90% recycled aluminium (IAI: recycled Al is ~96% lower than primary).",
         overrides={"recycled_al_content": 0.90}),

    dict(id="SC04", name="Plastic chassis",
         desc="ABS plastic chassis instead of aluminium. NOTE: low data quality on the "
              "plastic factor, and durability/repairability trade-offs are not modelled.",
         overrides={"chassis_material": "abs_plastic", "chassis_mass": 0.280,
                    "recycled_plastic_content": 0.30}),

    dict(id="SC05", name="Lightweight design",
         desc="Thinner chassis, smaller battery, lighter packaging.",
         overrides={"chassis_mass": 0.230, "battery_capacity_wh": 45, "battery_mass": 0.190,
                    "packaging_mass": 0.250}),

    dict(id="SC06", name="Three-year short life",
         desc="Device replaced after 3 years. Manufacturing burden amortised over few years.",
         overrides={"service_years": 3}),

    dict(id="SC07", name="Seven-year extended life",
         desc="Device kept 7 years (one battery replacement assumed necessary).",
         overrides={"service_years": 7, "battery_replacements": 1}),

    dict(id="SC08", name="Ten-year extended life",
         desc="Device kept 10 years (two battery replacements, one SSD upgrade).",
         overrides={"service_years": 10, "battery_replacements": 2, "ssd_upgrades": 1}),

    dict(id="SC09", name="Replace battery instead of laptop",
         desc="Battery fails at year 4; it is replaced and the laptop runs to 7 years.",
         overrides={"service_years": 7, "battery_replacements": 1,
                    "repair_transport_km": 0}),  # modular self-repair

    dict(id="SC10", name="Replace display instead of laptop",
         desc="Display fails at year 4; it is replaced and the laptop runs to 7 years.",
         overrides={"service_years": 7, "display_replacements": 1,
                    "repair_transport_km": 0}),

    dict(id="SC11", name="Repairable modular design",
         desc="Fully modular: self-repair (no repair transport), high repair success, "
              "battery + keyboard replaced over an 8-year life.",
         overrides={"service_years": 8, "battery_replacements": 1,
                    "keyboard_replacements": 1, "repair_transport_km": 0,
                    "repair_success_rate": 0.97}),

    dict(id="SC12", name="Refurbished second life",
         desc="5-year first life, then refurbished and used by a second user for 3 more years. "
              "Delivered service = 8 years.",
         overrides={"refurbished": 1, "second_life_years": 3,
                    "battery_replacements": 1}),

    dict(id="SC13", name="Air-freighted laptop",
         desc="100% air freight. DEFRA 2025: air is ~37x sea per tonne-km.",
         overrides={"air_share": 1.0}),

    dict(id="SC14", name="Sea-freighted laptop",
         desc="100% sea freight, no air.",
         overrides={"air_share": 0.0}),

    dict(id="SC15", name="Renewable-electricity use phase",
         desc="Used on a 100% renewable supply contract (0.03 kg CO2e/kWh).",
         overrides={"use_grid": "renewable_contract"}),

    dict(id="SC16", name="Carbon-intensive use phase",
         desc="Used on a coal-heavy grid (Poland, 0.70 kg CO2e/kWh).",
         overrides={"use_grid": "poland"}),

    dict(id="SC17", name="High recycling",
         desc="90% collection, 80% of collected mass to material recycling.",
         overrides={"collection_rate": 0.90, "recycling_rate": 0.80,
                    "incineration_rate": 0.15, "landfill_rate": 0.05}),

    dict(id="SC18", name="Low collection and recycling",
         desc="20% collection, 10% recycling. Most devices are lost to landfill/informal streams.",
         overrides={"collection_rate": 0.20, "recycling_rate": 0.10,
                    "incineration_rate": 0.30, "landfill_rate": 0.60}),

    dict(id="SC19", name="Best realistic eco-design",
         desc="Everything achievable stacked: 90% recycled Al, renewable manufacturing, "
              "lighter build, sea freight only, renewable use-phase grid, 10-year modular life "
              "with repairs, high recycling. All levers stay inside their allowed ranges.",
         overrides={"recycled_al_content": 0.90, "recycled_plastic_content": 0.90,
                    "renewable_share_mfg": 0.90, "chassis_mass": 0.250,
                    "packaging_mass": 0.250, "packaging_recycled_content": 1.0,
                    "air_share": 0.0, "use_grid": "renewable_contract",
                    "service_years": 10, "battery_replacements": 2, "ssd_upgrades": 1,
                    "repair_transport_km": 0, "repair_success_rate": 0.97,
                    "collection_rate": 0.90, "recycling_rate": 0.80,
                    "incineration_rate": 0.15, "landfill_rate": 0.05}),

    dict(id="SC20", name="Worst realistic configuration",
         desc="Primary aluminium, coal-heavy manufacturing, 100% air freight, coal-heavy "
              "use grid, 3-year life, no repair, almost no recycling.",
         overrides={"recycled_al_content": 0.0, "recycled_plastic_content": 0.0,
                    "renewable_share_mfg": 0.0, "chassis_mass": 0.420,
                    "air_share": 1.0, "use_grid": "poland", "annual_kwh": 45.0,
                    "service_years": 3, "collection_rate": 0.10, "recycling_rate": 0.05,
                    "incineration_rate": 0.25, "landfill_rate": 0.70,
                    "claim_recycling_credit": 0}),
]


class ScenarioEngine:
    def __init__(self, engine: LCAEngine | None = None):
        self.engine = engine or LCAEngine()

    def run_one(self, scenario_id: str) -> LCAResult:
        sc = self.get(scenario_id)
        return self.engine.run(sc["overrides"])

    def get(self, scenario_id: str) -> Dict[str, Any]:
        for s in SCENARIOS:
            if s["id"] == scenario_id:
                return s
        raise KeyError(scenario_id)

    def run_all(self) -> List[Dict[str, Any]]:
        """Runs every scenario. Returns comparison rows (all values COMPUTED)."""
        base = self.engine.run({})
        rows = []
        for sc in SCENARIOS:
            r = self.engine.run(sc["overrides"])
            rows.append({
                "scenario_id": sc["id"],
                "scenario": sc["name"],
                "total_kgco2e": round(r.total, 2),
                "per_service_year": round(r.per_service_year, 2),
                "delivered_years": r.delivered_service_years,
                "vs_baseline_pct": round((r.total - base.total) / base.total * 100, 1),
                "per_year_vs_baseline_pct": round(
                    (r.per_service_year - base.per_service_year) / base.per_service_year * 100, 1),
                "materials": round(r.stages["materials"], 2),
                "manufacturing": round(r.stages["manufacturing"], 2),
                "assembly": round(r.stages["assembly"], 2),
                "packaging": round(r.stages["packaging"], 2),
                "transport": round(r.stages["transport"], 2),
                "use": round(r.stages["use"], 2),
                "repair": round(r.stages["repair"], 2),
                "refurbishment": round(r.stages["refurbishment"], 2),
                "end_of_life": round(r.stages["end_of_life"], 2),
                "manufacturing_share_pct": round(r.manufacturing_share * 100, 1),
                "use_share_pct": round(r.use_share * 100, 1),
                "top_stage": r.top_stage()[0],
                "warnings": " | ".join(r.warnings) if r.warnings else "",
                "description": sc["desc"],
            })
        return rows

    def to_csv(self, path: str | None = None) -> str:
        rows = self.run_all()
        path = path or os.path.join(DATA, "scenario_inputs.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        return path


if __name__ == "__main__":
    se = ScenarioEngine()
    rows = se.run_all()
    print(f"{'ID':5s} {'Scenario':34s} {'Total':>8s} {'/yr':>7s} {'yrs':>4s} {'vs base':>9s}")
    print("-" * 74)
    for r in rows:
        print(f"{r['scenario_id']:5s} {r['scenario'][:34]:34s} "
              f"{r['total_kgco2e']:8.1f} {r['per_service_year']:7.1f} "
              f"{r['delivered_years']:4.0f} {r['per_year_vs_baseline_pct']:+8.1f}%")
    p = se.to_csv()
    print(f"\nwrote {p}")
    best = min(rows, key=lambda r: r["per_service_year"])
    worst = max(rows, key=lambda r: r["per_service_year"])
    print(f"\nBEST  per service year: {best['scenario']} = {best['per_service_year']} kg/yr")
    print(f"WORST per service year: {worst['scenario']} = {worst['per_service_year']} kg/yr")
    print(f"Spread: {worst['per_service_year']/best['per_service_year']:.1f}x")
