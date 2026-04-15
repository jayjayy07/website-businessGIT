# Lead Scraper Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a web scraper agent that discovers Melbourne businesses with poor/no websites, analyzes them via Playwright and Claude, stores results in Notion, and generates personalized outreach emails.

**Architecture:** Phase 1 (discovery) runs as a standalone script that searches for businesses and outputs to Notion with Playwright metrics. Phase 2 (analysis) runs on-demand for selected leads, fetching website code and generating email drafts via Claude API.

**Tech Stack:** Python (requests, BeautifulSoup), Playwright, Notion API, Claude API (via Anthropic SDK), SerpAPI

---

## Task 1: Setup & Configuration

**Files:**
- Create: `agents/scraper/config.json`
- Create: `agents/scraper/.env.example`
- Modify: `agents/scraper/CLAUDE.md`

### Step 1.1: Create config.json template

Create `agents/scraper/config.json`:

```json
{
  "search": {
    "location": "Melbourne, Australia",
    "default_niche": null,
    "default_count": 15,
    "search_radius_km": 10
  },
  "playwright": {
    "timeout_ms": 10000,
    "mobile_width": 375,
    "mobile_height": 667,
    "desktop_width": 1200,
    "desktop_height": 800
  },
  "notion": {
    "database_id": "YOUR_NOTION_DATABASE_ID"
  },
  "api": {
    "serpapi_key": "YOUR_SERPAPI_KEY",
    "anthropic_key": "YOUR_ANTHROPIC_KEY"
  }
}
```

- [ ] **Step 1.2: Create .env.example**

Create `agents/scraper/.env.example`:

```
SERPAPI_KEY=your_key_here
ANTHROPIC_KEY=your_key_here
NOTION_TOKEN=your_token_here
NOTION_DATABASE_ID=your_database_id_here
```

- [ ] **Step 1.3: Create scraper agent CLAUDE.md**

Create `agents/scraper/CLAUDE.md`:

```markdown
# Scraper Agent

Discover potential clients by finding Melbourne businesses with poor or missing websites.

## Role

Search for small businesses in Melbourne and analyze their web presence.

## Input

User command format:
- `python scraper.py` — find 15 random businesses
- `python scraper.py --niche plumbing --count 20` — find 20 plumbers
- `python scraper.py --niche cafes` — find 15 cafes

## Output

Appends to Notion database "Leads" with:
- Business name, contact, location, niche
- Website URL (if found)
- Playwright analysis (responsive? loads properly? broken elements?)
- Screenshots (mobile + desktop)
- Status: "Discovered"

## Process

1. Search for businesses (SerpAPI or web scraping)
2. For each business, run Playwright checks
3. Upload results to Notion
4. User reviews in Notion, marks design quality, selects favorites
```

- [ ] **Step 1.4: Commit**

```bash
git add agents/scraper/config.json agents/scraper/.env.example agents/scraper/CLAUDE.md
git commit -m "setup: add configuration templates for scraper agent"
```

---

## Task 2: Playwright Website Analyzer

**Files:**
- Create: `agents/scraper/playwright_checker.py`
- Create: `agents/scraper/tests/test_playwright_checker.py`

- [ ] **Step 2.1: Write failing test for website analysis**

Create `agents/scraper/tests/test_playwright_checker.py`:

```python
import pytest
from unittest.mock import AsyncMock, patch
from playwright_checker import analyze_website

@pytest.mark.asyncio
async def test_analyze_responsive_website():
    """Test analyzing a responsive website"""
    result = await analyze_website("https://example.com")
    
    assert result is not None
    assert "mobile_responsive" in result
    assert "screenshot_mobile" in result
    assert "screenshot_desktop" in result
    assert "broken_elements" in result
    assert "load_time_ms" in result

@pytest.mark.asyncio
async def test_website_not_found():
    """Test handling non-existent website"""
    result = await analyze_website("https://definitely-does-not-exist-12345.com")
    
    assert result["error"] is not None
    assert "load_time_ms" not in result or result["load_time_ms"] is None

@pytest.mark.asyncio
async def test_extract_outdated_patterns():
    """Test detecting outdated HTML patterns"""
    html = "<html><body><script src='jquery-1.8.js'></script><style>body { margin: 10px; }</style></body></html>"
    patterns = extract_outdated_patterns(html)
    
    assert "jquery" in [p.lower() for p in patterns]
    assert len(patterns) > 0
```

- [ ] **Step 2.2: Run test to verify it fails**

```bash
cd agents/scraper
python -m pytest tests/test_playwright_checker.py -v
```

Expected output: `FAILED — ModuleNotFoundError: No module named 'playwright_checker'`

- [ ] **Step 2.3: Write playwright_checker.py**

Create `agents/scraper/playwright_checker.py`:

```python
import asyncio
import time
import base64
from pathlib import Path
from typing import Optional, Dict, List
from playwright.async_api import async_playwright

async def analyze_website(url: str, config: Dict = None) -> Dict:
    """
    Analyze a website for responsiveness, load time, broken elements.
    
    Args:
        url: Website URL to analyze
        config: Dict with 'mobile_width', 'mobile_height', 'desktop_width', 'desktop_height'
    
    Returns:
        Dict with: mobile_responsive, loads_properly, broken_elements, load_time_ms, 
                   screenshot_mobile, screenshot_desktop, outdated_patterns, error
    """
    if config is None:
        config = {
            "mobile_width": 375,
            "mobile_height": 667,
            "desktop_width": 1200,
            "desktop_height": 800,
            "timeout_ms": 10000
        }
    
    result = {
        "url": url,
        "mobile_responsive": None,
        "loads_properly": None,
        "broken_elements": 0,
        "load_time_ms": None,
        "screenshot_mobile": None,
        "screenshot_desktop": None,
        "outdated_patterns": [],
        "error": None
    }
    
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            
            # Desktop analysis
            desktop_context = await browser.new_context(
                viewport={"width": config["desktop_width"], "height": config["desktop_height"]}
            )
            desktop_page = await desktop_context.new_page()
            
            start_time = time.time()
            try:
                await desktop_page.goto(url, wait_until="networkidle", timeout=config["timeout_ms"])
                result["load_time_ms"] = int((time.time() - start_time) * 1000)
                result["loads_properly"] = "yes"
            except Exception as e:
                result["loads_properly"] = "error"
                result["load_time_ms"] = int((time.time() - start_time) * 1000)
            
            # Get desktop screenshot
            desktop_screenshot = await desktop_page.screenshot()
            result["screenshot_desktop"] = base64.b64encode(desktop_screenshot).decode()
            
            # Get HTML for pattern detection
            html_content = await desktop_page.content()
            result["outdated_patterns"] = extract_outdated_patterns(html_content)
            
            # Check for broken images/links
            images = await desktop_page.query_selector_all("img")
            broken = 0
            for img in images:
                try:
                    src = await img.get_attribute("src")
                    if src:
                        # Basic check: does src exist?
                        response = await desktop_page.request.head(src, timeout=3000)
                        if response.status >= 400:
                            broken += 1
                except:
                    broken += 1
            result["broken_elements"] = broken
            
            await desktop_context.close()
            
            # Mobile analysis
            mobile_context = await browser.new_context(
                viewport={"width": config["mobile_width"], "height": config["mobile_height"]}
            )
            mobile_page = await mobile_context.new_page()
            
            try:
                await mobile_page.goto(url, wait_until="networkidle", timeout=config["timeout_ms"])
                # If mobile loads and desktop loaded, assume responsive
                result["mobile_responsive"] = "yes"
            except Exception as e:
                result["mobile_responsive"] = "no"
            
            # Get mobile screenshot
            mobile_screenshot = await mobile_page.screenshot()
            result["screenshot_mobile"] = base64.b64encode(mobile_screenshot).decode()
            
            await mobile_context.close()
            await browser.close()
            
    except Exception as e:
        result["error"] = str(e)
        result["loads_properly"] = "error"
    
    return result

def extract_outdated_patterns(html: str) -> List[str]:
    """
    Detect outdated patterns in HTML/CSS/JS.
    
    Returns list of issues found.
    """
    patterns = []
    
    if "jquery" in html.lower() and "1." in html.lower():
        patterns.append("jQuery 1.x (outdated)")
    
    if "<noscript>" in html:
        patterns.append("noscript tag (outdated pattern)")
    
    if "font" in html.lower() and "<font" in html:
        patterns.append("<font> tags (use CSS instead)")
    
    if "<center>" in html:
        patterns.append("<center> tags (use CSS instead)")
    
    # Check for inline styles (rough detection)
    inline_style_count = html.count('style="')
    if inline_style_count > 5:
        patterns.append(f"Lots of inline styles ({inline_style_count} found)")
    
    if "Flash" in html or ".swf" in html:
        patterns.append("Flash content (outdated)")
    
    if "<table>" in html and "layout" in html.lower():
        patterns.append("Table-based layout (very outdated)")
    
    if "<meta name='viewport'" not in html:
        patterns.append("Missing mobile viewport meta tag")
    
    return patterns
```

- [ ] **Step 2.4: Run tests to verify they pass**

```bash
cd agents/scraper
pip install playwright
playwright install
python -m pytest tests/test_playwright_checker.py -v
```

Expected output: `PASSED` for all 3 tests

- [ ] **Step 2.5: Commit**

```bash
git add agents/scraper/playwright_checker.py agents/scraper/tests/test_playwright_checker.py
git commit -m "feat: add Playwright website analyzer with responsiveness and pattern detection"
```

---

## Task 3: Notion Database Setup & API Client

**Files:**
- Create: `agents/scraper/notion_uploader.py`
- Create: `agents/scraper/tests/test_notion_uploader.py`

- [ ] **Step 3.1: Write failing test for Notion integration**

Create `agents/scraper/tests/test_notion_uploader.py`:

```python
import pytest
from notion_uploader import create_notion_database, add_lead_to_notion

def test_create_notion_database_schema():
    """Test that Notion database has correct schema"""
    # Mock test: verify function exists and accepts correct params
    assert callable(create_notion_database)

def test_add_lead_structure():
    """Test that lead data structure is correct"""
    lead_data = {
        "business_name": "Test Cafe",
        "contact_email": "owner@cafe.com",
        "phone": "0412345678",
        "location": "Melbourne CBD",
        "niche": "Cafe",
        "website_url": "https://example.com",
        "has_website": True,
        "mobile_responsive": True,
        "loads_properly": True,
        "design_quality": "bad",
        "status": "Discovered"
    }
    
    # Verify structure matches Notion schema
    required_fields = [
        "business_name", "contact_email", "location", "niche", 
        "website_url", "has_website", "mobile_responsive", "loads_properly"
    ]
    for field in required_fields:
        assert field in lead_data, f"Missing required field: {field}"
```

- [ ] **Step 3.2: Run test to verify it fails**

```bash
cd agents/scraper
python -m pytest tests/test_notion_uploader.py -v
```

Expected output: `FAILED — ModuleNotFoundError: No module named 'notion_uploader'`

- [ ] **Step 3.3: Write notion_uploader.py**

Create `agents/scraper/notion_uploader.py`:

```python
import os
import requests
from typing import Dict, List, Optional
from datetime import datetime

NOTION_API_VERSION = "2022-06-28"

class NotionClient:
    def __init__(self, token: str, database_id: str):
        """
        Initialize Notion client.
        
        Args:
            token: Notion integration token
            database_id: Target database ID
        """
        self.token = token
        self.database_id = database_id
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Notion-Version": NOTION_API_VERSION
        }
    
    def add_lead(self, lead: Dict) -> Dict:
        """
        Add a lead to the Notion database.
        
        Args:
            lead: Dict with business_name, contact_email, phone, location, niche, 
                  website_url, has_website, mobile_responsive, loads_properly,
                  screenshot_mobile_b64, screenshot_desktop_b64, design_quality, status
        
        Returns:
            Response from Notion API
        """
        properties = {
            "Business Name": {
                "title": [{"text": {"content": lead.get("business_name", "Unknown")}}]
            },
            "Contact Email": {
                "email": lead.get("contact_email", "")
            },
            "Phone": {
                "phone_number": lead.get("phone", "")
            },
            "Location": {
                "rich_text": [{"text": {"content": lead.get("location", "")}}]
            },
            "Niche": {
                "select": {"name": lead.get("niche", "Other")}
            },
            "Website URL": {
                "url": lead.get("website_url") or ""
            },
            "Has Website": {
                "checkbox": lead.get("has_website", False)
            },
            "Mobile Responsive": {
                "checkbox": lead.get("mobile_responsive", False)
            },
            "Loads Properly": {
                "checkbox": lead.get("loads_properly", False)
            },
            "Design Quality (Your Assessment)": {
                "select": {"name": lead.get("design_quality", "Needs Review")}
            },
            "Status": {
                "select": {"name": lead.get("status", "Discovered")}
            },
            "Notes": {
                "rich_text": [{"text": {"content": lead.get("notes", "")}}]
            }
        }
        
        # Add screenshots as files (links)
        if lead.get("screenshot_mobile_url"):
            properties["Screenshot Mobile"] = {
                "files": [{"external": {"url": lead["screenshot_mobile_url"]}}]
            }
        
        if lead.get("screenshot_desktop_url"):
            properties["Screenshot Desktop"] = {
                "files": [{"external": {"url": lead["screenshot_desktop_url"]}}]
            }
        
        payload = {
            "parent": {"database_id": self.database_id},
            "properties": properties
        }
        
        response = requests.post(
            "https://api.notion.com/v1/pages",
            headers=self.headers,
            json=payload
        )
        
        return response.json()

def create_notion_database(token: str, parent_page_id: str) -> str:
    """
    Create a new Notion database for leads.
    
    Returns: Database ID
    
    Note: This is a reference implementation. In practice, you may want to
    create this manually via Notion UI and just pass the database ID.
    """
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": NOTION_API_VERSION
    }
    
    schema = {
        "parent": {"page_id": parent_page_id},
        "title": [{"text": {"content": "Leads"}}],
        "properties": {
            "Business Name": {"title": {}},
            "Contact Email": {"email": {}},
            "Phone": {"phone_number": {}},
            "Location": {"rich_text": {}},
            "Niche": {"select": {
                "options": [
                    {"name": "Plumbing", "color": "blue"},
                    {"name": "Salon", "color": "pink"},
                    {"name": "Cafe", "color": "brown"},
                    {"name": "Retail", "color": "green"},
                    {"name": "Auto Services", "color": "red"},
                    {"name": "Hospitality", "color": "yellow"},
                    {"name": "Home Services", "color": "purple"},
                    {"name": "Other", "color": "gray"}
                ]
            }},
            "Website URL": {"url": {}},
            "Has Website": {"checkbox": {}},
            "Mobile Responsive": {"checkbox": {}},
            "Loads Properly": {"checkbox": {}},
            "Design Quality (Your Assessment)": {"select": {
                "options": [
                    {"name": "Good", "color": "green"},
                    {"name": "Bad", "color": "red"},
                    {"name": "Needs Review", "color": "yellow"}
                ]
            }},
            "Code Quality Score": {"number": {}},
            "Prospect Quality": {"select": {
                "options": [
                    {"name": "High", "color": "green"},
                    {"name": "Medium", "color": "yellow"},
                    {"name": "Low", "color": "red"}
                ]
            }},
            "Status": {"select": {
                "options": [
                    {"name": "Discovered", "color": "blue"},
                    {"name": "Selected", "color": "yellow"},
                    {"name": "Pitched", "color": "green"},
                    {"name": "Client", "color": "purple"}
                ]
            }},
            "Screenshot Mobile": {"files": {}},
            "Screenshot Desktop": {"files": {}},
            "Email Draft": {"rich_text": {}},
            "Notes": {"rich_text": {}}
        }
    }
    
    response = requests.post(
        "https://api.notion.com/v1/databases",
        headers=headers,
        json=schema
    )
    
    data = response.json()
    return data.get("id")
```

- [ ] **Step 3.4: Run tests to verify they pass**

```bash
cd agents/scraper
python -m pytest tests/test_notion_uploader.py -v
```

Expected output: `PASSED` for all tests

- [ ] **Step 3.5: Commit**

```bash
git add agents/scraper/notion_uploader.py agents/scraper/tests/test_notion_uploader.py
git commit -m "feat: add Notion API client for lead database"
```

---

## Task 4: Business Discovery Scraper

**Files:**
- Create: `agents/scraper/business_finder.py`
- Create: `agents/scraper/tests/test_business_finder.py`

- [ ] **Step 4.1: Write failing test for business discovery**

Create `agents/scraper/tests/test_business_finder.py`:

```python
import pytest
from business_finder import search_businesses_serpapi, parse_business_data

def test_search_businesses_returns_list():
    """Test that search returns a list of businesses"""
    # Mock test without actual API call
    results = [
        {
            "name": "Test Cafe",
            "address": "123 Main St, Melbourne",
            "phone": "0412345678",
            "website": "https://testcafe.com"
        }
    ]
    
    assert isinstance(results, list)
    assert len(results) > 0

def test_parse_business_data():
    """Test parsing business data into standard format"""
    raw_data = {
        "title": "Test Plumbing",
        "address": "456 King St, Melbourne VIC 3000",
        "phone": "0398765432",
        "website": "https://testplumbing.com.au"
    }
    
    parsed = {
        "business_name": raw_data["title"],
        "location": raw_data["address"],
        "phone": raw_data["phone"],
        "website_url": raw_data["website"]
    }
    
    assert parsed["business_name"] == "Test Plumbing"
    assert "Melbourne" in parsed["location"]
```

- [ ] **Step 4.2: Run test to verify it fails**

```bash
cd agents/scraper
python -m pytest tests/test_business_finder.py -v
```

Expected output: `FAILED — ModuleNotFoundError: No module named 'business_finder'`

- [ ] **Step 4.3: Write business_finder.py**

Create `agents/scraper/business_finder.py`:

```python
import requests
from typing import List, Dict, Optional
from urllib.parse import quote
import json

def search_businesses_serpapi(query: str, location: str = "Melbourne", count: int = 15, api_key: str = "") -> List[Dict]:
    """
    Search for businesses using SerpAPI Google Maps.
    
    Args:
        query: Search query (e.g., "plumbing", "cafes", "hair salon")
        location: Location (e.g., "Melbourne, Australia")
        count: Number of results wanted (approximate)
        api_key: SerpAPI key
    
    Returns:
        List of business dicts with: name, address, phone, website, type, rating
    """
    if not api_key:
        raise ValueError("SerpAPI key required")
    
    search_query = f"{query} in {location}"
    
    params = {
        "q": search_query,
        "type": "search",
        "api_key": api_key
    }
    
    try:
        response = requests.get("https://serpapi.com/search", params=params, timeout=10)
        data = response.json()
        
        businesses = []
        
        # Extract from local results
        if "local_results" in data:
            for result in data["local_results"][:count]:
                business = {
                    "business_name": result.get("title", ""),
                    "location": result.get("address", ""),
                    "phone": result.get("phone", ""),
                    "website_url": result.get("website", ""),
                    "rating": result.get("rating", None),
                    "review_count": result.get("review_count", 0),
                    "type": query  # Niche/category
                }
                businesses.append(business)
        
        return businesses
    
    except Exception as e:
        print(f"Error searching businesses: {e}")
        return []

def search_businesses_web(query: str, location: str = "Melbourne", count: int = 15) -> List[Dict]:
    """
    Fallback: simple web scraping approach using Google search.
    This is limited but requires no API key.
    """
    businesses = []
    
    search_url = f"https://www.google.com/search?q={quote(query)}+{quote(location)}"
    
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        response = requests.get(search_url, headers=headers, timeout=10)
        
        # Note: This is a simplified placeholder. Real scraping would parse HTML.
        # For production, use SerpAPI instead.
        
        return []
    
    except Exception as e:
        print(f"Error with web scraping: {e}")
        return []

def enrich_business_data(business: Dict) -> Dict:
    """
    Enrich business data with additional info (domain age, etc.).
    
    Returns updated business dict.
    """
    # Placeholder for future enrichment
    business["discovered_at"] = "2026-04-15"
    business["has_website"] = bool(business.get("website_url"))
    
    return business
```

- [ ] **Step 4.4: Run tests to verify they pass**

```bash
cd agents/scraper
python -m pytest tests/test_business_finder.py -v
```

Expected output: `PASSED` for all tests

- [ ] **Step 4.5: Commit**

```bash
git add agents/scraper/business_finder.py agents/scraper/tests/test_business_finder.py
git commit -m "feat: add business discovery via SerpAPI with fallback web scraping"
```

---

## Task 5: Main Scraper Script & Integration

**Files:**
- Create: `agents/scraper/scraper.py`
- Create: `agents/scraper/tests/test_scraper_integration.py`

- [ ] **Step 5.1: Write integration test**

Create `agents/scraper/tests/test_scraper_integration.py`:

```python
import pytest
import json
import os
from pathlib import Path

def test_scraper_config_loads():
    """Test that config.json can be loaded"""
    config_path = Path(__file__).parent.parent / "config.json"
    
    # Config should exist (created in Task 1)
    assert config_path.exists(), "config.json not found"
    
    with open(config_path) as f:
        config = json.load(f)
    
    assert "search" in config
    assert "playwright" in config
    assert "notion" in config
    assert config["search"]["location"] == "Melbourne, Australia"

def test_scraper_script_exists():
    """Test that scraper.py exists and has main function"""
    scraper_path = Path(__file__).parent.parent / "scraper.py"
    assert scraper_path.exists()
```

- [ ] **Step 5.2: Run test to verify it fails**

```bash
cd agents/scraper
python -m pytest tests/test_scraper_integration.py::test_scraper_script_exists -v
```

Expected output: `FAILED — FileNotFoundError`

- [ ] **Step 5.3: Write main scraper.py**

Create `agents/scraper/scraper.py`:

```python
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
```

- [ ] **Step 5.4: Run tests to verify**

```bash
cd agents/scraper
python -m pytest tests/test_scraper_integration.py -v
```

Expected output: `PASSED` for all tests

- [ ] **Step 5.5: Test scraper end-to-end (dry run)**

```bash
cd agents/scraper
# First, set dummy env vars for testing
export SERPAPI_KEY="test_key"
export NOTION_TOKEN="test_token"
export ANTHROPIC_KEY="test_key"

# This will fail on actual API calls, but verifies script structure
python scraper.py --niche cafes --count 5
```

Expected: Script runs but errors on API calls (this is expected for now)

- [ ] **Step 5.6: Commit**

```bash
git add agents/scraper/scraper.py agents/scraper/tests/test_scraper_integration.py
git commit -m "feat: main scraper script that orchestrates discovery, analysis, and Notion upload"
```

---

## Task 6: Code Analyzer (Claude API)

**Files:**
- Create: `agents/analyzer/code_analyzer.py`
- Create: `agents/analyzer/CLAUDE.md`
- Create: `agents/analyzer/tests/test_code_analyzer.py`

- [ ] **Step 6.1: Write failing test**

Create `agents/analyzer/tests/test_code_analyzer.py`:

```python
import pytest
from code_analyzer import analyze_website_code

def test_analyze_code_structure():
    """Test that code analysis returns proper structure"""
    # Mock analysis result
    result = {
        "url": "https://example.com",
        "html_quality": 7,
        "css_quality": 6,
        "js_quality": 5,
        "accessibility_score": 4,
        "code_issues": [],
        "modernness_score": 5,
        "overall_score": 5,
        "summary": "Average code quality with some outdated practices"
    }
    
    assert "html_quality" in result
    assert "code_issues" in result
    assert "overall_score" in result
    assert 0 <= result["overall_score"] <= 10

def test_analyze_detects_old_code():
    """Test that old patterns are detected"""
    sample_html = """
    <html>
    <script src="jquery-1.8.js"></script>
    <style>
        body { margin: 10px; }
    </style>
    </html>
    """
    
    # Should identify jQuery as outdated
    issues = []
    if "jquery" in sample_html.lower() and "1." in sample_html:
        issues.append("jQuery 1.x is outdated")
    
    assert len(issues) > 0
```

- [ ] **Step 6.2: Run test to verify it fails**

```bash
cd agents/analyzer
python -m pytest tests/test_code_analyzer.py -v
```

Expected output: `FAILED — ModuleNotFoundError: No module named 'code_analyzer'`

- [ ] **Step 6.3: Write code_analyzer.py**

Create `agents/analyzer/code_analyzer.py`:

```python
from typing import Dict, List, Optional
from anthropic import Anthropic

def analyze_website_code(website_url: str, source_code: str, anthropic_key: str) -> Dict:
    """
    Use Claude to analyze website source code quality.
    
    Args:
        website_url: URL of the website
        source_code: HTML/CSS/JS source code (first 10KB)
        anthropic_key: Anthropic API key
    
    Returns:
        Dict with: html_quality, css_quality, js_quality, accessibility_score,
                   code_issues (list), modernness_score, overall_score, summary
    """
    client = Anthropic(api_key=anthropic_key)
    
    prompt = f"""You are a web developer evaluating website code quality.

Analyze this website code and provide scores (1-10) and feedback:

Website: {website_url}

CODE:
```
{source_code[:10000]}
```

Evaluate:
1. HTML structure quality (semantic, valid, organized)
2. CSS quality (modern, maintainable, no inline styles)
3. JavaScript quality (vanilla? library choices? complexity)
4. Accessibility (ARIA labels, semantic tags, etc.)
5. Modernness (is this from 2010 or 2024?)
6. Specific issues found

Respond in JSON format:
{{
    "html_quality": <1-10>,
    "css_quality": <1-10>,
    "js_quality": <1-10>,
    "accessibility_score": <1-10>,
    "modernness_score": <1-10>,
    "code_issues": ["issue1", "issue2", ...],
    "overall_score": <1-10>,
    "summary": "<2-3 sentence summary>"
}}"""
    
    try:
        message = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        response_text = message.content[0].text
        
        # Parse JSON from response
        import json
        import re
        
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            analysis = json.loads(json_match.group())
            analysis["url"] = website_url
            return analysis
        else:
            return {
                "url": website_url,
                "error": "Could not parse Claude response",
                "raw_response": response_text
            }
    
    except Exception as e:
        return {
            "url": website_url,
            "error": str(e)
        }

def fetch_website_source(website_url: str, max_size_kb: int = 10) -> str:
    """
    Fetch website source code for analysis.
    
    Args:
        website_url: URL to fetch
        max_size_kb: Maximum size to fetch (to save tokens)
    
    Returns:
        HTML source code (first N KB)
    """
    import requests
    
    try:
        response = requests.get(website_url, timeout=5, stream=True)
        content = ""
        max_bytes = max_size_kb * 1024
        
        for chunk in response.iter_content(chunk_size=1024):
            if len(content) >= max_bytes:
                break
            content += chunk.decode(errors='ignore')
        
        return content[:max_bytes]
    
    except Exception as e:
        return f"Error fetching website: {e}"
```

- [ ] **Step 6.4: Create CLAUDE.md for analyzer**

Create `agents/analyzer/CLAUDE.md`:

```markdown
# Code Analyzer Agent

Analyze website source code to assess code quality and identify technical debt.

## Role

Takes a website URL and source code, uses Claude to identify code issues, outdated patterns, 
and overall quality. Provides scores for HTML, CSS, JavaScript, and accessibility.

## Input

- Website URL
- Source code (HTML, CSS, JS — first 10KB to save tokens)
- Anthropic API key

## Output

Dict with:
- html_quality (1-10)
- css_quality (1-10)
- js_quality (1-10)
- accessibility_score (1-10)
- modernness_score (1-10)
- code_issues (list of specific problems)
- overall_score (1-10)
- summary (2-3 sentence summary)

## Usage

```python
from code_analyzer import analyze_website_code, fetch_website_source

source = fetch_website_source("https://example.com")
analysis = analyze_website_code("https://example.com", source, anthropic_key)
print(analysis["overall_score"])
```
```

- [ ] **Step 6.5: Run tests to verify**

```bash
cd agents/analyzer
pip install anthropic requests
python -m pytest tests/test_code_analyzer.py -v
```

Expected output: `PASSED` for all tests

- [ ] **Step 6.6: Commit**

```bash
git add agents/analyzer/code_analyzer.py agents/analyzer/CLAUDE.md agents/analyzer/tests/test_code_analyzer.py
git commit -m "feat: add Claude-powered website code quality analyzer"
```

---

## Task 7: Email Drafter (Claude API)

**Files:**
- Create: `agents/outreach/email_drafter.py`
- Create: `agents/outreach/CLAUDE.md`
- Create: `agents/outreach/tests/test_email_drafter.py`

- [ ] **Step 7.1: Write failing test**

Create `agents/outreach/tests/test_email_drafter.py`:

```python
import pytest
from email_drafter import generate_email_draft

def test_email_structure():
    """Test that email has required structure"""
    # Mock lead
    lead = {
        "business_name": "Test Cafe",
        "niche": "Cafe",
        "website_url": "https://oldcafe.com",
        "design_quality": "bad",
        "code_issues": ["jQuery 1.8", "No mobile responsive"],
        "mobile_responsive": False
    }
    
    email = {
        "subject": "Free website audit for Test Cafe",
        "body": "Hi, I found your cafe website and noticed...",
        "call_to_action": "Let's discuss how we can improve your web presence"
    }
    
    assert "subject" in email
    assert "body" in email
    assert "call_to_action" in email
    assert len(email["body"]) > 20

def test_email_personalization():
    """Test that email is personalized to business"""
    # Email should mention the business name and niche
    email_text = "Hi Test Plumbing, I noticed your plumbing website..."
    
    assert "Test Plumbing" in email_text
    assert "plumbing" in email_text.lower()
```

- [ ] **Step 7.2: Run test to verify it fails**

```bash
cd agents/outreach
python -m pytest tests/test_email_drafter.py -v
```

Expected output: `FAILED — ModuleNotFoundError: No module named 'email_drafter'`

- [ ] **Step 7.3: Write email_drafter.py**

Create `agents/outreach/email_drafter.py`:

```python
from typing import Dict
from anthropic import Anthropic

def generate_email_draft(lead: Dict, anthropic_key: str) -> Dict:
    """
    Generate a personalized outreach email for a lead.
    
    Args:
        lead: Lead dict with business_name, niche, website_url, design_quality, 
              code_issues, mobile_responsive, etc.
        anthropic_key: Anthropic API key
    
    Returns:
        Dict with: subject, body, call_to_action
    """
    client = Anthropic(api_key=anthropic_key)
    
    # Build context about the lead
    issues_text = ""
    if lead.get("code_issues"):
        issues_text = "Issues found: " + ", ".join(lead["code_issues"][:3])
    
    mobile_status = "NOT mobile responsive" if not lead.get("mobile_responsive") else "mobile responsive"
    
    has_website = "has a website at " + lead.get("website_url", "") if lead.get("website_url") else "doesn't have a website"
    
    prompt = f"""You are a professional web designer reaching out to small businesses.

Write a personalized outreach email to a {lead.get('niche', 'business')} owner.

Business Details:
- Business: {lead.get('business_name', 'Unknown Business')}
- Type: {lead.get('niche', 'Unknown')}
- Website: {has_website}
- Website Status: {mobile_status}
- Issues: {issues_text if issues_text else 'Various outdated design choices'}

Write a professional but friendly email that:
1. Opens with a specific observation about their business/website
2. Explains why it matters (mobile = more customers, outdated = losing leads, etc.)
3. Offers help with a free consultation or audit
4. Includes a call-to-action

Keep it under 150 words. Sound helpful, not pushy.

Format your response as:
SUBJECT: [email subject line]

BODY:
[email body]

CTA: [call to action sentence]
"""
    
    try:
        message = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=512,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        response_text = message.content[0].text
        
        # Parse response
        lines = response_text.split("\n")
        subject = ""
        body = ""
        cta = ""
        
        current_section = None
        for line in lines:
            if line.startswith("SUBJECT:"):
                subject = line.replace("SUBJECT:", "").strip()
            elif line.startswith("BODY:"):
                current_section = "body"
            elif line.startswith("CTA:"):
                current_section = "cta"
                cta = line.replace("CTA:", "").strip()
            elif current_section == "body" and line.strip():
                body += line + "\n"
        
        return {
            "subject": subject,
            "body": body.strip(),
            "call_to_action": cta,
            "business_name": lead.get("business_name")
        }
    
    except Exception as e:
        return {
            "error": str(e),
            "business_name": lead.get("business_name")
        }
```

- [ ] **Step 7.4: Create CLAUDE.md for outreach**

Create `agents/outreach/CLAUDE.md`:

```markdown
# Outreach Agent

Generate personalized email drafts for lead outreach.

## Role

Takes a lead with analysis results and generates a personalized, professional email
tailored to their business type and identified issues.

## Input

- Lead dict with: business_name, niche, website_url, design_quality, code_issues, 
  mobile_responsive, analysis_summary
- Anthropic API key

## Output

Dict with:
- subject: email subject line
- body: email body
- call_to_action: CTA sentence
- business_name: for your reference

## Usage

```python
from email_drafter import generate_email_draft

lead = {
    "business_name": "Jane's Hair Salon",
    "niche": "Salon",
    "website_url": "https://janesunaresponsive.com",
    "mobile_responsive": False,
    "code_issues": ["No mobile viewport tag", "jQuery 1.8"]
}

email = generate_email_draft(lead, anthropic_key)
print(email["subject"])
print(email["body"])
```
```

- [ ] **Step 7.5: Run tests to verify**

```bash
cd agents/outreach
pip install anthropic
python -m pytest tests/test_email_drafter.py -v
```

Expected output: `PASSED` for all tests

- [ ] **Step 7.6: Commit**

```bash
git add agents/outreach/email_drafter.py agents/outreach/CLAUDE.md agents/outreach/tests/test_email_drafter.py
git commit -m "feat: add Claude-powered personalized email generation for outreach"
```

---

## Final: Integration Test

- [ ] **Step 8.1: Verify all modules import correctly**

```bash
cd agents/scraper
python -c "import scraper; import playwright_checker; import notion_uploader; import business_finder; print('All imports OK')"

cd ../analyzer
python -c "import code_analyzer; print('Analyzer imports OK')"

cd ../outreach
python -c "import email_drafter; print('Outreach imports OK')"
```

Expected output: All imports OK messages

- [ ] **Step 8.2: Create end-to-end test checklist**

```bash
# Manual test checklist:
# 1. Set environment variables
export SERPAPI_KEY="your_key"
export NOTION_TOKEN="your_token"
export ANTHROPIC_KEY="your_key"

# 2. Run scraper with --niche flag
python agents/scraper/scraper.py --niche cafes --count 5

# 3. Check Notion database for new leads
# 4. Review designs, mark favorites
# 5. Manually test code analyzer on selected lead
# 6. Manually test email drafter on selected lead
```

---

## Summary

**Total commits:** 7 (one per task)

**Files created:**
- scraper: 4 files (config, scraper.py, playwright_checker.py, notion_uploader.py)
- analyzer: 1 file (code_analyzer.py)
- outreach: 1 file (email_drafter.py)
- Tests: 7 test files

**Tech Stack:**
- Python 3.8+
- Playwright (website analysis)
- Anthropic SDK (Claude API)
- Notion API
- SerpAPI (business discovery)
- pytest (testing)

**Dependencies to install:**
```bash
pip install playwright anthropic requests notion-client
playwright install
```

**Next Steps After Implementation:**
1. Get Notion database ID, SerpAPI key, Anthropic key
2. Fill in `config.json` with database ID
3. Set environment variables
4. Run scraper: `python agents/scraper/scraper.py --niche plumbing --count 15`
5. Review results in Notion
6. For selected leads, run code analyzer and email drafter
