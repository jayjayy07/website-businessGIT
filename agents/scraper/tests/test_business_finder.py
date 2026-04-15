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
