"""Mass-balance and BOM-integrity tests."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.lca_engine import LCAEngine, ReferenceData, _num  # noqa: E402

PACKAGING = {"C19", "C20"}
PSU = "C18"


def test_device_mass_is_realistic():
    """Device (excl. PSU and packaging) must be a realistic 14in laptop mass."""
    ref = ReferenceData()
    device = sum(_num(r["mass_kg"]) for r in ref.bom
                 if r["component_id"] not in PACKAGING and r["component_id"] != PSU)
    assert 1.0 <= device <= 1.8, f"device mass {device:.3f} kg outside 1.0-1.8 kg"
    assert abs(device - 1.40) < 0.01, f"device mass {device:.3f} != declared 1.40 kg"


def test_shipped_mass_matches_engine():
    """Engine's shipped_mass() must equal the BOM sum at default inputs."""
    ref = ReferenceData()
    eng = LCAEngine(ref)
    bom_total = sum(_num(r["mass_kg"]) for r in ref.bom)
    engine_total = eng.shipped_mass(ref.default_inputs())
    assert abs(bom_total - engine_total) < 1e-6, \
        f"BOM {bom_total:.4f} != engine {engine_total:.4f}"


def test_manufacturing_shares_sum_to_100():
    """The anchored PCF component shares must sum to 100% of manufacturing."""
    ref = ReferenceData()
    total = sum(_num(r["manufacturing_impact"]) for r in ref.bom)
    # BASELINE_MFG_TOTAL in build_baseline.py
    assert abs(total - 76.0) < 0.05, f"anchored impacts sum to {total:.2f}, expected 76.0"


def test_no_negative_masses():
    ref = ReferenceData()
    for r in ref.bom:
        assert _num(r["mass_kg"]) >= 0, f"{r['component_id']} has negative mass"


def test_every_component_has_a_source():
    ref = ReferenceData()
    for r in ref.bom:
        assert r["source_id"] in ref.sources, \
            f"{r['component_id']} cites unknown source {r['source_id']}"


def test_chassis_mass_override_changes_shipped_mass():
    ref = ReferenceData()
    eng = LCAEngine(ref)
    p = ref.default_inputs()
    base = eng.shipped_mass(p)
    p["chassis_mass"] = 0.230  # 100 g lighter
    lighter = eng.shipped_mass(p)
    assert abs((base - lighter) - 0.100) < 1e-6, "chassis mass override not reflected"
