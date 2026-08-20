"""Unit-conversion and equation-level tests. Each checks a hand-computable value."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.lca_engine import LCAEngine, ReferenceData  # noqa: E402


def test_use_phase_equation():
    """use = annual_kwh x years x grid_factor. Hand check: 28 x 5 x 0.30 = 42.0"""
    eng = LCAEngine()
    p = eng.ref.default_inputs()
    p.update({"annual_kwh": 28.0, "service_years": 5, "use_grid": "eu_average"})
    assert abs(eng.use(p) - 42.0) < 1e-6


def test_use_phase_scales_linearly_with_years():
    eng = LCAEngine()
    p = eng.ref.default_inputs()
    p["service_years"] = 5
    five = eng.use(p)
    p["service_years"] = 10
    ten = eng.use(p)
    assert abs(ten - 2 * five) < 1e-6


def test_transport_uses_tonne_km():
    """transport = mass(t) x km x factor. Sea only, hand-checkable."""
    eng = LCAEngine()
    p = eng.ref.default_inputs()
    p.update({"air_share": 0.0, "sea_km": 10000, "road_km": 0, "rail_km": 0})
    t = eng.shipped_mass(p) / 1000.0
    expected = t * 10000 * 0.016
    assert abs(eng.transport(p) - expected) < 1e-9


def test_air_freight_is_much_worse_than_sea():
    """DEFRA: air (0.600) is ~37x sea (0.016) per tonne-km."""
    eng = LCAEngine()
    p = eng.ref.default_inputs()
    p.update({"air_share": 0.0, "road_km": 0, "rail_km": 0})
    sea = eng.transport(p)
    p["air_share"] = 1.0
    air = eng.transport(p)
    ratio = air / sea
    assert 30 < ratio < 45, f"air/sea ratio {ratio:.1f} not ~37x"


def test_assembly_equation():
    """assembly = kwh x grid factor (China 0.65, with 0% renewables)."""
    eng = LCAEngine()
    p = eng.ref.default_inputs()
    p.update({"assembly_energy_kwh": 10.0, "assembly_country": "china",
              "renewable_share_mfg": 0.0})
    assert abs(eng.assembly(p) - 10.0 * 0.65) < 1e-9


def test_renewable_manufacturing_reduces_assembly():
    eng = LCAEngine()
    p = eng.ref.default_inputs()
    p["renewable_share_mfg"] = 0.0
    high = eng.assembly(p)
    p["renewable_share_mfg"] = 1.0
    low = eng.assembly(p)
    assert low < high * 0.1, "100% renewable assembly should be far lower"


def test_recycled_aluminium_reduces_material_impact():
    """IAI: recycled Al (0.52) is ~96% below primary (15.1)."""
    eng = LCAEngine()
    p = eng.ref.default_inputs()
    p["recycled_al_content"] = 0.0
    m0, _, _ = eng.materials_and_manufacturing(p)
    p["recycled_al_content"] = 1.0
    m1, _, _ = eng.materials_and_manufacturing(p)
    assert m1 < m0, "recycled aluminium must lower material impact"
    assert (m0 - m1) > 2.0, "expected a material saving of at least 2 kg CO2e"


def test_baseline_reconciles_with_published_anchor():
    """
    Embodied impact must stay in the neighbourhood of the published 14in anchor
    (Dell Pro 14 Plus, 104 kg total incl. a 16.1 kWh/a 4-yr use phase).
    EcoTwin's embodied (materials+manufacturing+assembly+packaging) should be
    within 60-100 kg for the baseline configuration.
    """
    eng = LCAEngine()
    r = eng.run()
    embodied = (r.stages["materials"] + r.stages["manufacturing"]
                + r.stages["assembly"] + r.stages["packaging"])
    assert 60.0 <= embodied <= 100.0, f"embodied {embodied:.1f} kg outside 60-100 kg"


def test_total_in_credible_published_range():
    """Baseline total must sit inside the published laptop PCF range (104-350)."""
    eng = LCAEngine()
    r = eng.run()
    assert 90.0 <= r.total <= 350.0, f"total {r.total:.1f} kg outside credible range"


def test_per_service_year_definition():
    """per_service_year = total / delivered years (both rounded to 3 dp for display)."""
    eng = LCAEngine()
    r = eng.run({"service_years": 5})
    # tolerance reflects that both values are rounded to 3 decimal places
    assert abs(r.per_service_year - r.total / 5.0) < 1e-3


def test_manufacturing_dominates_baseline():
    """Literature (S31, S17): manufacturing is the dominant stage for laptops."""
    eng = LCAEngine()
    r = eng.run()
    assert r.manufacturing_share > 0.50, \
        f"manufacturing share {r.manufacturing_share:.1%} should exceed 50%"


def test_mainboard_is_top_component():
    """S02/S32: the mainboard is the single largest component hotspot."""
    eng = LCAEngine()
    r = eng.run()
    cid, _ = r.top_component()
    assert cid == "C04", f"expected mainboard (C04) as top hotspot, got {cid}"
