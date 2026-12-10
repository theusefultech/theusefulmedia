#!/usr/bin/env python3
"""New in the Library (parity row 14, the Library's version of The Useful Apps changes page). Free, no Claude.

Keeps library/data/changes.json, a ledger of when each public Library page first went live (first git commit that
added it; pages found later get the day they were first seen), and builds from it:
  /library/changes/   every new page, newest first, grouped by week, with a chart of pages added per week
  /library/feed.xml   Atom feed of the newest 60 pages with their real dates (replaces the old fixed list)
Runs in seo.yml on every push. Usage: python3 scripts/library_changes.py
"""
import datetime, html, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from library_kit import C, E, BASE, ver, lead  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "library")
LEDGER = os.path.join(LIB, "data", "changes.json")
TODAY = datetime.date.today().isoformat()
SKIP = ("changes", "lost", "offline", "profile", "shelf", "data", "img", "fonts", "icons", "og", "challenge/tracker")
TYPES = {"books": "Book breakdown", "ideas": "Idea", "best": "Best books for", "compare": "Book vs book",
         "books-like": "What to read next", "ask": "Is there a book for that?", "problems": "Problem fix",
         "people": "Bookshelf", "episodes": "Podcast shelf", "new": "New book", "awards": "Awards",
         "recommended": "Most recommended", "game": "Game", "today": "Idea of the Day", "": "Library"}


def first_added(rel):
    try:
        out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%cs", "--", rel], cwd=ROOT,
                             capture_output=True, text=True, timeout=30).stdout.split()
        return out[-1] if out else None
    except Exception:
        return None


def meta(src):
    t = re.search(r"(?is)<title>(.*?)</title>", src)
    d = re.search(r'(?is)<meta name="description" content="([^"]*)"', src)
    t = html.unescape(t.group(1)).strip() if t else ""
    t = re.sub(r"\s*[·|]\s*The Useful Library\s*$", "", t)
    return t, html.unescape(d.group(1)).strip() if d else ""


def scan():
    pages = {}
    for dirpath, _, files in os.walk(LIB):
        if "index.html" not in files: continue
        rel = os.path.relpath(os.path.join(dirpath, "index.html"), ROOT).replace(os.sep, "/")
        inner = rel[len("library/"):-len("index.html")]
        if any(inner.startswith(s + "/") for s in SKIP): continue
        src = open(os.path.join(ROOT, rel), encoding="utf-8", errors="ignore").read()
        if re.search(r'(?i)name="robots"[^>]*noindex', src[:6000]) or 'http-equiv="refresh"' in src[:4000]: continue
        title, desc = meta(src)
        kind = inner.split("/")[0] if inner.count("/") >= 2 or inner.split("/")[0] in ("game", "today", "recommended") else ""
        pages["/" + rel[:-len("index.html")]] = {"rel": rel, "title": title, "desc": desc, "type": TYPES.get(kind, "Library")}
    return pages


def week_start(d):
    d = datetime.date.fromisoformat(d); return (d - datetime.timedelta(days=d.weekday())).isoformat()


def nice(d, year=False):
    d = datetime.date.fromisoformat(d); return f"{d.day} {d.strftime('%b')}" + (f" {d.year}" if year else "")


def main():
    try: led = json.load(open(LEDGER))
    except Exception: led = {}
    pages = scan()
    for path, p in pages.items():
        e = led.get(path)
        if not e:
            led[path] = {"added": first_added(p["rel"]) or TODAY, "title": p["title"], "type": p["type"], "desc": p["desc"]}
        else:
            e.update(title=p["title"], type=p["type"], desc=p["desc"])
    live = {k: v for k, v in led.items() if k in pages}
    json.dump(led, open(LEDGER, "w"), indent=1, sort_keys=True, ensure_ascii=False)
    items = sorted(live.items(), key=lambda kv: (kv[1]["added"], kv[0]), reverse=True)

    # weekly counts, last 8 weeks
    weeks = {}
    for _, v in items: weeks[week_start(v["added"])] = weeks.get(week_start(v["added"]), 0) + 1
    w0 = datetime.date.fromisoformat(week_start(TODAY))
    first = datetime.date.fromisoformat(min(weeks)) if weeks else w0
    span = min(8, (w0 - first).days // 7 + 1)
    last8 = [(w0 - datetime.timedelta(weeks=i)).isoformat() for i in range(span - 1, -1, -1)]
    mx = max([weeks.get(w, 0) for w in last8] + [1])
    bars = ""
    for i, w in enumerate(last8):
        n = weeks.get(w, 0); h = round(120 * n / mx) if n else 2
        bars += (f'<g><rect x="{i*44+6}" y="{140-h}" width="32" height="{h}" rx="6" fill="var(--green)" opacity="{1 if i == 7 else .55}" style="--i:{i}" class="ch-bar"><title>Week of {nice(w)}: {n} pages</title></rect>'
                 f'<text x="{i*44+22}" y="{134-h}" text-anchor="middle" font-size="13" font-weight="700" fill="var(--text)">{n}</text>'
                 f'<text x="{i*44+22}" y="160" text-anchor="middle" font-size="11" fill="var(--muted)">{nice(w)}</text></g>')
    chart = f'<svg viewBox="0 0 {44 * len(last8)} 168" style="max-width:{44 * len(last8) * 1.6:.0f}px" width="100%" role="img" aria-label="Pages added per week" data-visual>{bars}</svg>'
    this_week = weeks.get(w0.isoformat(), 0)

    groups, cur = "", None
    for path, v in items:
        w = week_start(v["added"])
        if w != cur:
            if cur: groups += "</ol></section>"
            cur = w
            groups += f'<section class="chg-week"><h2>Week of {nice(w, True)} <span>{weeks[w]} new</span></h2><ol class="chg-list">'
        groups += f'<li><time datetime="{v["added"]}">{nice(v["added"])}</time><a href="{path}"><b>{E(v["title"])}</b><small>{E(v["type"])}</small></a></li>'
    groups += "</ol></section>" if cur else ""

    title = "New in the Library: every page added, newest first"
    desc = f"Every page added to The Useful Library, newest first: {len(items)} pages so far, {this_week} this week. Book breakdowns, best-of lists, ideas, bookshelves and new books."
    path = "/library/changes/"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": BASE + path, "url": BASE + path, "name": title, "description": desc, "dateModified": TODAY,
         "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + p, "name": v["title"]} for i, (p, v) in enumerate(items[:30])]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": "New in the Library", "item": BASE + path}]}]}
    css = """<style>
.chg-hero{display:grid;gap:18px}.chg-hero .card{padding:18px}
.ch-bar{transform-origin:bottom;transform-box:fill-box;animation:chg-grow .6s var(--ease) both;animation-delay:calc(var(--i)*60ms)}
@keyframes chg-grow{from{transform:scaleY(0)}}
.chg-week h2{font-size:22px;font-weight:700;margin:0 0 10px}.chg-week h2 span{font-size:15px;color:var(--muted);font-weight:400;margin-left:6px}
.chg-list{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}
.chg-list li{display:grid;grid-template-columns:64px 1fr;gap:12px;align-items:center;background:var(--card);border-radius:14px;padding:12px 14px;box-shadow:0 1px 0 var(--line)}
.chg-list time{font-size:14px;color:var(--muted)}
.chg-list a{text-decoration:none;color:var(--text);display:flex;flex-direction:column;gap:2px}.chg-list a:hover b{color:var(--green)}
.chg-list small{color:var(--muted);font-size:13px}
.chg-rss{display:inline-flex;gap:8px;align-items:center}
</style>"""
    main_html = f'''<main id="main" class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li aria-current="page">New in the Library</li></ol></nav>
<section class="chg-hero"><h1 class="rise">New in the Library</h1>
<p class="lede rise d1">{len(items)} pages so far. {this_week} added this week. Every new book breakdown, list, idea and bookshelf lands here first, with the day it went live.</p>
<div class="card rise d2">{chart}<p class="mono" style="margin-top:6px">Pages added per week{", last 8 weeks" if len(last8) == 8 else ", since the Library opened"}.</p></div>
<p><a class="btn btn-line chg-rss" href="/library/feed.xml"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="3" cy="13" r="2" fill="currentColor"/><path d="M1 7a8 8 0 0 1 8 8M1 2a13 13 0 0 1 13 13" stroke="currentColor" stroke-width="2" fill="none"/></svg>Follow with RSS</a> <a class="btn btn-line" href="/library/new/">New books</a></p></section>
{groups}
{lead("library-changes", "Get the new pages every Monday")}
'''
    out = C.head_for(title, desc, path, ld) + css + "</head>" + C.body_top + main_html + "</main>" + C.foot
    os.makedirs(os.path.join(LIB, "changes"), exist_ok=True)
    open(os.path.join(LIB, "changes", "index.html"), "w", encoding="utf-8").write(out)

    # Atom feed, newest 60
    esc = lambda s: html.escape(s or "", quote=True)
    ents = "".join(f'<entry><title>{esc(v["title"])}</title><link href="{BASE}{p}"/><id>{BASE}{p}</id><updated>{v["added"]}T00:00:00Z</updated>'
                   f'<category term="{esc(v["type"])}"/><summary>{esc(v["desc"])}</summary><author><name>Raja</name></author></entry>' for p, v in items[:60])
    upd = items[0][1]["added"] if items else TODAY
    feed = (f'<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom"><title>The Useful Library: new pages</title>'
            f'<subtitle>Every new page on The Useful Library: book breakdowns, best-of lists, ideas, bookshelves and new books.</subtitle>'
            f'<link href="{BASE}/library/feed.xml" rel="self"/><link href="{BASE}/library/changes/"/><id>{BASE}/library/</id><updated>{upd}T00:00:00Z</updated>{ents}</feed>')
    open(os.path.join(LIB, "feed.xml"), "w", encoding="utf-8").write(feed)
    print(f"New in the Library: {len(items)} pages, {this_week} this week; feed.xml has {min(60, len(items))} entries")


if __name__ == "__main__":
    main()
