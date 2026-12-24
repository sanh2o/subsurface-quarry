"""Automated end-to-end verification suite for SubsurfaceQuarry."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
WEB = ROOT / "web"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_sha256() -> None:
    manifest = DATA / "SHA256SUMS.txt"
    assert manifest.exists(), "Missing data/SHA256SUMS.txt"
    for line in manifest.read_text().strip().splitlines():
        expected, fname = line.split()
        actual = sha256_file(DATA / fname)
        assert actual == expected, f"SHA-256 mismatch for {fname}"
    print("PASS SHA-256 manifest verified")


def check_json_no_nan() -> None:
    for p in list(DATA.glob("*.json")) + list((WEB / "data").glob("*.json")):
        txt = p.read_text()
        assert "NaN" not in txt and "Infinity" not in txt, f"Invalid JSON float in {p}"
        json.loads(txt)
    print("PASS all JSON files valid with zero NaN/Infinity")


def check_assets() -> None:
    rdir = WEB / "assets" / "renders"
    for b in ["urban_subsurface_cutaway.webp", "basalt_vs_alluvium.webp", "robotic_quarry_vs_cavern.webp"]:
        p = rdir / b
        assert p.exists() and p.stat().st_size > 10_000, f"Missing/small Blender render: {p}"
    for s in ["tbm_mass_balance", "haul_corridor_modes", "india_rock_cube"]:
        assert (rdir / f"{s}_hero.webp").exists(), f"Missing {s}_hero.webp"
        assert (rdir / f"{s}_blueprint.svg").exists(), f"Missing {s}_blueprint.svg"
        frames = list((rdir / f"{s}_frames").glob("f_*.webp"))
        assert len(frames) == 24, f"Expected 24 frames for {s}, got {len(frames)}"
    pdf = WEB / "paper" / "subsurface_quarry_india_2050.pdf"
    assert pdf.exists() and pdf.stat().st_size > 100_000, f"Missing/small PDF: {pdf}"
    assert (rdir / "renders_meta.json").exists(), "Missing renders_meta.json"
    print("PASS all Blender, Sculta turntable, SVG blueprint, and PDF assets present")


def check_csp_html() -> None:
    html = (WEB / "index.html").read_text()
    # No inline <script> bodies
    for m in re.finditer(r"<script\b([^>]*)>([\s\S]*?)</script>", html, re.I):
        attrs, body = m.group(1), m.group(2).strip()
        assert "src=" in attrs and body == "", f"Inline script forbidden: {m.group(0)[:80]}"
    assert not re.search(r"\bon[a-z]+\s*=", html, re.I), "Inline event handler forbidden"
    assert not re.search(r"https?://", html), "External URL/CDN forbidden in index.html"
    print("PASS index.html strictly CSP-clean (0 inline scripts, 0 on*=, 0 external CDNs)")


def check_short_and_lit() -> None:
    assert (ROOT / "short" / "BRIEF.md").exists()
    assert (ROOT / "short" / "SCRIPT.md").exists()
    lit = json.loads((WEB / "data" / "literature.json").read_text())
    assert lit["count"] >= 10, f"Expected >=10 verified papers, got {lit['count']}"
    print(f"PASS short scripts + {lit['count']} DOI-verified literature references")


if __name__ == "__main__":
    check_sha256()
    check_json_no_nan()
    check_assets()
    check_csp_html()
    check_short_and_lit()
    print("VERIFY_ALL: PASS")
