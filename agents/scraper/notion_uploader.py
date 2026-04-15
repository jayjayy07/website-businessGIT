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
