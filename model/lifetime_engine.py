"""
EcoTwin LCA - lifetime-extension engine.

Quantifies the effect of keeping a laptop longer, and answers the harder question:
"at what point does replacing with a more efficient laptop beat continued use?"
"""
from __future__ import annotations

from typing import Dict, List, Any

from .lca_engine import LCAEngine


class LifetimeEngine:
    def __init__(self, engine: LCAEngine | None = None):
        self.engine = engine or LCAEngine()

    def curve(self, years_range=range(2, 11),
              params: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
        """Impact vs service life. The core 'extend the life' evidence."""
        rows = []
        for y in years_range:
            p = dict(params or {})
            p["service_years"] = y
            # realistic repair burden: a battery roughly every 4 years beyond year 4
            p.setdefault("battery_replacements", max(0, int((y - 1) // 4)))
            r = self.engine.run(p)
            emb = (r.stages["materials"] + r.stages["manufacturing"]
                   + r.stages["assembly"] + r.stages["packaging"] + r.stages["transport"])
            rows.append({
                "service_years": y,
                "total_kgco2e": round(r.total, 2),
                "per_service_year": round(r.per_service_year, 2),
                "embodied": round(emb, 2),
                "embodied_per_year": round(emb / y, 2),
                "use": round(r.stages["use"], 2),
                "repair": round(r.stages["repair"], 2),
                "end_of_life": round(r.stages["end_of_life"], 2),
                "battery_replacements": p["battery_replacements"],
            })
        return rows

    def extension_benefit(self, from_years: int, to_years: int,
                          params: Dict[str, Any] | None = None) -> Dict[str, Any]:
        """
        Benefit of extending from A to B years.

        Compared on a PER SERVICE YEAR basis (functional equivalence): a laptop kept
        3 years and a laptop kept 7 years do not deliver the same service, so totals
        are not comparable - only impact per delivered year is.
        """
        c = {r["service_years"]: r for r in self.curve(range(2, 11), params)}
        a, b = c[from_years], c[to_years]
        saving_per_year = a["per_service_year"] - b["per_service_year"]
        return {
            "from_years": from_years,
            "to_years": to_years,
            "per_year_before": a["per_service_year"],
            "per_year_after": b["per_service_year"],
            "saving_per_service_year": round(saving_per_year, 2),
            "saving_pct": round(saving_per_year / a["per_service_year"] * 100, 1),
            "total_before": a["total_kgco2e"],
            "total_after": b["total_kgco2e"],
            "extra_repair_burden": round(b["repair"] - a["repair"], 2),
            "extra_use_burden": round(b["use"] - a["use"], 2),
            "embodied_amortisation": (
                f"{a['embodied_per_year']:.1f} -> {b['embodied_per_year']:.1f} kg CO2e/yr"),
            "note": ("Extending life spreads the (dominant) manufacturing burden over more "
                     "delivered years. The extra use-phase and repair burden is far smaller "
                     "than the embodied impact saved."),
        }

    def replacement_break_even(self, efficiency_gain: float = 0.15,
                               params: Dict[str, Any] | None = None) -> Dict[str, Any]:
        """
        When does replacing with a MORE EFFICIENT laptop beat keeping the old one?

        Keeping: you pay the old laptop's electricity.
        Replacing: you pay a NEW laptop's embodied impact, then lower electricity.
        Break-even = embodied_new / annual_electricity_saving.
        """
        p = dict(params or {})
        r = self.engine.run(p)
        emb_new = (r.stages["materials"] + r.stages["manufacturing"] + r.stages["assembly"]
                   + r.stages["packaging"] + r.stages["transport"])
        annual_kwh = float(r.inputs.get("annual_kwh", 28.0))
        grid = r.inputs.get("use_grid", "eu_average")
        gf = self.engine.ref.grid_factor(grid if grid in self.engine.ref.grids else "eu_average")
        annual_saving = annual_kwh * efficiency_gain * gf
        be = emb_new / annual_saving if annual_saving > 1e-9 else float("inf")
        return {
            "efficiency_gain": efficiency_gain,
            "new_laptop_embodied": round(emb_new, 2),
            "annual_electricity_saving_kgco2e": round(annual_saving, 3),
            "break_even_years": round(be, 1) if be != float("inf") else float("inf"),
            "verdict": (
                "Replacing an otherwise-working laptop for efficiency alone is NOT justified: "
                f"the new device's embodied impact ({emb_new:.0f} kg CO2e) would take "
                f"{be:.0f} years of electricity savings to pay back - far longer than a laptop lasts."
                if be > 10 else
                "Replacement could pay back within a typical service life - check the assumptions."),
            "caveat": ("Assumes the old laptop still meets the user's needs. If it cannot run "
                       "required software, the functional unit is no longer satisfied and this "
                       "comparison does not apply."),
        }


class CircularityEngine:
    """Refurbishment, second life, reuse and recovery."""

    def __init__(self, engine: LCAEngine | None = None):
        self.engine = engine or LCAEngine()

    def second_life(self, first_life: int = 5, second_life: int = 3,
                    params: Dict[str, Any] | None = None) -> Dict[str, Any]:
        base_p = dict(params or {})
        base_p["service_years"] = first_life
        linear = self.engine.run(base_p)

        circ_p = dict(base_p)
        circ_p.update({"refurbished": 1, "second_life_years": second_life,
                       "battery_replacements": 1})
        circular = self.engine.run(circ_p)

        return {
            "linear_total": round(linear.total, 2),
            "linear_years": linear.delivered_service_years,
            "linear_per_year": round(linear.per_service_year, 2),
            "circular_total": round(circular.total, 2),
            "circular_years": circular.delivered_service_years,
            "circular_per_year": round(circular.per_service_year, 2),
            "refurbishment_impact": round(circular.stages["refurbishment"], 2),
            "repair_impact": round(circular.stages["repair"], 2),
            "saving_per_service_year": round(
                linear.per_service_year - circular.per_service_year, 2),
            "saving_pct": round(
                (linear.per_service_year - circular.per_service_year)
                / linear.per_service_year * 100, 1),
            "interpretation": (
                f"A second user extends delivered service from {first_life} to "
                f"{first_life + second_life} years for only "
                f"{round(circular.total - linear.total, 1)} kg CO2e of extra impact "
                f"(refurbishment + a new battery). The manufacturing burden - which dominates - "
                f"is spread over {second_life} more years of use."),
        }

    def recovery_sweep(self, params: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
        """How much does end-of-life recovery actually move the needle?"""
        rows = []
        for coll, rec, label in [
            (0.10, 0.05, "Almost none (informal disposal)"),
            (0.35, 0.25, "Low (global average-ish)"),
            (0.55, 0.40, "Baseline (EU WEEE)"),
            (0.75, 0.60, "Good"),
            (0.95, 0.85, "Best case (near-full recovery)"),
        ]:
            p = dict(params or {})
            p.update({"collection_rate": coll, "recycling_rate": rec,
                      "incineration_rate": max(0.0, 0.9 - rec), "landfill_rate": 0.10})
            r = self.engine.run(p)
            rows.append({
                "label": label,
                "collection_rate": coll,
                "recycling_rate": rec,
                "end_of_life_kgco2e": round(r.stages["end_of_life"], 2),
                "total_kgco2e": round(r.total, 2),
                "per_service_year": round(r.per_service_year, 2),
            })
        return rows


if __name__ == "__main__":
    le = LifetimeEngine()
    print("LIFETIME CURVE (impact per delivered service year)")
    print(f"{'yrs':>4s} {'total':>8s} {'per-yr':>8s} {'embodied/yr':>12s} {'use':>7s} {'repair':>7s}")
    print("-" * 52)
    for r in le.curve():
        print(f"{r['service_years']:4d} {r['total_kgco2e']:8.1f} {r['per_service_year']:8.1f} "
              f"{r['embodied_per_year']:12.1f} {r['use']:7.1f} {r['repair']:7.1f}")

    print("\nEXTENSION BENEFITS")
    for a, b in [(3, 5), (5, 7), (5, 10)]:
        e = le.extension_benefit(a, b)
        print(f"  {a} -> {b} yr: {e['per_year_before']:.1f} -> {e['per_year_after']:.1f} "
              f"kg/yr  (saving {e['saving_pct']:.1f}%)")

    print("\nREPLACE-FOR-EFFICIENCY BREAK-EVEN")
    for g in (0.15, 0.30, 0.50):
        b = le.replacement_break_even(g)
        print(f"  {g*100:.0f}% more efficient new laptop -> "
              f"break-even {b['break_even_years']} years")

    ce = CircularityEngine()
    print("\nSECOND LIFE (5 yr first life + 3 yr second user)")
    s = ce.second_life()
    print(f"  linear:   {s['linear_total']:.1f} kg over {s['linear_years']:.0f} yr "
          f"= {s['linear_per_year']:.1f} kg/yr")
    print(f"  circular: {s['circular_total']:.1f} kg over {s['circular_years']:.0f} yr "
          f"= {s['circular_per_year']:.1f} kg/yr   (saving {s['saving_pct']:.1f}%)")

    print("\nEND-OF-LIFE RECOVERY SWEEP")
    for r in ce.recovery_sweep():
        print(f"  {r['label']:32s} EoL {r['end_of_life_kgco2e']:6.2f}  "
              f"total {r['total_kgco2e']:7.2f}")
