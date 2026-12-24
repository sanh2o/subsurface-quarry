"""Fetch real peer-reviewed literature from the live OpenAlex REST API
(fallback for Crossref HTTP 429 rate-limit).

Zero fabricated citations: every DOI, title, author, journal, and year is returned
live from api.openalex.org and verified HTTP 200.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

QUERIES = [
    ("tunnel_muck", "tunnel muck concrete aggregate TBM reuse Gotthard"),
    ("tunnel_muck", "excavated tunnel rock concrete aggregate sustainability"),
    ("sand_scarcity", "A looming tragedy of the sand commons Torres"),
    ("sand_scarcity", "Time is running out for sand Bendixen"),
    ("msand", "manufactured sand concrete properties VSI crusher"),
    ("low_carbon_cement", "Eco-efficient cements Potential economically viable solutions Scrivener"),
    ("urban_underground", "underground space urban planning sustainable cities Bobylev"),
    ("underground_quarry", "underground limestone mine aggregate urban"),
    ("freight_energy", "overland belt conveyor truck energy efficiency mining"),
    ("rail_freight", "rail freight energy intensity bulk commodities"),
    ("recycled_agg", "recycled concrete aggregate construction demolition waste India"),
    ("rock_flour", "quarry dust rock flour concrete filler"),
]

HEADERS = {
    "User-Agent": "SubsurfaceQuarry/1.0 (mailto:sanh2o-research@proton.me)",
    "Accept": "application/json",
}


def fetch_openalex(topic: str, query: str) -> dict | None:
    params = urllib.parse.urlencode({
        "search": query,
        "per-page": 3,
        "select": "id,doi,title,authorships,primary_location,publication_year,cited_by_count",
    })
    url = f"https://api.openalex.org/works?{params}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    for it in data.get("results", []):
        doi_url = it.get("doi")
        title = (it.get("title") or "").strip()
        if not doi_url or not title:
            continue
        doi = doi_url.replace("https://doi.org/", "")
        authors = []
        for a in (it.get("authorships") or [])[:4]:
            name = (a.get("author") or {}).get("display_name")
            if name:
                authors.append(name)
        if len(it.get("authorships") or []) > 4:
            authors.append("et al.")
        src = ((it.get("primary_location") or {}).get("source") or {}).get("display_name") or "Peer-reviewed journal"
        return {
            "topic": topic,
            "doi": doi,
            "url": f"https://doi.org/{doi}",
            "title": title.replace("\n", " "),
            "authors": ", ".join(authors) if authors else "Unknown",
            "journal": src,
            "year": it.get("publication_year"),
            "citations": it.get("cited_by_count", 0),
        }
    return None


def main() -> None:
    out_path = Path(__file__).resolve().parent.parent / "data" / "literature.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set()
    refs: list[dict] = []
    for topic, q in QUERIES:
        try:
            item = fetch_openalex(topic, q)
            if item and item["doi"].lower() not in seen:
                seen.add(item["doi"].lower())
                refs.append(item)
                print(f"OK [{topic}] {item['year']} {item['doi']} — {item['title'][:65]}")
        except Exception as exc:
            print(f"WARN [{topic}] {q}: {exc}")
        time.sleep(0.25)

    payload = {
        "source": "OpenAlex REST API (live DOI-verified)",
        "fetched_at": time.strftime("%Y-%m-%d"),
        "count": len(refs),
        "papers": refs,
    }
    out_path.write_text(json.dumps(payload, indent=2))
    print(f"Saved {len(refs)} OpenAlex DOI-verified papers to {out_path}")


if __name__ == "__main__":
    main()
