import json
from typing import Dict, List, Optional
from pathlib import Path

class NotionClient:
    def __init__(self, token: str = None, database_id: str = None):
        """
        Initialize Notion client.

        Since Claude has direct Notion access via MCP, this client
        saves leads to JSON for batch upload instead of using API token.

        Args:
            token: Ignored (not needed)
            database_id: Notion database ID (for reference only)
        """
        self.database_id = database_id
        self.leads_file = Path("discovered_leads.json")
        self.leads = []

    def add_lead(self, lead: Dict) -> Dict:
        """
        Add a lead to the batch queue.

        Args:
            lead: Dict with business data

        Returns:
            Success confirmation dict
        """
        # Clean up base64 screenshots (too large for JSON)
        clean_lead = lead.copy()
        clean_lead.pop("screenshot_mobile", None)
        clean_lead.pop("screenshot_desktop", None)

        self.leads.append(clean_lead)

        return {
            "success": True,
            "message": f"Lead queued: {lead.get('business_name', 'Unknown')}",
            "total_queued": len(self.leads)
        }

    def save_batch(self) -> Dict:
        """Save all queued leads to JSON file."""
        try:
            with open(self.leads_file, "w") as f:
                json.dump({
                    "database_id": self.database_id,
                    "leads": self.leads,
                    "count": len(self.leads)
                }, f, indent=2, default=str)

            return {
                "success": True,
                "message": f"Saved {len(self.leads)} leads to {self.leads_file}",
                "file": str(self.leads_file)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


def create_notion_database(token: str = None, parent_page_id: str = None) -> Dict:
    """
    Note: Database is already created in Notion.
    This function is kept for compatibility but not needed.
    """
    return {
        "success": True,
        "message": "Database already exists - no action needed",
        "database_id": "2c64e459186a43b08b599c92fa7d5e08"
    }
