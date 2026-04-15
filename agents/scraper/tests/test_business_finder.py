import pytest
from unittest.mock import patch, MagicMock
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from business_finder import search_businesses_serpapi, enrich_business_data

@pytest.mark.parametrize("api_response,expected_count", [
    # Happy path: normal API response
    ({
        "local_results": [
            {
                "title": "Test Cafe",
                "address": "123 Main St, Melbourne",
                "phone": "0412345678",
                "website": "https://testcafe.com",
                "rating": 4.5,
                "review_count": 42
            },
            {
                "title": "Test Plumbing",
                "address": "456 King St, Melbourne",
                "phone": "0398765432",
                "website": "https://testplumbing.com.au",
                "rating": 4.8,
                "review_count": 103
            }
        ]
    }, 2),
    # Empty results
    ({"local_results": []}, 0),
    # No local_results key
    ({}, 0),
])
def test_search_businesses_serpapi(api_response, expected_count):
    """Test SerpAPI search with mocked requests"""
    with patch("business_finder.requests.get") as mock_get:
        # Setup mock response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = api_response
        mock_get.return_value = mock_response

        # Call function
        results = search_businesses_serpapi(
            query="cafes",
            location="Melbourne",
            count=15,
            api_key="test_key_123"
        )

        # Assertions
        assert isinstance(results, list)
        assert len(results) == expected_count

        if expected_count > 0:
            # Check structure of first result
            first = results[0]
            assert "business_name" in first
            assert "location" in first
            assert "phone" in first
            assert "website_url" in first
            assert "type" in first
            assert first["type"] == "cafes"

def test_search_businesses_serpapi_missing_api_key():
    """Test that missing API key raises error"""
    with pytest.raises(ValueError, match="SerpAPI key required"):
        search_businesses_serpapi(
            query="plumbing",
            api_key=""  # Empty key
        )

def test_search_businesses_serpapi_http_error():
    """Test that HTTP errors raise exception"""
    with patch("business_finder.requests.get") as mock_get:
        # Setup mock response with error status
        mock_response = MagicMock()
        mock_response.status_code = 429
        mock_response.text = "Rate limit exceeded"
        mock_get.return_value = mock_response

        # Should return empty list, not crash
        results = search_businesses_serpapi(
            query="cafes",
            api_key="test_key"
        )

        assert results == []

def test_search_businesses_serpapi_request_exception():
    """Test that network errors are caught"""
    with patch("business_finder.requests.get") as mock_get:
        # Simulate network error
        import requests
        mock_get.side_effect = requests.ConnectionError("Network timeout")

        # Should return empty list, not crash
        results = search_businesses_serpapi(
            query="cafes",
            api_key="test_key"
        )

        assert results == []

def test_enrich_business_data():
    """Test that enrich_business_data adds required fields"""
    business = {
        "business_name": "Test Business",
        "location": "Melbourne",
        "website_url": "https://example.com"
    }

    enriched = enrich_business_data(business)

    assert "discovered_at" in enriched
    assert "has_website" in enriched
    assert enriched["has_website"] is True
    assert enriched["discovered_at"] is not None

def test_enrich_business_data_no_website():
    """Test enrich with no website"""
    business = {
        "business_name": "No Site Business",
        "location": "Melbourne",
        "website_url": ""  # No website
    }

    enriched = enrich_business_data(business)

    assert enriched["has_website"] is False
    assert "discovered_at" in enriched
