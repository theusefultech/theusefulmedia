#!/usr/bin/env python3
"""Recommended now: reading lists by problem for The Useful Library (L-218, Raja OK 15 Dec 2026).

Builds /library/lists/ (hub), /library/lists/<list>/ (1 page per problem) and a Library book page for any
listed book that has none yet (/library/books/<slug>/, same shell, no chapter verdict until Raja reads it).

Sources (no Claude, no API): library/data/recs.json (transcript engine, pulled daily by library-recs.yml) and
library/data/lists_playlist.json (Raja's Blog playlist, group 8). Curation in library/data/lists.json: which
books belong to which problem, other spellings, and mentions that are not a recommendation.
A book shows on a list only when 2+ different creators recommended it in the last window_days.
library/data/lists_state.json keeps each list's last change date and a change log (the Useful Life issues link
a list when it changes). Runs inside the daily Library bookshelves workflow after library_recs.py.
Usage: python3 scripts/build_lists.py [--today YYYY-MM-DD]
"""
import datetime, hashlib, html, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "library")
DATA = os.path.join(LIB, "data")
BASE = "https://theusefulmedia.com"
e = html.escape
TODAY = datetime.date.fromisoformat(sys.argv[sys.argv.index("--today") + 1]) if "--today" in sys.argv else datetime.date.today()
norm = lambda s: re.sub(r"^(the|a) ", "", re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().replace("&", "and")).strip())
slugify = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()).strip("-")[:60]
mmss = lambda t: f"{int(t or 0) // 3600}:{int(t or 0) % 3600 // 60:02d}:{int(t or 0) % 60:02d}" if int(t or 0) >= 3600 else f"{int(t or 0) // 60}:{int(t or 0) % 60:02d}"
def nice(d):
    d = d if isinstance(d, datetime.date) else datetime.date.fromisoformat(d)
    return f"{d.day} {d.strftime('%b %Y')}"

CFG = json.load(open(os.path.join(DATA, "lists.json")))
RECS = json.load(open(os.path.join(DATA, "recs.json")))
PLAY = json.load(open(os.path.join(DATA, "lists_playlist.json")))
STATE_P = os.path.join(DATA, "lists_state.json")
STATE = json.load(open(STATE_P)) if os.path.exists(STATE_P) else {"lists": {}, "changes": []}
META = json.load(open(os.path.join(DATA, "lists_meta.json"))) if os.path.exists(os.path.join(DATA, "lists_meta.json")) else {}
SINCE = TODAY - datetime.timedelta(days=CFG["window_days"])
WEEK = TODAY - datetime.timedelta(days=7)
BOOKS = CFG["books"]
ALIAS = {}
for slug, b in BOOKS.items():
    for t in [b["t"]] + b.get("aka", []): ALIAS[norm(t)] = slug
PEOPLE = {p["slug"] for p in RECS.get("people", []) if os.path.exists(os.path.join(LIB, "people", p["slug"], "index.html"))}

def excluded(vid, slug):
    return next((x["why"] for x in CFG["exclude"] if x["video"] == vid and x.get("book") in (None, slug)), None)

def page_url(slug):
    return f"/library/books/{slug}/" if os.path.exists(os.path.join(LIB, "books", slug, "index.html")) else None

def collect():
    """Every counted recommendation: {book: [ {person, pslug, date, vid, ts, note, title, source, url} ]}"""
    out = {}
    eps = [dict(x, kind="yt" if not x["id"].startswith("pod-") else "pod") for x in RECS.get("episodes", [])]
    for v in PLAY["videos"]:
        eps.append({"id": v["id"], "channel": v["channel"], "title": v["title"], "date": v["date"], "url": None, "kind": "yt",
                    "books": [dict(b, person=v["channel"]) for b in v["books"]], "playlist": True})
    for ep in eps:
        d = datetime.date.fromisoformat(ep["date"][:10])
        if d < SINCE or d > TODAY: continue
        for b in ep["books"]:
            slug = ALIAS.get(norm(b["title"])) or ALIAS.get(norm(b["title"] + " " + (b.get("author") or "")))  # the engine sometimes splits a title ("Fooled" / "Randomness")
            if not slug: continue
            person = (b.get("person") or ep.get("channel") or "").strip()
            if not person or excluded(ep["id"], slug): continue
            if norm(person) and norm(person) in norm(BOOKS[slug]["by"]): continue  # the author's own book
            rows = out.setdefault(slug, [])
            ps = slugify(person)
            if any(r["pslug"] == ps for r in rows):  # 1 row per creator: keep the newest moment
                r = next(r for r in rows if r["pslug"] == ps)
                if ep["date"] <= r["date"]: continue
                rows.remove(r)
            link = ep.get("url") if ep["kind"] == "pod" and ep.get("url") and not re.search(r"rss|feed|flightcast|megaphone|art19|libsyn|anchor\.fm/s/", ep["url"]) else None
            rows.append({"person": person, "pslug": ps, "date": ep["date"][:10], "vid": ep["id"], "ts": int(b.get("ts") or 0),
                         "note": clean_note(b.get("note"), BOOKS[slug]["by"]), "title": ep.get("title", ""), "show": ep.get("channel", ""),
                         "kind": ep["kind"], "url": link})
    for rows in out.values(): rows.sort(key=lambda r: r["date"], reverse=True)
    return out

def clean_note(note, author):
    """Engine notes read like "James Clear; build good habits". Drop the author's name, no semicolons, full sentences."""
    author = " ".join(w for w in norm(author).split() if len(w) > 1)  # "Michael A. Singer" -> "michael singer"
    last = author.split()[-1] if author else ""
    parts = [x.strip() for x in re.split(r";|\s+-\s+", note or "") if x.strip()]
    parts = [x for x in parts if not (norm(re.sub(r"^(dr|prof)\.?\s+", "", x, flags=re.I)) and norm(re.sub(r"^(dr|prof)\.?\s+", "", x, flags=re.I)) in author) and not (norm(x) and (norm(x) in norm(author) or norm(x) == last or norm(x).endswith(" s book") and last in norm(x)))] or parts
    keep = []
    for x in parts:
        x = x[0].upper() + x[1:]
        if keep and len(". ".join(keep + [x])) > 105: break
        keep.append(x)
    out = ". ".join(keep)
    return (out.rstrip(".") + ".") if out else ""

def verdict(slug):
    p = os.path.join(LIB, "books", slug, "index.html")
    if not os.path.exists(p): return None
    m = re.search(r'"reviewBody": "((?:[^"\\]|\\.)*)"', open(p).read())
    return json.loads('"' + m.group(1) + '"') if m else None

def first_sentence(t):
    m = re.match(r"(.+?[.!?])(\s|$)", t or "")
    return m.group(1) if m else t

def cover(slug, w=72, cls="ls-cover"):
    p = f"/library/img/covers/{slug}.webp"
    if not os.path.exists(os.path.join(ROOT, p.strip("/"))): return ""
    return f'<img class="{cls}" src="{p}" alt="{e(BOOKS[slug]["t"])} cover" width="{w}" height="{round(w * 1.5)}" loading="lazy" decoding="async">'

PLAY_SVG = '<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z" fill="currentColor"/></svg>'
def rec_row(r):
    who = f'<a href="/library/people/{r["pslug"]}/">{e(r["person"])}</a>' if r["pslug"] in PEOPLE else e(r["person"])
    if r["kind"] == "yt":
        act = (f'<button class="ls-play" type="button" data-yt="{e(r["vid"])}" data-t="{r["ts"]}" aria-label="Play {e(r["person"])} on this book from {mmss(r["ts"])}">'
               f'{PLAY_SVG}<span>Play from {mmss(r["ts"])}</span></button>')
    elif r["url"]:
        act = f'<a class="ls-play" href="{e(r["url"])}" rel="noopener" target="_blank">{PLAY_SVG}<span>Listen at {mmss(r["ts"])}</span></a>'
    else:
        act = f'<span class="ls-src">{e(r["show"])}, at {mmss(r["ts"])}</span>'
    return (f'<div class="ls-rec" role="listitem"><p class="ls-who"><b>{who}</b><span class="ls-date">{nice(r["date"])}</span></p>'
            f'<p class="ls-why">{e(r["note"])}</p>{act}<div class="ls-player" hidden></div></div>')

def recs_block(rows, open_n=2):
    head = "".join(rec_row(r) for r in rows[:open_n])
    rest = rows[open_n:]
    more = (f'<details class="ls-more"><summary>{len(rest)} more {"recommendation" if len(rest) == 1 else "recommendations"}</summary><div class="ls-recs" role="list">{"".join(rec_row(r) for r in rest)}</div></details>') if rest else ""
    return f'<div class="ls-recs" role="list">{head}</div>{more}'

def buy_row(slug, own=True):
    b = BOOKS[slug]; q = e(f'{b["t"]} {b["by"]}')
    page = page_url(slug)
    link = f'<a class="ls-link" href="{page}">{"Which chapters to read" if verdict(slug) else "Book page"}</a>' if (page and own) else ""
    import urllib.parse
    amz = "https://www.amazon.com/s?k=" + urllib.parse.quote_plus(f'{b["t"]} {b["by"]}') + "&amp;i=stripbooks&amp;tag=theusefultech-20"  # real link without JS; library.js swaps in Amazon.in for India
    return (f'<div class="ls-buy"><a class="btn btn-green" href="{amz}" rel="sponsored noopener" target="_blank" data-buy="{q}">Get the book</a>'
            f'<a class="btn btn-line" href="https://www.amazon.com/hz/audible/mlp?tag=theusefultech-20" rel="sponsored noopener" target="_blank" data-buy="{q}" data-fmt="audio">Audiobook</a>{link}</div>')

def is_2026(slug):
    y = (META.get(slug) or {}).get("year")
    return bool(y and int(y) >= 2026)

def book_card(i, slug, rows):
    b = BOOKS[slug]; v = verdict(slug)
    tag = '<span class="tag green">2026 release</span>' if is_2026(slug) else ""
    new = '<span class="tag brass">New this week</span>' if any(r["date"] >= WEEK.isoformat() for r in rows) else ""
    take = (f'<blockquote class="ls-take"><span class="mono">Raja&#39;s take</span><p>{e(first_sentence(v))}</p></blockquote>') if v else ""
    return (f'<li class="card ls-book reveal" id="{slug}"><div class="ls-head">{cover(slug)}<div class="ls-meta">'
            f'<span class="mono">#{i} · {e(b["by"])}</span><h3 class="serif">{e(b["t"])}</h3>'
            f'<p class="ls-count"><b>{len(rows)} creators</b> recommended it since {nice(SINCE)}</p><p class="ls-tags">{tag}{new}</p></div></div>'
            f'{take}{recs_block(rows)}{buy_row(slug)}</li>')

def ranked(lst, recs):
    rows = [(s, recs.get(s, [])) for s in lst["books"]]
    rows = [(s, r) for s, r in rows if len(r) >= 2]
    rows.sort(key=lambda x: (-len(x[1]), -max(int(r["date"].replace("-", "")) for r in x[1]), BOOKS[x[0]]["t"]))
    return rows

TPL = open(os.path.join(LIB, "books", "index.html")).read()
def shell(path, title, desc, main, crumbs, ld=None, og=None):
    h = TPL
    h = re.sub(r"<title>.*?</title>", lambda m: f"<title>{e(title)}</title>", h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{e(desc)}">', h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', lambda m: f'<link rel="canonical" href="{BASE}{path}">', h, count=1)
    for k, val in (("og:title", title), ("og:description", desc), ("og:url", BASE + path), ("twitter:title", title), ("twitter:description", desc)):
        h = re.sub(rf'(<meta (?:property|name)="{k}" content=")[^"]*(">)', lambda m: m.group(1) + e(val) + m.group(2), h, count=1)
    if og:
        for k in ("og:image", "twitter:image"):
            h = re.sub(rf'(<meta (?:property|name)="{k}" content=")[^"]*(">)', lambda m: m.group(1) + BASE + og + m.group(2), h, count=1)
    for asset in ("library.css", "library.js"):  # new CSS/JS for these pages: point at the current file, not a stale cached copy
        v = hashlib.md5(open(os.path.join(LIB, asset), "rb").read()).hexdigest()[:8]
        h = re.sub(rf"/library/{re.escape(asset)}\?v=[0-9a-f]+", f"/library/{asset}?v={v}", h)
    graph = [{"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(crumbs)]}] + (ld or [])
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph})}</script>', h, count=1, flags=re.S)
    h = re.sub(r'(<div class="lib-links">.*?)<a href="/library/books/" aria-current="page">', r'\1<a href="/library/books/">', h, count=1, flags=re.S)
    nav = '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(f'<li aria-current="page">{e(n)}</li>' if i == len(crumbs) - 1 else f'<li><a href="{u}">{e(n)}</a></li>' for i, (n, u) in enumerate(crumbs)) + "</ol></nav>"
    h, n = re.subn(r'<main\b[^>]*\bid="main"[^>]*>.*?</main>', lambda m: f'<main id="main" class="wrap ls-page">{nav}{main}</main>', h, count=1, flags=re.S)
    if not n: raise SystemExit("build_lists: <main> not found in the /library/books/ template")
    return h

written = []
def write(path, doc):
    # ux_check (SB-39) clicks every [data-ux-state]: mark the first player, the first fold and the first FAQ so each state is opened and checked
    for pat in ('<button class="ls-play" type="button"', '<summary>', '<details class="card ls-faq"><summary'):
        doc = doc.replace(pat, pat.replace("<button", "<button data-ux-state").replace("<summary", "<summary data-ux-state") if pat != '<details class="card ls-faq"><summary' else '<details class="card ls-faq"><summary data-ux-state', 1)
    d = os.path.join(ROOT, path.strip("/")); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(doc); written.append(path)

def art(slug, alt):
    lt, dk = f"/library/img/lists/{slug}-light.webp", f"/library/img/lists/{slug}-dark.webp"
    if not os.path.exists(os.path.join(ROOT, lt.strip("/"))): return ""
    return (f'<div class="ls-art rise" data-visual><img class="on-lt" src="{lt}" alt="{e(alt)}" width="720" height="540" fetchpriority="high">'
            f'<img class="on-dk" src="{dk}" alt="" width="720" height="540" aria-hidden="true"></div>')

def signup(campaign, h2, p, btn):
    return (f'<section class="card ls-signup reveal" id="signup"><h2>{h2}</h2><p>{p}</p>'
            f'<form class="signup" data-life-signup data-campaign="{campaign}" novalidate><label class="vh" for="em-{campaign}">Email address</label>'
            f'<input id="em-{campaign}" type="email" autocomplete="email" placeholder="you@email.com" required><button class="btn btn-green" type="submit">{btn}</button></form>'
            f'<div class="signup-msg" aria-live="polite"></div><p class="ls-fine">The Useful Life, free. Unsubscribe anytime.</p></section>')

def chips(lists, here=""):
    return ('<nav class="ls-chips" aria-label="Other lists">' + "".join(
        f'<a class="tag{" green" if l["slug"] == here else ""}" href="/library/lists/{l["slug"]}/"{" aria-current=page" if l["slug"] == here else ""}>{e(l["short"])}</a>' for l in lists) + "</nav>")

def newest_strip(items, title_week="New this week", title_old="Newest recommendations"):
    wk = [x for x in items if x[1]["date"] >= WEEK.isoformat()]
    show = (wk or items)[:6]
    if not show: return ""
    cards = "".join(f'<a class="card ls-new lift" href="{href}">{cover(slug, 44, "ls-cover sm")}<span><b>{e(BOOKS[slug]["t"])}</b>'
                    f'<small>{e(r["person"])} · {nice(r["date"])}</small></span></a>' for slug, r, href in show)
    return (f'<section class="ls-strip reveal" aria-label="{title_week if wk else title_old}"><h2>{title_week if wk else title_old}</h2>'
            + ("" if wk else f'<p class="ls-fine">Nothing new in the last 7 days. These are the latest, newest first.</p>')
            + f'<div class="ls-row" tabindex="0">{cards}</div></section>')

def main():
    recs = collect()
    lists = [l for l in CFG["lists"] if len(ranked(l, recs)) >= 2]
    built = {}
    for l in lists:
        rows = ranked(l, recs)
        sig = hashlib.sha1(json.dumps([(s, sorted(r["pslug"] for r in rr)) for s, rr in rows]).encode()).hexdigest()[:12]
        st = STATE["lists"].get(l["slug"], {})
        if st.get("sig") != sig:
            before = st.get("books", [])
            added = [s for s, _ in rows if s not in before]
            if st: STATE["changes"].insert(0, {"date": TODAY.isoformat(), "list": l["slug"], "added": added, "dropped": [s for s in before if s not in [x for x, _ in rows]]})
            st = {"sig": sig, "updated": TODAY.isoformat(), "books": [s for s, _ in rows]}
            STATE["lists"][l["slug"]] = st
        built[l["slug"]] = (l, rows, st["updated"])
    STATE["changes"] = STATE["changes"][:60]
    json.dump(STATE, open(STATE_P, "w"), indent=1)

    # ---- list pages
    for slug, (l, rows, upd) in built.items():
        path = f"/library/lists/{slug}/"
        ncre = len({r["pslug"] for _, rr in rows for r in rr})
        top = rows[0]
        cards = "".join(book_card(i + 1, s, rr) for i, (s, rr) in enumerate(rows))
        items = sorted(((s, r, f"#{s}") for s, rr in rows for r in rr), key=lambda x: x[1]["date"], reverse=True)
        short = (f'#1: {e(BOOKS[top[0]]["t"])}, {len(top[1])} creators.'
                 + (f' Next: {e(BOOKS[rows[1][0]]["t"])}, {len(rows[1][1])}.' if len(rows) > 1 else ""))
        faq = [(f"What book do creators recommend most for {l['problem']} right now?", f'{BOOKS[top[0]]["t"]}, named by {len(top[1])} creators since {nice(SINCE)}.'),
               ("How is this list made?", [f"We note every book creators recommend in their videos and podcasts, with the moment they say it.", f"A book needs 2 or more different creators in the last {CFG['window_days']} days.", "Books named in passing, the author's own book and unread books do not count.", "Nobody pays to be on it."]),
               ("Do these creators endorse this page?", "No. They are named because what they said on video is the reason a book is here. Each line links to that moment so you can hear it yourself.")]
        ld = [{"@type": "ItemList", "name": l["h1"], "numberOfItems": len(rows), "itemListOrder": "https://schema.org/ItemListOrderDescending",
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Book", "name": BOOKS[s]["t"], "author": {"@type": "Person", "name": BOOKS[s]["by"]}, "url": BASE + (page_url(s) or path)}} for i, (s, _) in enumerate(rows)]},
              {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": " ".join(a) if isinstance(a, list) else a}} for q, a in faq]}]
        main_html = (f'<section class="ls-hero">{art(slug, l["h1"])}<div class="ls-hero-txt"><h1 class="rise d1">{e(l["h1"])}</h1>'
                     f'<p class="lede rise d2">{e(l["lede"])}</p><p class="mono rise d2">Updated {nice(upd)} · {len(rows)} books · {ncre} creators</p></div></section>'
                     + f'<div class="card ls-short"><span class="mono">The short answer</span><p>{short}</p></div>'
                     + chips(lists, slug) + newest_strip(items)
                     + f'<section class="ls-sec"><h2>The list</h2><ol class="ls-books">{cards}</ol></section>'
                     + signup(f"list-{slug}", "Email me when this list changes", f"When a book joins or leaves this list, the next issue of The Useful Life links it. Plus 2 short book lists a week.", "Email me")
                     + '<section class="ls-sec"><h2>Questions</h2>' + "".join(f'<details class="card ls-faq"><summary><b>{e(q)}</b></summary>' + (("<ul>" + "".join(f"<li>{e(x)}</li>" for x in a) + "</ul>") if isinstance(a, list) else f"<p>{e(a)}</p>") + "</details>" for q, a in faq) + "</section>")
        og = f"/library/og/lists-{slug}.png" if os.path.exists(os.path.join(LIB, "og", f"lists-{slug}.png")) else None
        write(path, shell(path, f'{l["h1"]} | The Useful Library', f'{len(rows)} books {ncre} creators recommended for {l["problem"]} since {nice(SINCE)}, each with the moment they said it. #1: {BOOKS[top[0]]["t"]}. Updated {nice(upd)}.',
                          main_html, [("Library", "/library/"), ("Reading lists", "/library/lists/"), (l["short"], path)], ld, og))

    # ---- hub
    items = sorted(((s, r, f"/library/lists/{l['slug']}/#{s}") for l, rows, _ in built.values() for s, rr in rows for r in rr), key=lambda x: x[1]["date"], reverse=True)
    seen, uniq = set(), []
    for x in items:
        if (x[0], x[1]["pslug"]) in seen: continue
        seen.add((x[0], x[1]["pslug"])); uniq.append(x)
    allrec = {r["pslug"] for _, rows, _ in built.values() for _, rr in rows for r in rr}
    lcards = ""
    for slug, (l, rows, upd) in built.items():
        lart = f'<img class="ls-thumb on-lt" src="/library/img/lists/{slug}-thumb-light.webp" alt="" width="120" height="90" loading="lazy"><img class="ls-thumb on-dk" src="/library/img/lists/{slug}-thumb-dark.webp" alt="" width="120" height="90" loading="lazy">' if os.path.exists(os.path.join(LIB, "img", "lists", f"{slug}-light.webp")) else ""
        fan = "".join(cover(s, 40, "ls-cover sm") for s, _ in rows[:4])
        lcards += (f'<a class="card lift ls-lcard reveal" href="/library/lists/{slug}/">{lart}<span class="ls-lmeta"><b class="serif">{e(l["short"])}</b>'
                   f'<small>{len(rows)} books · updated {nice(upd)}</small><span class="ls-fan">{fan}</span></span></a>')
    nlist = sum(len(rows) for _, rows, _ in built.values())
    hero_covers = "".join(cover(s, 72, "ls-cover") for s in list(dict.fromkeys(s for _, rows, _ in built.values() for s, _ in rows[:1]))[:6])
    hub_ld = [{"@type": "ItemList", "name": "Reading lists by problem", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/library/lists/{s}/", "name": l["h1"]} for i, (s, (l, _, _)) in enumerate(built.items())]}]
    hub = (f'<section class="ls-hero hub"><div class="ls-hero-txt"><h1 class="rise d1">Recommended now: books for the problem you have</h1>'
           f'<p class="lede rise d2">Books creators recommend now, sorted by the problem they fix.</p>'
           f'<p class="mono rise d2">Updated {nice(max(u for _, _, u in built.values()))} · {len(built)} lists · {len(allrec)} creators since {nice(SINCE)}</p></div>'
           f'<div class="ls-coverfan rise" data-visual aria-hidden="true">{hero_covers}</div></section>'
           + f'<section class="ls-sec"><h2>Pick your problem</h2><div class="ls-lists">{lcards}</div></section>'
           + newest_strip(uniq)
           + '<section class="ls-sec"><details class="card ls-faq"><summary><b>How these lists are made</b></summary>'
           + f'<ul><li>Sources: what creators say about books in their videos and podcasts, plus the reading videos Raja saves.</li><li>A book makes a list when 2 or more different creators recommended it in the last {CFG["window_days"]} days.</li><li>Books named in passing, the author&#39;s own book and unread books do not count.</li><li>Lists update when new recommendations come in and show the date they last changed.</li><li>No 2026 release has 2 recent recommendations yet. The newest books are on <a href="/library/new/">New books</a>.</li></ul></details></section>'
           + signup("lists-hub", "Get the lists by email", "2 short book lists a week from The Useful Life, each one on 1 problem, plus these lists when they change.", "Send me the lists"))
    write("/library/lists/", shell("/library/lists/", "Recommended now: reading lists by problem | The Useful Library",
                                   f"{nlist} books creators recommend right now for a fresh start, focus, money, overthinking, people skills and starting a business. Each one linked to the moment they said it.",
                                   hub, [("Library", "/library/"), ("Reading lists", "/library/lists/")], hub_ld, "/library/og/lists.png" if os.path.exists(os.path.join(LIB, "og", "lists.png")) else None))

    # ---- book pages for listed books that have none yet (same shell; no chapter verdict until Raja reads it)
    onlists = {}
    for slug, (l, rows, _) in built.items():
        for s, _ in rows: onlists.setdefault(s, []).append(l)
    for s, ls in onlists.items():
        d = os.path.join(LIB, "books", s, "index.html")
        if os.path.exists(d) and "data-lists-book" not in open(d).read(): continue  # a full Library page exists: never touch it
        b = BOOKS[s]; rr = recs[s]; y = (META.get(s) or {}).get("year")
        path = f"/library/books/{s}/"
        sims = [x for l in ls for x, _ in built[l["slug"]][1] if x != s and verdict(x)]
        sims = list(dict.fromkeys(sims))[:4]
        simh = ("<section class=ls-sec><h2>Books on the same lists with chapter verdicts</h2><div class=ls-row tabindex=0>" + "".join(
            f'<a class="card ls-new lift" href="/library/books/{x}/">{cover(x, 44, "ls-cover sm")}<span><b>{e(BOOKS[x]["t"])}</b><small>{e(BOOKS[x]["by"])}</small></span></a>' for x in sims) + "</div></section>") if sims else ""
        body = (f'<section class="ls-bhero" data-lists-book>{cover(s, 132, "ls-cover big")}<div><span class="mono">{e(b["by"])}{f" · first published {y}" if y else ""}</span>'
                f'<h1 class="serif rise d1">{e(b["t"])}</h1><p class="lede">{len(rr)} creators recommended it since {nice(SINCE)}. Here is what they said, with the moment they said it.</p>{buy_row(s, own=False)}</div></section>'
                + f'<section class="ls-sec"><h2>Why creators recommend it now</h2>{recs_block(rr, 3)}</section>'
                + '<section class="ls-sec"><h2>On these lists</h2><nav class="ls-chips">' + "".join(f'<a class="tag green" href="/library/lists/{l["slug"]}/#{s}">{e(l["short"])}</a>' for l in ls) + "</nav>"
                + '<p class="ls-fine">No chapter verdict yet: Raja has not read this one. Books he has read show which chapters to read, skim or skip.</p></section>'
                + simh + signup(f"list-{ls[0]['slug']}", "Email me when this list changes", f"When the {ls[0]['short'].lower()} list changes, The Useful Life links it. Plus 2 book lists a week.", "Email me"))
        # What else the same creators recommend right now (any book they named in the window), most-named first
        names = {r["pslug"] for r in rr}
        others = {}
        for ep in RECS.get("episodes", []):
            if ep["date"][:10] < SINCE.isoformat(): continue
            for x in ep["books"]:
                ps = slugify(x.get("person") or ep.get("channel") or "")
                if ps not in names or ALIAS.get(norm(x["title"])) == s or len(x["title"]) > 60: continue
                if re.search(r"\b(bible|gita|quran|koran|torah|scripture)\b", x["title"], re.I): continue  # no religious texts (SB-34 spirit)
                k = ALIAS.get(norm(x["title"])) or norm(x["title"])
                o = others.setdefault(k, {"t": BOOKS[k]["t"] if k in BOOKS else x["title"], "by": BOOKS[k]["by"] if k in BOOKS else (x.get("author") or ""), "who": set()})
                o["who"].add(next(r["person"] for r in rr if r["pslug"] == ps))  # 1 spelling per creator (Björn / Bjorn)
        others = sorted(others.items(), key=lambda kv: (-len(kv[1]["who"]), kv[1]["t"]))[:8]
        def olink(k, o):
            u = page_url(k) if k in BOOKS else None
            t = f'<a href="{u}">{e(o["t"])}</a>' if u else e(o["t"])
            return f'<li>{t}{(" by " + e(o["by"])) if o["by"] else ""}, named by {e(", ".join(sorted(o["who"])))}</li>'
        alsoh = (f'<section class="ls-sec"><h2>Other books the same creators named recently</h2><ul class="ls-also">{"".join(olink(k, o) for k, o in others)}</ul></section>') if others else ""
        who = ", ".join(f'{r["person"]} ({nice(r["date"])})' for r in rr)
        bfaq = [(f'Who recommended {b["t"]} recently?', [f'{r["person"]}, {nice(r["date"])}' for r in rr]),
                (f'Is {b["t"]} worth reading in 2027?', f'{len(rr)} creators named it on video in the last {CFG["window_days"]} days. Press play next to each name to hear why in their words, then decide.'),
                ("Where does this page come from?", "We note the books creators recommend on video, with the moment they say it. Creators are named because of what they said. None of them endorses this page.")]
        body += alsoh + '<section class="ls-sec"><h2>Questions</h2>' + "".join(f'<details class="card ls-faq"><summary><b>{e(q)}</b></summary>' + (("<ul>" + "".join(f"<li>{e(x)}</li>" for x in a) + "</ul>") if isinstance(a, list) else f"<p>{e(a)}</p>") + "</details>" for q, a in bfaq) + "</section>"
        ld = [{"@type": "Book", "name": b["t"], "author": {"@type": "Person", "name": b["by"]}, "url": BASE + path, **({"datePublished": str(y)} if y else {}), "image": f"{BASE}/library/img/covers/{s}.webp"},
              {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ". ".join(a) + "." if isinstance(a, list) else a}} for q, a in bfaq]}]
        write(path, shell(path, f'{b["t"]} by {b["by"]}: why creators recommend it now | The Useful Library',
                          f'{len(rr)} creators recommended {b["t"]} since {nice(SINCE)}. What each one said, with the moment in their video, plus where to get the book and audiobook.',
                          body, [("Library", "/library/"), ("Books", "/library/books/"), (b["t"], path)], ld))

    # ---- sitemap
    sm = os.path.join(ROOT, "sitemap.xml"); s0 = open(sm).read(); add = ""
    for p in written:
        if f"<loc>{BASE}{p}</loc>" not in s0: add += f"  <url><loc>{BASE}{p}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n"
    if add: open(sm, "w").write(s0.replace("</urlset>", add + "</urlset>"))
    print(f"lists: {len(built)} ({', '.join(f'{k} {len(v[1])}' for k, v in built.items())}) | book pages made: {sum(1 for p in written if p.startswith('/library/books/'))} | sitemap +{add.count('<url>')}")
    return built

if __name__ == "__main__":
    main()
