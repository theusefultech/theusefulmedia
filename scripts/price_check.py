#!/usr/bin/env python3
"""Price gate (Raja "ok", 10 Dec 2026). The Useful Apps paid spots are $29 Fast review, $50 Featured launch,
$79/mo Spotlight, $199 Headliner and $449 Full Launch & Review (brain/rules.md, Money and offers). The $249
Featured Launch is retired. This fails the build when a built page sells $249 as a launch or listing offer, so
the old price cannot come back from another chat or tool. App and gear prices of $249 (AirPods and the like)
are fine: only $249 next to offer words counts. Free, rules only, no Claude usage.
Usage: python3 scripts/price_check.py DIST_DIR"""
import os, re, sys

OFFER = r"(featured\s+launch|launch\s+packs?|indie\s+packs?|featured\s+spot|book\s+featured|send\s+and\s+pay|\d+\s+days\s+featured)"
BAD = re.compile(OFFER + r"[^<>\n]{0,40}\$\s?249\b|\$\s?249\b[^<>\n]{0,40}" + OFFER, re.I)
SKIP = ("shop-emails",)  # the $249 December email pack for Shopify shops is a different product

def main(root):
    hits = []
    for d, _, files in os.walk(root):
        if any(s in d for s in SKIP):
            continue
        for f in files:
            if not f.endswith((".html", ".js", ".txt", ".json", ".xml")):
                continue
            p = os.path.join(d, f)
            try:
                t = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for m in BAD.finditer(t):
                hits.append((os.path.relpath(p, root), t[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")))
    if hits:
        print(f"PRICE GATE FAILED: {len(hits)} place(s) still sell the retired $249 launch.")
        for p, ctx in hits[:40]:
            print(f"  {p}: ...{ctx}...")
        print("Fix: use $50 Featured launch, $199 Headliner or $449 Full Launch & Review (brain/rules.md, Money and offers).")
        sys.exit(1)
    print("Price gate: no retired $249 launch offers.")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dist")
