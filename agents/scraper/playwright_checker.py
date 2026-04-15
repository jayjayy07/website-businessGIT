import time
import base64
import requests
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
                        # Use requests library for HEAD check
                        try:
                            r = requests.head(src, timeout=3, allow_redirects=True)
                            if r.status_code >= 400:
                                broken += 1
                        except Exception:
                            broken += 1
                except Exception:
                    broken += 1
            result["broken_elements"] = broken

            # Mobile analysis
            mobile_context = await browser.new_context(
                viewport={"width": config["mobile_width"], "height": config["mobile_height"]}
            )
            mobile_page = await mobile_context.new_page()

            try:
                await mobile_page.goto(url, wait_until="networkidle", timeout=config["timeout_ms"])
                result["mobile_responsive"] = "yes"
            except Exception as e:
                result["mobile_responsive"] = "no"

            # Get mobile screenshot
            mobile_screenshot = await mobile_page.screenshot()
            result["screenshot_mobile"] = base64.b64encode(mobile_screenshot).decode()

            # NOW check responsiveness by comparing rendered widths BEFORE closing contexts
            # This must happen while both desktop_page and mobile_page are still open
            try:
                desktop_computed_width = await desktop_page.evaluate("document.body.offsetWidth")
                mobile_computed_width = await mobile_page.evaluate("document.body.offsetWidth")

                # If layout adapts to viewport (computed width close to target), it's responsive
                desktop_width = config["desktop_width"]
                mobile_width = config["mobile_width"]

                if abs(desktop_computed_width - desktop_width) < 50 and \
                   abs(mobile_computed_width - mobile_width) < 50:
                    result["mobile_responsive"] = "yes"
                else:
                    result["mobile_responsive"] = "no"
            except Exception as e:
                pass  # Keep previous responsiveness result from page load attempt

            # NOW close contexts after all page evaluations are complete
            await mobile_context.close()
            await desktop_context.close()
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

    if "<meta name='viewport'" not in html and '<meta name="viewport"' not in html:
        patterns.append("Missing mobile viewport meta tag")

    return patterns
