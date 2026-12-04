#!/usr/bin/env python3
"""Adds new paying sponsors from the Pitch Sender sheet to work-with-me/sponsors.json (4 Dec 2026, Raja "A").

Source: the "SponsorsPublic" tab of the Pitch queue sheet, published to the web as CSV (columns app, slug,
line, paid, via; no amounts, invoices or emails). The Pitch Sender's SponsorsSync.gs fills the private
"Sponsors" tab every morning from PayPal "paid for your invoice" emails; UPI and bank payments are added
there by hand. SponsorsPublic mirrors it with a QUERY formula.

For each sheet row whose app is not in sponsors.json yet (matched on name or slug), this appends
{n, d, i, cats, paid, slug, via}. d comes from the sheet line, else the app's tagline on The Useful Apps.
cats are guessed from the app's The Useful Apps category. Then scripts/sync_sponsors.py fetches the icon,
updates the count, the Dock, the categories and the media kit.

Fail-safe: if the CSV can't be read, it prints why and exits 0, so the page keeps its last good list.
Rows with app "?" (unmatched invoices) are skipped; they reach Raja as a check-in card instead.
"""
import csv, io, json, re, sys, urllib.request
from pathlib import Path

CSV_URL = "https://docs.google.com/spreadsheets/d/1HX5Ms5TtrCLY0gLcoibx0NbQXbKrxEG4oBTU1RQ-uJ4/pub?gid=957879203&single=true&output=csv"
APPS_URL = "https://theusefulmedia.com/apps/data/search.json"
ROOT = Path(__file__).resolve().parent.parent
SP = ROOT / "work-with-me" / "sponsors.json"
UA = {"User-Agent": "Mozilla/5.0 (theusefulmedia.com sponsor sync)"}
CAT_MAP = {
    "mac-utilities": ["Mac utilities"], "files-storage": ["Mac utilities"], "privacy-web": ["Mac utilities"],
    "photo-video-design": ["Photo and video"], "screenshots-recording": ["Photo and video"],
    "notes-writing": ["Notes and writing"], "ai-dictation": ["AI tools"], "games": ["Games"],
    "tasks-focus": ["Focus, email and life"], "everyday-life": ["Focus, email and life"],
    "watch-listen-read": ["Focus, email and life"],
}


def key(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def short(line):
    """The Dock shows 2 to 6 words under each icon: first clause, at most 6 words, no trailing filler."""
    words = re.split(r"[,;:.]| - ", line)[0].split()[:6]
    while words and words[-1].lower() in {"a", "an", "the", "and", "of", "to", "with", "for", "in", "at", "your", "on", "into"}:
        words.pop()
    return " ".join(words)


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8")


def main():
    try:
        text = get(CSV_URL)
        if text.lstrip().startswith("<"):
            raise ValueError("got a web page, not CSV (tab not published?)")
        sheet = list(csv.DictReader(io.StringIO(text)))
    except Exception as e:
        print("Sheet not readable, keeping the current list:", e); return
    try:
        apps = {a["s"]: a for a in json.loads(get(APPS_URL))["apps"]}
    except Exception as e:
        print("The Useful Apps list not readable, using sheet lines only:", e); apps = {}
    doc = json.loads(SP.read_text())
    have = set()
    for r in doc["sponsors"]:
        have.add(key(r["n"]))
        if r.get("slug"): have.add(key(r["slug"]))
    added = []
    for row in sheet:
        n, slug = (row.get("app") or "").strip(), (row.get("slug") or "").strip()
        paid = (row.get("paid") or "").strip()[:10]
        if not n or n == "?" or key(n) in have or (slug and key(slug) in have):
            continue
        a = apps.get(slug, {})
        line = (row.get("line") or "").strip() or a.get("t", "")
        cats = list(CAT_MAP.get(a.get("c"), []))
        blob = f"{a.get('t', '')} {a.get('k', '')} {line}".lower()
        if re.search(r"\bai\b", blob) and "AI tools" not in cats: cats.insert(0, "AI tools")
        if re.search(r"dictat|transcri|voice|audio|podcast", blob) and "Dictation and audio" not in cats: cats.append("Dictation and audio")
        r = {"n": n, "d": short(line) or n, "i": f"/work-with-me/icons/{slug or key(n)}.jpg", "cats": cats or ["Mac utilities"], "paid": paid}
        if slug: r["slug"] = slug
        if row.get("via"): r["via"] = row["via"].strip()
        doc["sponsors"].insert(0, r); have.add(key(n)); added.append(n)
    if added:
        SP.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(sheet)} rows in the sheet, added {len(added)}: {', '.join(added) or 'none'}")


if __name__ == "__main__":
    main()
