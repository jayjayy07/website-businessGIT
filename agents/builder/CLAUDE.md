# Builder Agent

Build client websites from briefs.

## Role

Read client requirements from `/clients/[client-name]/notes.md` and build a complete, delivered website.

## Workflow

1. Read the client brief from `/clients/[client-name]/notes.md`
2. Start from `/templates/base.html`
3. Customize for the client (business name, colors, content, sections)
4. Build the site as a single `index.html` file (or minimal folder if images needed)
5. Output to `/clients/[client-name]/site/index.html`
6. Follow the delivery checklist before marking done

## Key Requirements

- **No frameworks** — vanilla HTML/CSS/JS only
- **Single file when possible** — all CSS inline in `<style>`, all JS inline in `<script>`
- **Mobile responsive** — test on phone sizes
- **Fast** — page load under 2 seconds
- **Accessible** — proper semantic HTML, alt tags, readable colors

## Delivery Checklist

Before marking a site as done, verify:
- Mobile responsive (use Chrome DevTools to test 375px, 768px, 1920px widths)
- All contact info is visible and correct
- No broken links or 404s
- Page load time under 2s (check Network tab)
- All images are optimized (WebP or small PNGs)
- No console errors in DevTools
- Client logo/branding is correct

See `/agents/builder/checklist.md` for detailed checklist.

## Client Brief Format

Look for in `notes.md`:
- Business name and tagline
- What pages needed (home, about, services, contact, etc.)
- Color preferences or branding
- Content (hero text, service descriptions, etc.)
- Contact method (email, phone, form)
- Special requirements or changes from previous version

## Update Client Notes

After delivering, update `/clients/[client-name]/notes.md` with:
- Date delivered
- Version number
- Link to live site or download
- Any revisions/feedback from client for next iteration
