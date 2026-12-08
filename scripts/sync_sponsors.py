#!/usr/bin/env python3
"""Keeps the sponsor proof on /work-with-me/ and the media kit in step with work-with-me/sponsors.json (4 Dec 2026, Raja: "ensure this page will automatically be updated").

sponsors.json is the single list of every app that paid for a spot. This script:
1. Fetches a missing icon for any row with a The Useful Apps slug (theusefulmedia.com/apps/img/<slug>-icon.webp), 120 px JPEG.
2. Writes the sponsor count (apps paid since countFrom) to facts.json, so every data-fact="sponsors" number follows.
3. Rewrites the inline ICONS (with each paid date, for the sponsor calendar) and CATS blocks and the sponsor count text in work-with-me/index.html.
4. Exits 1 if a row has no icon file, so the workflow run shows red instead of shipping a blank tile.

Run by .github/workflows/sponsors.yml on every change to sponsors.json and daily at 11:37 IST, after scripts/pull_sponsors_sheet.py adds new sponsors from the Pitch Sender sheet. Safe to run any time.
Media kit: the workflow runs scripts/build_media_kit.py after this.
"""
import io, json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SP = ROOT / "work-with-me" / "sponsors.json"
FACTS = ROOT / "work-with-me" / "facts.json"
PAGE = ROOT / "work-with-me" / "index.html"
ICONS = ROOT / "work-with-me" / "icons"


def fetch_icon(slug, dest):
    from PIL import Image
    url = f"https://theusefulmedia.com/apps/img/{slug}-icon.webp"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (theusefulmedia.com sponsor sync)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        im = Image.open(io.BytesIO(r.read())).convert("RGB").resize((120, 120), Image.LANCZOS)
    im.save(dest, quality=85)


def main():
    doc = json.loads(SP.read_text())
    rows, since = doc["sponsors"], doc.get("countFrom", "2026-09-01")
    missing = []
    for r in rows:
        f = ROOT / r["i"].lstrip("/")
        if not f.exists() and r.get("slug"):
            try:
                fetch_icon(r["slug"], f); print("icon fetched", r["n"])
            except Exception as e:
                print("icon fetch failed", r["n"], e)
        if not f.exists():
            missing.append(r["n"])
    count = sum(1 for r in rows if re.match(r"\d{4}-\d{2}", r.get("paid", "")) and r["paid"] >= since[:len(r["paid"])])
    total = len(rows)
    facts = json.loads(FACTS.read_text())
    if facts.get("sponsors") != str(count) or facts.get("sponsorsTotal") != str(total):
        facts["sponsors"] = str(count)
        facts["sponsorsTotal"] = str(total)
        FACTS.write_text(json.dumps(facts, indent=2, ensure_ascii=False) + "\n")
    h = PAGE.read_text()
    icons = {"sponsors": [{"n": r["n"], "d": r["d"], "i": r["i"], "paid": r.get("paid", "")} for r in rows], "aff": doc.get("aff", [])}
    h = re.sub(r"var ICONS = \{.*?\};\n", lambda m: "var ICONS = " + json.dumps(icons, ensure_ascii=False) + ";\n", h, count=1, flags=re.S)
    cats = {c: [r["n"] for r in rows if c in r.get("cats", [])] for c in doc["cats"]}
    body = ",\n".join(f"    {json.dumps(c)}: {json.dumps(v, ensure_ascii=False)}" for c, v in cats.items() if v)
    h = re.sub(r"  var CATS = \{.*?\n  \};", lambda m: "  var CATS = {\n" + body + "\n  };", h, count=1, flags=re.S)
    h = re.sub(r'(<b data-fact="sponsors">)\d+(</b>)', rf"\g<1>{count}\2", h)
    h = re.sub(r"\b\d+ apps (that )?paid for a spot since September", lambda m: f"{count} apps {m.group(1) or ''}paid for a spot since September", h)
    PAGE.write_text(h)
    print(f"{len(rows)} sponsors in the Dock, {count} paid since {since}")
    if missing:
        print("NO ICON:", ", ".join(missing)); sys.exit(1)


if __name__ == "__main__":
    main()
