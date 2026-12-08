#!/usr/bin/env python3
"""Freshness and number-consistency audit for theusefulmedia.com.

Reads work-with-me/facts.json and scans every public page for:
  1. Dates that have passed but are still written as future ("out 17 Nov", "coming", "soon", "beta").
  2. Retired things still linked or named outside their own folder (facts.retired).
  3. Apps marked live in facts.apps but still called "coming", "soon" or "beta" anywhere.
  4. Numbers that disagree with facts.json (followers, guides, appGuides, appsListed, newsletterSubs, gumroadOrders, sponsorsTotal).
  5. Stale facts.json (older than 2 days).

Usage:
  python3 scripts/freshness_audit.py           # report only (always exits 0)
  python3 scripts/freshness_audit.py --strict  # exits 1 if number mismatches or stale facts.json exist
"""
import argparse, datetime as dt, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
F = json.loads((ROOT / "work-with-me" / "facts.json").read_text())
TODAY = dt.date.today()
SKIP = {".git", ".github", "scripts", "assets", "node_modules", "fonts", "icons"}
ARCHIVE = ("/tech/library/",)
MON = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
FUTURE = re.compile(r"\b(out|arrives?|launch(?:es|ing)?|coming|available|releas(?:es|ing))\b[^.<]{0,30}?\b(?:on\s+)?(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*(?:\s+(\d{4}))?", re.I)
SOON = re.compile(r"\b(coming soon|coming to the app store|join the (?:free )?beta|free iphone beta|testflight)\b", re.I)


def text_of(html):
    html = re.sub(r"<script(?![^>]*ld\+json).*?</script>|<style.*?</style>", " ", html, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def pages():
    for p in ROOT.rglob("*"):
        if p.suffix in (".html", ".txt") and not (set(p.relative_to(ROOT).parts) & SKIP):
            yield p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="exit 1 if numbers disagree with facts.json or facts.json is stale")
    args = ap.parse_args()

    out = {"date": TODAY.isoformat(), "factsAgeDays": 0, "pastDates": [], "retired": [], "liveCalledSoon": [], "numbers": []}
    upd_str = F.get("updated")
    if upd_str:
        out["factsAgeDays"] = (TODAY - dt.date.fromisoformat(upd_str[:10])).days

    live = [a for a in F.get("apps", []) if a.get("status") == "live"]
    followers_k = int(F["followers"].replace(",", "")) // 1000
    expected_guides = str(F.get("guides", ""))
    expected_app_guides = str(F.get("appGuides", ""))
    expected_apps = str(F.get("appsListed", ""))
    expected_nl_plus = str(F.get("newsletterSubsPlus", ""))
    expected_sp_total = str(F.get("sponsorsTotal", ""))
    expected_orders = str(F.get("gumroadOrders", ""))

    for p in pages():
        rel = "/" + str(p.relative_to(ROOT)).replace("index.html", "")
        if rel.startswith(ARCHIVE):
            continue
        raw = p.read_text(errors="ignore")
        if re.search(r'location\.replace\(|http-equiv="refresh"', raw[:4000]) and "og:description" not in raw:
            continue
        t = text_of(raw)
        for m in FUTURE.finditer(t):
            y = int(m.group(4) or TODAY.year)
            try:
                d = dt.date(y, MON[m.group(3)[:3].lower()], int(m.group(2)))
            except ValueError:
                continue
            if d < TODAY and "Watch at" not in m.group(0):
                out["pastDates"].append({"page": rel, "text": m.group(0)[:80]})
        for name, needle in F.get("retired", {}).items():
            own = needle.startswith("/") and rel.startswith(needle)
            if not own and needle in raw:
                out["retired"].append({"page": rel, "thing": name})
        for a in live:
            for m in re.finditer(re.escape(a["name"]) + r"\s+(?:beta|coming soon|is coming)\b", t, re.I):
                out["liveCalledSoon"].append({"page": rel, "app": a["name"], "text": m.group(0)})
            for m in SOON.finditer(t):
                window = t[max(0, m.start() - 200): m.end() + 200]
                if a["name"] in window:
                    out["liveCalledSoon"].append({"page": rel, "app": a["name"], "text": m.group(0)})
        for m in re.finditer(r"\b(\d{2})K\+", t):
            if abs(int(m.group(1)) - followers_k) > 1:
                out["numbers"].append({"page": rel, "found": m.group(0), "facts": f"{followers_k}K+"})

        # Cross-page consistency checks against facts.json
        if rel in ("/", "/about/", "/products/", "/links/") and expected_guides:
            for m in re.finditer(r"(?:See all|Browse all|2 brands,)\s+(\d{2})\b", t):
                if m.group(1) != expected_guides:
                    out["numbers"].append({"page": rel, "found": m.group(0), "facts": expected_guides})
        if rel == "/llms.txt" and expected_app_guides:
            m = re.search(r"\[Best-of guides\]\([^)]+\):\s+(\d+)\s+guides", raw)
            if m and m.group(1) != expected_app_guides:
                out["numbers"].append({"page": rel, "found": f"{m.group(1)} guides", "facts": f"{expected_app_guides} guides"})
        if rel in ("/about/", "/tech/") and expected_nl_plus:
            for m in re.finditer(r"Join\s+([\d,]+\+)\s+Apple users", t):
                if m.group(1) != expected_nl_plus:
                    out["numbers"].append({"page": rel, "found": m.group(0), "facts": expected_nl_plus})
        if rel == "/stats/" and expected_apps:
            for m in re.finditer(r"next to ([\d,]+) others", t):
                if m.group(1) != expected_apps:
                    out["numbers"].append({"page": rel, "found": m.group(0), "facts": expected_apps})
        if rel == "/stats/" and expected_sp_total:
            for m in re.finditer(r"\b(\d+) apps have booked a spot\.", t):
                if m.group(1) != expected_sp_total:
                    out["numbers"].append({"page": rel, "found": m.group(0), "facts": expected_sp_total})
        if rel == "/team/" and expected_orders:
            m = re.search(r'data-fact-to="gumroadOrders">([^<]+)<', raw)
            if m and m.group(1).strip() != expected_orders:
                out["numbers"].append({"page": rel, "found": m.group(1).strip(), "facts": expected_orders})

    for k in out:
        if isinstance(out[k], list):
            seen, uniq = set(), []
            for x in out[k]:
                key = json.dumps(x, sort_keys=True)
                if key not in seen:
                    seen.add(key)
                    uniq.append(x)
            out[k] = uniq
    out["focus"] = F.get("focus")
    if out["focus"] and out["focus"].get("next") and out["focus"]["next"]["from"] <= TODAY.isoformat():
        out["focusNote"] = "focus.next has started: move it into focus and set a new next"
    (ROOT / "scripts" / "freshness_report.json").write_text(json.dumps(out, indent=2) + "\n")
    summary = {k: len(v) if isinstance(v, list) else v for k, v in out.items() if k != "focus"}
    print(json.dumps(summary))
    if args.strict and (out["numbers"] or out["factsAgeDays"] > 2):
        print("STRICT FAIL:", json.dumps(out["numbers"], indent=2), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
