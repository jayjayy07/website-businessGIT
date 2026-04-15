#!/usr/bin/env python3

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

from business_finder import search_businesses_serpapi, enrich_business_data
from playwright_checker import analyze_website
from notion_uploader import NotionClient

async def main():
    parser = argparse.ArgumentParser(description="Find Melbourne businesses with poor websites")
    parser.add_argument("--niche", type=str, default=None, help="Business niche (e.g., plumbing, cafes)")
    parser.add_argument("--count", type=int, default=15, help="Number of businesses to find")
    parser.add_argument("--config", type=str, default="config.json", help="Path to config.json")

    args = parser.parse_args()

    # Load config
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: config.json not found at {config_path}")
        sys.exit(1)

    with open(config_path) as f:
        config = json.load(f)

    # Load API keys from environment
    serpapi_key = os.getenv("SERPAPI_KEY") or config["api"].get("serpapi_key")
    anthropic_key = os.getenv("ANTHROPIC_KEY") or config["api"].get("anthropic_key")
    notion_token = os.getenv("NOTION_TOKEN") or config["api"].get("notion_token")

    if not all([serpapi_key, notion_token]):
        print("Error: Missing API keys. Set SERPAPI_KEY and NOTION_TOKEN environment variables.")
        sys.exit(1)

    # Determine search query
    niche = args.niche or config["search"].get("default_niche", "")
    count = args.count
    location = config["search"]["location"]

    print(f"Searching for {count} businesses in {location}" + (f" ({niche})" if niche else ""))

    # Step 1: Find businesses
    try:
        businesses = search_businesses_serpapi(
            query=niche or "business",
            location=location,
            count=count,
            api_key=serpapi_key
        )
        print(f"Found {len(businesses)} businesses")
    except Exception as e:
        print(f"Error searching businesses: {e}")
        sys.exit(1)

    if not businesses:
        print("No businesses found. Check your API key and search terms.")
        sys.exit(1)

    # Step 2: Analyze each website with Playwright
    print("Analyzing websites...")
    analyzed_leads = []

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

        # Combine business data with analysis
        lead = {
            **business,
            **analysis,
            "design_quality": "Needs Review",
            "status": "Discovered"
        }

        analyzed_leads.append(lead)
        print("done")

    # Step 3: Upload to Notion
    print("Uploading to Notion...")
    notion_client = NotionClient(notion_token, config["notion"]["database_id"])

    for lead in analyzed_leads:
        try:
            response = notion_client.add_lead(lead)
            # Check if successful
            if "id" not in response:
                print(f"  Warning: Failed to add {lead['business_name']}: {response.get('message', 'Unknown error')}")
            else:
                print(f"  Added: {lead['business_name']}")
        except Exception as e:
            print(f"  Error adding {lead['business_name']}: {e}")

    print("\nDone! Check your Notion database for new leads.")

if __name__ == "__main__":
    asyncio.run(main())
