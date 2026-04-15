# Website Business

A three-agent system for finding, qualifying, and building websites for small businesses.

## Business Model

- **Stack**: Vanilla HTML/CSS/JS (no frameworks, no build tools, no npm)
- **Pricing**: $500–$2,000 per site
- **Target**: Small businesses without a website or with outdated ones
- **Delivery**: Single HTML file or minimal folder structure, fully responsive

## Folder Structure

- `/agents/` — three agents (scraper, qualifier, builder), each with its own CLAUDE.md
- `/templates/` — reusable starter templates
- `/leads/` — lead data in JSON format (output from scraper)
- `/clients/` — one folder per client, containing brief and delivered site

## Workflow

1. **Scraper** searches for potential clients and appends to `/leads/leads.json`
2. **Qualifier** reads leads, scores them, drafts outreach messages
3. You review and approve high-scoring leads
4. **Builder** takes approved client briefs and delivers sites to `/clients/client-name/site/`

## Stack Requirements

- No React, Vue, or frameworks
- No build tools or npm
- No external dependencies — vanilla JS only
- All site files should run directly in browser
- Mobile-responsive (CSS grid/flexbox)
- Page load time under 2 seconds
