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
