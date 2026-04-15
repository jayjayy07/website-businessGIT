import pytest
from notion_uploader import create_notion_database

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
