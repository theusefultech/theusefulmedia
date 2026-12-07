#!/usr/bin/env python3
"""Keeps the public numbers on theusefulmedia.com current.

1. Reads The Useful Tech's public Medium stats from mymedium.info/@theusefultech
   (followers, total articles, total views, read ratio) and writes them to
   work-with-me/facts.json. If the page can't be read, the old numbers stay.
2. Rewrites every place those numbers are typed into the site (homepage, about,
   sponsor, studio, llms.txt and any data-fact span), so nothing is left stale.
   facts.json is the single source: change a number there and every page follows.
3. Drops booked sponsor dates that are already in the past from work-with-me/slots.json.

Run by .github/workflows/refresh-facts.yml once a day. Safe to run any time.

Numbers the daily job can't read (Beehiiv and HQ need sign-in) come in as arguments,
from Repo pickup when the Daily site stats email task hands them over:
  python3 scripts/refresh_facts.py --newsletter 1,340 --book 2026-11-17,2026-11-23
--newsletter replaces the subscriber count everywhere; --book adds booked sponsor dates.
"""
import argparse
import datetime as dt
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACTS = ROOT / "work-with-me" / "facts.json"
SLOTS = ROOT / "work-with-me" / "slots.json"
STATS_URL = "https://mymedium.info/@theusefultech/"
PAGES = ["index.html", "about/index.html", "work-with-me/index.html", "studio/index.html",
         "products/index.html", "network/index.html", "tech/index.html", "llms.txt"]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (theusefulmedia.com facts refresh)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")


def num(s):
    return int(re.sub(r"[^\d]", "", s))


OWN_STATS = ROOT / "stats" / "data.json"


def read_own_stats():
    """stats/data.json is refreshed weekly from Medium's own stats, so it wins whenever it is 10 days old or less."""
    d = json.loads(OWN_STATS.read_text())
    upd = dt.datetime.fromisoformat(d["updated"].replace("Z", "+00:00"))
    if (dt.datetime.now(dt.timezone.utc) - upd).days > 10:
        raise ValueError(f"stats/data.json is from {d['updated']}")
    a = d["account"]
    out = {"followers": a["followers"], "posts": a["posts"], "views": a["views"],
           "readRatio": round(a["reads"] / a["views"] * 100, 1)}
    if out["followers"] < 50000 or out["posts"] < 400 or out["views"] < 3_000_000:
        raise ValueError(f"stats look wrong: {out}")
    return out


def read_medium():
    try:
        return read_own_stats()
    except Exception as e:
        print("own stats not used, falling back to mymedium.info:", e, file=sys.stderr)
    h = fetch(STATS_URL)
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", h)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))
    out = {}
    m = re.search(r"Followers:\s*([\d,]+)", t)
    if m: out["followers"] = num(m.group(1))
    m = re.search(r"Total Articles\s*([\d,]+)", t)
    if m: out["posts"] = num(m.group(1))
    m = re.search(r"Total Views\s*([\d,]+)", t)
    if m: out["views"] = num(m.group(1))
    m = re.search(r"Read Ratio\s*([\d.]+)%", t)
    if m: out["readRatio"] = float(m.group(1))
    # sanity: never write a number that looks broken
    if out.get("followers", 0) < 50000 or out.get("posts", 0) < 400 or out.get("views", 0) < 3_000_000:
        raise ValueError(f"stats look wrong: {out}")
    return out


REACH_URL = "https://theusefulmedia.com/apps/api/reach"
SUBS_URL = "https://useful-signup.raja-822.workers.dev/?count=tech"
REACH_BOOKED = []  # filled by read_reach
CLICKS_MIN = 100  # the clicks tile stays hidden until it shows a number worth showing


def read_reach(facts):
    """M06: site visitors and clicks sent to apps (useful-apps Worker), newsletter subscribers (useful-signup Worker)."""
    try:
        r = json.loads(fetch(REACH_URL))
        v, first = int(r.get("visitors") or 0), r.get("visitorsSince")
        if v >= 100:
            facts["siteVisitors"] = f"{v:,}"
            if not first:
                pass  # keep the old label rather than guess the period
            elif (dt.date.today() - dt.date.fromisoformat(first)).days >= 29:
                facts["siteVisitorsLabel"] = "site visitors in the last 30 days"
            else:
                d = dt.date.fromisoformat(first)
                facts["siteVisitorsLabel"] = f"site visitors since {d.day} {d.strftime('%b')}"
        c = int(r.get("appClicks") or 0)
        if c >= CLICKS_MIN:
            facts["appClicks"] = f"{c:,}"
            cf = r.get("clicksSince")
            if cf and (dt.date.today() - dt.date.fromisoformat(cf)).days >= 29:
                facts["appClicksLabel"] = "clicks sent to apps in the last 30 days"
            elif cf:
                d = dt.date.fromisoformat(cf)
                facts["appClicksLabel"] = f"clicks sent to apps since {d.day} {d.strftime('%b')}"
        else:
            facts.pop("appClicks", None); facts.pop("appClicksLabel", None)
        b = r.get("booked")
        if isinstance(b, list):  # 23 Nov 2026 (Raja, "ok stats A"): booked sponsor dates from HQ, via the Worker
            REACH_BOOKED.extend(d for d in b if isinstance(d, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d))
        print("reach:", r)
    except Exception as e:
        print("reach not read, keeping old numbers:", e, file=sys.stderr)
    try:
        n = json.loads(fetch(SUBS_URL)).get("subscribers")
        if isinstance(n, int) and 500 <= n <= 100000:
            facts["newsletterSubs"] = f"{n:,}"
            print("newsletter:", n)
    except Exception as e:
        print("newsletter count not read, keeping old number:", e, file=sys.stderr)


APPS_URL = "https://theusefulmedia.com/apps/data/search.json"


def read_apps(facts):
    """27 Nov 2026 (Raja "A"): 1 app number site-wide, the apps listed in The Useful Apps directory right now."""
    try:
        n = len(json.loads(fetch(APPS_URL)).get("apps", []))
        if 100 <= n <= 5000:
            facts["appsListed"] = f"{n:,}"
    except Exception as e:
        print("app count not read, keeping the old one:", e, file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--newsletter", help="Beehiiv The Useful Tech active subscribers, e.g. 1,340")
    ap.add_argument("--book", help="comma-separated YYYY-MM-DD dates with a committed sponsored post")
    args = ap.parse_args()
    facts = json.loads(FACTS.read_text())
    old = dict(facts)
    read_reach(facts)
    read_apps(facts)
    if args.newsletter:
        n = num(args.newsletter)
        if 500 <= n <= 100000:
            facts["newsletterSubs"] = f"{n:,}"
    try:
        m = read_medium()
        facts["followers"] = f"{m['followers']:,}"
        facts["posts"] = str(m["posts"])
        facts["views"] = f"{m['views'] / 1e6:.2f}M"
        if "readRatio" in m:
            facts["readRatio"] = f"{m['readRatio']:.1f}%"
        print("medium:", m)
    except Exception as e:  # keep old numbers, still fix the pages and slots
        print("medium stats not read, keeping old numbers:", e, file=sys.stderr)

    followers = num(facts["followers"])
    posts = int(facts["posts"])
    k = followers // 1000                      # 78
    rounded = f"{k},000"                       # 78,000
    posts_plus = f"{posts // 10 * 10}+"        # 470+

    changed = False
    pretty_day = dt.date.today().strftime("%-d %b %Y")  # 11 Nov 2026, the date shown on the sponsor page
    for rel in PAGES:
        p = ROOT / rel
        if not p.exists():
            continue
        s0 = s = p.read_text()
        # exact values typed into the page (old value -> new value)
        for key in ("followers", "views", "newsletterSubs", "readRatio", "openRate", "clickRate"):
            a, b = old.get(key), facts.get(key)
            if a and b and a != b and re.search(r"\d", a) and len(a) >= 3:
                s = s.replace(a, b)
        # every <x data-fact="key">value</x>
        s = re.sub(r'(data-fact="(\w+)">)([^<]*)(<)',
                   lambda mm: mm.group(1) + (mm.group(3) if mm.group(2) == "updated" else facts.get(mm.group(2), mm.group(3))) + mm.group(4), s)
        # count-up numbers tied to a fact: data-count="510" data-fact-n="appsListed">510<
        s = re.sub(r'data-count="\d+" data-fact-n="(\w+)">[^<]*<',
                   lambda mm: (f'data-count="{num(facts[mm.group(1)])}" data-fact-n="{mm.group(1)}">{facts[mm.group(1)]}<' if facts.get(mm.group(1)) else mm.group(0)), s)
        # 4 Dec 2026: the views count-up ("3.39" animating to a "3.42M" label) ends on the real number
        vm = re.match(r"([\d.]+)M$", facts.get("views", ""))
        if vm:
            s = re.sub(r'data-count="[\d.]+" data-dec="2" data-suffix="M">[^<]*<',
                       f'data-count="{vm.group(1)}" data-dec="2" data-suffix="M">{facts["views"]}<', s)
        # tiles that wait for a number (data-need="key") are hidden until facts.json has it
        s = re.sub(r'(<[a-z]+ [^>]*data-need="(\w+)")( hidden)?', lambda mm: mm.group(1) + ("" if facts.get(mm.group(2)) else " hidden"), s)
        if s != s0:  # numbers moved, so the "as of" date moves too
            s = re.sub(r'(data-fact="updated">)[^<]*(<)', rf"\g<1>{pretty_day}\2", s)
        # rounded follower counts: 78,000 / 78,000+ / 78K+ / data-count="78" data-suffix="K+"
        s = re.sub(r"\b\d{2},000(?=\+?\s+(?:Apple users|readers|followers|Mac users|people|Apple Watch|MacBook|iPhone))", rounded, s)
        s = re.sub(r"\b\d{2},000\+ followers", rounded + "+ followers", s)
        s = re.sub(r"\b\d{2}K\+", f"{k}K+", s)
        s = re.sub(r'data-count="\d{2}" data-suffix="K\+"', f'data-count="{k}" data-suffix="K+"', s)
        # rounded post counts: 460+ posts / data-count="460" data-suffix="+">460+
        s = re.sub(r'data-count="\d{3}" data-suffix="\+">\d{3}\+',
                   f'data-count="{posts // 10 * 10}" data-suffix="+">{posts_plus}', s)
        s = re.sub(r"\b\d{3}\+ (posts|articles|stories)", rf"{posts_plus} \1", s)
        s = re.sub(r'(aria-label=")\d{2}K\+:', rf"\g<1>{k}K+:", s)
        if s != s0:
            p.write_text(s)
            changed = True
            print("updated", rel)

    # Keep live stats/index.html numbers in sync with stats/data.json and facts.json (7 Dec 2026)
    sp = ROOT / "stats" / "index.html"
    if sp.exists() and OWN_STATS.exists():
        d = json.loads(OWN_STATS.read_text())
        a = d.get("account") or {}
        s0 = s = sp.read_text()
        if a.get("followers"):
            nf = f"{int(a['followers']):,}"
            s = re.sub(r'data-to="\d+"([^>]*>)[\d,]+(</b>)', rf'data-to="{int(a["followers"])}"\g<1>{nf}\2', s, count=1)
            for key in ("followers",):
                if old.get(key) and old[key] != nf:
                    s = s.replace(old[key], nf)
        if a.get("emailSubscribers"):
            ns = f"{int(a['emailSubscribers']):,}"
            s = re.sub(r'\b7,9\d\d\b', ns, s)
        if facts.get("appsListed"):
            s = re.sub(r'next to [\d,]+ others', f'next to {facts["appsListed"]} others', s)
        if facts.get("sponsors"):
            s = re.sub(r'\b\d+ apps have booked a spot\.', f'{facts["sponsors"]} apps have booked a spot.', s)
        if d.get("updated"):
            u = dt.date.fromisoformat(d["updated"][:10])
            utxt = f"{u.day} {u.strftime('%B %Y')}"
            s = re.sub(r'"dateModified": "[^"]+"', f'"dateModified": "{d["updated"]}"', s)
            s = re.sub(r'(Last reading:|last on|on) \d{1,2} [A-Z][a-z]+ 202\d\.', rf'\1 {utxt}.', s)
        if s != s0:
            sp.write_text(s)
            changed = True
            print("updated stats/index.html")

    # booked dates: keep today and later only
    slots = json.loads(SLOTS.read_text())
    today = dt.date.today().isoformat()
    extra = [d.strip() for d in (args.book or "").split(",") if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d.strip())]
    keep = sorted(set(d for d in slots.get("booked", []) + extra + REACH_BOOKED if d >= today))
    if keep != slots.get("booked"):
        slots["booked"] = keep
        changed = True

    if facts != old or changed:
        facts["updated"] = today
        slots["updated"] = today
        FACTS.write_text(json.dumps(facts, indent=2, ensure_ascii=False) + "\n")
        SLOTS.write_text(json.dumps(slots, indent=2, ensure_ascii=False) + "\n")
    print("done")


if __name__ == "__main__":
    main()
