"""Unit, conservation, monotonicity & Python/JS parity tests for SubsurfaceQuarry."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import subsurface_model as sm


def test_mass_conservation():
    for mult in [1, 10, 15, 20]:
        m = sm.compute_macro_scenario(mult)
        parts = m["cement_mt_yr"] + m["fine_sand_mt_yr"] + m["coarse_agg_mt_yr"] + m["water_mt_yr"]
        assert abs(parts - m["concrete_mt_yr"]) < 0.1, f"Mass mismatch at {mult}x"
        assert abs((m["fine_sand_gt_yr"] + m["coarse_agg_gt_yr"]) - m["total_agg_gt_yr"]) < 0.005


def test_river_sand_exhausted():
    m15 = sm.compute_macro_scenario(15)
    assert m15["river_share_of_sand_pct"] < 1.0
    assert m15["river_overshoot_x"] > 100.0
    assert m15["msand_required_gt_yr"] > 12.0


def test_energy_not_bottleneck():
    e15_10 = sm.compute_energy_budget(15, 10, 10)
    e15_30 = sm.compute_energy_budget(15, 30, 10)
    assert e15_10["earth_moving_pct_of_grid"] < 5.0
    assert e15_30["earth_moving_pct_of_grid"] < 2.0


def test_tbm_lining_and_alluvium_coarse_zero():
    for geo in ["deccan_basalt", "peninsular_granite", "coastal_charnockite"]:
        y = sm.compute_tbm_yield(12.5, 0.50, geo)
        assert 5.0 < y["lining_self_consumption_pct"] < 20.0
        assert y["net_surplus_t_km"] > 200_000.0
        assert y["net_credit_cr_km"] > 0.0

    alluv = sm.compute_tbm_yield(12.5, 0.50, "indo_gangetic_alluvium")
    assert alluv["coarse_usable_t_km"] == 0.0


def test_cost_bridge_sums_to_100():
    bridge = sm.compute_cost_bridge()
    assert bridge[0]["end_cr_km"] == 1000.0
    assert abs(bridge[-1]["end_cr_km"] - 100.0) < 1e-6


def test_transport_monotonic_and_crossovers():
    tc = sm.compute_transport_curves()
    curves = tc["curves"]
    for mode in ["etruck", "conveyor", "rail", "barge"]:
        vals = [row[mode] for row in curves]
        assert all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1)), f"{mode} not monotonic"
    d_star = tc["breakeven_vs_cavern_km"]["etruck"]
    assert d_star is not None and 10.0 < d_star < 180.0
    assert tc["mode_crossovers_km"]["etruck_to_conveyor"] < tc["mode_crossovers_km"]["conveyor_to_rail"]


def test_city_portfolios_sum_to_100():
    cities = sm.compute_city_atlas(15.0)
    assert len(cities) == 10
    for c in cities:
        p = c["portfolio"]
        s = p["urban_tbm_pct"] + p["functional_caverns_pct"] + p["external_rim_quarry_pct"] + p["circular_rca_pct"]
        assert abs(s - 100.0) < 0.2, f"{c['name']} sums to {s}"
        if not c["is_hard_rock"]:
            assert p["urban_tbm_pct"] == 0.0
            assert p["functional_caverns_pct"] == 0.0


def test_js_python_simulator_parity():
    app_js = Path(__file__).resolve().parent.parent / "web" / "js" / "app.js"
    if not app_js.exists():
        return  # Skip until Step 5 creates app.js
    cases = [
        {"concrete_mult": 15, "tbm_cost_cr_km": 100, "geology_id": "deccan_basalt", "haul_km": 60, "cavern_credit_inr_t": 120, "power_inr_kwh": 2.0},
        {"concrete_mult": 20, "tbm_cost_cr_km": 150, "geology_id": "peninsular_granite", "haul_km": 120, "cavern_credit_inr_t": 180, "power_inr_kwh": 1.5},
        {"concrete_mult": 10, "tbm_cost_cr_km": 200, "geology_id": "indo_gangetic_alluvium", "haul_km": 165, "cavern_credit_inr_t": 100, "power_inr_kwh": 3.0},
    ]
    script = (
        "const fs = require('fs');"
        f"const src = fs.readFileSync({json.dumps(str(app_js))}, 'utf8');"
        "const m = src.match(/\\/\\* PARITY_START \\*\\/([\\s\\S]*?)\\/\\* PARITY_END \\*\\//);"
        "if (!m) { console.error('No PARITY block'); process.exit(2); }"
        "const fn = new Function(m[1] + '; return evaluateCustomScenario;')();"
        f"const cases = {json.dumps(cases)};"
        "console.log(JSON.stringify(cases.map(c => fn(c.concrete_mult, c.tbm_cost_cr_km, c.geology_id, c.haul_km, c.cavern_credit_inr_t, c.power_inr_kwh))));"
    )
    res = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    js_out = json.loads(res.stdout)
    for c, got in zip(cases, js_out):
        exp = sm.evaluate_custom_scenario(**c)
        assert set(got.keys()) == set(exp.keys()), f"Key mismatch for {c}"
        for k in exp:
            if isinstance(exp[k], float):
                assert got[k] is not None and abs(got[k] - exp[k]) <= 0.1001, f"Parity mismatch {k} for {c}: JS={got[k]} PY={exp[k]}"
            else:
                assert got[k] == exp[k], f"Parity mismatch {k} for {c}: JS={got[k]} PY={exp[k]}"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
