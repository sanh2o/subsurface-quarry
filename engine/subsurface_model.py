"""Deterministic first-principles physics, geology, TBM economics & transport engine
for SubsurfaceQuarry: India's 2040–2060 10–20x concrete & aggregate boom.

All parameters explicitly tagged as EMPIRICAL_2025 vs SCENARIO_2040_2060.
Pure Python stdlib (no numpy required) for zero-dependency reproducibility.
"""
from __future__ import annotations

import math
from typing import Any

# ---------------------------------------------------------------------------
# 1. Explicit Parameter Registry (EMPIRICAL_2025 vs SCENARIO_2040_2060)
# ---------------------------------------------------------------------------

EMPIRICAL_2025 = {
    "india_cement_mt_yr": 430.0,          # USGS MCS / CMA approximate annual output (~425-440 Mt/yr)
    "mix_cement_kg_m3": 350.0,            # IS 456 / IS 10262 structural concrete nominal M25–M35
    "mix_fine_sand_kg_m3": 700.0,         # Fine aggregate (sand / M-sand)
    "mix_coarse_agg_kg_m3": 1150.0,       # Coarse crushed rock (10 mm + 20 mm)
    "mix_water_kg_m3": 175.0,             # Effective w/c = 0.50
    "bedrock_density_t_m3": 2.75,         # Typical Deccan basalt / Peninsular granite-gneiss
    "sustainable_river_sand_gt_yr": 0.12, # Indicative India sustainable fluvial replenishment cap (order of magnitude)
    "india_grid_twh_yr": 1800.0,          # ~1,750–1,850 TWh/yr electricity generation baseline
    "baseline_tunnel_km_yr": 220.0,       # Approximate annual TBM + drill-blast urban/rail/water bore in India
    "metro_tbm_cost_2025_cr_km": 1000.0,  # Reference urban twin-tube underground metro corridor (INR Cr/km, real 2025)
    "muck_disposal_credit_2025_inr_t": 180.0,  # Urban tipping + haulage cost avoided when muck is reused locally
}

SCENARIO_2040_2060 = {
    "concrete_multipliers": [1, 10, 15, 20],
    "default_multiplier": 15,
    "horizon_years": 20,                  # 2040–2060 cumulative window
    "energy_multipliers": [1, 10, 20, 30],
    "default_power_inr_kwh": 2.0,         # Abundant renewable/nuclear/fusion-era industrial electricity (real 2025 INR)
    "tbm_cost_2050_cr_km": 100.0,         # Target 10x cost drop in real 2025 INR
    "tbm_kwh_per_t": 12.0,                # Specific boring + muck haul + ventilation energy (range 10–14)
    "vsi_crush_kwh_per_t": 5.0,           # Primary + secondary cone + VSI cubical M-sand shaping
    "electric_cement_kwh_per_t": 750.0,   # Electrified kiln / low-carbon calcination + CCUS (LC3/electrochemical mix)
    "avg_national_haul_km": 65.0,         # Weighted mean aggregate haul distance for national energy budget
    "tunnel_multipliers": [1, 10, 20],
    "hard_rock_tbm_fraction": 0.65,       # Share of future Indian tunneling in competent rock / recoverable strata
    "circular_rca_share_pct": 12.0,       # Recycled concrete aggregate + lean structural topology optimization
    "vsi_fines_fraction": 0.14,           # <75 um rock flour usable as mineral filler / CO2-mineralized SCM
    "cavern_default_lease_credit_inr_t": 120.0, # Subsurface space credit (data center / cold logistics / stormwater vault)
    "urban_vsi_capex_opex_inr_t": 145.0,  # On-site zero-dust crushing, washing & vertical shaft hoisting
    "muck_disposal_avoided_inr_t": 165.0, # Avoided urban dump tipping + outward haul credit (real 2025 INR)
    "truck_payload_t": 40.0,              # Autonomous electric rigid/articulated aggregate tipper payload
    "highway_truck_lane_cap_hr": 1400.0,  # Saturation flow (one direction, dedicated heavy-truck lane, vehicles/hr)
}

GEOLOGY_PROFILES: dict[str, dict[str, Any]] = {
    "deccan_basalt": {
        "name": "Deccan Basalt",
        "region": "Western & Central India (Mumbai, Pune, Nagpur)",
        "density_t_m3": 2.85,
        "coarse_recovery": 0.72,
        "msand_recovery": 0.14,      # Total usable = 0.86 (14% rock flour / vesicular losses -> filler)
        "tbm_kwh_per_t": 13.0,
        "overburden_note": "Shallow weathered regolith (5–20 m) over dense amygdaloidal/columnar basalt.",
        "is_hard_rock": True,
    },
    "peninsular_granite": {
        "name": "Peninsular Granite / Gneiss",
        "region": "Southern Shield (Bengaluru, Hyderabad)",
        "density_t_m3": 2.72,
        "coarse_recovery": 0.70,
        "msand_recovery": 0.15,      # Total usable = 0.85
        "tbm_kwh_per_t": 14.0,
        "overburden_note": "Competent crystalline gneiss/granite below 8–25 m saprolite/red soil.",
        "is_hard_rock": True,
    },
    "coastal_charnockite": {
        "name": "Coastal Charnockite / Shield",
        "region": "Southeast Coast (Chennai)",
        "density_t_m3": 2.78,
        "coarse_recovery": 0.66,
        "msand_recovery": 0.16,      # Total usable = 0.82 (saline wash + alluvial pocket allowance)
        "tbm_kwh_per_t": 13.5,
        "overburden_note": "15–45 m coastal sand/clay alluvium over dense charnockite bedrock; barge option.",
        "is_hard_rock": True,
    },
    "indo_gangetic_alluvium": {
        "name": "Indo-Gangetic Alluvium",
        "region": "Northern & Eastern Plains (Delhi-NCR, Kolkata, Lucknow–Patna)",
        "density_t_m3": 1.95,
        "coarse_recovery": 0.00,     # Zero structural coarse rock in silt/clay alluvium!
        "msand_recovery": 0.25,      # Washed fill/sub-grade fine sand only (non-structural or blended)
        "tbm_kwh_per_t": 7.5,
        "overburden_note": "300–2,000 m unconsolidated silt, clay, and aquifers. Cannot yield coarse aggregate.",
        "is_hard_rock": False,
    },
}

TUNNEL_CLASSES = [
    {
        "id": "metro_single",
        "label": "Single-Track Metro",
        "outer_diam_m": 6.5,
        "lining_thick_m": 0.30,
        "typical_use": "Stacked urban rapid transit bores",
    },
    {
        "id": "rail_freight",
        "label": "Rail / Freight Bore",
        "outer_diam_m": 9.5,
        "lining_thick_m": 0.38,
        "typical_use": "Underground metro logistics & suburban rail",
    },
    {
        "id": "urban_highway",
        "label": "Urban Highway / Storm",
        "outer_diam_m": 12.5,
        "lining_thick_m": 0.50,
        "typical_use": "Subsurface arterial rings & cloudburst vaults",
    },
    {
        "id": "mega_water_double",
        "label": "Mega Water / Double-Deck",
        "outer_diam_m": 15.0,
        "lining_thick_m": 0.60,
        "typical_use": "Inter-basin water transfer & dual-deck corridors",
    },
]

# 6-lever waterfall from ₹1,000 Cr/km (2025 real urban twin-tube) to ₹100 Cr/km (2050 real)
COST_BRIDGE_LEVERS = [
    {
        "id": "baseline_2025",
        "label": "2025 Metro Tunnel Baseline",
        "delta_cr_km": 1000.0,
        "type": "start",
        "note": "Real 2025 INR urban twin-tube underground metro corridor (excl. land peaks).",
    },
    {
        "id": "autonomous_advance",
        "label": "Autonomous 5–8× Advance Rate",
        "delta_cr_km": -280.0,
        "type": "step",
        "note": "50–80 m/day continuous boring, robotic cutter change, hybrid thermal-mechanical pre-weakening.",
    },
    {
        "id": "fleet_lining",
        "label": "Reusable Fleet TBMs & Continuous Lining",
        "delta_cr_km": -190.0,
        "type": "step",
        "note": "Standardized multi-bore TBM amortization + automated slip-form / 3D-printed segmental rings.",
    },
    {
        "id": "mined_stations",
        "label": "Mined Modular Cavern Stations",
        "delta_cr_km": -175.0,
        "type": "step",
        "note": "Deep mined tubes & compact vertical shafts replacing disruptive surface cut-and-cover boxes.",
    },
    {
        "id": "schedule_idc",
        "label": "24/7 Autonomy & Collapsed IDC",
        "delta_cr_km": -125.0,
        "type": "step",
        "note": "3× shorter build schedule slashes financing interest during construction, labor & overhead.",
    },
    {
        "id": "cheap_materials",
        "label": "80% Cheaper Green Materials & Power",
        "delta_cr_km": -111.0,
        "type": "step",
        "note": "Carbon-neutral concrete, automated precast, abundant renewable/nuclear-era electricity.",
    },
    {
        "id": "muck_credit",
        "label": "Closed-Loop Muck → Aggregate Credit",
        "delta_cr_km": -19.0,
        "type": "credit",
        "note": "Twin-tube 12.5 m hard-rock bore (~₹9.6 Cr/km per bore × 2 ≈ ₹19 Cr/km net rock + disposal savings).",
    },
]

# Transport mode specifications (2040–2060 electric era, real 2025 INR)
TRANSPORT_MODES = {
    "etruck": {
        "name": "Autonomous 40t Electric Tipper",
        "short": "E-Truck (40t)",
        "color": "#C0553A",
        "kwh_per_t_km": 0.055,
        "non_energy_inr_t_km": 2.29,     # Tire wear, autonomous chassis capex, 4th-power road wear, congestion
        "terminal_inr_t": 35.0,          # Loading + weighing + tip turnaround
    },
    "conveyor": {
        "name": "Covered Overland Pipe Conveyor",
        "short": "Pipe Conveyor",
        "color": "#B58129",
        "kwh_per_t_km": 0.020,
        "non_energy_inr_t_km": 1.71,     # Opex + amortized ₹11 Cr/km capex at 10 Mt/yr steady flow
        "terminal_inr_t": 42.0,          # Transfer hoppers + enclosed urban discharge silo
    },
    "rail": {
        "name": "Heavy-Haul Electrified Unit Rail",
        "short": "Electric Rail",
        "color": "#445B7E",
        "kwh_per_t_km": 0.015,
        "non_energy_inr_t_km": 0.82,     # Rolling stock + track maintenance + line haul
        "terminal_inr_t": 105.0,         # Quarry rail siding + urban unloading + short feeder
    },
    "barge": {
        "name": "Coastal / Inland Electric Barge",
        "short": "Electric Barge",
        "color": "#4B7957",
        "kwh_per_t_km": 0.011,
        "non_energy_inr_t_km": 0.53,     # Barge hull + propulsion + port fairway fees
        "terminal_inr_t": 145.0,         # Dual-port grab/conveyor transshipment + feeder
    },
}

# 10 Indian Megacities — geological & logistical case atlas
CITY_SPECS: list[dict[str, Any]] = [
    {
        "id": "mumbai",
        "name": "Mumbai MMR",
        "state": "Maharashtra",
        "geology_id": "deccan_basalt",
        "overburden_m": 12,
        "quarry_ring_km": 68,
        "coastal": True,
        "cement_2025_mt": 14.0,
        "urban_river_sand_cap_mt": 1.8,
        "tbm_km_yr_2050": 180,
        "cavern_demand_share_pct": 34.0,   # High land value + coastal stormwater + data/utility vaults
        "preferred_external_mode": "barge",
        "notes": "Deccan Basalt directly under island & suburbs; ultra-high land value makes mined caverns + barge rim supply ideal.",
    },
    {
        "id": "bengaluru",
        "name": "Bengaluru",
        "state": "Karnataka",
        "geology_id": "peninsular_granite",
        "overburden_m": 16,
        "quarry_ring_km": 48,
        "coastal": False,
        "cement_2025_mt": 8.5,
        "urban_river_sand_cap_mt": 1.1,
        "tbm_km_yr_2050": 145,
        "cavern_demand_share_pct": 30.0,
        "preferred_external_mode": "conveyor",
        "notes": "Competent Peninsular Gneiss enables stacked metro/road bores + dedicated pipe conveyors from ring quarries.",
    },
    {
        "id": "hyderabad",
        "name": "Hyderabad",
        "state": "Telangana",
        "geology_id": "peninsular_granite",
        "overburden_m": 10,
        "quarry_ring_km": 42,
        "coastal": False,
        "cement_2025_mt": 9.2,
        "urban_river_sand_cap_mt": 1.5,
        "tbm_km_yr_2050": 130,
        "cavern_demand_share_pct": 28.0,
        "preferred_external_mode": "conveyor",
        "notes": "Shallow Archaean granite sheet — arguably India's easiest hard-rock geology for low-cost TBM + cavern quarries.",
    },
    {
        "id": "pune",
        "name": "Pune",
        "state": "Maharashtra",
        "geology_id": "deccan_basalt",
        "overburden_m": 9,
        "quarry_ring_km": 36,
        "coastal": False,
        "cement_2025_mt": 6.2,
        "urban_river_sand_cap_mt": 0.9,
        "tbm_km_yr_2050": 95,
        "cavern_demand_share_pct": 26.0,
        "preferred_external_mode": "conveyor",
        "notes": "Dense basalt ridges on three flanks allow ultra-short covered pipe conveyors paired with urban road/water bores.",
    },
    {
        "id": "chennai",
        "name": "Chennai",
        "state": "Tamil Nadu",
        "geology_id": "coastal_charnockite",
        "overburden_m": 28,
        "quarry_ring_km": 58,
        "coastal": True,
        "cement_2025_mt": 7.8,
        "urban_river_sand_cap_mt": 1.0,
        "tbm_km_yr_2050": 110,
        "cavern_demand_share_pct": 22.0,
        "preferred_external_mode": "barge",
        "notes": "Coastal alluvium masks deep charnockite; deep stormwater/metro bores plus coastal aggregate barges fit best.",
    },
    {
        "id": "nagpur",
        "name": "Nagpur",
        "state": "Maharashtra",
        "geology_id": "deccan_basalt",
        "overburden_m": 11,
        "quarry_ring_km": 30,
        "coastal": False,
        "cement_2025_mt": 3.4,
        "urban_river_sand_cap_mt": 0.8,
        "tbm_km_yr_2050": 55,
        "cavern_demand_share_pct": 18.0,
        "preferred_external_mode": "etruck",
        "notes": "Lower density & 30 km rim quarries mean short-haul autonomous e-trucks & conveyors compete tightly with caverns.",
    },
    {
        "id": "delhi_ncr",
        "name": "Delhi-NCR",
        "state": "NCR / HR / UP",
        "geology_id": "indo_gangetic_alluvium",
        "overburden_m": 220,
        "quarry_ring_km": 115,
        "coastal": False,
        "cement_2025_mt": 16.5,
        "urban_river_sand_cap_mt": 2.4,
        "tbm_km_yr_2050": 210,
        "cavern_demand_share_pct": 0.0,
        "preferred_external_mode": "rail",
        "notes": "Mostly deep alluvium except south Aravalli edge; TBM yields silt/fill only. Dedicated unit-rail corridors are essential.",
    },
    {
        "id": "kolkata",
        "name": "Kolkata",
        "state": "West Bengal",
        "geology_id": "indo_gangetic_alluvium",
        "overburden_m": 1200,
        "quarry_ring_km": 195,
        "coastal": True,
        "cement_2025_mt": 6.8,
        "urban_river_sand_cap_mt": 1.6,
        "tbm_km_yr_2050": 85,
        "cavern_demand_share_pct": 0.0,
        "preferred_external_mode": "rail",
        "notes": "Deep Bengal delta alluvium (>1 km). Zero local coarse rock; depends on electrified unit rail from Jharkhand/Rajmahal + river barges.",
    },
    {
        "id": "lucknow_patna",
        "name": "Lucknow–Patna Belt",
        "state": "UP / Bihar",
        "geology_id": "indo_gangetic_alluvium",
        "overburden_m": 950,
        "quarry_ring_km": 165,
        "coastal": False,
        "cement_2025_mt": 7.5,
        "urban_river_sand_cap_mt": 2.1,
        "tbm_km_yr_2050": 75,
        "cavern_demand_share_pct": 0.0,
        "preferred_external_mode": "rail",
        "notes": "Heart of Ganga alluvium. Vindhyan & Chota Nagpur rim quarries linked by heavy-haul electric rail beat trucking decisively.",
    },
    {
        "id": "ahmedabad_surat",
        "name": "Ahmedabad–Surat",
        "state": "Gujarat",
        "geology_id": "indo_gangetic_alluvium",
        "overburden_m": 310,
        "quarry_ring_km": 92,
        "coastal": True,
        "cement_2025_mt": 9.0,
        "urban_river_sand_cap_mt": 1.4,
        "tbm_km_yr_2050": 115,
        "cavern_demand_share_pct": 0.0,
        "preferred_external_mode": "barge",
        "notes": "Alluvial plains with sea access; Saurashtra basalt shipped via electric coastal barge + electric rail replaces diesel tippers.",
    },
]


# ---------------------------------------------------------------------------
# 2. Core Calculation Functions
# ---------------------------------------------------------------------------

def mix_density_kg_m3() -> float:
    p = EMPIRICAL_2025
    return (
        p["mix_cement_kg_m3"]
        + p["mix_fine_sand_kg_m3"]
        + p["mix_coarse_agg_kg_m3"]
        + p["mix_water_kg_m3"]
    )


def compute_macro_scenario(multiplier: float = 15.0) -> dict[str, Any]:
    """Exact mass & volume balance for an N-times Indian concrete year vs 2025."""
    p = EMPIRICAL_2025
    s = SCENARIO_2040_2060

    cement_mt = p["india_cement_mt_yr"] * multiplier
    concrete_m3 = (cement_mt * 1e9) / p["mix_cement_kg_m3"]  # m³/yr
    fine_mt = (concrete_m3 * p["mix_fine_sand_kg_m3"]) / 1e9
    coarse_mt = (concrete_m3 * p["mix_coarse_agg_kg_m3"]) / 1e9
    water_mt = (concrete_m3 * p["mix_water_kg_m3"]) / 1e9
    concrete_mt = cement_mt + fine_mt + coarse_mt + water_mt
    agg_mt = fine_mt + coarse_mt
    agg_gt = agg_mt / 1000.0

    # Bedrock solid volume equivalent (in-situ before swell)
    solid_rock_km3_yr = (agg_gt * 1e9) / (p["bedrock_density_t_m3"] * 1e9)
    cube_edge_km_yr = solid_rock_km3_yr ** (1.0 / 3.0)

    cum_years = s["horizon_years"]
    cum_agg_gt = agg_gt * cum_years
    cum_rock_km3 = solid_rock_km3_yr * cum_years
    cum_cube_edge_km = cum_rock_km3 ** (1.0 / 3.0)

    river_cap_gt = p["sustainable_river_sand_gt_yr"]
    fine_gt = fine_mt / 1000.0
    river_share_of_sand_pct = min(100.0, (river_cap_gt / fine_gt) * 100.0)
    msand_required_gt = max(0.0, fine_gt - river_cap_gt)
    overshoot_vs_river = fine_gt / river_cap_gt

    # 2025-equivalent e-truck fleet trips at 40 t payload
    annual_truck_trips_m = (agg_mt / s["truck_payload_t"])  # millions of loaded trips/yr

    return {
        "multiplier": multiplier,
        "cement_mt_yr": round(cement_mt, 2),
        "fine_sand_mt_yr": round(fine_mt, 2),
        "coarse_agg_mt_yr": round(coarse_mt, 2),
        "water_mt_yr": round(water_mt, 2),
        "concrete_mt_yr": round(concrete_mt, 2),
        "concrete_b_m3_yr": round(concrete_m3 / 1e9, 3),
        "total_agg_gt_yr": round(agg_gt, 3),
        "fine_sand_gt_yr": round(fine_gt, 3),
        "coarse_agg_gt_yr": round(coarse_mt / 1000.0, 3),
        "solid_rock_km3_yr": round(solid_rock_km3_yr, 3),
        "cube_edge_km_yr": round(cube_edge_km_yr, 3),
        "cum_20yr_agg_gt": round(cum_agg_gt, 2),
        "cum_20yr_rock_km3": round(cum_rock_km3, 2),
        "cum_20yr_cube_edge_km": round(cum_cube_edge_km, 3),
        "river_sand_cap_gt_yr": river_cap_gt,
        "river_share_of_sand_pct": round(river_share_of_sand_pct, 2),
        "river_overshoot_x": round(overshoot_vs_river, 1),
        "msand_required_gt_yr": round(msand_required_gt, 3),
        "loaded_40t_trips_billions_yr": round(annual_truck_trips_m / 1000.0, 3),
    }


def compute_energy_budget(
    concrete_multiplier: float = 15.0,
    energy_multiplier: float = 10.0,
    tunnel_multiplier: float = 10.0,
    avg_haul_km: float = 65.0,
) -> dict[str, Any]:
    """Compare concrete/aggregate/tunneling electricity against 10x–30x Indian grid."""
    macro = compute_macro_scenario(concrete_multiplier)
    s = SCENARIO_2040_2060
    p = EMPIRICAL_2025

    grid_twh = p["india_grid_twh_yr"] * energy_multiplier
    agg_tonnes = macro["total_agg_gt_yr"] * 1e9
    cement_tonnes = macro["cement_mt_yr"] * 1e6

    # TWh = tonnes * kWh/t / 1e9
    vsi_crush_twh = (agg_tonnes * s["vsi_crush_kwh_per_t"]) / 1e9
    # Blended 2050 electric haul (avg 0.022 kWh/t-km across rail/conveyor/barge/e-truck)
    blended_haul_kwh_t_km = 0.022
    haul_twh = (agg_tonnes * avg_haul_km * blended_haul_kwh_t_km) / 1e9

    # Tunneling energy for national bore km at avg 10.5 m diameter
    avg_bore_area = math.pi * (10.5 / 2.0) ** 2
    tunnel_km = p["baseline_tunnel_km_yr"] * tunnel_multiplier
    tunnel_tonnes = tunnel_km * 1000.0 * avg_bore_area * p["bedrock_density_t_m3"]
    tbm_twh = (tunnel_tonnes * s["tbm_kwh_per_t"]) / 1e9

    cement_twh = (cement_tonnes * s["electric_cement_kwh_per_t"]) / 1e9

    earth_moving_twh = vsi_crush_twh + haul_twh + tbm_twh
    total_construction_twh = earth_moving_twh + cement_twh

    return {
        "concrete_multiplier": concrete_multiplier,
        "energy_multiplier": energy_multiplier,
        "tunnel_multiplier": tunnel_multiplier,
        "grid_twh_yr": round(grid_twh, 1),
        "vsi_crush_twh": round(vsi_crush_twh, 1),
        "haul_twh": round(haul_twh, 1),
        "tbm_twh": round(tbm_twh, 1),
        "cement_twh": round(cement_twh, 1),
        "earth_moving_twh": round(earth_moving_twh, 1),
        "total_construction_twh": round(total_construction_twh, 1),
        "earth_moving_pct_of_grid": round((earth_moving_twh / grid_twh) * 100.0, 2),
        "total_pct_of_grid": round((total_construction_twh / grid_twh) * 100.0, 2),
    }


def compute_tbm_yield(
    outer_diam_m: float,
    lining_thick_m: float,
    geology_id: str = "deccan_basalt",
) -> dict[str, Any]:
    """Exact circular bore rock yield, lining self-consumption, and net usable surplus per km."""
    geo = GEOLOGY_PROFILES[geology_id]
    r_out = outer_diam_m / 2.0
    r_in = max(0.0, r_out - lining_thick_m)
    excav_m3_km = math.pi * (r_out ** 2) * 1000.0
    lining_m3_km = math.pi * (r_out ** 2 - r_in ** 2) * 1000.0

    # Aggregate mass required per m³ of segmental lining concrete (IS 456/10262)
    agg_per_m3_concrete_t = (
        EMPIRICAL_2025["mix_fine_sand_kg_m3"] + EMPIRICAL_2025["mix_coarse_agg_kg_m3"]
    ) / 1000.0
    lining_agg_t_km = lining_m3_km * agg_per_m3_concrete_t

    excav_t_km = excav_m3_km * geo["density_t_m3"]
    usable_recovery = geo["coarse_recovery"] + geo["msand_recovery"]
    gross_usable_t_km = excav_t_km * usable_recovery
    coarse_usable_t_km = excav_t_km * geo["coarse_recovery"]
    msand_usable_t_km = excav_t_km * geo["msand_recovery"]
    fines_loss_t_km = excav_t_km * (1.0 - usable_recovery)

    # Lining draws from local usable rock if geology supplies structural coarse rock
    if geo["is_hard_rock"]:
        net_surplus_t_km = max(0.0, gross_usable_t_km - lining_agg_t_km)
        self_consumption_pct = (lining_agg_t_km / excav_t_km) * 100.0
    else:
        net_surplus_t_km = msand_usable_t_km  # Fill/non-structural sand only; lining needs imported coarse rock
        self_consumption_pct = (lining_agg_t_km / excav_t_km) * 100.0

    # Muck value + avoided disposal credit at ₹100 Cr/km reference
    agg_value_inr_t = 340.0 if geo["is_hard_rock"] else 65.0
    disposal_avoided_inr_t = SCENARIO_2040_2060["muck_disposal_avoided_inr_t"]
    crushing_opex_inr_t = SCENARIO_2040_2060["urban_vsi_capex_opex_inr_t"] if geo["is_hard_rock"] else 85.0
    net_credit_inr_km = (
        net_surplus_t_km * agg_value_inr_t
        + excav_t_km * usable_recovery * disposal_avoided_inr_t
        - excav_t_km * usable_recovery * crushing_opex_inr_t
    )
    net_credit_cr_km = net_credit_inr_km / 1e7

    return {
        "outer_diam_m": outer_diam_m,
        "lining_thick_m": lining_thick_m,
        "geology_id": geology_id,
        "excav_m3_km": round(excav_m3_km, 1),
        "excav_t_km": round(excav_t_km, 0),
        "excav_mt_km": round(excav_t_km / 1e6, 4),
        "lining_m3_km": round(lining_m3_km, 1),
        "lining_agg_t_km": round(lining_agg_t_km, 0),
        "lining_self_consumption_pct": round(self_consumption_pct, 2),
        "usable_recovery_pct": round(usable_recovery * 100.0, 1),
        "coarse_usable_t_km": round(coarse_usable_t_km, 0),
        "msand_usable_t_km": round(msand_usable_t_km, 0),
        "fines_loss_t_km": round(fines_loss_t_km, 0),
        "net_surplus_t_km": round(net_surplus_t_km, 0),
        "net_surplus_mt_km": round(net_surplus_t_km / 1e6, 4),
        "net_credit_cr_km": round(net_credit_cr_km, 2),
        "credit_pct_of_100cr": round((net_credit_cr_km / 100.0) * 100.0, 1),
    }


def compute_cost_bridge() -> list[dict[str, Any]]:
    """Compute running cumulative totals for the ₹1,000 → ₹100 Cr/km waterfall."""
    rows = []
    running = 0.0
    for item in COST_BRIDGE_LEVERS:
        if item["type"] == "start":
            start = 0.0
            end = item["delta_cr_km"]
            running = end
        else:
            start = running
            end = running + item["delta_cr_km"]
            running = end
        rows.append({
            **item,
            "start_cr_km": round(start, 2),
            "end_cr_km": round(end, 2),
        })
    return rows


def compute_national_tunnel_scale(concrete_multiplier: float = 15.0) -> list[dict[str, Any]]:
    """Honesty check: how much of national concrete demand can linear tunnels supply?"""
    macro = compute_macro_scenario(concrete_multiplier)
    demand_gt = macro["total_agg_gt_yr"]
    base_km = EMPIRICAL_2025["baseline_tunnel_km_yr"]
    hard_share = SCENARIO_2040_2060["hard_rock_tbm_fraction"]
    # Representative blended bore diameter 10.5 m, 0.42 m lining
    yield_hard = compute_tbm_yield(10.5, 0.42, "deccan_basalt")

    out = []
    for tmult in SCENARIO_2040_2060["tunnel_multipliers"]:
        km_yr = base_km * tmult
        hard_km = km_yr * hard_share
        net_gt = (hard_km * yield_hard["net_surplus_t_km"]) / 1e9
        share_pct = (net_gt / demand_gt) * 100.0
        capex_lakh_cr = (km_yr * (1000.0 if tmult == 1 else 100.0)) / 1e5
        out.append({
            "tunnel_multiplier": tmult,
            "annual_km": round(km_yr, 0),
            "hard_rock_km": round(hard_km, 0),
            "net_usable_gt_yr": round(net_gt, 3),
            "share_of_national_demand_pct": round(share_pct, 2),
            "implied_capex_lakh_cr_yr": round(capex_lakh_cr, 2),
        })
    return out


def mode_cost_inr_per_t(
    mode: str,
    distance_km: float,
    power_inr_kwh: float = 2.0,
) -> float:
    """Delivered aggregate transport cost (INR/t, real 2025) excluding mine-mouth rock price."""
    m = TRANSPORT_MODES[mode]
    return m["terminal_inr_t"] + distance_km * (
        m["non_energy_inr_t_km"] + m["kwh_per_t_km"] * power_inr_kwh
    )


def urban_cavern_net_cost_inr_per_t(
    power_inr_kwh: float = 2.0,
    cavern_lease_credit_inr_t: float = 120.0,
    tbm_cost_cr_km: float = 100.0,
    geology_id: str = "deccan_basalt",
) -> float:
    """Incremental net cost (INR/t) of producing usable aggregate directly beneath a city.

    Starts from urban VSI crushing + vertical shaft hoisting + 5 km urban feeder, adds
    incremental mining premium scaled modestly with tunneling cost, minus avoided muck
    disposal credit (for co-produced bores) and partial subsurface cavern space lease credit.
    """
    geo = GEOLOGY_PROFILES[geology_id]
    if not geo["is_hard_rock"]:
        return 9999.0  # Infeasible for structural coarse rock in deep alluvium

    s = SCENARIO_2040_2060
    base_processing = s["urban_vsi_capex_opex_inr_t"] + (s["vsi_crush_kwh_per_t"] + geo["tbm_kwh_per_t"]) * power_inr_kwh
    # Short 5 km autonomous urban electric shuttle from shaft head to batching plant
    local_feeder = mode_cost_inr_inr_t_short(5.0, power_inr_kwh)
    # Excavation cost premium for dedicated hard-rock cavern mining (~₹265/t at ₹100 Cr/km parity)
    excav_premium = 265.0 * (tbm_cost_cr_km / 100.0)
    # Blended credit: avoided outward muck haul/tip + subsurface cavern real-estate lease
    # (for dedicated cavern quarries, lease credit replaces muck credit)
    net = base_processing + local_feeder + excav_premium - cavern_lease_credit_inr_t
    return max(40.0, net)


def mode_cost_inr_inr_t_short(km: float, power_inr_kwh: float) -> float:
    return 18.0 + km * (2.15 + 0.055 * power_inr_kwh)


def compute_transport_curves(
    power_inr_kwh: float = 2.0,
    cavern_lease_credit_inr_t: float = 120.0,
    tbm_cost_cr_km: float = 100.0,
    geology_id: str = "deccan_basalt",
    max_km: int = 300,
    step_km: int = 10,
) -> dict[str, Any]:
    """Delivered cost (INR/t, excl. common ₹180/t rim quarry rock-face cost) vs haul distance."""
    rim_quarry_base_inr_t = 180.0
    cavern_cost = urban_cavern_net_cost_inr_per_t(
        power_inr_kwh=power_inr_kwh,
        cavern_lease_credit_inr_t=cavern_lease_credit_inr_t,
        tbm_cost_cr_km=tbm_cost_cr_km,
        geology_id=geology_id,
    )
    points = []
    for d in range(0, max_km + 1, step_km):
        row = {
            "km": d,
            "etruck": round(rim_quarry_base_inr_t + mode_cost_inr_per_t("etruck", d, power_inr_kwh), 1),
            "conveyor": round(rim_quarry_base_inr_t + mode_cost_inr_per_t("conveyor", d, power_inr_kwh), 1),
            "rail": round(rim_quarry_base_inr_t + mode_cost_inr_per_t("rail", d, power_inr_kwh), 1),
            "barge": round(rim_quarry_base_inr_t + mode_cost_inr_per_t("barge", d, power_inr_kwh), 1),
            "cavern": round(cavern_cost, 1) if GEOLOGY_PROFILES[geology_id]["is_hard_rock"] else None,
        }
        points.append(row)

    # Exact linear break-even distances where cavern beats each external mode
    breakevens: dict[str, float | None] = {}
    if GEOLOGY_PROFILES[geology_id]["is_hard_rock"]:
        for mkey, spec in TRANSPORT_MODES.items():
            slope = spec["non_energy_inr_t_km"] + spec["kwh_per_t_km"] * power_inr_kwh
            intercept = rim_quarry_base_inr_t + spec["terminal_inr_t"]
            d_star = (cavern_cost - intercept) / slope
            breakevens[mkey] = round(max(0.0, d_star), 1)
    else:
        breakevens = {mkey: None for mkey in TRANSPORT_MODES}

    # Highway truck saturation for a 50 Mt/yr single-city aggregate inflow
    ref_mt = 50.0
    trips_yr = (ref_mt * 1e6) / SCENARIO_2040_2060["truck_payload_t"]
    # Loaded trucks/hr assuming 20 active haul hours/day, 350 days/yr
    loaded_per_hr = trips_yr / (20.0 * 350.0)
    both_ways_per_hr = loaded_per_hr * 2.0
    lane_pct = (loaded_per_hr / SCENARIO_2040_2060["highway_truck_lane_cap_hr"]) * 100.0

    # Crossover distances among surface modes
    def cross(a: str, b: str) -> float:
        ma, mb = TRANSPORT_MODES[a], TRANSPORT_MODES[b]
        sa = ma["non_energy_inr_t_km"] + ma["kwh_per_t_km"] * power_inr_kwh
        sb = mb["non_energy_inr_t_km"] + mb["kwh_per_t_km"] * power_inr_kwh
        return round((mb["terminal_inr_t"] - ma["terminal_inr_t"]) / (sa - sb), 1)

    return {
        "power_inr_kwh": power_inr_kwh,
        "cavern_lease_credit_inr_t": cavern_lease_credit_inr_t,
        "tbm_cost_cr_km": tbm_cost_cr_km,
        "rim_quarry_base_inr_t": rim_quarry_base_inr_t,
        "cavern_delivered_inr_t": round(cavern_cost, 1) if GEOLOGY_PROFILES[geology_id]["is_hard_rock"] else None,
        "breakeven_vs_cavern_km": breakevens,
        "mode_crossovers_km": {
            "etruck_to_conveyor": cross("etruck", "conveyor"),
            "conveyor_to_rail": cross("conveyor", "rail"),
            "rail_to_barge": cross("rail", "barge"),
        },
        "highway_saturation_50mt": {
            "annual_mt": ref_mt,
            "loaded_trips_m_yr": round(trips_yr / 1e6, 3),
            "loaded_trucks_per_hr": round(loaded_per_hr, 1),
            "both_ways_trucks_per_hr": round(both_ways_per_hr, 1),
            "pct_of_single_heavy_lane": round(lane_pct, 1),
            "interval_seconds_loaded": round(3600.0 / loaded_per_hr, 1),
        },
        "curves": points,
    }


def compute_city_atlas(multiplier: float = 15.0) -> list[dict[str, Any]]:
    """Compute geology-specific sustainable 2050 supply portfolio for 10 Indian metros."""
    p = EMPIRICAL_2025
    s = SCENARIO_2040_2060
    agg_per_cement = (p["mix_fine_sand_kg_m3"] + p["mix_coarse_agg_kg_m3"]) / p["mix_cement_kg_m3"]
    power = s["default_power_inr_kwh"]

    rows = []
    for c in CITY_SPECS:
        geo = GEOLOGY_PROFILES[c["geology_id"]]
        demand_2025_mt = c["cement_2025_mt"] * agg_per_cement
        demand_2050_mt = demand_2025_mt * multiplier

        # Linear TBM bore yield (avg 10.5 m diameter)
        tbm_info = compute_tbm_yield(10.5, 0.42, c["geology_id"])
        tbm_usable_mt = (c["tbm_km_yr_2050"] * tbm_info["net_surplus_t_km"]) / 1e6 if geo["is_hard_rock"] else 0.0
        tbm_pct = min(22.0, (tbm_usable_mt / demand_2050_mt) * 100.0) if geo["is_hard_rock"] else 0.0

        cavern_pct = c["cavern_demand_share_pct"] if geo["is_hard_rock"] else 0.0
        circular_pct = s["circular_rca_share_pct"]
        external_pct = max(0.0, 100.0 - tbm_pct - cavern_pct - circular_pct)

        # Normalize to exact 100.0%
        total_p = tbm_pct + cavern_pct + external_pct + circular_pct
        tbm_pct = round((tbm_pct / total_p) * 100.0, 1)
        cavern_pct = round((cavern_pct / total_p) * 100.0, 1)
        circular_pct = round((circular_pct / total_p) * 100.0, 1)
        external_pct = round(100.0 - tbm_pct - cavern_pct - circular_pct, 1)

        local_avoided_mt = demand_2050_mt * ((tbm_pct + cavern_pct + circular_pct) / 100.0)
        truck_trips_eliminated_m = local_avoided_mt * 1e6 / s["truck_payload_t"] / 1e6

        # Compare all-e-truck baseline vs optimal 2050 portfolio
        all_etruck_inr_t = mode_cost_inr_per_t("etruck", c["quarry_ring_km"], power)
        ext_mode_inr_t = mode_cost_inr_per_t(c["preferred_external_mode"], c["quarry_ring_km"], power)
        savings_external_cr = (demand_2050_mt * (external_pct / 100.0) * 1e6 * max(0.0, all_etruck_inr_t - ext_mode_inr_t)) / 1e7
        savings_local_cr = (local_avoided_mt * 1e6 * all_etruck_inr_t * 0.85) / 1e7  # 85% haul avoided
        total_savings_cr_yr = savings_external_cr + savings_local_cr

        river_overshoot_2050 = (
            (c["cement_2025_mt"] * multiplier * (p["mix_fine_sand_kg_m3"] / p["mix_cement_kg_m3"]))
            / c["urban_river_sand_cap_mt"]
        )

        rows.append({
            "id": c["id"],
            "name": c["name"],
            "state": c["state"],
            "geology_id": c["geology_id"],
            "geology_name": geo["name"],
            "is_hard_rock": geo["is_hard_rock"],
            "overburden_m": c["overburden_m"],
            "quarry_ring_km": c["quarry_ring_km"],
            "coastal": c["coastal"],
            "preferred_external_mode": c["preferred_external_mode"],
            "preferred_external_mode_name": TRANSPORT_MODES[c["preferred_external_mode"]]["short"],
            "demand_2025_mt": round(demand_2025_mt, 1),
            "demand_2050_mt": round(demand_2050_mt, 1),
            "river_sand_overshoot_2050_x": round(river_overshoot_2050, 1),
            "tbm_km_yr_2050": c["tbm_km_yr_2050"],
            "tbm_usable_mt_yr": round(tbm_usable_mt, 2),
            "portfolio": {
                "urban_tbm_pct": tbm_pct,
                "functional_caverns_pct": cavern_pct,
                "external_rim_quarry_pct": external_pct,
                "circular_rca_pct": circular_pct,
            },
            "all_etruck_cost_inr_t": round(all_etruck_inr_t, 1),
            "optimal_ext_cost_inr_t": round(ext_mode_inr_t, 1),
            "truck_trips_eliminated_m_yr": round(truck_trips_eliminated_m, 2),
            "annual_transport_savings_cr": round(total_savings_cr_yr, 0),
            "notes": c["notes"],
        })
    return rows


def evaluate_custom_scenario(
    concrete_mult: float = 15.0,
    tbm_cost_cr_km: float = 100.0,
    geology_id: str = "deccan_basalt",
    haul_km: float = 60.0,
    cavern_credit_inr_t: float = 120.0,
    power_inr_kwh: float = 2.0,
) -> dict[str, Any]:
    """Standalone scenario evaluator — mirrored identically in web/js/app.js for parity tests."""
    p = EMPIRICAL_2025
    s = SCENARIO_2040_2060
    geo = GEOLOGY_PROFILES[geology_id]

    cement_mt = p["india_cement_mt_yr"] * concrete_mult
    concrete_m3 = (cement_mt * 1e9) / p["mix_cement_kg_m3"]
    agg_gt = (concrete_m3 * (p["mix_fine_sand_kg_m3"] + p["mix_coarse_agg_kg_m3"])) / 1e12
    rock_km3 = (agg_gt * 1e9) / (p["bedrock_density_t_m3"] * 1e9)

    rim_base = 180.0
    etruck = rim_base + mode_cost_inr_per_t("etruck", haul_km, power_inr_kwh)
    conveyor = rim_base + mode_cost_inr_per_t("conveyor", haul_km, power_inr_kwh)
    rail = rim_base + mode_cost_inr_per_t("rail", haul_km, power_inr_kwh)
    barge = rim_base + mode_cost_inr_per_t("barge", haul_km, power_inr_kwh)

    if geo["is_hard_rock"]:
        cavern = urban_cavern_net_cost_inr_per_t(
            power_inr_kwh=power_inr_kwh,
            cavern_lease_credit_inr_t=cavern_credit_inr_t,
            tbm_cost_cr_km=tbm_cost_cr_km,
            geology_id=geology_id,
        )
        slope_et = TRANSPORT_MODES["etruck"]["non_energy_inr_t_km"] + TRANSPORT_MODES["etruck"]["kwh_per_t_km"] * power_inr_kwh
        d_star_etruck = max(0.0, (cavern - (rim_base + TRANSPORT_MODES["etruck"]["terminal_inr_t"])) / slope_et)
    else:
        cavern = None
        d_star_etruck = None

    candidates = [
        ("etruck", etruck),
        ("conveyor", conveyor),
        ("rail", rail),
        ("barge", barge),
    ]
    if cavern is not None:
        candidates.append(("cavern", cavern))
    winner_mode, winner_cost = min(candidates, key=lambda kv: kv[1])

    # National grid energy share at 10x baseline grid (18,000 TWh/yr)
    grid_10x = p["india_grid_twh_yr"] * 10.0
    crush_twh = (agg_gt * 1e9 * s["vsi_crush_kwh_per_t"]) / 1e9
    haul_twh = (agg_gt * 1e9 * haul_km * 0.022) / 1e9
    energy_share_10x_pct = ((crush_twh + haul_twh) / grid_10x) * 100.0

    # Truck trips avoided for a 50 Mt/yr city if 35% supplied locally in hard rock
    local_share = 0.35 if geo["is_hard_rock"] else 0.12
    trips_avoided_m = (50.0 * local_share * 1e6) / s["truck_payload_t"] / 1e6

    return {
        "agg_gt_yr": round(agg_gt, 3),
        "solid_rock_km3_yr": round(rock_km3, 3),
        "etruck_inr_t": round(etruck, 1),
        "conveyor_inr_t": round(conveyor, 1),
        "rail_inr_t": round(rail, 1),
        "barge_inr_t": round(barge, 1),
        "cavern_inr_t": round(cavern, 1) if cavern is not None else None,
        "breakeven_etruck_km": round(d_star_etruck, 1) if d_star_etruck is not None else None,
        "winner_mode": winner_mode,
        "winner_cost_inr_t": round(winner_cost, 1),
        "energy_share_10x_pct": round(energy_share_10x_pct, 2),
        "trips_avoided_per_50mt_city_m": round(trips_avoided_m, 3),
    }


def build_summary_payload() -> dict[str, Any]:
    """Assemble full structured dataset consumed by web SPA, figures, and paper."""
    default_m = SCENARIO_2040_2060["default_multiplier"]
    macro_list = [compute_macro_scenario(m) for m in SCENARIO_2040_2060["concrete_multipliers"]]
    energy_matrix = [
        compute_energy_budget(concrete_multiplier=cm, energy_multiplier=em, tunnel_multiplier=10.0)
        for cm in [10, 15, 20]
        for em in [1, 10, 20, 30]
    ]
    tbm_yields = {
        geo_id: [
            {**tc, **compute_tbm_yield(tc["outer_diam_m"], tc["lining_thick_m"], geo_id)}
            for tc in TUNNEL_CLASSES
        ]
        for geo_id in GEOLOGY_PROFILES
    }
    bridge = compute_cost_bridge()
    nat_scale = compute_national_tunnel_scale(default_m)
    transport = compute_transport_curves(
        power_inr_kwh=SCENARIO_2040_2060["default_power_inr_kwh"],
        cavern_lease_credit_inr_t=SCENARIO_2040_2060["cavern_default_lease_credit_inr_t"],
        tbm_cost_cr_km=SCENARIO_2040_2060["tbm_cost_2050_cr_km"],
        geology_id="deccan_basalt",
    )
    cities = compute_city_atlas(default_m)

    # Headline KPI snapshot
    m15 = compute_macro_scenario(15)
    e15_10 = compute_energy_budget(15, 10, 10)
    tbm12 = compute_tbm_yield(12.5, 0.50, "deccan_basalt")

    return {
        "schema_version": "1.0.0",
        "title": "SubsurfaceQuarry — Mining Your Own City's Bedrock",
        "empirical_2025": EMPIRICAL_2025,
        "scenario_2040_2060": SCENARIO_2040_2060,
        "geology_profiles": GEOLOGY_PROFILES,
        "transport_modes": TRANSPORT_MODES,
        "headline": {
            "agg_15x_gt_yr": m15["total_agg_gt_yr"],
            "agg_20yr_cum_gt": m15["cum_20yr_agg_gt"],
            "rock_cube_20yr_edge_km": m15["cum_20yr_cube_edge_km"],
            "river_overshoot_15x": m15["river_overshoot_x"],
            "tbm_cost_2025_cr_km": EMPIRICAL_2025["metro_tbm_cost_2025_cr_km"],
            "tbm_cost_2050_cr_km": SCENARIO_2040_2060["tbm_cost_2050_cr_km"],
            "tbm_125m_credit_cr_km": tbm12["net_credit_cr_km"],
            "tbm_125m_credit_pct": tbm12["credit_pct_of_100cr"],
            "breakeven_etruck_km": transport["breakeven_vs_cavern_km"]["etruck"],
            "breakeven_conveyor_km": transport["breakeven_vs_cavern_km"]["conveyor"],
            "earth_energy_share_10x_pct": e15_10["earth_moving_pct_of_grid"],
            "linear_tbm_10x_share_pct": nat_scale[1]["share_of_national_demand_pct"],
            "linear_tbm_20x_share_pct": nat_scale[2]["share_of_national_demand_pct"],
        },
        "macro_scenarios": macro_list,
        "energy_matrix": energy_matrix,
        "tbm_yields": tbm_yields,
        "cost_bridge": bridge,
        "national_tunnel_scale": nat_scale,
        "transport": transport,
        "cities": cities,
        "parity_sample": evaluate_custom_scenario(),
    }
