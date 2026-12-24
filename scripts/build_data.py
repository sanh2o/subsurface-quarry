"""Generate SubsurfaceQuarry JSON datasets, mirror to web/data/, and write SHA256SUMS."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import subsurface_model as sm  # noqa: E402


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    data_dir = ROOT / "data"
    web_data = ROOT / "web" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    web_data.mkdir(parents=True, exist_ok=True)

    summary = sm.build_summary_payload()
    cities = {
        "multiplier": summary["scenario_2040_2060"]["default_multiplier"],
        "cities": summary["cities"],
    }
    scenarios = {
        "multipliers": [10, 15, 20],
        "by_multiplier": {
            str(m): {
                "macro": sm.compute_macro_scenario(m),
                "cities": sm.compute_city_atlas(m),
                "national_tunnel_scale": sm.compute_national_tunnel_scale(m),
            }
            for m in [10, 15, 20]
        },
    }

    (data_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    (data_dir / "cities.json").write_text(json.dumps(cities, indent=2))
    (data_dir / "scenarios.json").write_text(json.dumps(scenarios, indent=2))

    # Mirror to web/data/
    for name in ["summary.json", "cities.json", "scenarios.json", "literature.json"]:
        src = data_dir / name
        if src.exists():
            shutil.copy2(src, web_data / name)

    # SHA-256 manifest
    lines = []
    for f in sorted(data_dir.glob("*.json")):
        lines.append(f"{sha256_file(f)}  {f.name}")
    (data_dir / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n")

    h = summary["headline"]
    print("Built SubsurfaceQuarry datasets:")
    print(f"  15x Aggregate/yr : {h['agg_15x_gt_yr']} Gt/yr (20-yr cum: {h['agg_20yr_cum_gt']} Gt, cube edge {h['rock_cube_20yr_edge_km']} km)")
    print(f"  River overshoot  : {h['river_overshoot_15x']}x")
    print(f"  12.5m TBM credit : ₹{h['tbm_125m_credit_cr_km']} Cr/km ({h['tbm_125m_credit_pct']}% of ₹100 Cr/km)")
    print(f"  Break-even truck : {h['breakeven_etruck_km']} km | conveyor: {h['breakeven_conveyor_km']} km")
    print(f"  Energy share 10x : {h['earth_energy_share_10x_pct']}% of 18,000 TWh grid")
    print(f"  Linear TBM share : {h['linear_tbm_10x_share_pct']}% (10x km) / {h['linear_tbm_20x_share_pct']}% (20x km)")


if __name__ == "__main__":
    main()
