# Scraper Agent

Discover potential clients by finding Melbourne businesses with poor or missing websites.

## Role

Search for small businesses in Melbourne and analyze their web presence.

## Input

User command format:
- `python scraper.py` — find 15 random businesses
- `python scraper.py --niche plumbing --count 20` — find 20 plumbers
- `python scraper.py --niche cafes` — find 15 cafes

## Output

Appends to Notion database "Leads" with:
- Business name, contact, location, niche
- Website URL (if found)
- Playwright analysis (responsive? loads properly? broken elements?)
- Screenshots (mobile + desktop)
- Status: "Discovered"

## Process

1. Search for businesses (SerpAPI or web scraping)
2. For each business, run Playwright checks
3. Upload results to Notion
4. User reviews in Notion, marks design quality, selects favorites
