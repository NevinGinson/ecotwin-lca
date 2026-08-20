"""
EcoTwin LCA - core calculation engine.

A streamlined comparative LCA and eco-design decision-support model based on
publicly available data. NOT a certified ISO 14040/14044 study (see LIMITATIONS.md).

Functional unit : provision of one functional laptop for N years of service
                  (default 5; user-variable 2-10).
System boundary : cradle-to-grave (materials -> manufacturing -> distribution ->
                  use -> repair/refurbishment/second life -> end of life).
Indicator       : climate change, GWP100 (kg CO2e). Version 1 is climate-focused.

DOUBLE-COUNTING CONTROL
-----------------------
Electronics manufacturing impact is NOT computed as mass x material factor -- that
badly underestimates semiconductors. Instead each component carries an ANCHORED
manufacturing impact derived from a published 14-inch laptop PCF component split
(Dell Pro 14 Plus PB14250, 2025). Material factors are used ONLY to compute the
*delta* when the user changes a material-dominated component (chassis, plastics,
packaging), and to compute recycling credits. Components whose material factor is
0.0 in material_factors.csv are anchored-only and are never mass-driven.

Rules enforced:
  * material production and component manufacturing are never both charged
  * assembly energy is charged separately from component manufacturing
  * a replaced component charges NEW component production once, in the repair stage
  * recycling burdens and credits are netted in one place (end_of_life)
  * second-life service years are added to delivered service, not to impact
"""
from __future__ import annotations

import csv
import os
from dataclasses import dataclass, field, asdict
from typing import Dict, Any

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")

STAGES = ["materials", "manufacturing", "assembly", "packaging", "transport",
          "use", "repair", "refurbishment", "end_of_life"]


# ---------------------------------------------------------------- data loading
def _load(name: str) -> list:
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _num(x, default=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


class ReferenceData:
    """Loads the CSV reference tables once."""

    def __init__(self):
        self.bom = _load("bill_of_materials.csv")
        self.materials = {r["material"]: r for r in _load("material_factors.csv")}
        self.grids = {r["grid"]: r for r in _load("electricity_factors.csv")}
        self.transport = {r["mode"]: r for r in _load("transport_factors.csv")}
        self.recycling = {r["route"]: r for r in _load("recycling_factors.csv")}
        self.inputs = {r["input_id"]: r for r in _load("baseline_inputs.csv")}
        self.sources = {r["source_id"]: r for r in _load("source_register.csv")}

    # convenience accessors
    def grid_factor(self, grid: str) -> float:
        return _num(self.grids[grid]["gwp_kgco2e_per_kwh"])

    def transport_factor(self, mode: str) -> float:
        return _num(self.transport[mode]["gwp_kgco2e_per_tonne_km"])

    def material_gwp(self, material: str, recycled_fraction: float = 0.0) -> float:
        """Blended material factor: primary and recycled, by recycled fraction."""
        m = self.materials[material]
        prim = _num(m["gwp_kgco2e_per_kg"])
        rec = _num(m["recycled_gwp_kgco2e_per_kg"])
        f = _clamp(recycled_fraction, 0.0, 1.0)
        return prim * (1.0 - f) + rec * f

    def component(self, cid: str) -> dict:
        for r in self.bom:
            if r["component_id"] == cid:
                return r
        raise KeyError(cid)

    def default_inputs(self) -> Dict[str, Any]:
        out = {}
        for k, r in self.inputs.items():
            d = r["default"]
            try:
                out[k] = float(d)
                if out[k].is_integer() and r["unit"] in ("count", "boolean", "GB", "Wh", "inch", "years"):
                    out[k] = int(out[k])
            except ValueError:
                out[k] = d  # categorical (e.g. "aluminium", "eu_average")
        return out


# ---------------------------------------------------------------- validation
class ValidationError(ValueError):
    pass


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def validate_inputs(p: Dict[str, Any]) -> None:
    """Reject physically impossible configurations (tested in tests/test_edge_cases.py)."""
    if _num(p.get("service_years", 5)) <= 0:
        raise ValidationError("service_years must be > 0")
    if _num(p.get("service_years", 5)) > 20:
        raise ValidationError("service_years above 20 is not modelled")
    for frac in ("recycled_al_content", "recycled_plastic_content", "packaging_recycled_content",
                 "renewable_share_mfg", "air_share", "repair_success_rate",
                 "collection_rate", "recycling_rate", "incineration_rate", "landfill_rate",
                 "avoided_replacement_factor"):
        v = _num(p.get(frac, 0.0))
        if v < 0.0 or v > 1.0:
            raise ValidationError(f"{frac} must be between 0 and 1 (got {v})")
    for mass in ("chassis_mass", "battery_mass", "packaging_mass"):
        if _num(p.get(mass, 0.0)) < 0.0:
            raise ValidationError(f"{mass} must be >= 0")
    eol_sum = (_num(p.get("recycling_rate", 0)) + _num(p.get("incineration_rate", 0))
               + _num(p.get("landfill_rate", 0)))
    if eol_sum > 1.0 + 1e-9:
        raise ValidationError(
            f"recycling + incineration + landfill must not exceed 1.0 (got {eol_sum:.3f})")
    for cnt in ("battery_replacements", "display_replacements", "keyboard_replacements",
                "ssd_upgrades", "ram_upgrades", "mainboard_replacements"):
        if _num(p.get(cnt, 0)) < 0:
            raise ValidationError(f"{cnt} must be >= 0")
    if _num(p.get("second_life_years", 0)) < 0:
        raise ValidationError("second_life_years must be >= 0")


# ---------------------------------------------------------------- result object
@dataclass
class LCAResult:
    stages: Dict[str, float] = field(default_factory=dict)
    components: Dict[str, float] = field(default_factory=dict)
    total: float = 0.0
    delivered_service_years: float = 5.0
    per_service_year: float = 0.0
    per_operating_hour: float = 0.0
    inputs: Dict[str, Any] = field(default_factory=dict)
    warnings: list = field(default_factory=list)

    def to_dict(self):
        return asdict(self)

    @property
    def manufacturing_share(self) -> float:
        emb = (self.stages.get("materials", 0) + self.stages.get("manufacturing", 0)
               + self.stages.get("assembly", 0) + self.stages.get("packaging", 0))
        return emb / self.total if self.total else 0.0

    @property
    def use_share(self) -> float:
        return self.stages.get("use", 0) / self.total if self.total else 0.0

    def top_component(self):
        if not self.components:
            return (None, 0.0)
        return max(self.components.items(), key=lambda kv: kv[1])

    def top_stage(self):
        pos = {k: v for k, v in self.stages.items() if v > 0}
        if not pos:
            return (None, 0.0)
        return max(pos.items(), key=lambda kv: kv[1])


# ---------------------------------------------------------------- the engine
class LCAEngine:
    """Transparent cradle-to-grave engine. Every equation is visible below."""

    # capacity scaling exponent for semiconductors: impact scales sub-linearly with
    # capacity (density improvements). 0.7 is an ASSUMPTION (A-05) with range 0.5-1.0.
    SEMI_SCALING_EXPONENT = 0.7

    # Reference capacities of the ANCHOR product (Dell Pro 14 Plus PB14250, S01).
    # The published shares (S04/S05) correspond to THESE capacities, so scaling must
    # be relative to them -- not to the EcoTwin baseline.
    REF_SSD_GB = 256
    REF_RAM_GB = 16
    REF_DISPLAY_IN = 14
    REF_BATTERY_WH = 55

    # components that are ANCHORED (impact from published PCF split, not mass x factor)
    ANCHORED = {"C03", "C04", "C05", "C06", "C07", "C08", "C12", "C13", "C14",
                "C15", "C18"}
    # components whose impact IS material-driven (redesign levers act via material factors)
    MATERIAL_DRIVEN = {"C01", "C02", "C09", "C10", "C11", "C16", "C17"}
    PACKAGING = {"C19", "C20"}

    def __init__(self, ref: ReferenceData | None = None):
        self.ref = ref or ReferenceData()
        self._fab_uplift = self._calibrate_fabrication_uplift()

    # ---------------------------------------------------------------- helpers
    def _anchored(self, cid: str) -> float:
        return _num(self.ref.component(cid)["manufacturing_impact"])

    def _calibrate_fabrication_uplift(self) -> Dict[str, float]:
        """
        FABRICATION UPLIFT (documented in METHODOLOGY.md, ASSUMPTION A-09).

        A cradle-to-gate MATERIAL factor (e.g. IAI aluminium, 15.1 kg CO2e/kg) covers
        production of the metal -- it does NOT cover turning that metal into a finished
        laptop part: CNC machining, forming, anodising, surface finish, and the scrap
        generated in doing so. For a machined aluminium unibody this is a large share.

        We therefore calibrate, per material-driven component, an uplift factor:

            uplift = anchored_component_impact / raw_material_impact_at_baseline

        This makes the baseline reconcile EXACTLY with the published PCF anchor, while
        still letting redesign levers (material choice, recycled content, mass) flow
        through the material factor. The uplift is held constant during redesign, i.e.
        we assume the fabrication route does not change.

        Limitation: the uplift is a calibration, not an independent measurement. It is
        reported transparently in the app's Data Quality page.
        """
        uplift: Dict[str, float] = {}
        defaults = self.ref.default_inputs()
        for row in self.ref.bom:
            cid = row["component_id"]
            if cid not in self.MATERIAL_DRIVEN:
                continue
            mass = _num(row["mass_kg"])
            mat = row["material"]
            if cid == "C01":
                rec = _num(defaults.get("recycled_al_content", 0.0))
            elif mat in ("abs_plastic", "ldpe_plastic"):
                rec = _num(defaults.get("recycled_plastic_content", 0.0))
            else:
                rec = 0.0
            raw = mass * self.ref.material_gwp(mat, rec)
            anchored = self._anchored(cid)
            uplift[cid] = (anchored / raw) if raw > 1e-9 else 1.0
        return uplift

    # ---------------------------------------------------------------- stages
    def materials_and_manufacturing(self, p) -> tuple[float, float, Dict[str, float]]:
        """
        Returns (materials_impact, manufacturing_impact, per-component dict).

        materials      = material-driven components (chassis, plastics, metals):
                         mass x blended material factor
        manufacturing  = anchored electronics components from the published PCF split,
                         scaled by the user's design levers
        """
        comps: Dict[str, float] = {}
        materials = 0.0
        manufacturing = 0.0

        ren = _clamp(_num(p.get("renewable_share_mfg", 0.0)), 0, 1)
        # a renewable manufacturing grid reduces the *energy-driven* part of component
        # manufacturing. Electronics manufacturing is ~60% electricity-driven (ASSUMPTION A-08).
        elec_intensity_of_mfg = 0.60
        grid_base = self.ref.grid_factor("china")
        grid_used = grid_base * (1 - ren) + self.ref.grid_factor("renewable_contract") * ren
        mfg_energy_scale = 1.0 - elec_intensity_of_mfg * (1.0 - grid_used / grid_base)

        for row in self.ref.bom:
            cid = row["component_id"]
            if cid in self.PACKAGING:
                continue
            mass = _num(row["mass_kg"])
            mat = row["material"]

            if cid in self.MATERIAL_DRIVEN:
                # ---- material-driven: mass x blended factor -------------------
                if cid == "C01":  # chassis
                    mat = p.get("chassis_material", "aluminium")
                    mass = _num(p.get("chassis_mass", mass))
                    rec = _num(p.get("recycled_al_content", 0.0)) if mat == "aluminium" \
                        else _num(p.get("recycled_plastic_content", 0.0))
                elif mat in ("abs_plastic", "ldpe_plastic"):
                    rec = _num(p.get("recycled_plastic_content", 0.0))
                else:
                    rec = 0.0
                # material production x fabrication uplift (machining/forming/finishing)
                impact = mass * self.ref.material_gwp(mat, rec) * self._fab_uplift.get(cid, 1.0)
                materials += impact

            elif cid in self.ANCHORED:
                # ---- anchored electronics, scaled by design levers ------------
                # scaling is relative to the ANCHOR product's specification (REF_*)
                impact = self._anchored(cid) * mfg_energy_scale
                if cid == "C04":  # mainboard
                    impact *= _num(p.get("mainboard_impact_scale", 1.0))
                elif cid == "C03":  # display: scales with AREA (size^2)
                    size = _num(p.get("display_size_in", self.REF_DISPLAY_IN))
                    impact *= (size / self.REF_DISPLAY_IN) ** 2
                elif cid == "C06":  # RAM
                    impact *= (_num(p.get("ram_gb", 16)) / self.REF_RAM_GB) ** self.SEMI_SCALING_EXPONENT
                elif cid == "C07":  # SSD - anchor product is 256 GB (S04)
                    impact *= (_num(p.get("ssd_gb", 512)) / self.REF_SSD_GB) ** self.SEMI_SCALING_EXPONENT
                elif cid == "C08":  # battery: scales linearly with capacity
                    impact *= _num(p.get("battery_capacity_wh", 55)) / self.REF_BATTERY_WH
                manufacturing += impact
            else:
                impact = 0.0

            comps[cid] = comps.get(cid, 0.0) + impact

        return materials, manufacturing, comps

    def assembly(self, p) -> float:
        """assembly impact = assembly energy x assembly grid factor."""
        kwh = _num(p.get("assembly_energy_kwh", 8.0))
        country = p.get("assembly_country", "china")
        base = self.ref.grid_factor(country if country in self.ref.grids else "china")
        ren = _clamp(_num(p.get("renewable_share_mfg", 0.0)), 0, 1)
        factor = base * (1 - ren) + self.ref.grid_factor("renewable_contract") * ren
        return kwh * factor

    def packaging(self, p) -> float:
        """Packaging = mass x blended material factor (cardboard-dominated)."""
        mass = _num(p.get("packaging_mass", 0.45))
        rec = _num(p.get("packaging_recycled_content", 0.6))
        # 0.4 kg cardboard : 0.05 kg plastic -> weight the blended factor by that split
        card_share, film_share = 0.889, 0.111
        f = (card_share * self.ref.material_gwp("cardboard", rec)
             + film_share * self.ref.material_gwp("ldpe_plastic", rec))
        return mass * f

    def shipped_mass(self, p) -> float:
        """Device + PSU + packaging, in kg."""
        device = sum(_num(r["mass_kg"]) for r in self.ref.bom
                     if r["component_id"] not in self.PACKAGING and r["component_id"] != "C18")
        # apply user chassis/battery mass overrides
        device += (_num(p.get("chassis_mass", 0.33)) - 0.33)
        device += (_num(p.get("battery_mass", 0.23)) - 0.23)
        psu = _num(self.ref.component("C18")["mass_kg"])
        pack = _num(p.get("packaging_mass", 0.45))
        return device + psu + pack

    def transport(self, p) -> float:
        """transport impact = mass(t) x distance(km) x mode factor, summed over modes."""
        t = self.shipped_mass(p) / 1000.0
        air_share = _clamp(_num(p.get("air_share", 0.05)), 0, 1)
        sea_km = _num(p.get("sea_km", 19000))
        road_km = _num(p.get("road_km", 800))
        rail_km = _num(p.get("rail_km", 0))
        # the long-haul leg is split between sea and air
        long_haul = sea_km
        imp = t * long_haul * (1 - air_share) * self.ref.transport_factor("sea")
        imp += t * long_haul * air_share * self.ref.transport_factor("air")
        imp += t * road_km * self.ref.transport_factor("road")
        imp += t * rail_km * self.ref.transport_factor("rail")
        return imp

    def use(self, p) -> float:
        """use impact = annual electricity x service years x grid factor."""
        kwh = _num(p.get("annual_kwh", 28.0))
        yrs = _num(p.get("service_years", 5))
        grid = p.get("use_grid", "eu_average")
        return kwh * yrs * self.ref.grid_factor(grid if grid in self.ref.grids else "eu_average")

    def repair(self, p, comps: Dict[str, float]) -> float:
        """
        repair impact = replacement component production
                      + repair transport
                      + repair energy
        The AVOIDED new-product impact is NOT credited here -- it is handled explicitly
        in the repair-vs-replace engine, to avoid embedding an optimistic credit in the
        baseline footprint. (Double-counting control.)
        """
        rep_map = {
            "battery_replacements": "C08",
            "display_replacements": "C03",
            "keyboard_replacements": "C09",
            "ssd_upgrades": "C07",
            "ram_upgrades": "C06",
            "mainboard_replacements": "C04",
        }
        total = 0.0
        n_events = 0
        for key, cid in rep_map.items():
            n = _num(p.get(key, 0))
            if n <= 0:
                continue
            n_events += n
            # charge NEW production of that component, at the current design's impact
            total += n * comps.get(cid, self._anchored(cid) if cid in self.ANCHORED else 0.0)

        if n_events == 0:
            return 0.0

        # repair logistics: round-trip parcel, ~0.5 kg shipping mass per event
        km = _num(p.get("repair_transport_km", 200))
        total += n_events * (0.5 / 1000.0) * km * self.ref.transport_factor("road")
        # repair energy (bench test, reimaging) - small
        total += n_events * 0.5 * self.ref.grid_factor("eu_average")

        # a failed repair still incurs the impact but delivers no service extension;
        # divide by success rate to reflect expected impact per successful repair
        succ = _clamp(_num(p.get("repair_success_rate", 0.9)), 0.01, 1.0)
        return total / succ

    def refurbishment(self, p) -> float:
        """refurbishment = inspection + cleaning + testing + logistics (ASSUMPTION A-03)."""
        if not _num(p.get("refurbished", 0)):
            return 0.0
        kwh = 5.0  # S35
        imp = kwh * self.ref.grid_factor("eu_average")
        imp += (self.shipped_mass(p) / 1000.0) * 500 * self.ref.transport_factor("road")
        return imp

    def end_of_life(self, p, comps: Dict[str, float]) -> float:
        """
        end_of_life = collection + dismantling + recycling burden + incineration + landfill
                      - recycling credit (substitution approach, if claimed)
        Only the COLLECTED fraction is processed; the rest is treated as landfill.
        """
        coll = _clamp(_num(p.get("collection_rate", 0.55)), 0, 1)
        r_rate = _clamp(_num(p.get("recycling_rate", 0.40)), 0, 1)
        i_rate = _clamp(_num(p.get("incineration_rate", 0.50)), 0, 1)
        l_rate = _clamp(_num(p.get("landfill_rate", 0.10)), 0, 1)
        s = r_rate + i_rate + l_rate
        if s > 0:  # normalise the collected-stream split
            r_rate, i_rate, l_rate = r_rate / s, i_rate / s, l_rate / s
        claim = bool(_num(p.get("claim_recycling_credit", 1)))

        total = 0.0
        for row in self.ref.bom:
            cid = row["component_id"]
            mass = _num(row["mass_kg"])
            if cid == "C01":
                mass = _num(p.get("chassis_mass", mass))
            elif cid == "C08":
                mass = _num(p.get("battery_mass", mass))
            route = row["recycling_route"]
            rf = self.ref.recycling.get(route, self.ref.recycling["weee_specialist"])

            collected = mass * coll
            uncollected = mass * (1 - coll)

            # collected stream
            rec_mass = collected * r_rate
            inc_mass = collected * i_rate
            lf_mass = collected * l_rate

            total += rec_mass * _num(rf["burden_kgco2e_per_kg"])
            if claim:
                recov = _num(rf["recovery_rate"])
                total += rec_mass * _num(rf["credit_kgco2e_per_kg"]) * recov
            total += inc_mass * _num(self.ref.recycling["incineration"]["burden_kgco2e_per_kg"])
            total += lf_mass * _num(self.ref.recycling["landfill"]["burden_kgco2e_per_kg"])
            # uncollected -> landfill/informal
            total += uncollected * _num(self.ref.recycling["landfill"]["burden_kgco2e_per_kg"])

        # collection logistics
        total += (self.shipped_mass(p) / 1000.0) * 150 * self.ref.transport_factor("road") * coll
        return total

    # ---------------------------------------------------------------- run
    def run(self, params: Dict[str, Any] | None = None) -> LCAResult:
        p = self.ref.default_inputs()
        if params:
            p.update(params)
        validate_inputs(p)

        materials, manufacturing, comps = self.materials_and_manufacturing(p)
        assembly = self.assembly(p)
        packaging = self.packaging(p)
        transport = self.transport(p)
        use = self.use(p)
        repair = self.repair(p, comps)
        refurb = self.refurbishment(p)
        eol = self.end_of_life(p, comps)

        stages = {
            "materials": materials,
            "manufacturing": manufacturing,
            "assembly": assembly,
            "packaging": packaging,
            "transport": transport,
            "use": use,
            "repair": repair,
            "refurbishment": refurb,
            "end_of_life": eol,
        }
        total = sum(stages.values())

        # delivered service = first life + (second life if refurbished)
        first = _num(p.get("service_years", 5))
        second = _num(p.get("second_life_years", 0)) if _num(p.get("refurbished", 0)) else 0.0
        delivered = first + second

        res = LCAResult(
            stages={k: round(v, 3) for k, v in stages.items()},
            components={k: round(v, 3) for k, v in comps.items() if abs(v) > 1e-9},
            total=round(total, 3),
            delivered_service_years=delivered,
            per_service_year=round(total / delivered, 3) if delivered else 0.0,
            per_operating_hour=round(total / (delivered * 365 * 8), 6) if delivered else 0.0,
            inputs=p,
        )

        # data-quality / methodology warnings surfaced to the UI
        if _num(p.get("air_share", 0)) > 0.30:
            res.warnings.append("High air-freight share: transport factor (S27) carries wide uncertainty.")
        if _num(p.get("avoided_replacement_factor", 0.8)) >= 0.95:
            res.warnings.append("Avoided-replacement credit near 1.0 is optimistic (rebound effects ignored).")
        if not _num(p.get("claim_recycling_credit", 1)):
            res.warnings.append("Recycling credits disabled (cut-off approach): end-of-life shows burden only.")
        if _num(p.get("service_years", 5)) < 3:
            res.warnings.append("Very short service life: manufacturing burden is amortised over few years.")
        if p.get("chassis_material") == "abs_plastic":
            res.warnings.append("Plastic chassis uses a PlasticsEurope-class factor with LOW data quality (see LIMITATIONS).")
        return res


# convenience singleton for the app
_engine = None


def get_engine() -> LCAEngine:
    global _engine
    if _engine is None:
        _engine = LCAEngine()
    return _engine


if __name__ == "__main__":
    e = LCAEngine()
    r = e.run()
    print("EcoTwin baseline (modular 14in laptop, 5-year service life)")
    print("-" * 62)
    for k, v in r.stages.items():
        print(f"  {k:16s} {v:8.2f} kg CO2e   {v/r.total*100:5.1f}%")
    print("-" * 62)
    print(f"  {'TOTAL':16s} {r.total:8.2f} kg CO2e")
    print(f"  per service year  {r.per_service_year:8.2f} kg CO2e/yr "
          f"({r.delivered_service_years:.0f} yr delivered)")
    print(f"  manufacturing share {r.manufacturing_share*100:.1f}%   use share {r.use_share*100:.1f}%")
    tc, tv = r.top_component()
    print(f"  top component: {tc} ({tv:.1f} kg CO2e)")
    ts, tsv = r.top_stage()
    print(f"  top stage:     {ts} ({tsv:.1f} kg CO2e)")
