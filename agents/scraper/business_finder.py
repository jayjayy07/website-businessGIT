import requests
from typing import List, Dict, Optional
from urllib.parse import quote
from datetime import datetime

def search_businesses_serpapi(query: str, location: str = "Melbourne", count: int = 15, api_key: str = "") -> List[Dict]:
    """
    Search for actual businesses using SerpAPI Google Maps.

    Args:
        query: Search query (e.g., "car detailing", "hairdresser", "interior design")
        location: Location (e.g., "Melbourne, Australia")
        count: Number of results wanted (approximate)
        api_key: SerpAPI key

    Returns:
        List of business dicts with: business_name, location, phone, website_url, type, rating
    """
    if not api_key:
        raise ValueError("SerpAPI key required")

    params = {
        "q": f"{query} {location}",
        "engine": "google_maps",  # Critical: search Google Maps for actual business websites
        "api_key": api_key
    }

    try:
        response = requests.get("https://serpapi.com/search", params=params, timeout=10)
        if response.status_code != 200:
            raise Exception(f"SerpAPI error {response.status_code}: {response.text}")
        data = response.json()

        businesses = []

        # Check for errors in response
        if "error" in data:
            raise Exception(f"SerpAPI error: {data['error']}")

        # Extract from local results (Google Maps returns actual business listings)
        local_results = data.get("local_results", [])
        if local_results and isinstance(local_results, list):
            for result in local_results[:count]:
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
        else:
            # No local results found - return empty instead of falling back to articles
            print(f"No local results found for '{query}' in {location}")
            return []

        return businesses

    except Exception as e:
        import traceback
        print(f"Error searching businesses: {e}")
        traceback.print_exc()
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

def parse_business_data(raw_data: Dict) -> Dict:
    """
    Parse raw business data into standard format.

    Args:
        raw_data: Dictionary with business info

    Returns:
        Standardized business dictionary
    """
    parsed = {
        "business_name": raw_data.get("title", ""),
        "location": raw_data.get("address", ""),
        "phone": raw_data.get("phone", ""),
        "website_url": raw_data.get("website", "")
    }
    return parsed

def enrich_business_data(business: Dict) -> Dict:
    """
    Enrich business data with additional info (domain age, etc.).

    Returns updated business dict.
    """
    # Placeholder for future enrichment
    business["discovered_at"] = datetime.now().isoformat()
    business["has_website"] = bool(business.get("website_url"))

    return business
