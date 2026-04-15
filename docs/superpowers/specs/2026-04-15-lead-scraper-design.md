# Lead Scraper Agent Design

**Date:** 2026-04-15  
**Scope:** Web scraper agent that finds Melbourne local businesses with poor/no websites and outputs to Notion  
**Target:** Small batches of 10-20 high-quality leads per search

---

## Overview

A two-phase system that automates business discovery, analyzes website functionality and code quality, and generates outreach emails.

**Phase 1 (Automated):** Find businesses → check website health → output to Notion  
**Phase 2 (On-Demand):** Deep code analysis + email drafting for selected leads

---

## Phase 1: Discovery & Initial Analysis

### Search & Scraping

**Trigger:** User command like `find me leads` or `find me leads --niche plumbing --count 15`

**Data sources:**
- SerpAPI (free tier for Google Maps business data) or direct web scraping
- Local business directories (Yellow Pages, service-specific directories)
- Google Business Profile data (where accessible)

**Search scope:**
- Default: all business types in Melbourne
- Optional: narrow by niche (plumbing, salons, cafes, etc.)
- Target: 10-20 businesses per batch

**For each business found, capture:**
- Business name
- Location (suburb/postcode)
- Niche/category
- Contact info (phone, email if available)
- Website URL (if exists)

### Playwright Functional Analysis

For each website found (or attempted):

**Checks performed:**
- Mobile responsiveness (does layout adapt? media queries working?)
- Load time (acceptable speed?)
- Broken images/fonts/links
- HTTP errors or redirects
- Outdated patterns (no mobile meta tags, Flash, inline styles everywhere)
- Screenshots at mobile (375px) and desktop (1200px) widths

**Output metrics:**
- `mobile_responsive`: yes/no
- `loads_properly`: yes/no/slow
- `broken_elements`: count
- `design_signals`: list of outdated patterns found

**No website case:**
- Flag as "no website found"
- Mark as high-value prospect
- Skip to Notion output

### Notion Output

Create/update Notion database with columns:

| Property | Type | Notes |
|----------|------|-------|
| Business Name | Title | |
| Contact Email | Email | |
| Phone | Phone Number | |
| Location | Text | Melbourne suburb |
| Niche | Select | Plumbing, Salon, Cafe, etc. |
| Website URL | URL | Empty if no website |
| Has Website | Checkbox | |
| Mobile Responsive | Checkbox | From Playwright |
| Loads Properly | Checkbox | From Playwright |
| Screenshot Mobile | File | From Playwright |
| Screenshot Desktop | File | From Playwright |
| Design Quality (Your Assessment) | Select | Good / Bad / Needs Review |
| Code Quality Score | Number | Set in Phase 2 |
| Prospect Quality | Select | High / Medium / Low |
| Status | Select | Discovered / Selected / Pitched / Client |
| Email Draft | Text | Generated in Phase 2 |
| Notes | Text | Your own notes |

**Initial state:** All new leads marked `Design Quality: "Needs Review"`, `Status: "Discovered"`

---

## Phase 2: Deep Analysis & Outreach (On-Demand)

### User Selection

User reviews Notion database, marks design quality as "good" or "bad" based on screenshots and their judgment. Selects favorite prospects by marking `Status: "Selected"`.

### Code Analysis

For each selected business:

1. **Fetch source code:**
   - Download HTML/CSS/JS from website
   - If access blocked, mark as "unavailable"

2. **Claude code analysis:**
   - Review HTML structure (semantic? outdated?)
   - Review CSS (bloated? modern practices? accessibility?)
   - Review JS (vanilla? old framework? unnecessary complexity?)
   - Overall assessment: code quality score (1-10)
   - Specific findings: "lots of inline styles", "using jQuery from 2010", "no ARIA labels", etc.

3. **Synthesis:**
   - Combine: Playwright metrics + code quality + user's design judgment
   - Generate prospect quality score: High/Medium/Low
   - Update Notion with code quality findings

### Email Drafting

Claude generates customized email draft:
- Reference specific issues found (e.g., "Your site isn't mobile responsive, which means you're losing mobile customers")
- Suggest improvements based on their niche
- Call-to-action: offer free consultation or quote
- Tone: helpful, not pushy

**User reviews draft → approves/edits → sends**

---

## Technical Stack

| Component | Technology | Cost |
|-----------|-----------|------|
| Business discovery | SerpAPI or web scraping | Free/cheap |
| Website analysis | Playwright | Free (npm) |
| Code fetching | HTTP requests | Free |
| Code analysis | Claude API | ~$0.10-0.20 per site |
| Database | Notion API | Free |
| Orchestration | Python script + Claude API agent | Free base, Claude costs on demand |

---

## Data Flow

```
User command ("find me leads")
  ↓
Scraper finds businesses (SerpAPI/web scraping)
  ↓
For each business:
  ├─ Playwright: check if has website, test responsiveness/speed
  └─ Screenshot: capture mobile + desktop views
  ↓
Write to Notion (business info + Playwright metrics + screenshots)
  ↓
User reviews Notion, marks design quality, selects favorites
  ↓
For each selected favorite:
  ├─ Fetch website source code
  ├─ Claude: analyze code quality
  ├─ Claude: synthesize all findings
  └─ Notion: update prospect quality score
  ↓
Claude: generate email draft
  ↓
User: review email → send
```

---

## Notion Database Setup

Single database: "Leads" with all columns listed above. Can add views later:
- **All Leads** table view (default, all businesses)
- **Your Top Picks** filtered view (Status = "Selected")
- **High-Quality Prospects** filtered view (Prospect Quality = "High")
- **Pitched** filtered view (Status = "Pitched")

---

## Success Criteria

✅ Finds 10-20 relevant Melbourne businesses per search  
✅ Correctly identifies websites that are non-responsive or broken  
✅ Captures accurate contact info  
✅ Code analysis identifies real quality issues  
✅ Email drafts are personalized and professional  
✅ Cost per prospect discovery: < $0.25 (Playwright free, Claude only on selected leads)

---

## Future Enhancements (v2)

- Instagram business account discovery
- Automated email sending (with your approval)
- CRM integration
- Lead scoring based on business metrics (Yelp reviews, Google rating, etc.)
- Recurring automated searches by niche

---

## Files to Create

- `agents/scraper/scraper.py` — discovery + Playwright + Notion integration
- `agents/scraper/config.json` — SerpAPI key, Notion database ID, search parameters
- `agents/analyzer/code_analyzer.py` — Claude API integration for code analysis
- `agents/outreach/email_drafter.py` — Claude API integration for email generation
- Update `CLAUDE.md` in each agent folder with detailed role instructions
