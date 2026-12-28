#!/usr/bin/env python3
"""Keeps every public number on theusefulmedia.com current from 1 central source (work-with-me/facts.json).

1. Pulls live stats with 3-attempt retries and sanity bounds:
   - Medium: stats/data.json when <=10 days old, else mymedium.info/@theusefultech (never rolls verified counts backwards).
   - Site visitors, app clicks & booked sponsor dates: https://theusefulmedia.com/apps/api/reach
   - Newsletter subscribers (Tech + Life + combined): https://useful-signup.raja-822.workers.dev/?count=tech|life
   - Useful Apps listed count: https://theusefulmedia.com/apps/data/search.json
   - Useful Apps buying guides count: https://theusefulmedia.com/apps/sitemap.xml (/apps/best/*/)
   - Local single-source counts: products/index.html (guides), work-with-me/sponsors.json (sponsors + sponsorsTotal).
2. Rewrites every page that displays dynamic numbers (data-fact, data-fact-n, data-fact-to, rounded counts, stats/index.html, llms.txt).
3. Drops past booked sponsor dates from work-with-me/slots.json.
4. Writes work-with-me/refresh-status.json so the Mac self-healing watchdog can detect and auto-repair any source failure.

Run daily by .github/workflows/refresh-facts.yml and backed up by the Mac freshness watchdog. Safe to run any time.
"""
import argparse
import datetime as dt
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACTS = ROOT / "work-with-me" / "facts.json"
SLOTS = ROOT / "work-with-me" / "slots.json"
SPONSORS = ROOT / "work-with-me" / "sponsors.json"
STATUS_FILE = ROOT / "work-with-me" / "refresh-status.json"
OWN_STATS = ROOT / "stats" / "data.json"

STATS_URL = "https://mymedium.info/@theusefultech/"
REACH_URL = "https://theusefulmedia.com/apps/api/reach"
SUBS_TECH_URL = "https://useful-signup.raja-822.workers.dev/?count=tech"
SUBS_LIFE_URL = "https://useful-signup.raja-822.workers.dev/?count=life"
APPS_URL = "https://theusefulmedia.com/apps/data/search.json"
APPS_SITEMAP_URL = "https://theusefulmedia.com/apps/sitemap.xml"

PAGES = [
    "index.html",
    "our-apps/index.html",
    "about/index.html",
    "work-with-me/index.html",
    "ai-visibility/index.html",
    "launch-video/index.html",
    "studio/index.html",
    "products/index.html",
    "tech/index.html",
    "links/index.html",
    "team/index.html",
    "cohort/index.html",
    "library/about/index.html",
    "wristkeeper/press/index.html",
    "skypane/index.html",
    "llms.txt",
    "dev-partner/index.html",
    "creator-pulse/index.html",
    "gift/index.html",
    "products/expense-guide/index.html",
    "404.html",
]

REACH_BOOKED = []
CLICKS_MIN = 100


def fetch(url, retries=3):
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (theusefulmedia.com facts refresh)"},
            )
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception as e:
            last_err = e
            if attempt + 1 < retries:
                time.sleep(2 * (attempt + 1))
    raise last_err


def num(s):
    return int(re.sub(r"[^\d]", "", str(s or "0")) or 0)


def read_own_stats():
    """stats/data.json is refreshed weekly from Medium's own stats, so it wins whenever it is 10 days old or less."""
    d = json.loads(OWN_STATS.read_text())
    upd = dt.datetime.fromisoformat(d["updated"].replace("Z", "+00:00"))
    if (dt.datetime.now(dt.timezone.utc) - upd).days > 10:
        raise ValueError(f"stats/data.json is from {d['updated']}")
    a = d["account"]
    out = {
        "followers": int(a["followers"]),
        "posts": int(a["posts"]),
        "views": int(a["views"]),
        "readRatio": round(a["reads"] / a["views"] * 100, 1),
        "source": "stats/data.json",
    }
    if out["followers"] < 50000 or out["posts"] < 400 or out["views"] < 3_000_000:
        raise ValueError(f"stats look wrong: {out}")
    return out


def read_medium(old_facts):
    try:
        return read_own_stats()
    except Exception as e:
        print("own stats not used, falling back to mymedium.info:", e, file=sys.stderr)
    h = fetch(STATS_URL)
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", h)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))
    out = {"source": "mymedium.info"}
    m = re.search(r"Followers:\s*([\d,]+)", t)
    if m:
        out["followers"] = num(m.group(1))
    m = re.search(r"Total Articles\s*([\d,]+)", t)
    if m:
        out["posts"] = num(m.group(1))
    m = re.search(r"Total Views\s*([\d,]+)", t)
    if m:
        out["views"] = num(m.group(1))
    m = re.search(r"Read Ratio\s*([\d.]+)%", t)
    if m:
        out["readRatio"] = float(m.group(1))
    if out.get("followers", 0) < 50000 or out.get("posts", 0) < 400 or out.get("views", 0) < 3_000_000:
        raise ValueError(f"stats look wrong: {out}")
    # Monotonicity guard: never let a stale third-party mirror roll verified counts backwards
    prev_f = num(old_facts.get("followers"))
    prev_p = num(old_facts.get("posts"))
    if prev_f and out["followers"] < prev_f:
        out["followers"] = prev_f
    if prev_p and out["posts"] < prev_p:
        out["posts"] = prev_p
    prev_vm = re.match(r"([\d.]+)M$", str(old_facts.get("views", "")))
    if prev_vm and (out["views"] / 1e6) < float(prev_vm.group(1)):
        out["views"] = int(round(float(prev_vm.group(1)) * 1e6))
    return out


def read_reach(facts, status):
    try:
        r = json.loads(fetch(REACH_URL))
        v, first = int(r.get("visitors") or 0), r.get("visitorsSince")
        if v >= 100:
            facts["siteVisitors"] = f"{v:,}"
            if first:
                if (dt.date.today() - dt.date.fromisoformat(first)).days >= 29:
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
            facts.pop("appClicks", None)
            facts.pop("appClicksLabel", None)
        b = r.get("booked")
        if isinstance(b, list):
            REACH_BOOKED.extend(d for d in b if isinstance(d, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d))
        status["reach"] = "ok"
        print("reach:", r)
    except Exception as e:
        status["reach"] = f"error: {e}"
        print("reach not read, keeping old numbers:", e, file=sys.stderr)

    tech_n = num(facts.get("newsletterSubs"))
    life_n = num(facts.get("lifeNewsletterSubs"))
    try:
        n = json.loads(fetch(SUBS_TECH_URL)).get("subscribers")
        if isinstance(n, int) and 500 <= n <= 100000:
            tech_n = n
            facts["newsletterSubs"] = f"{n:,}"
            status["newsletterTech"] = "ok"
            print("newsletter tech:", n)
    except Exception as e:
        status["newsletterTech"] = f"error: {e}"
        print("newsletter tech count not read, keeping old number:", e, file=sys.stderr)

    try:
        nl = json.loads(fetch(SUBS_LIFE_URL)).get("subscribers")
        if isinstance(nl, int) and 100 <= nl <= 100000:
            life_n = nl
            facts["lifeNewsletterSubs"] = f"{nl:,}"
            status["newsletterLife"] = "ok"
            print("newsletter life:", nl)
    except Exception as e:
        status["newsletterLife"] = f"error: {e}"
        print("newsletter life count not read, keeping old number:", e, file=sys.stderr)

    if tech_n >= 500:
        facts["newsletterSubsPlus"] = f"{(tech_n // 100) * 100:,}+"
    if tech_n >= 500 and life_n >= 100:
        total_nl = tech_n + life_n
        facts["newsletterReadersTotal"] = f"{(total_nl // 100) * 100:,}+"


def read_apps(facts, status):
    try:
        n = len(json.loads(fetch(APPS_URL)).get("apps", []))
        if 100 <= n <= 5000:
            facts["appsListed"] = f"{n:,}"
            status["appsListed"] = "ok"
            print("appsListed:", n)
            if isinstance(facts.get("focus"), dict) and "bio" in facts["focus"]:
                n_plus = f"{(n // 10) * 10}+"
                facts["focus"]["bio"] = re.sub(
                    r"\b\d{3}\+? hand-picked Mac and iPhone apps",
                    f"{n_plus} hand-picked Mac and iPhone apps",
                    facts["focus"]["bio"],
                )
    except Exception as e:
        status["appsListed"] = f"error: {e}"
        print("app count not read, keeping old one:", e, file=sys.stderr)

    try:
        sm = fetch(APPS_SITEMAP_URL)
        guides_n = len(re.findall(r"<loc>https://theusefulmedia\.com/apps/best/[^<]+/</loc>", sm))
        if 10 <= guides_n <= 500:
            facts["appGuides"] = str(guides_n)
            status["appGuides"] = "ok"
            print("appGuides:", guides_n)
    except Exception as e:
        status["appGuides"] = f"error: {e}"
        print("app guides count not read, keeping old one:", e, file=sys.stderr)


def read_local_counts(facts, status):
    # 15 Dec 2026 (Raja A, L-202 item A): "guides" is the number of single guides and templates, the same
    # list the $149 Everything Bundle sells (39 on Gumroad, checked 27 Dec 2026). Bundles, apps and tools
    # (Useful Studio, Creator Pulse, the Cowork audit) never count. Card count was 37 because it added bundles.
    # Change it here by hand when a guide joins or leaves the bundle: facts["guides"] / facts["guidesSource"].
    facts.setdefault("guidesSource", "Everything Bundle on Gumroad (theusefultech.gumroad.com/l/bdezhud)")
    # Sponsors counts from work-with-me/sponsors.json
    if SPONSORS.exists():
        doc = json.loads(SPONSORS.read_text())
        rows = doc.get("sponsors") or []
        since = doc.get("countFrom", "2026-09-01")
        since_n = sum(1 for r in rows if re.match(r"\d{4}-\d{2}", r.get("paid", "")) and r["paid"] >= since[:len(r["paid"])])
        if rows:
            facts["sponsors"] = str(since_n)
            facts["sponsorsTotal"] = str(len(rows))
            status["sponsors"] = "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--newsletter", help="Beehiiv The Useful Tech active subscribers, e.g. 1,537")
    ap.add_argument("--book", help="comma-separated YYYY-MM-DD dates with a committed sponsored post")
    args = ap.parse_args()

    facts = json.loads(FACTS.read_text())
    old = dict(facts)
    status = {"runAt": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}

    read_local_counts(facts, status)
    read_reach(facts, status)
    read_apps(facts, status)

    if args.newsletter:
        n = num(args.newsletter)
        if 500 <= n <= 100000:
            facts["newsletterSubs"] = f"{n:,}"
            facts["newsletterSubsPlus"] = f"{(n // 100) * 100:,}+"

    try:
        m = read_medium(old)
        facts["followers"] = f"{m['followers']:,}"
        facts["posts"] = str(m["posts"])
        facts["views"] = f"{m['views'] / 1e6:.2f}M"
        if "readRatio" in m:
            facts["readRatio"] = f"{m['readRatio']:.1f}%"
        status["medium"] = f"ok ({m.get('source', 'unknown')})"
        print("medium:", m)
    except Exception as e:
        status["medium"] = f"error: {e}"
        print("medium stats not read, keeping old numbers:", e, file=sys.stderr)

    # Ensure derived keys always exist
    tech_n = num(facts.get("newsletterSubs"))
    if tech_n >= 500 and not facts.get("newsletterSubsPlus"):
        facts["newsletterSubsPlus"] = f"{(tech_n // 100) * 100:,}+"
    open_pct = float(str(facts.get("openRate", "55%")).rstrip("%") or 55) / 100.0
    est_opens = max(100, int(round((tech_n * open_pct) / 50.0) * 50))

    followers = num(facts["followers"])
    posts = int(facts["posts"])
    k = followers // 1000
    rounded = f"{k},000"
    posts_plus = f"{posts // 10 * 10}+"

    changed = False
    pretty_day = dt.date.today().strftime("%-d %b %Y")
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
        s = re.sub(
            r'(data-fact="(\w+)">)([^<]*)(<)',
            lambda mm: mm.group(1) + (mm.group(3) if mm.group(2) == "updated" else str(facts.get(mm.group(2), mm.group(3)))) + mm.group(4),
            s,
        )
        # count-up numbers tied to a fact: data-count="510" data-fact-n="appsListed">510<
        s = re.sub(
            r'data-count="\d+" data-fact-n="(\w+)">[^<]*<',
            lambda mm: (
                f'data-count="{num(facts[mm.group(1)])}" data-fact-n="{mm.group(1)}">{facts[mm.group(1)]}<'
                if facts.get(mm.group(1))
                else mm.group(0)
            ),
            s,
        )
        # ink/data-to numbers tied to a fact: data-to="1008" data-fact-to="gumroadOrders">1,008<
        s = re.sub(
            r'data-to="\d+" data-fact-to="(\w+)">[^<]*<',
            lambda mm: (
                f'data-to="{num(facts[mm.group(1)])}" data-fact-to="{mm.group(1)}">{facts[mm.group(1)]}<'
                if facts.get(mm.group(1))
                else mm.group(0)
            ),
            s,
        )
        # views count-up ending on real number
        vm = re.match(r"([\d.]+)M$", facts.get("views", ""))
        if vm:
            s = re.sub(
                r'data-count="[\d.]+" data-dec="2" data-suffix="M">[^<]*<',
                f'data-count="{vm.group(1)}" data-dec="2" data-suffix="M">{facts["views"]}<',
                s,
            )
        # tiles that wait for a number (data-need="key")
        s = re.sub(
            r'(<[a-z]+ [^>]*data-need="(\w+)")( hidden)?',
            lambda mm: mm.group(1) + ("" if facts.get(mm.group(2)) else " hidden"),
            s,
        )
        if s != s0:
            s = re.sub(r'(data-fact="updated">)[^<]*(<)', rf"\g<1>{pretty_day}\2", s)
        # 15 Dec 2026 (Raja A, L-202 item A): every "<n> Useful Tech readers" on any page is the live Beehiiv count
        if facts.get("newsletterSubs"):
            s = re.sub(r"\b\d{1,2},\d{3}\+? Useful Tech readers", f"{facts['newsletterSubs']} Useful Tech readers", s)
        if facts.get("appsListed"):
            s = re.sub(r"\b\d{3},?\d{0,3} hand-picked apps", f"{facts['appsListed']} hand-picked apps", s)
            # 25 Dec 2026: the My apps page line was typed by hand and failed the numbers check 3 days running
            _n10 = int(facts["appsListed"].replace(",", "")) // 10 * 10
            s = re.sub(r"\b\d{3}\+? hand-picked Mac and iPhone apps", f"{_n10}+ hand-picked Mac and iPhone apps", s)
        # rounded follower counts
        s = re.sub(r"\b\d{2},000(?=\+?\s+(?:Apple users|readers|followers|Mac users|people|Apple Watch|MacBook|iPhone))", rounded, s)
        s = re.sub(r"\b\d{2},000\+ followers", rounded + "+ followers", s)
        s = re.sub(r"\b\d{2}K\+", f"{k}K+", s)
        s = re.sub(r'data-count="\d{2}" data-suffix="K\+"', f'data-count="{k}" data-suffix="K+"', s)
        # rounded post counts
        s = re.sub(
            r'data-count="\d{3}" data-suffix="\+">\d{3}\+',
            f'data-count="{posts // 10 * 10}" data-suffix="+">{posts_plus}',
            s,
        )
        s = re.sub(r"\b\d{3}\+ (posts|articles|stories)", rf"{posts_plus} \1", s)
        s = re.sub(r'(aria-label=")\d{2}K\+:', rf"\g<1>{k}K+:", s)

        # Page-specific structured syncs
        if rel == "work-with-me/index.html":
            s = re.sub(
                r"'newsletter feature': \[\['[\d,]+', 'subscribers'\], \['About [\d,]+', 'opens per issue'\]",
                f"'newsletter feature': [['{facts['newsletterSubs']}', 'subscribers'], ['About {est_opens:,}', 'opens per issue']",
                s,
            )
        elif rel == "products/index.html" and facts.get("guides"):
            g = facts["guides"]
            s = re.sub(r'content="\d+ guides, templates and bundles', f'content="{g} guides and templates, plus bundles', s)
            s = re.sub(r'<p class="lede rise rise-2">\d+ guides and 2 apps', f'<p class="lede rise rise-2">{g} guides and 2 apps', s)
            s = re.sub(r'content="\d+ guides and templates', f'content="{g} guides and templates', s)
        elif rel == "llms.txt":
            if facts.get("appGuides"):
                s = re.sub(r"(\[Best-of guides\]\([^)]+\): )\d+ guides", rf"\g<1>{facts['appGuides']} guides", s)
            if facts.get("newsletterSubs"):
                s = re.sub(r"[\d,]+\+? newsletter readers", f"{facts['newsletterSubs']} Useful Tech readers", s)
            if facts.get("sponsors"):
                s = re.sub(r"\b\d+\+ paid sponsor spots since September", f"{facts['sponsors']}+ paid sponsor spots since September", s)

        if s != s0:
            p.write_text(s)
            changed = True
            print("updated", rel)

    # Keep live stats/index.html in sync with stats/data.json and facts.json
    sp = ROOT / "stats" / "index.html"
    if sp.exists() and OWN_STATS.exists():
        d = json.loads(OWN_STATS.read_text())
        a = d.get("account") or {}
        s0 = s = sp.read_text()
        if a.get("followers"):
            nf = f"{int(a['followers']):,}"
            s = re.sub(r'data-to="\d+"([^>]*>)[\d,]+(</b>)', rf'data-to="{int(a["followers"])}"\g<1>{nf}\2', s, count=1)
            if old.get("followers") and old["followers"] != nf:
                s = s.replace(old["followers"], nf)
        if a.get("emailSubscribers"):
            ns = f"{int(a['emailSubscribers']):,}"
            s = re.sub(r"\b7,9\d\d\b", ns, s)
        if facts.get("appsListed"):
            s = re.sub(r"next to [\d,]+ others", f'next to {facts["appsListed"]} others', s)
        if facts.get("newsletterSubs"):
            nrt = facts["newsletterSubs"]
            s = re.sub(r"featured to [\d,]+\+? Useful Tech readers", f"featured to {nrt} Useful Tech readers", s)
            s = re.sub(r"newsletter reaches [\d,]+\+? Useful Tech readers", f"newsletter reaches {nrt} Useful Tech readers", s)
            s = re.sub(r'(<b class="ink">)[\d,]+\+?(</b>\s*Useful Tech readers)', rf"\g<1>{nrt}\2", s)
        sp_total = facts.get("sponsorsTotal") or facts.get("sponsors")
        if sp_total:
            s = re.sub(r"\b\d+ apps have booked a spot\.", f"{sp_total} apps have booked a spot.", s)
            s = re.sub(r"<span>\d+ sponsors</span>", f"<span>{sp_total} sponsors</span>", s)
        if d.get("updated"):
            u = dt.date.fromisoformat(d["updated"][:10])
            utxt = f"{u.day} {u.strftime('%B %Y')}"
            s = re.sub(r'"dateModified": "[^"]+"', f'"dateModified": "{d["updated"]}"', s)
            s = re.sub(r"(Last reading:|last on|on) \d{1,2} [A-Z][a-z]+ 202\d\.", rf"\1 {utxt}.", s)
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

    status["factsUpdated"] = facts.get("updated")
    status["changed"] = bool(facts != old or changed)
    STATUS_FILE.write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n")
    print("done")


if __name__ == "__main__":
    main()
