# Definition of done (Raja, plan A, 25 Nov 2026)

A page change is done only when all of these pass. No exceptions for "small" fixes.

1. Rendered with real data at 375, 393 and 430 px wide, plus 1440, light and dark. Look at the screenshot, not the code.
2. Nothing overlaps, nothing is cut off, no sideways scroll, no label squeezed to 1 or 2 words per line, tap targets at least 40 px.
3. Every number matches the rest of the site (apps listed, followers, prices). 78K is always "Medium followers" linked to https://medium.com/@theusefultech.
4. Design rules: no orange accents, no coloured top or left stripes on cards, no ticket-shaped tags, dark mode pitch black. Type follows the 2 Dec 2026 anti-slop file (docs/anti-slop.md in theusefulmedia/useful-posts): SF Pro through the system font stack, 2 weights, no glass, no gradients except ones that draw a real object, no eyebrow labels, no pulse dots. Check with scripts/design_slop_check.py from useful-posts.
5. Copy passes scripts/slop_check.py from theusefulmedia/useful-posts (built pages also get the deslop pass). Quoted reviews keep their words.
6. No 404 links, no broken images, no JS errors, no ad-blocker trigger words in URLs or class names (never /advertise/, /ads/, .sponsor-banner).
7. A tour tip, toast or floating button never covers a paid spot (mark paid spots with data-paid).
8. Every bug Raja reports becomes an automatic check so it cannot come back.
9. CSS: a single grid column is `minmax(0, 1fr)`, never `1fr` (a long word or a wide child stretches `1fr` past the screen). Flex items in a sideways scroll row get `flex: none` so they never squash their own text.

Tools, all free:
- Before anything on theusefulmedia.com goes live: the site lock (CLAUDE.md, SITE LOCK). Held pages: https://theusefulmedia.com/publish-status.json
- Before every deploy of The Useful Apps: scripts/layout_check.py --dir dist --widths 375,393,430,1280 (theusefultech/useful-apps, runs in the Cloudflare build). Flags sideways scroll, spill out of cards, text hidden under other elements, squeezed labels and JS errors.
- Every morning: the same check on every live page (scripts/cf_checks.sh, 3 parts).
- Every night: tools/qa in theusefultech/theusefulmedia renders both sites at 375, 393, 430, 1440 and dark, and emails only problems that are new since the night before.
