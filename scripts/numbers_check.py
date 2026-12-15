#!/usr/bin/env python3
"""Site numbers gate (15 Dec 2026, Raja "A", L-202 item A).

1 source for every audience and catalog number on theusefulmedia.com and The Useful Apps:
work-with-me/facts.json (refreshed daily at 07:11 IST by refresh-facts.yml from Beehiiv, Medium and the apps sitemap).

This check fails when any page shows a number that is not the one in facts.json:
  - newsletter readers: "<n> Useful Tech readers", "<n>+ newsletter readers", "<n>+ Apple fans", ... (1,000 to 2,999)
    must be the exact live Useful Tech count (newsletterSubs). The 2-newsletter total is never shown (Raja A).
  - apps listed: "<n> hand-picked apps", "<n> curated apps", "<n> apps listed", "next to <n> others"
  - guides: "<n> guides" on the main site, "all <n> guides" anywhere (the Everything Bundle list)
  - newsletter open rate: "<n>% opens", "<n>% open rate"

Usage:
  python3 scripts/numbers_check.py --dir .                 # repo files (theusefulmedia)
  python3 scripts/numbers_check.py --dir dist --facts data/site-facts.json   # built Useful Apps pages
  python3 scripts/numbers_check.py --live                  # every live sitemap page
Exit 1 on any mismatch. The Useful Apps keeps an identical copy in scripts/numbers_check.py.
"""
import argparse, json, re, sys, urllib.request, concurrent.futures as cf
from pathlib import Path

SKIP_PARTS = {".git", ".github", "node_modules", "scripts", "fonts", "bids", "rosewood"}
SKIP_PREFIX = ("/library/", "/tech/library/", "/es/", "/de/", "/ja/", "/pt/")


def text_of(html):
    html = re.sub(r"<script(?![^>]*ld\+json).*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
    html = re.sub(r'<meta[^>]+content="([^"]*)"[^>]*>', r" \1 ", html)
    t = re.sub(r"<[^>]+>", " ", html)
    t = t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&#43;", "+")
    return re.sub(r"\s+", " ", t)


def n(s):
    return int(re.sub(r"[^\d]", "", s or "0") or 0)


def rules(F):
    tech = F["newsletterSubs"]
    apps = n(F.get("appsListed"))
    guides = str(F.get("guides", ""))
    open_rate = F.get("openRate", "")
    R = []
    nl = re.compile(r"\b([12],\d{3})(\+?)\s+(?:combined\s+)?(?:(?:The\s+)?Useful Tech\s+|Apple\s+|[Nn]ewsletter\s+)*(readers|subscribers|users|fans)\b")
    R.append(("newsletter readers", nl, lambda m: m.group(1) == tech and not m.group(2), f"{tech} Useful Tech readers"))
    ap = re.compile(r"\b(\d{3})(\+?)\s+(?:hand-picked|curated)\s+(?:Apple\s+|Mac and iPhone\s+)?apps\b|\b(\d{3})\s+apps listed\b|\bnext to (\d{3}) (?:others|Apple apps)\b")

    def ap_ok(m):
        v = int(m.group(1) or m.group(3) or m.group(4))
        if v < apps * 0.6:  # a smaller count is another list (e.g. the 120-app App Library guide), not the catalog
            return True
        if m.group(2):  # rounded "660+" is fine if it is the live count rounded down to 10
            return v == apps // 10 * 10
        return v == apps
    R.append(("apps listed", ap, ap_ok, f"{apps:,}"))
    if guides:
        R.append(("Everything Bundle guides", re.compile(r"\b[Aa]ll (\d{2}) guides(?= in the Everything Bundle| in 1 instant)"), lambda m: m.group(1) == guides, f"all {guides} guides"))
    if open_rate:
        R.append(("newsletter open rate", re.compile(r"\b(\d{2})% (?:opens|open rate|average open rate)\b"), lambda m: m.group(1) + "%" == open_rate, open_rate))
    return R


def main_site_guides(F):
    g = str(F.get("guides", ""))
    return re.compile(r"\b(\d{2}) guides(?! in the Everything)(?:,| and| built|\b)"), g


OTHER_OUTLETS = ("/dock-or-delete/apple-ad-prices/",)  # open rates and list sizes of other newsletters, not ours


def check_text(rel, t, R, F, host_main):
    bad = []
    for name, rx, ok, want in R:
        if name in ("newsletter open rate", "newsletter readers") and rel.startswith(OTHER_OUTLETS):
            continue
        for m in rx.finditer(t):
            if not ok(m):
                bad.append({"page": rel, "rule": name, "found": m.group(0), "want": want})
    if host_main and not rel.startswith("/apps/"):
        rx, g = main_site_guides(F)
        if g:
            for m in rx.finditer(t):
                if "Best-of guides" in t[max(0, m.start() - 60):m.start()]:  # The Useful Apps best-of guides, a different count
                    continue
                if m.group(1) != g:
                    bad.append({"page": rel, "rule": "guides", "found": m.group(0), "want": f"{g} guides"})
    return bad


def from_dir(d, R, F, base):
    out = []
    root = Path(d)
    for p in root.rglob("*"):
        if p.suffix not in (".html", ".txt") or set(p.relative_to(root).parts) & SKIP_PARTS:
            continue
        rel = base + "/" + str(p.relative_to(root)).replace("index.html", "")
        rel = re.sub(r"/+", "/", rel)
        if rel.startswith(SKIP_PREFIX) or "/preview/" in rel:
            continue
        out += check_text(rel, text_of(p.read_text(errors="ignore")), R, F, host_main=(base == ""))
    return out


def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (numbers_check)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def from_live(R, F):
    urls = []
    for sm in ("https://theusefulmedia.com/sitemap.xml", "https://theusefulmedia.com/apps/sitemap.xml"):
        urls += re.findall(r"<loc>([^<]+)</loc>", get(sm))
    urls += ["https://theusefulmedia.com/llms.txt"]
    out = []

    def one(u):
        rel = u.replace("https://theusefulmedia.com", "")
        if rel.startswith(SKIP_PREFIX):
            return []
        try:
            return check_text(rel, text_of(get(u)), R, F, host_main=True)
        except Exception as e:
            return [{"page": rel, "rule": "fetch", "found": str(e)[:80], "want": "HTTP 200"}]
    with cf.ThreadPoolExecutor(12) as ex:
        for r in ex.map(one, urls):
            out += r
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir")
    ap.add_argument("--base", default="", help="URL prefix of the files in --dir, e.g. /apps for Useful Apps dist/apps")
    ap.add_argument("--facts", default=str(Path(__file__).resolve().parent.parent / "work-with-me" / "facts.json"))
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--skip", default="", help="comma list of rules to skip, e.g. 'apps listed' for the Useful Apps build, whose own catalog count is newer than facts.json")
    a = ap.parse_args()
    F = json.loads(Path(a.facts).read_text())
    R = [r for r in rules(F) if r[0] not in {x.strip() for x in a.skip.split(",") if x.strip()}]
    bad = from_live(R, F) if a.live else from_dir(a.dir or ".", R, F, a.base)
    seen, uniq = set(), []
    for b in bad:
        k = (b["page"], b["found"])
        if k not in seen:
            seen.add(k)
            uniq.append(b)
    for b in uniq[:200]:
        print(f'FAIL {b["page"]}: "{b["found"]}" ({b["rule"]}, should be {b["want"]})')
    print(f"numbers_check: {len(uniq)} mismatches, facts updated {F.get('updated')}")
    sys.exit(1 if uniq else 0)


if __name__ == "__main__":
    main()
