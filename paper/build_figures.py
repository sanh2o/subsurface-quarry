"""Generate 4 high-DPI (300 dpi) Mineral Editorial matplotlib vector PDF + PNG figures."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT.parent / "data" / "summary.json").read_text())

# Mineral Editorial Palette
BG = "#F2EFE8"
CANVAS = "#E6E2D9"
INK = "#1F272D"
MUTED = "#4C5760"
GRID = "#D3CEC2"
TEAL = "#1A6B6D"
TERRA = "#C0553A"
OCHRE = "#B58129"
SAGE = "#4B7957"
INDIGO = "#445B7E"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": INK,
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "grid.color": GRID,
    "grid.linewidth": 0.7,
})


def save_both(fig: plt.Figure, stem: str) -> None:
    fig.savefig(ROOT / f"{stem}.pdf", bbox_inches="tight", dpi=300)
    fig.savefig(ROOT / f"{stem}.png", bbox_inches="tight", dpi=300)
    plt.close(fig)


def fig1_macro_mass_energy() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.1), gridspec_kw={"wspace": 0.28})

    macros = DATA["macro_scenarios"]
    labels = [f"{int(m['multiplier'])}×" for m in macros]
    x = np.arange(len(labels))
    fine = [m["fine_sand_gt_yr"] for m in macros]
    coarse = [m["coarse_agg_gt_yr"] for m in macros]
    b1 = ax1.bar(x, coarse, width=0.58, color=TEAL, label="Coarse Crushed Rock (Gt/yr)")
    b2 = ax1.bar(x, fine, width=0.58, bottom=coarse, color=OCHRE, label="Fine Sand / M-Sand (Gt/yr)")
    ax1.axhline(DATA["empirical_2025"]["sustainable_river_sand_gt_yr"], color=TERRA, ls="--", lw=1.6,
                label="India Sustainable River Sand (0.12 Gt/yr)")
    for i, m in enumerate(macros):
        ax1.text(i, m["total_agg_gt_yr"] + 1.0, f"{m['total_agg_gt_yr']:.1f} Gt", ha="center", va="bottom",
                 fontsize=8.5, fontweight="bold", color=INK)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_ylim(0, 54)
    ax1.set_ylabel("Annual Aggregate Demand (Gt / yr)")
    ax1.set_title("A. Aggregate Appetite vs River Sand Cap")
    ax1.grid(axis="y", alpha=0.6)
    ax1.legend(loc="upper left", fontsize=7.8, frameon=True, facecolor=CANVAS, edgecolor=GRID)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: Earth-moving energy share across 10x / 20x / 30x grids for 15x concrete
    em_rows = [r for r in DATA["energy_matrix"] if r["concrete_multiplier"] == 15]
    ex = np.arange(len(em_rows))
    elabels = [f"{int(r['energy_multiplier'])}×\n({int(r['grid_twh_yr']//1000)}k TWh)" for r in em_rows]
    earth_pct = [r["earth_moving_pct_of_grid"] for r in em_rows]
    cem_pct = [r["total_pct_of_grid"] - r["earth_moving_pct_of_grid"] for r in em_rows]
    ax2.bar(ex, earth_pct, width=0.58, color=SAGE, label="Crushing + Haul + TBM (%)")
    ax2.bar(ex, cem_pct, width=0.58, bottom=earth_pct, color=INDIGO, label="Electric Cement Calcination (%)")
    for i, r in enumerate(em_rows):
        ax2.text(i, r["total_pct_of_grid"] + 1.6, f"{r['total_pct_of_grid']:.1f}%\n({r['earth_moving_pct_of_grid']:.1f}% rock)",
                 ha="center", va="bottom", fontsize=7.6, color=INK)
    ax2.set_xticks(ex)
    ax2.set_xticklabels(elabels, fontsize=8.2)
    ax2.set_ylim(0, max(r["total_pct_of_grid"] for r in em_rows) * 1.25)
    ax2.set_ylabel("Share of National Electricity Grid (%)")
    ax2.set_title("B. Energy Share at 15× Concrete (1×–30× Grid)")
    ax2.grid(axis="y", alpha=0.6)
    ax2.legend(loc="upper right", fontsize=7.8, frameon=True, facecolor=CANVAS, edgecolor=GRID)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle("India 2040–2060 Concrete Boom: Material Scale vs. Energy Abundance", fontsize=13, fontweight="bold", y=1.03)
    save_both(fig, "fig1_macro_mass_energy")


def fig2_tbm_cost_bridge() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3), gridspec_kw={"wspace": 0.30, "width_ratios": [1.35, 1.0]})

    bridge = DATA["cost_bridge"]
    short_labels = ["2025\nBase", "Auto.\nAdvance", "Fleet &\nLining", "Mined\nStations", "24/7 &\nIDC", "Green\nMat.", "Muck\nCredit", "2050\nTarget"]
    x = np.arange(len(short_labels))

    # Plot bars
    for i, b in enumerate(bridge):
        if b["type"] == "start":
            ax1.bar(i, b["end_cr_km"], color=INDIGO, width=0.62)
            ax1.text(i, b["end_cr_km"] + 22, "₹1,000", ha="center", va="bottom", fontsize=8, fontweight="bold")
        elif b["type"] == "credit":
            ax1.bar(i, abs(b["delta_cr_km"]), bottom=b["end_cr_km"], color=SAGE, width=0.62)
            ax1.text(i, b["start_cr_km"] + 22, f"{int(b['delta_cr_km'])}", ha="center", va="bottom", fontsize=7.8, color=SAGE, fontweight="bold")
        else:
            ax1.bar(i, abs(b["delta_cr_km"]), bottom=b["end_cr_km"], color=TEAL, width=0.62)
            ax1.text(i, b["start_cr_km"] + 22, f"{int(b['delta_cr_km'])}", ha="center", va="bottom", fontsize=7.8, color=TEAL, fontweight="bold")
        if i < len(bridge) - 1:
            ax1.plot([i + 0.31, i + 0.69], [b["end_cr_km"], b["end_cr_km"]], color=MUTED, lw=0.7, ls=":")

    # Final target bar
    ax1.bar(len(bridge), 100.0, color=OCHRE, width=0.62)
    ax1.text(len(bridge), 122, "₹100 Cr", ha="center", va="bottom", fontsize=8, fontweight="bold", color=INK)
    ax1.set_xticks(x)
    ax1.set_xticklabels(short_labels, fontsize=7.6)
    ax1.set_ylim(0, 1140)
    ax1.set_ylabel("INR Cr / km (Real 2025 Prices)")
    ax1.set_title("A. ₹1,000 → ₹100 Cr/km Tunnel Cost Waterfall")
    ax1.grid(axis="y", alpha=0.6)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: Tunnel class net rock yield (Deccan Basalt vs Alluvium)
    t_basalt = DATA["tbm_yields"]["deccan_basalt"]
    t_alluv = DATA["tbm_yields"]["indo_gangetic_alluvium"]
    tx = np.arange(len(t_basalt))
    w = 0.36
    b_net = [r["net_surplus_mt_km"] for r in t_basalt]
    b_lin = [r["lining_agg_t_km"] / 1e6 for r in t_basalt]
    a_fill = [r["msand_usable_t_km"] / 1e6 for r in t_alluv]
    ax2.bar(tx - w / 2, b_net, width=w, color=TEAL, label="Basalt Net Surplus")
    ax2.bar(tx - w / 2, b_lin, width=w, bottom=b_net, color=TERRA, label="Lining Self-Use")
    ax2.bar(tx + w / 2, a_fill, width=w, color=OCHRE, label="Alluvium Fill Sand Only")
    for i, r in enumerate(t_basalt):
        ax2.text(i - w / 2, r["net_surplus_mt_km"] + r["lining_agg_t_km"] / 1e6 + 0.015, f"{r['net_surplus_mt_km']:.2f}",
                 ha="center", va="bottom", fontsize=7.2, fontweight="bold")
    ax2.set_xticks(tx)
    ax2.set_xticklabels([f"{r['outer_diam_m']} m\n{r['label'].split()[0]}" for r in t_basalt], fontsize=8)
    ax2.set_ylim(0, 0.56)
    ax2.set_ylabel("Million Tonnes per km Bore (Mt/km)")
    ax2.set_title("B. Rock Yield & Lining Use by Diameter")
    ax2.grid(axis="y", alpha=0.6)
    ax2.legend(loc="upper left", fontsize=7.5, frameon=True, facecolor=CANVAS, edgecolor=GRID)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle("TBM Economics & Mass Balance: Turning Urban Muck into Local Aggregate", fontsize=13, fontweight="bold", y=1.03)
    save_both(fig, "fig2_tbm_cost_bridge")


def fig3_transport_crossover() -> None:
    fig, ax = plt.subplots(figsize=(9.2, 4.4))
    tc = DATA["transport"]
    pts = tc["curves"]
    km = [r["km"] for r in pts]
    styles = [
        ("etruck", "Autonomous 40t E-Truck", TERRA, "-", 2.3),
        ("conveyor", "Covered Pipe Conveyor", OCHRE, "-", 2.3),
        ("rail", "Electrified Unit Rail", INDIGO, "-", 2.3),
        ("barge", "Coastal Electric Barge", SAGE, "-", 2.1),
        ("cavern", "Urban Cavern Quarry (net of ₹120/t lease)", TEAL, "--", 2.2),
    ]
    for key, label, color, ls, lw in styles:
        vals = [r[key] for r in pts]
        ax.plot(km, vals, color=color, linestyle=ls, linewidth=lw, label=label)

    # Annotate exact crossovers
    d_et = tc["breakeven_vs_cavern_km"]["etruck"]
    d_cv = tc["breakeven_vs_cavern_km"]["conveyor"]
    y_cav = tc["cavern_delivered_inr_t"]
    ax.scatter([d_et, d_cv], [y_cav, y_cav], color=[TERRA, OCHRE], edgecolor=INK, s=60, zorder=6)
    ax.annotate(f"E-truck parity\n{d_et:.1f} km", xy=(d_et, y_cav), xytext=(d_et - 38, y_cav + 98),
                arrowprops=dict(arrowstyle="->", color=TERRA, lw=1.2), fontsize=8, color=INK, fontweight="bold",
                bbox=dict(facecolor=BG, edgecolor="none", pad=1.5))
    ax.annotate(f"Conveyor parity\n{d_cv:.1f} km", xy=(d_cv, y_cav), xytext=(d_cv + 18, y_cav - 92),
                arrowprops=dict(arrowstyle="->", color=OCHRE, lw=1.2), fontsize=8, color=INK, fontweight="bold",
                bbox=dict(facecolor=BG, edgecolor="none", pad=1.5))

    ax.set_xlim(0, 300)
    ax.set_ylim(180, 920)
    ax.set_xlabel("One-Way Quarry-to-City Haul Distance (km)")
    ax.set_ylabel("Delivered Aggregate Cost (INR / tonne, Real 2025)")
    ax.set_title("The Distance of Moving Earth: Delivered Cost Crossover Across 5 Electric Modes")
    ax.grid(True, alpha=0.6)
    ax.legend(loc="upper left", fontsize=8.3, frameon=True, facecolor=CANVAS, edgecolor=GRID)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    save_both(fig, "fig3_transport_crossover")


def fig4_india_city_geology() -> None:
    cities = sorted(DATA["cities"], key=lambda c: (not c["is_hard_rock"], -c["portfolio"]["urban_tbm_pct"] - c["portfolio"]["functional_caverns_pct"]))
    fig, ax = plt.subplots(figsize=(10.2, 4.9))
    y = np.arange(len(cities))
    tbm = np.array([c["portfolio"]["urban_tbm_pct"] for c in cities])
    cav = np.array([c["portfolio"]["functional_caverns_pct"] for c in cities])
    rca = np.array([c["portfolio"]["circular_rca_pct"] for c in cities])
    ext = np.array([c["portfolio"]["external_rim_quarry_pct"] for c in cities])

    ax.barh(y, tbm, color=TEAL, label="Urban TBM Bore Muck")
    ax.barh(y, cav, left=tbm, color=SAGE, label="Functional Subsurface Caverns")
    ax.barh(y, rca, left=tbm + cav, color=OCHRE, label="Circular C&D / RCA + Lean Design")
    ax.barh(y, ext, left=tbm + cav + rca, color=INDIGO, label="Robotic Rim Quarry (Rail / Barge / Conv.)")

    ax.axhline(5.5, color=TERRA, ls="--", lw=1.4, zorder=4)
    ax.text(50.0, 5.5, "  Peninsular Hard Rock ↑   |   Deep Alluvium ↓  ", ha="center", va="center",
            fontsize=7.8, color=TERRA, fontweight="bold", zorder=5,
            bbox=dict(facecolor=BG, edgecolor=TERRA, lw=0.7, boxstyle="round,pad=0.25"))

    for i, c in enumerate(cities):
        ax.text(101.0, i, f"{int(c['demand_2050_mt'])} Mt/yr · {c['preferred_external_mode_name']} ({c['quarry_ring_km']} km)",
                va="center", ha="left", fontsize=7.6, color=MUTED)

    ax.set_yticks(y)
    ax.set_yticklabels([c["name"] for c in cities], fontsize=8.8, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, 140)
    ax.set_xlabel("Share of 2050 Sustainable Aggregate Supply (%)")
    ax.set_title("10 Indian Megacities: Optimal 2050 Aggregate Portfolio by Bedrock Geology (15× Scenario)")
    ax.grid(axis="x", alpha=0.5)
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, -0.24), ncol=2, fontsize=8, frameon=True, facecolor=CANVAS, edgecolor=GRID)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    save_both(fig, "fig4_india_city_geology")


if __name__ == "__main__":
    fig1_macro_mass_energy()
    fig2_tbm_cost_bridge()
    fig3_transport_crossover()
    fig4_india_city_geology()
    print("Generated 4 Mineral Editorial figures (PDF + PNG) in", ROOT)
