# theusefulmedia.com rules for every chat and task

- Visual rule (Raja, 17 Nov 2026): every page gets a visual element (image, chart, illustration, drawn SVG, canvas or a CSS mockup marked `data-visual`). Never a wall of text. `scripts/visual_check.py` runs inside the site lock (below) and holds back any page without one.
- `plans/visual-backlog.txt` lists the old pages that still need a visual. When you fix one, delete its line in the same commit. Never add a new page to it.
- SITE LOCK (Raja "A", 30 Dec 2026, L-977): a push to `main` is not live yet. `.github/workflows/publish.yml` checks every changed page first (visual, prices, numbers, phone and laptop layout, menus, JS errors, links, design approval) and copies only what passes to the branch `live`, which GitHub Pages serves. A page that fails keeps its old version online and the rest goes live. So:
  1. Never push to `live`, and never change `publish.yml` or the Pages settings without Raja's OK.
  2. After a push wait 4 to 8 minutes, then read https://theusefulmedia.com/publish-status.json. Say "live" only when `main` there is your commit (or newer), your page is not in `held`, and you opened the live URL.
  3. If your page is in `held`, fix the reason listed and push again. Nobody else will. Raja gets an alert email after 3 hours.
  4. A new design (new page, or a page rebuilt from scratch) needs `plans/page-proofs/<slug>.json` first, format in `scripts/page_proof.py`. This repo is public: write only "A, date time" for Raja's OK, never his words.
  5. Publishing a held page anyway is only on Raja's words: `gh workflow run publish.yml -f force=/page/`.
- Pull before you push. Other chats push often.
- Anti-slop (Raja, 2 Dec 2026, mandatory): read `docs/anti-slop.md` in theusefulmedia/useful-posts before building or editing any page. Type is SF Pro everywhere through `-apple-system, BlinkMacSystemFont, system-ui, sans-serif` (Space Grotesk, JetBrains Mono, Geist, Manrope, DM Serif Display and Instrument Serif are retired). 2 weights, no gradients except ones that draw a real object (mark the file `slop-ok-gradients`), no eyebrow labels, no pulse dots, no glass, no italic accent words in headings. Colour tokens are `--text`, `--bg`, `--purple-strong` (not ink/paper). Check every changed page with `python3 scripts/design_slop_check.py <file>` from useful-posts before pushing.
