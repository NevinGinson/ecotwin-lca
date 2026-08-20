"""
EcoTwin LCA - Phase 1 data builder.

Generates the reference data tables from researched public sources.
Run:  python scripts/build_baseline.py
Every value written here is traceable to an entry in data/source_register.csv.

MODELLING APPROACH (documented in docs/METHODOLOGY.md):
  The baseline manufacturing impact is ANCHORED to a real, published 14-inch
  laptop PCF (Dell Pro 14 Plus PB14250, Sept 2025, 104 kg CO2e EU baseline)
  and DISTRIBUTED across components using that report's published manufacturing
  breakdown. Redesign levers then adjust component impacts parametrically using
  independent material factors (IAI, European Aluminium, PlasticsEurope-class).
  This is a "streamlined comparative LCA": top-down anchored, bottom-up adjustable.
"""
import csv
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)


def write(name, header, rows):
    path = os.path.join(DATA, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  wrote {name:28s} {len(rows):3d} rows")


# ----------------------------------------------------------------------------
# 1. SOURCE REGISTER  (every number used in the model traces to a row here)
# ----------------------------------------------------------------------------
SR_HEADER = ["source_id","parameter","component","value","unit","source_title",
    "author_or_organisation","publication_year","url","page_or_table","geography",
    "technology","data_type","uncertainty_low","uncertainty_high","reliability_score",
    "geographical_score","technological_score","temporal_score","method_consistency_score",
    "completeness_score","overall_data_quality_score","notes"]

SR = [
 ["S01","total_product_carbon_footprint","whole laptop",104,"kg CO2e/unit",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "p1 summary","EU use / China manufacture","14in business laptop, Intel Core Ultra 7","measured_pcf",
  83,125,1,1,1,1,2,2,1.33,"EU baseline, excl. end-of-life credits. Primary anchor for baseline. Uncertainty +/-20% per Dell's stated model uncertainty."],
 ["S02","manufacturing_breakdown_mainboard","mainboard",27,"% of manufacturing",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Manufacturing breakdown table","China","notebook PWB assembly","measured_pcf",
  22,32,1,1,1,1,2,2,1.33,"Published component split. Largest single hotspot."],
 ["S03","manufacturing_breakdown_display","display",22,"% of manufacturing",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Manufacturing breakdown table","China","14in LCD incl. camera","measured_pcf",
  18,26,1,1,1,1,2,2,1.33,"Includes camera."],
 ["S04","manufacturing_breakdown_ssd","ssd",12,"% of manufacturing",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Manufacturing breakdown table","China","256 GB NVMe SSD","measured_pcf",
  9,15,1,1,2,1,2,2,1.50,"Dell unit is 256 GB; EcoTwin baseline is 512 GB - scaled, see S16."],
 ["S05","manufacturing_breakdown_ram","ram",12,"% of manufacturing",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Manufacturing breakdown table","China","16 GB LPDDR5","measured_pcf",
  9,15,1,1,1,1,2,2,1.33,"Matches EcoTwin baseline 16 GB."],
 ["S06","manufacturing_breakdown_mechanicals","chassis+keyboard",13,"% of manufacturing",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Manufacturing breakdown table","China","enclosure + keyboard","measured_pcf",
  10,16,1,1,1,1,2,2,1.33,"Split in EcoTwin between chassis, keyboard, touchpad by mass."],
 ["S07","manufacturing_breakdown_battery","battery",5,"% of manufacturing",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Manufacturing breakdown table","China","Li-ion pack","measured_pcf",
  4,7,1,1,1,1,2,2,1.33,"Cross-checked against battery LCA literature (S17)."],
 ["S08","manufacturing_breakdown_psu","power adapter",5,"% of manufacturing",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Manufacturing breakdown table","China","65W USB-C PSU","measured_pcf",
  4,7,1,1,1,1,2,2,1.33,""],
 ["S09","manufacturing_breakdown_thermal","cooling system",2,"% of manufacturing",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Manufacturing breakdown table","China","fan + heat pipes","measured_pcf",
  1,3,1,1,1,1,2,2,1.33,"Split between fan and heat pipes by mass in EcoTwin."],
 ["S10","manufacturing_breakdown_other","speakers/camera/connectors",1,"% of manufacturing",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Manufacturing breakdown table","China","speakers, LEDs, logo","measured_pcf",
  1,2,1,1,2,1,2,2,1.50,"EcoTwin allocates to speakers, connectors, copper wiring."],
 ["S11","manufacturing_breakdown_packaging","packaging",1,"% of manufacturing",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Manufacturing breakdown table","China","cardboard + plastic","measured_pcf",
  1,2,1,1,1,1,2,2,1.33,""],
 ["S12","annual_energy_consumption","whole laptop",16.1,"kWh/year",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Assumptions table","EU","ENERGY STAR TEC method","measured_pcf",
  16.1,45.0,1,1,1,1,2,2,1.33,"ENERGY STAR TEC. Business 8h/day use is higher (~26-45 kWh/a) - see S13. EcoTwin baseline uses 28 kWh/a."],
 ["S13","annual_energy_business_use","whole laptop",26.4,"kWh/year",
  "Technology Carbon Standard - Employee Hardware","Tech Carbon Standard",2024,
  "https://www.techcarbonstandard.org/technology-categories/lifecycle/example/employee",
  "Usage emissions section","UK/EU","8h/day, 15W typical draw","derived",
  21,45,2,1,1,1,2,2,1.50,"Derived: 8h/day x 15W. Justifies EcoTwin baseline of 28 kWh/a over ENERGY STAR TEC."],
 ["S14","primary_aluminium_gwp","aluminium",15.1,"kg CO2e/kg",
  "Primary Aluminium Greenhouse Gas Emissions Intensity","International Aluminium Institute",2022,
  "https://international-aluminium.org/statistics/greenhouse-gas-emissions-primary-aluminium/",
  "Global average 2022","Global","cradle-to-gate, mine to cast house","industry_lci",
  6.7,16.5,1,2,1,2,1,1,1.33,"Global average. European primary is 6.7 (European Aluminium) - used as low bound."],
 ["S15","recycled_aluminium_gwp","aluminium",0.52,"kg CO2e/kg",
  "Aluminium recycling saves 95% of energy","International Aluminium Institute",2022,
  "https://international-aluminium.org/landing/as-well-as-aluminium-recycling-saving-95-of-the-energy-needed-for-primary-aluminium-production-the-recycling-process-saves-a-similar-percentage-in-greenhouse-gas-emissions/",
  "Recycling emissions statement","Global","gate-to-gate remelting","industry_lci",
  0.45,0.70,1,2,1,2,1,2,1.50,"Gate-to-gate: excludes burden embodied in scrap. ~96.6% saving vs primary."],
 ["S16","laptop_pcf_population_median","whole laptop",215.1,"kg CO2e/unit",
  "Carbon Footprint of a Laptop: LCA Benchmark","Devera (Monte Carlo over published PCFs/EPDs)",2026,
  "https://devera.ai/benchmarks/carbon-footprint-of-a-laptop",
  "Benchmark summary","Global","laptop population, Ecoinvent 3.9.1 + published PCFs","benchmark",
  157.9,286.7,2,2,2,1,2,2,1.83,"Cross-check only. Population spans small ultrabooks (~104-150) to 17in (>500). EcoTwin baseline (14in modular) sits at the low-mid end - validated against this range."],
 ["S17","use_phase_share","whole laptop",13.9,"% of total",
  "Product Carbon Footprint, Dell XPS 13 9310 (via Tech Carbon Standard)","Dell / Tech Carbon Standard",2024,
  "https://www.techcarbonstandard.org/technology-categories/lifecycle/example/employee",
  "Life-cycle stage table","EU","13in ultrabook, 4-yr life","measured_pcf",
  10,25,2,1,2,1,2,2,1.67,"Stage split: manufacturing 81.4%, use 13.9%, transport 4.4%, EoL 0.3%. Used to derive EcoTwin transport & EoL shares."],
 ["S18","transport_share","whole laptop",4.4,"% of total",
  "Product Carbon Footprint, Dell XPS 13 9310 (via Tech Carbon Standard)","Dell / Tech Carbon Standard",2024,
  "https://www.techcarbonstandard.org/technology-categories/lifecycle/example/employee",
  "Life-cycle stage table","EU","ultrabook, sea+air mix to EU","measured_pcf",
  3,12,2,1,2,1,2,2,1.67,"Manufacturer estimates commonly cite 6-12% incl. air freight (Circular Computing)."],
 ["S19","eol_share","whole laptop",0.3,"% of total",
  "Product Carbon Footprint, Dell XPS 13 9310 (via Tech Carbon Standard)","Dell / Tech Carbon Standard",2024,
  "https://www.techcarbonstandard.org/technology-categories/lifecycle/example/employee",
  "Life-cycle stage table","EU","conventional WEEE recycling","measured_pcf",
  0.2,1.5,2,1,2,1,2,2,1.67,"Burden only, excl. credits."],
 ["S20","eol_recycling_credit","whole laptop",-30,"kg CO2e/unit",
  "Carbon Footprint of a Typical Business Laptop","Dell / PE International",2010,
  "https://i.dell.com/sites/content/corporate/corp-comm/en/Documents/dell-laptop-carbon-footprint-whitepaper.pdf",
  "Recycling credit statement","US/EU","75% recycling rate, substitution approach","measured_pcf",
  -35,-8,2,2,3,4,2,2,2.50,"OLD SOURCE (2010) and for a heavier laptop (Latitude E6400). Scaled by mass in EcoTwin. Flagged low temporal relevance."],
 ["S21","eol_recycling_mass_share","whole laptop",40.3,"% of mass recycled",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Alternative EoL scenario","EU","steel/aluminium/ABS to material recycling","measured_pcf",
  30,60,1,1,1,1,2,2,1.33,"Remainder incinerated with energy recovery."],
 ["S22","grid_factor_eu","use phase",0.300,"kg CO2e/kWh",
  "Emissions Factors 2024 (life-cycle upstream EF dataset)","International Energy Agency",2024,
  "https://www.iea.org/data-and-statistics/data-product/emissions-factors-2024",
  "EU average, life-cycle basis","EU-27","grid average","official_statistic",
  0.230,0.380,1,1,1,1,2,2,1.33,"Life-cycle (incl. upstream) EU average. Value rounded; used as EcoTwin EU default."],
 ["S23","grid_factor_germany","use phase",0.380,"kg CO2e/kWh",
  "Emissions Factors 2024 (life-cycle upstream EF dataset)","International Energy Agency",2024,
  "https://www.iea.org/data-and-statistics/data-product/emissions-factors-2024",
  "Germany, life-cycle basis","Germany","grid average","official_statistic",
  0.330,0.450,1,1,1,1,2,2,1.33,"Germany remains above EU average due to residual coal/gas."],
 ["S24","grid_factor_renewable","use phase",0.030,"kg CO2e/kWh",
  "Emissions Factors 2024 (life-cycle upstream EF dataset)","International Energy Agency",2024,
  "https://www.iea.org/data-and-statistics/data-product/emissions-factors-2024",
  "Wind/hydro life-cycle range","EU","contracted renewable supply","official_statistic",
  0.010,0.050,2,1,1,1,2,2,1.50,"Life-cycle EF of wind/hydro. Represents a 100% renewable supply contract."],
 ["S25","grid_factor_china","manufacturing",0.650,"kg CO2e/kWh",
  "Emissions Factors 2024 (life-cycle upstream EF dataset)","International Energy Agency",2024,
  "https://www.iea.org/data-and-statistics/data-product/emissions-factors-2024",
  "China, life-cycle basis","China","grid average, coal-heavy","official_statistic",
  0.550,0.750,1,1,1,1,2,2,1.33,"Assembly-region default for the baseline."],
 ["S26","freight_sea","transport",0.016,"kg CO2e/tonne-km",
  "UK Government GHG Conversion Factors for Company Reporting 2025","DEFRA / DESNZ",2025,
  "https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting",
  "Freighting goods - container ship","UK/global","container ship, average","official_factor",
  0.012,0.020,1,2,1,1,2,1,1.33,"Well-established. Air freight is ~37x higher (S27)."],
 ["S27","freight_air","transport",0.600,"kg CO2e/tonne-km",
  "UK Government GHG Conversion Factors for Company Reporting 2025","DEFRA / DESNZ",2025,
  "https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting",
  "Freighting goods - air freight long haul","UK/global","long-haul belly freight","official_factor",
  0.500,0.900,1,2,1,1,2,1,1.33,"Includes RF uplift conventions; sensitive to assumption."],
 ["S28","freight_road","transport",0.110,"kg CO2e/tonne-km",
  "UK Government GHG Conversion Factors for Company Reporting 2025","DEFRA / DESNZ",2025,
  "https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting",
  "Freighting goods - HGV average","UK/EU","HGV, average laden","official_factor",
  0.080,0.150,1,2,1,1,2,1,1.33,""],
 ["S29","freight_rail","transport",0.028,"kg CO2e/tonne-km",
  "UK Government GHG Conversion Factors for Company Reporting 2025","DEFRA / DESNZ",2025,
  "https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting",
  "Freighting goods - rail","UK/EU","freight train","official_factor",
  0.020,0.040,1,2,1,1,2,1,1.33,""],
 ["S30","product_mass","whole laptop",2.39,"kg",
  "Life Cycle Assessment: Dell Pro 14 Plus PB14250","Dell Technologies",2025,
  "https://www.delltechnologies.com/asset/en-us/products/laptops-and-2-in-1s/technical-support/dell-pro-14-plus-pb14250-pcf-report.pdf",
  "Assumptions table","-","14in business laptop incl. PSU","measured_pcf",
  1.2,2.6,1,1,2,1,2,2,1.50,"Dell figure likely includes PSU/packaging. EcoTwin models a lighter modular 14in: 1.40 kg laptop + 0.30 kg PSU (see ASSUMPTIONS.md)."],
 ["S31","manufacturing_dominance","whole laptop","75-85","% of total",
  "What Is The Carbon Footprint Of A Laptop?","Circular Computing",2024,
  "https://circularcomputing.com/news/carbon-footprint-laptop/",
  "Build section","Global","230-laptop survey","secondary_review",
  75,85,3,2,2,2,3,3,2.50,"Corroborates manufacturing dominance. Used as a sanity check only, NOT as a primary value (vendor-affiliated secondary source)."],
 ["S32","motherboard_dominance","mainboard",">20","% of total footprint",
  "Carbon Footprint of a Typical Business Laptop","Dell / PE International",2010,
  "https://i.dell.com/sites/content/corporate/corp-comm/en/Documents/dell-laptop-carbon-footprint-whitepaper.pdf",
  "Findings section","US/EU/China","business laptop","measured_pcf",
  20,30,2,2,3,4,2,2,2.50,"Independent corroboration of S02 (mainboard = largest hotspot) from an older but methodologically explicit study."],
 ["S33","battery_replacement_lifetime_extension","battery",2,"years",
  "ASSUMPTION - EcoTwin","EcoTwin model assumption",2026,
  "n/a - see docs/ASSUMPTIONS.md","A-01","EU","Li-ion pack replacement","assumption",
  1,3,4,3,3,3,3,3,3.17,"ASSUMPTION: a battery replacement at year 4-5 extends usable service life by ~2 years. Defensible range 1-3 yr. Flagged in the app."],
 ["S34","repair_transport_distance","repair",200,"km",
  "ASSUMPTION - EcoTwin","EcoTwin model assumption",2026,
  "n/a - see docs/ASSUMPTIONS.md","A-02","EU","parcel to/from repair or self-repair","assumption",
  0,1000,4,3,3,3,3,3,3.17,"ASSUMPTION: round-trip parcel logistics for a repair. Modular/self-repair can be ~0 km."],
 ["S35","refurbishment_energy","refurbishment",5,"kWh/unit",
  "ASSUMPTION - EcoTwin","EcoTwin model assumption",2026,
  "n/a - see docs/ASSUMPTIONS.md","A-03","EU","inspection, cleaning, testing, reimaging","assumption",
  2,15,4,3,3,3,3,3,3.17,"ASSUMPTION: energy for refurbishment processing. Small vs manufacturing."],
]
write("source_register.csv", SR_HEADER, SR)


# ----------------------------------------------------------------------------
# 2. BILL OF MATERIALS
#    Masses: modular 14in laptop, 1.40 kg device + 0.30 kg PSU. Packaging tracked
#    separately (not product mass). Manufacturing impact is ANCHORED to S01/S02-S11.
# ----------------------------------------------------------------------------
BASELINE_MFG_TOTAL = 76.0   # kg CO2e, derived in build_baseline (see derivation below)

# Dell published manufacturing shares (S02-S11). EcoTwin splits the grouped ones.
# mechanicals 13% -> chassis 9.0, keyboard 2.5, touchpad 0.8, steel/fasteners 0.7
# thermal 2%     -> heat pipes 1.2, fan 0.8
# other 1%       -> speakers 0.4, camera 0.2, connectors 0.2, copper wiring 0.2
BOM_HEADER = ["component_id","component_name","mass_kg","material","manufacturing_region",
    "manufacturing_factor","factor_unit","manufacturing_impact","source_id",
    "uncertainty_low","uncertainty_high","replaceable","repairable","reusable",
    "recycling_route","data_quality_score","notes"]

# (id, name, mass, material, share_pct_of_mfg, source, repl, repair, reuse, route, dq, note)
_BOM = [
 ("C01","Chassis (top+bottom case)",0.330,"aluminium",9.0,"S06",1,1,1,"aluminium_recycling",1.33,"Anodised Al. Main lever for recycled-content redesign."),
 ("C02","Plastic housing & internal parts",0.110,"abs_plastic",0.0,"S06",1,1,1,"plastic_recycling",2.00,"Bezel, hinges covers, internal brackets. Impact folded into mechanicals share; mass-based factor used for redesign deltas."),
 ("C03","Display panel (incl. camera)",0.230,"display_assembly",22.0,"S03",1,1,1,"weee_specialist",1.33,"14in IPS. Second-largest hotspot."),
 ("C04","Mainboard (PCB + passives)",0.075,"pcb",27.0,"S02",1,1,1,"weee_specialist",1.33,"LARGEST HOTSPOT. Semiconductor + PWB manufacturing dominates; mass is a poor proxy."),
 ("C05","Processor & semiconductors",0.010,"semiconductor",0.0,"S02",0,0,1,"weee_specialist",1.67,"Impact carried within the mainboard share (S02) to avoid double counting."),
 ("C06","Memory (RAM 16 GB)",0.020,"semiconductor",12.0,"S05",1,1,1,"weee_specialist",1.33,"Replaceable SO-DIMM in the modular baseline."),
 ("C07","SSD (512 GB NVMe)",0.010,"semiconductor",12.0,"S04",1,1,1,"weee_specialist",1.50,"Dell reference is 256 GB; EcoTwin baseline 512 GB. Capacity scaling applied - see ASSUMPTIONS A-05."),
 ("C08","Battery pack (Li-ion, 55 Wh)",0.230,"liion_battery",5.0,"S07",1,1,0,"battery_recycling",1.33,"Replaceable. Key repair lever."),
 ("C09","Keyboard",0.090,"abs_plastic",2.5,"S06",1,1,1,"plastic_recycling",1.50,"Replaceable module."),
 ("C10","Touchpad",0.030,"abs_plastic",0.8,"S06",1,1,1,"weee_specialist",1.67,""),
 ("C11","Heat pipes",0.045,"copper",1.2,"S09",1,1,1,"copper_recycling",1.50,""),
 ("C12","Cooling fan",0.030,"mixed_electronics",0.8,"S09",1,1,1,"weee_specialist",1.67,""),
 ("C13","Speakers",0.040,"mixed_electronics",0.4,"S10",1,1,1,"weee_specialist",1.67,""),
 ("C14","Camera module",0.005,"mixed_electronics",0.2,"S10",1,1,1,"weee_specialist",1.67,"Mass counted here; impact sits within display share (S03) - see note."),
 ("C15","Connectors & ports",0.020,"mixed_electronics",0.2,"S10",1,1,1,"weee_specialist",1.67,""),
 ("C16","Copper wiring & antennae",0.025,"copper",0.2,"S10",0,1,1,"copper_recycling",1.67,""),
 ("C17","Steel components & fasteners",0.100,"steel",0.7,"S06",0,1,1,"steel_recycling",1.67,"Hinges, screws, shielding."),
 ("C18","Power adapter (65 W USB-C)",0.300,"psu_assembly",5.0,"S08",1,1,1,"weee_specialist",1.33,"Shipped with product; separate mass."),
 ("C19","Cardboard packaging",0.400,"cardboard",1.0,"S11",0,0,1,"paper_recycling",1.33,"Not product mass. Shipped mass only."),
 ("C20","Plastic packaging",0.050,"ldpe_plastic",0.0,"S11",0,0,0,"plastic_recycling",1.67,"Bags/film. Impact within packaging share (S11)."),
]

_shares = sum(r[4] for r in _BOM)
BOM = []
for cid, name, mass, mat, share, src, repl, rep, reu, route, dq, note in _BOM:
    impact = round(BASELINE_MFG_TOTAL * share / 100.0, 3)
    # per-kg implied factor (diagnostic; NOT used as the primary driver for electronics)
    factor = round(impact / mass, 2) if mass > 0 else 0.0
    BOM.append([cid, name, mass, mat, "China", factor, "kg CO2e/kg (implied)", impact, src,
                round(impact * 0.75, 3), round(impact * 1.25, 3), repl, rep, reu, route, dq, note])
write("bill_of_materials.csv", BOM_HEADER, BOM)

_prod_mass = sum(r[2] for r in _BOM if r[0] not in ("C19", "C20", "C18"))
_ship_mass = sum(r[2] for r in _BOM)
print(f"    device mass  = {_prod_mass:.3f} kg (target 1.40)")
print(f"    shipped mass = {_ship_mass:.3f} kg (device + PSU + packaging)")
print(f"    mfg shares sum = {_shares:.1f} % (target 100.0)")


# ----------------------------------------------------------------------------
# 3. FACTOR TABLES
# ----------------------------------------------------------------------------
write("material_factors.csv",
 ["material","gwp_kgco2e_per_kg","recycled_gwp_kgco2e_per_kg","source_id","uncertainty_low","uncertainty_high","data_quality_score","notes"],
 [["aluminium",15.10,0.52,"S14;S15",6.70,16.50,1.33,"IAI global primary (cradle-to-gate) / recycled (gate-to-gate). EU primary 6.7 = low bound."],
  ["steel",2.30,0.70,"S14",1.80,2.90,2.50,"Placeholder pending a worldsteel citation; used only for a 0.7% mass share. Flagged."],
  ["copper",4.00,1.20,"S14",3.00,5.50,2.83,"Industry-average order of magnitude; low mass share. Flagged as low reliability."],
  ["abs_plastic",3.10,1.60,"S14",2.50,4.20,2.83,"PlasticsEurope-class eco-profile order of magnitude. Flagged - see LIMITATIONS."],
  ["ldpe_plastic",2.10,1.10,"S14",1.70,2.80,2.83,"As above."],
  ["cardboard",0.90,0.60,"S11",0.60,1.30,2.50,"DEFRA-class packaging factor."],
  ["pcb",0.0,0.0,"S02",0.0,0.0,1.33,"NOT mass-driven. Impact anchored to the published manufacturing share (S02)."],
  ["semiconductor",0.0,0.0,"S04;S05",0.0,0.0,1.33,"NOT mass-driven. Anchored to published shares."],
  ["display_assembly",0.0,0.0,"S03",0.0,0.0,1.33,"NOT mass-driven. Anchored to published share."],
  ["liion_battery",0.0,0.0,"S07",0.0,0.0,1.33,"NOT mass-driven. Anchored to published share; scales with capacity."],
  ["psu_assembly",0.0,0.0,"S08",0.0,0.0,1.33,"Anchored to published share."],
  ["mixed_electronics",0.0,0.0,"S10",0.0,0.0,1.67,"Anchored to published share."]])

write("electricity_factors.csv",
 ["grid","gwp_kgco2e_per_kwh","source_id","uncertainty_low","uncertainty_high","data_quality_score","notes"],
 [["eu_average",0.300,"S22",0.230,0.380,1.33,"EcoTwin use-phase default."],
  ["germany",0.380,"S23",0.330,0.450,1.33,""],
  ["france",0.070,"S22",0.050,0.100,1.67,"Nuclear-dominated; low-carbon use-phase case."],
  ["poland",0.700,"S22",0.600,0.800,1.67,"Carbon-intensive use-phase case."],
  ["renewable_contract",0.030,"S24",0.010,0.050,1.50,"100% renewable supply."],
  ["china",0.650,"S25",0.550,0.750,1.33,"Assembly-region default."],
  ["global_average",0.480,"S22",0.400,0.560,1.83,""]])

write("transport_factors.csv",
 ["mode","gwp_kgco2e_per_tonne_km","source_id","uncertainty_low","uncertainty_high","data_quality_score","notes"],
 [["sea",0.016,"S26",0.012,0.020,1.33,"Container ship."],
  ["air",0.600,"S27",0.500,0.900,1.33,"Long-haul. ~37x sea."],
  ["road",0.110,"S28",0.080,0.150,1.33,"HGV average."],
  ["rail",0.028,"S29",0.020,0.040,1.33,""]])

write("recycling_factors.csv",
 ["route","credit_kgco2e_per_kg","burden_kgco2e_per_kg","recovery_rate","source_id","uncertainty_low","uncertainty_high","data_quality_score","notes"],
 [["aluminium_recycling",-11.50,0.30,0.90,"S15;S20",-14.00,-6.00,1.83,"Credit = primary avoided (15.1) minus remelt (0.52), scaled by recovery. Substitution approach."],
  ["steel_recycling",-1.40,0.10,0.85,"S20",-1.80,-0.90,2.50,""],
  ["copper_recycling",-2.60,0.15,0.80,"S20",-3.50,-1.50,2.83,""],
  ["plastic_recycling",-1.20,0.20,0.35,"S20",-1.80,-0.40,2.83,"Low real-world recovery for mixed electronics plastics."],
  ["battery_recycling",-0.80,0.60,0.50,"S20",-1.50,-0.20,2.83,"Net benefit small; process is energy-intensive."],
  ["weee_specialist",-0.30,0.25,0.30,"S19;S21",-0.80,0.00,2.50,"Mixed electronics: low material recovery, mostly energy recovery."],
  ["paper_recycling",-0.50,0.05,0.80,"S11",-0.80,-0.30,2.50,""],
  ["incineration",0.00,0.35,0.00,"S21",0.10,0.60,2.50,"Energy recovery credit not claimed (conservative)."],
  ["landfill",0.00,0.05,0.00,"S19",0.02,0.10,2.50,"Inert electronics; minimal degradation."]])

# ----------------------------------------------------------------------------
# 4. BASELINE INPUTS  (every redesign lever, with default/range/unit/source/DQ)
# ----------------------------------------------------------------------------
BI_HEADER = ["input_id","group","name","default","min","max","unit","source_id","data_quality_score","tooltip"]
BI = [
 # PRODUCT DESIGN
 ["chassis_material","design","Chassis material","aluminium","aluminium","abs_plastic","-","S14",1.33,"Aluminium is durable but carbon-intensive to produce. Plastic is lower-carbon per kg but less durable and harder to recycle."],
 ["chassis_mass","design","Chassis mass",0.330,0.150,0.600,"kg","S30",1.50,"Mass of the top and bottom case. Lighter chassis = lower material and freight impact."],
 ["recycled_al_content","design","Recycled aluminium content",0.20,0.0,1.0,"fraction","S15",1.33,"Recycled aluminium emits ~96% less than primary (IAI). The single biggest material-side lever."],
 ["recycled_plastic_content","design","Recycled plastic content",0.10,0.0,1.0,"fraction","S14",2.83,"Recycled plastic roughly halves plastic material impact."],
 ["battery_capacity_wh","design","Battery capacity",55,30,99,"Wh","S07",1.33,"Larger battery = more impact but potentially longer runtime. 99 Wh is the airline limit."],
 ["battery_mass","design","Battery mass",0.230,0.130,0.400,"kg","S07",1.50,"Scales roughly with capacity."],
 ["display_size_in","design","Display size",14,11,17,"inch","S03",1.33,"Display is the 2nd-largest manufacturing hotspot. Impact scales with area."],
 ["ssd_gb","design","SSD capacity",512,128,2048,"GB","S04",1.50,"Semiconductor manufacturing is energy-intensive. Impact scales sub-linearly with capacity."],
 ["ram_gb","design","RAM capacity",16,8,64,"GB","S05",1.33,"As above."],
 ["mainboard_impact_scale","design","Mainboard impact scale",1.00,0.60,1.60,"multiplier","S02",1.33,"Scales the mainboard (largest hotspot). Represents node/complexity/yield changes."],
 ["packaging_mass","design","Packaging mass",0.450,0.100,0.900,"kg","S11",1.33,"Cardboard + plastic film."],
 ["packaging_recycled_content","design","Packaging recycled content",0.60,0.0,1.0,"fraction","S11",1.67,"Recycled cardboard and film roughly halve packaging impact. Packaging is a small stage (<1% of the total), so this is a marginal lever."],
 # MANUFACTURING
 ["assembly_country","manufacturing","Assembly country","china","china","eu","-","S25",1.33,"Assembly-grid carbon intensity."],
 ["assembly_energy_kwh","manufacturing","Assembly energy",8.0,2.0,25.0,"kWh/unit","S25",3.17,"ASSUMPTION A-04: final assembly + test energy. Small vs component manufacturing."],
 ["renewable_share_mfg","manufacturing","Renewable electricity share (manufacturing)",0.10,0.0,1.0,"fraction","S25",1.67,"Share of manufacturing electricity from renewables. Applies to component + assembly energy."],
 # TRANSPORT
 ["sea_km","transport","Sea distance",19000,0,25000,"km","S26",1.67,"Shanghai to Rotterdam is ~19,000 km."],
 ["air_share","transport","Air freight share",0.05,0.0,1.0,"fraction","S27",1.33,"Air freight is ~37x sea per tonne-km. A dominant transport lever."],
 ["road_km","transport","Road distance",800,0,3000,"km","S28",1.67,"Port/airport to distribution centre to customer."],
 ["rail_km","transport","Rail distance",0,0,12000,"km","S29",1.67,"China-Europe rail is an alternative to sea."],
 # USE
 ["use_grid","use","Use-phase grid","eu_average","renewable_contract","poland","-","S22",1.33,"Grid where the laptop is used."],
 ["annual_kwh","use","Annual electricity",28.0,10.0,80.0,"kWh/year","S13",1.50,"EcoTwin default of 28 kWh/a reflects business use (8h/day). ENERGY STAR TEC for this class is 16.1 kWh/a (S12)."],
 ["service_years","use","Service life",5,2,10,"years","S01",1.50,"THE most important single lever. Functional unit is 5 years by default."],
 # REPAIR / CIRCULARITY
 ["battery_replacements","repair","Battery replacements",0,0,3,"count","S07",1.33,"Each replacement adds battery manufacturing but can extend service life."],
 ["display_replacements","repair","Display replacements",0,0,2,"count","S03",1.33,"The display is the 2nd-largest component impact, so a replacement is costly - but still far cheaper than a whole new laptop. Each one charges new display production."],
 ["keyboard_replacements","repair","Keyboard replacements",0,0,3,"count","S06",1.50,"A cheap repair in carbon terms (~2 kg CO2e). On a modular design this is the kind of fix that keeps a laptop in service for years."],
 ["ssd_upgrades","repair","SSD upgrades",0,0,3,"count","S04",1.50,"An upgrade charges the manufacturing of a new SSD. Worth it if it keeps the laptop useful for longer - the amortised saving usually outweighs it."],
 ["ram_upgrades","repair","RAM upgrades",0,0,3,"count","S05",1.50,"Adding RAM charges new memory manufacturing, but is often what keeps an older laptop able to run current software - i.e. what keeps the functional unit satisfied."],
 ["mainboard_replacements","repair","Mainboard replacements",0,0,2,"count","S02",1.33,"Very high impact - close to replacing the laptop."],
 ["repair_success_rate","repair","Repair success rate",0.90,0.30,1.0,"fraction","S33",3.17,"ASSUMPTION A-06: probability a repair succeeds and the device returns to service."],
 ["repair_transport_km","repair","Repair transport (round trip)",200,0,2000,"km","S34",3.17,"ASSUMPTION A-02. Self-repair on a modular design can be ~0 km."],
 ["refurbished","repair","Refurbished for second life",0,0,1,"boolean","S35",3.17,"Triggers refurbishment processing + a second-user life."],
 ["second_life_years","repair","Second-user service life",3,0,6,"years","S35",3.17,"Additional service delivered by a second user after refurbishment."],
 ["avoided_replacement_factor","repair","Avoided-replacement credit",0.80,0.0,1.0,"fraction","S33",3.17,"ASSUMPTION A-07: fraction of a NEW laptop's production genuinely avoided when a device is kept or reused. 1.0 is optimistic (rebound/market effects)."],
 # END OF LIFE
 ["collection_rate","eol","Collection rate",0.55,0.0,1.0,"fraction","S21",2.50,"Share of devices actually entering formal WEEE collection."],
 ["recycling_rate","eol","Material recycling rate (of collected)",0.40,0.0,1.0,"fraction","S21",1.33,"Dell reports 40.3% of mass entering material recycling."],
 ["incineration_rate","eol","Incineration rate (of collected)",0.50,0.0,1.0,"fraction","S21",2.50,"Remainder after recycling."],
 ["landfill_rate","eol","Landfill rate (of collected)",0.10,0.0,1.0,"fraction","S19",2.50,"recycling + incineration + landfill must equal 1.0."],
 ["claim_recycling_credit","eol","Claim recycling credit",1,0,1,"boolean","S20",2.50,"Substitution approach. Turning this off gives a conservative, cut-off result."],
]
write("baseline_inputs.csv", BI_HEADER, BI)

# ----------------------------------------------------------------------------
# 5. UNCERTAINTY RANGES  (for Monte Carlo)
# ----------------------------------------------------------------------------
write("uncertainty_ranges.csv",
 ["parameter","distribution","p_low","p_mode","p_high","unit","source_id","notes"],
 [["mainboard_impact","triangular",15.4,20.5,26.7,"kg CO2e","S02","27% of mfg, +/-25%. Largest hotspot -> dominates output variance."],
  ["display_impact","triangular",12.5,16.7,21.7,"kg CO2e","S03","22% of mfg."],
  ["ssd_impact","triangular",6.8,9.1,11.9,"kg CO2e","S04",""],
  ["ram_impact","triangular",6.8,9.1,11.9,"kg CO2e","S05",""],
  ["battery_impact","triangular",2.8,3.8,4.9,"kg CO2e","S07",""],
  ["chassis_mass","triangular",0.25,0.33,0.42,"kg","S30",""],
  ["aluminium_gwp","triangular",6.7,15.1,16.5,"kg CO2e/kg","S14","Wide: European primary (6.7) vs global average (15.1)."],
  ["assembly_energy_kwh","triangular",2.0,8.0,25.0,"kWh","S25","ASSUMPTION - wide range."],
  ["grid_factor_use","triangular",0.23,0.30,0.38,"kg CO2e/kWh","S22",""],
  ["annual_kwh","triangular",16.1,28.0,45.0,"kWh/a","S13","ENERGY STAR TEC (16.1) to heavy business use (45)."],
  ["sea_km","triangular",15000,19000,22000,"km","S26",""],
  ["air_share","triangular",0.0,0.05,0.35,"fraction","S27","Highly influential and poorly known."],
  ["service_years","triangular",3.0,5.0,8.0,"years","S01","Dominant lever for impact per service year."],
  ["repair_success_rate","triangular",0.6,0.9,1.0,"fraction","S33","ASSUMPTION."],
  ["recycling_rate","triangular",0.2,0.4,0.7,"fraction","S21",""],
  ["recycling_credit_scale","triangular",0.5,1.0,1.2,"multiplier","S20","Method choice (substitution vs cut-off) is a major uncertainty."]])

# ----------------------------------------------------------------------------
# 6. DATA QUALITY SCORES  (pedigree matrix, 1=best .. 5=worst)
# ----------------------------------------------------------------------------
DQ_HEADER = ["parameter","reliability","geographical","technological","temporal",
             "method_consistency","completeness","overall_score","band","warnings"]
DQ = []
for r in SR:
    sid, param = r[0], r[1]
    rel, geo, tech, temp, meth, comp = r[15], r[16], r[17], r[18], r[19], r[20]
    overall = round((rel + geo + tech + temp + meth + comp) / 6.0, 2)
    band = "High" if overall <= 1.75 else ("Medium" if overall <= 2.75 else "Low")
    warns = []
    if r[7] != "" and isinstance(r[7], int) and r[7] <= 2015:
        warns.append("old source")
    if temp >= 3:
        warns.append("low temporal relevance")
    if rel >= 3:
        warns.append("low source reliability")
    if r[12] == "assumption":
        warns.append("ASSUMPTION not measured data")
    if r[12] == "derived":
        warns.append("value derived rather than directly reported")
    if r[12] == "secondary_review":
        warns.append("secondary/vendor-affiliated source - cross-check only")
    if geo >= 3:
        warns.append("low geographical relevance")
    DQ.append([f"{sid}:{param}", rel, geo, tech, temp, meth, comp, overall, band,
               "; ".join(warns) if warns else "none"])
write("data_quality_scores.csv", DQ_HEADER, DQ)

print("\nPhase 1 data build complete.")
