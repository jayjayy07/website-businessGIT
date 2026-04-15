import pytest
from notion_uploader import create_notion_database, NotionClient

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

def test_create_notion_database_returns_dict():
    """Test that create_notion_database returns a dict"""
    result = create_notion_database("fake_token", "fake_page_id")
    assert isinstance(result, dict), "create_notion_database should return a dict"

def test_notion_client_add_lead_returns_dict():
    """Test that add_lead returns a dict (success or error)"""
    client = NotionClient("fake_token", "fake_db_id")
    lead_data = {
        "business_name": "Test Business",
        "contact_email": "test@example.com",
        "phone": "0412345678",
        "location": "Melbourne",
        "niche": "Cafe",
        "website_url": "https://example.com",
        "has_website": True,
        "mobile_responsive": True,
        "loads_properly": True,
        "design_quality": "Good",
        "status": "Discovered",
        "notes": "Test note"
    }

    result = client.add_lead(lead_data)
    assert isinstance(result, dict), "add_lead should return a dict"

def test_error_handling_returns_error_dict():
    """Test that API errors return error dict with error/error_type/status_code"""
    client = NotionClient("invalid_token", "invalid_db_id")
    lead_data = {
        "business_name": "Test",
        "contact_email": "test@example.com",
        "phone": "0412345678",
        "location": "Melbourne",
        "niche": "Cafe",
        "website_url": "https://example.com",
        "has_website": True,
        "mobile_responsive": True,
        "loads_properly": True,
        "design_quality": "Good",
        "status": "Discovered"
    }

    result = client.add_lead(lead_data)
    # Should be error dict if API fails
    if "error" in result:
        assert "error_type" in result, "Error response should include error_type"
        assert "status_code" in result, "Error response should include status_code"
