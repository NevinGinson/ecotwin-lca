"""
EcoTwin LCA - repair-vs-replace decision engine.

Answers: "Should this laptop be repaired or replaced, from a life-cycle impact view?"

METHOD (documented, and the avoided-burden logic is made explicit rather than hidden):

  REPAIR path
    impact_repair = new component production
                  + repair logistics + repair energy
                  + use-phase of the EXISTING laptop over the extended years
    (divided by repair success rate: a failed repair still costs impact but delivers
     no service)

  REPLACE path
    impact_replace = full embodied impact of a NEW laptop
                   + use-phase of the NEW laptop over its lifetime
                   - the residual value of the old laptop is NOT credited (it is scrapped)
    The new laptop may be MORE EFFICIENT, which is the honest counter-argument to
    "always repair". We model that with an efficiency-gain parameter.

  Both paths must deliver the SAME SERVICE to be comparable (ISO 14044 functional
  equivalence). We therefore compare over a COMMON service horizon and express
  results per service year.

  BREAK-EVEN
    The number of additional service years the repaired laptop must deliver before
    repairing beats replacing. Below that, replacement (with a more efficient device)
    can genuinely be better - a result the tool must be honest enough to show.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, Any

from .lca_engine import LCAEngine, _num

# Which BOM component each failure maps to
FAILURE_COMPONENTS = {
    "battery": "C08",
    "display": "C03",
    "keyboard": "C09",
    "ssd": "C07",
    "mainboard": "C04",
}

# Typical additional service life unlocked by fixing each part (ASSUMPTION A-01 family).
# These are model assumptions with ranges, flagged in the UI.
DEFAULT_EXTENSION_YEARS = {
    "battery": 2.0,
    "display": 3.0,
    "keyboard": 3.0,
    "ssd": 3.0,
    "mainboard": 3.0,
}


@dataclass
class RepairDecision:
    failed_component: str
    current_age_years: float
    extension_years: float
    repair_impact: float
    replace_impact: float
    avoided_manufacturing: float
    additional_use_impact: float
    repair_per_service_year: float
    replace_per_service_year: float
    break_even_years: float
    recommendation: str
    margin_pct: float
    uncertainty_low: float
    uncertainty_high: float
    warnings: list

    def to_dict(self):
        return asdict(self)


class RepairReplaceEngine:
    def __init__(self, engine: LCAEngine | None = None):
        self.engine = engine or LCAEngine()

    # ------------------------------------------------------------------ helpers
    def embodied_of_new_laptop(self, params: Dict[str, Any] | None = None) -> float:
        """Embodied (cradle-to-gate + distribution) impact of a NEW laptop."""
        r = self.engine.run(params or {})
        return (r.stages["materials"] + r.stages["manufacturing"] + r.stages["assembly"]
                + r.stages["packaging"] + r.stages["transport"])

    def component_production_impact(self, failure: str,
                                    params: Dict[str, Any] | None = None) -> float:
        """Impact of manufacturing ONE replacement component, at the current design."""
        p = self.engine.ref.default_inputs()
        if params:
            p.update(params)
        _, _, comps = self.engine.materials_and_manufacturing(p)
        cid = FAILURE_COMPONENTS[failure]
        return comps.get(cid, 0.0)

    # ------------------------------------------------------------------ decision
    def decide(self,
               failed_component: str,
               current_age_years: float = 4.0,
               extension_years: float | None = None,
               new_laptop_efficiency_gain: float = 0.15,
               replacement_lifetime: float = 5.0,
               repair_success_rate: float = 0.90,
               repair_transport_km: float = 200.0,
               annual_kwh: float = 28.0,
               grid: str = "eu_average",
               avoided_replacement_factor: float = 0.80,
               params: Dict[str, Any] | None = None) -> RepairDecision:
        """
        new_laptop_efficiency_gain : fraction less electricity the NEW laptop uses
                                     (0.15 = 15% more efficient). This is the honest
                                     argument FOR replacement.
        avoided_replacement_factor : how much of a new laptop's production is genuinely
                                     avoided by repairing (rebound effects mean it is < 1).
        """
        if failed_component not in FAILURE_COMPONENTS:
            raise ValueError(f"unknown component '{failed_component}'")

        warnings = []
        ext = extension_years if extension_years is not None \
            else DEFAULT_EXTENSION_YEARS[failed_component]

        gf = self.engine.ref.grid_factor(grid if grid in self.engine.ref.grids else "eu_average")
        tf_road = self.engine.ref.transport_factor("road")

        # ---------------- REPAIR path -----------------------------------------
        comp_prod = self.component_production_impact(failed_component, params)
        logistics = (0.5 / 1000.0) * repair_transport_km * tf_road   # ~0.5 kg parcel
        repair_energy = 0.5 * gf
        succ = max(0.01, min(1.0, repair_success_rate))
        repair_fixed = (comp_prod + logistics + repair_energy) / succ

        # the repaired (older, less efficient) laptop keeps drawing its original power
        repair_use = annual_kwh * ext * gf
        repair_total = repair_fixed + repair_use

        # ---------------- REPLACE path ----------------------------------------
        new_embodied = self.embodied_of_new_laptop(params)
        # only the fraction genuinely avoided counts as a burden of NOT repairing
        effective_new_embodied = new_embodied * avoided_replacement_factor
        new_annual_kwh = annual_kwh * (1.0 - new_laptop_efficiency_gain)
        # compare over the SAME horizon (the extension years) for functional equivalence
        replace_use = new_annual_kwh * ext * gf
        replace_total = effective_new_embodied + replace_use

        # ---------------- diagnostics -----------------------------------------
        avoided_manufacturing = effective_new_embodied
        # extra use-phase burden of keeping the OLD, less efficient machine
        additional_use_impact = repair_use - replace_use   # > 0 if old device is thirstier

        repair_pspy = repair_total / ext if ext > 0 else float("inf")
        replace_pspy = replace_total / ext if ext > 0 else float("inf")

        # ---------------- BREAK-EVEN ------------------------------------------
        # Repair wins while:  repair_fixed + kWh_old*t*gf  <  new_embodied_eff + kWh_new*t*gf
        # The efficiency penalty of the old machine per year:
        annual_penalty = (annual_kwh - new_annual_kwh) * gf     # >= 0
        if annual_penalty <= 1e-9:
            # the old machine is no thirstier -> repair always wins once it is cheaper up-front
            break_even = 0.0 if repair_fixed <= effective_new_embodied else float("inf")
        else:
            # years at which the two paths cross
            break_even = (effective_new_embodied - repair_fixed) / annual_penalty
            break_even = max(0.0, break_even)

        # ---------------- recommendation --------------------------------------
        if repair_total < replace_total:
            rec = "REPAIR"
            margin = (replace_total - repair_total) / replace_total * 100
        else:
            rec = "REPLACE"
            margin = (repair_total - replace_total) / repair_total * 100

        # ---------------- uncertainty (component impact +/-25%, per source register)
        lo_repair = ((comp_prod * 0.75 + logistics + repair_energy) / succ) + repair_use
        hi_repair = ((comp_prod * 1.25 + logistics + repair_energy) / succ) + repair_use
        unc_low = lo_repair - replace_total
        unc_high = hi_repair - replace_total

        # ---------------- warnings --------------------------------------------
        if failed_component == "mainboard":
            warnings.append(
                "A mainboard is the largest single component impact - replacing it approaches "
                "the embodied cost of a new laptop. This is the case where 'repair' is least obvious.")
        if avoided_replacement_factor >= 0.95:
            warnings.append(
                "Avoided-replacement factor near 1.0 assumes repairing PERFECTLY prevents a new "
                "laptop being built. Rebound and market effects mean this is optimistic (A-07).")
        if new_laptop_efficiency_gain > 0.30:
            warnings.append(
                "A >30% efficiency gain for the new device is aggressive; recent laptop "
                "generations improve far less than that.")
        if ext < 1.0:
            warnings.append("Extension under 1 year: repair rarely pays back environmentally.")
        if (unc_low < 0 < unc_high):
            warnings.append(
                "UNCERTAINTY SPANS ZERO: with +/-25% on the component impact, the recommendation "
                "could flip. Treat this as a close call, not a clear answer.")
        warnings.append(
            f"Service-life extension of {ext:.1f} yr is a model ASSUMPTION (A-01), not measured data.")

        return RepairDecision(
            failed_component=failed_component,
            current_age_years=current_age_years,
            extension_years=ext,
            repair_impact=round(repair_total, 2),
            replace_impact=round(replace_total, 2),
            avoided_manufacturing=round(avoided_manufacturing, 2),
            additional_use_impact=round(additional_use_impact, 2),
            repair_per_service_year=round(repair_pspy, 2),
            replace_per_service_year=round(replace_pspy, 2),
            break_even_years=round(break_even, 2) if break_even != float("inf") else float("inf"),
            recommendation=rec,
            margin_pct=round(margin, 1),
            uncertainty_low=round(unc_low, 2),
            uncertainty_high=round(unc_high, 2),
            warnings=warnings,
        )

    def decide_all(self, **kw) -> Dict[str, RepairDecision]:
        return {c: self.decide(c, **kw) for c in FAILURE_COMPONENTS}


if __name__ == "__main__":
    rr = RepairReplaceEngine()
    print("REPAIR vs REPLACE  (laptop aged 4 yr, new device 15% more efficient,")
    print("                    avoided-replacement factor 0.80)\n")
    hdr = f"{'Failure':10s} {'Repair':>8s} {'Replace':>9s} {'Break-even':>11s} {'Verdict':>9s} {'Margin':>8s}"
    print(hdr)
    print("-" * len(hdr))
    for comp in FAILURE_COMPONENTS:
        d = rr.decide(comp)
        be = "never" if d.break_even_years == float("inf") else f"{d.break_even_years:.1f} yr"
        print(f"{comp:10s} {d.repair_impact:8.1f} {d.replace_impact:9.1f} "
              f"{be:>11s} {d.recommendation:>9s} {d.margin_pct:7.1f}%")

    print("\nSensitivity: what if the new laptop were 40% more efficient?")
    for comp in ("battery", "mainboard"):
        d = rr.decide(comp, new_laptop_efficiency_gain=0.40)
        print(f"  {comp:10s} -> {d.recommendation} (margin {d.margin_pct:.1f}%)")
