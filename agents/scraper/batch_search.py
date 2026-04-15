#!/usr/bin/env python3

import asyncio
import json
import os
import sys
from pathlib import Path
from business_finder import search_businesses_serpapi, enrich_business_data
from playwright_checker import analyze_website
from notion_uploader import NotionClient

async def search_niche(niche, count, api_key, config):
    """Search and analyze a single niche."""
    print(f"\n[SEARCHING] {niche.upper()}")
    print("=" * 60)

    try:
        businesses = search_businesses_serpapi(
            query=niche,
            location=config["search"]["location"],
            count=count,
            api_key=api_key
        )
        print(f"Found {len(businesses)} businesses")
    except Exception as e:
        print(f"Error searching {niche}: {e}")
        return []

    analyzed_leads = []
    print("Analyzing websites...")

    for i, business in enumerate(businesses, 1):
        print(f"  [{i}/{len(businesses)}] {business['business_name']}...", end=" ", flush=True)

        if business.get("website_url"):
            analysis = await analyze_website(business["website_url"], config["playwright"])
        else:
            analysis = {
                "url": "",
                "mobile_responsive": None,
                "loads_properly": None,
                "broken_elements": 0,
                "load_time_ms": None,
                "screenshot_mobile": None,
                "screenshot_desktop": None,
                "outdated_patterns": [],
                "error": "No website found"
            }

        lead = {
            **business,
            **analysis,
            "design_quality": "Needs Review",
            "status": "Discovered"
        }

        analyzed_leads.append(lead)
        print("done")

    return analyzed_leads

async def main():
    config_path = Path("config.json")
    with open(config_path) as f:
        config = json.load(f)

    serpapi_key = os.getenv("SERPAPI_KEY") or config["api"].get("serpapi_key")

    niches = [
        ("car detailing", 10),
        ("hairdresser", 10),
        ("interior designer", 10),
        ("landscape design", 10),
        ("wedding planner", 10),
        ("photographer", 10),
        ("real estate agent", 10),
    ]

    all_leads = []

    for niche, count in niches:
        leads = await search_niche(niche, count, serpapi_key, config)
        all_leads.extend(leads)

    # Save all leads to JSON
    with open("discovered_leads.json", "w") as f:
        json.dump({
            "database_id": config["notion"]["database_id"],
            "leads": all_leads,
            "count": len(all_leads)
        }, f, indent=2, default=str)

    print("\n" + "=" * 60)
    print(f"[DONE] Found and analyzed {len(all_leads)} premium leads")
    print(f"   File: discovered_leads.json")
    print(f"\nBreakdown:")
    for niche, _ in niches:
        count = sum(1 for l in all_leads if l.get("type") == niche)
        print(f"   - {niche}: {count}")
    print("\n[NEXT] Upload to Notion")

if __name__ == "__main__":
    asyncio.run(main())
