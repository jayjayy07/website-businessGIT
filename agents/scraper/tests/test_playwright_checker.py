import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from playwright_checker import analyze_website, extract_outdated_patterns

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

    # Either error is set or loads_properly is set to error
    assert result["error"] is not None or result["loads_properly"] == "error"

@pytest.mark.asyncio
async def test_extract_outdated_patterns():
    """Test detecting outdated HTML patterns"""
    html = "<html><body><script src='jquery-1.8.js'></script><style>body { margin: 10px; }</style></body></html>"
    patterns = extract_outdated_patterns(html)

    # Check if any pattern contains 'jquery'
    assert any("jquery" in p.lower() for p in patterns)
    assert len(patterns) > 0
