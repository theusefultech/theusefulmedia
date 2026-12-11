#!/usr/bin/env python3
"""New books on The Useful Library (plans/library-now.md, Raja "A" 10 Dec 2026, style frames approved "A").
Free, no Claude. Reads library/data/radar.json (verified 2025-26 nonfiction) and library/data/recs.json, builds:
  /library/new/<book>/      who is talking about it: every podcast and creator mention, newest first, linked to the source
  /library/new/             every verified new book, most recently named first
  /library/this-week/       new books named in the last 30 days, ranked by how many voices, + older books named this week
  /library/new/<yyyy-mm>/   the month's page: new books named this month
Rules: facts only from 2 agreeing sources (release date: Apple Books + Open Library year). Each mention line is the
transcript engine's own summary or the episode's title, never invented. Politics is left out (Library = useful books).
Covers: Apple Books artwork, saved as WebP under library/img/new/. Usage: python3 scripts/build_new_books.py [--today YYYY-MM-DD]
"""
import datetime, io, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from library_kit import C, E, BASE, L, go, lead  # noqa: E402

TODAY = datetime.date.today()
if "--today" in sys.argv: TODAY = datetime.date.fromisoformat(sys.argv[sys.argv.index("--today") + 1])
D = os.path.join(L, "data")
POL = {"Political Science", "Politics & Current Events", "Public Administration", "Cookbooks, Food & Wine", "Special Diet Cookbooks", "Humor", "True Crime"}
FIT = {"Self-Improvement", "Psychology", "Business & Personal Finance", "Personal Finance", "Investing", "Careers", "Management & Leadership",
       "Small Business & Entrepreneurship", "Science & Nature", "Computers & Internet", "Spirituality", "Philosophy", "Health, Mind & Body",
       "Mathematics", "Family & Relationships", "Parenting", "Finance"}  # The Library = books that help you live and work better
# Hand-checked exceptions to the category filter, each with the reason (L-131, 11 Dec 2026).
ALLOW = {"the-new-dark-ages": "about the decline of reading; Apple also files it under politics"}
DASH = lambda t: re.sub(r"\s*[\u2014\u2013]\s*", ", ", t)
IMG = os.path.join(L, "img", "new")
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
nice = lambda d: f"{int(d[8:10])} {MON[int(d[5:7]) - 1]} {d[:4]}"
short = lambda d: f"{int(d[8:10])} {MON[int(d[5:7]) - 1]}"
CSS_PATH = "/library/new/new.css"


def load(n, empty):
    try: return json.load(open(os.path.join(D, n)))
    except Exception: return empty


def cover(b):
    """Apple Books artwork as WebP. Returns the site path, or '' when there is none."""
    os.makedirs(IMG, exist_ok=True)
    f = os.path.join(IMG, b["slug"] + ".webp")
    if not os.path.exists(f) and b.get("apple_art"):
        try:
            from PIL import Image
            raw = urllib.request.urlopen(urllib.request.Request(b["apple_art"].replace("600x600bb", "400x600bb"), headers={"user-agent": "Mozilla/5.0"}), timeout=30).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            if im.width > 400: im = im.resize((400, round(im.height * 400 / im.width)))
            im.save(f, "WEBP", quality=82)
        except Exception as e:
            print("cover failed:", b["slug"], e)
    return f"/library/img/new/{b['slug']}.webp" if os.path.exists(f) else ""


def who(m): return m.get("creator") or m["show"]


def line(m):
    if m.get("via") == "transcript" and m.get("context"): return DASH(m["context"]).rstrip(".") + "."
    if m.get("episode"): return "Episode: " + DASH(m["episode"])
    return "Named in the show notes."


def cta(m):
    ts = int(m.get("ts") or 0)
    if "youtube.com" in m.get("url", ""): return f"Watch at {ts // 3600}:{ts % 3600 // 60:02d}:{ts % 60:02d}" if ts >= 3600 else f"Watch at {ts // 60}:{ts % 60:02d}"
    return "Listen"


PLAY = '<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="M2 1l9 5-9 5z" fill="currentColor"/></svg>'


def crumbs(*items):
    li = "".join(f'<li><a href="{u}">{E(t)}</a></li>' if u else f'<li aria-current="page">{E(t)}</li>' for t, u in items)
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{li}</ol></nav>'


def head(title, desc, path, ld, og="/library/og.png"):
    import hashlib
    v = hashlib.md5(open(os.path.join(L, "new", "new.css"), "rb").read()).hexdigest()[:8]
    h = C.head_for(title, desc, path, {"@context": "__LD__"}, og).replace(json.dumps({"@context": "__LD__"}), json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"))
    return h + f'<link rel="stylesheet" href="{CSS_PATH}?v={v}">\n'


def write(path, html):
    d = os.path.join(L, path.strip("/").split("library/", 1)[1]) if path != "/library/" else L
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)


def card(b, sub):
    c = b["cover"]
    img = f'<img src="{c}" alt="{E(b["title"])} cover" width="64" height="96" loading="lazy">' if c else '<span class="nb-nc" aria-hidden="true"></span>'
    return f'<a class="nb-card" href="/library/new/{b["slug"]}/">{img}<span><b>{E(b["title"])}</b><small>{E(", ".join(b["authors"]))}</small><em>{E(sub)}</em></span></a>'


AW = load("awards_2026.json", {})
NAMES = {"mind": "mind and meaning", "health": "health and the body", "work": "work, money and tech", "science": "science and big ideas"}


def vote(b):
    k = next((k for k, v in AW.items() if k != "year" and b["slug"] in v), None)
    if not k or TODAY.isoformat() > "2026-12-31": return ""
    return (f'<a class="card lift" style="padding:16px 20px;text-decoration:none;color:var(--text);display:flex;gap:14px;align-items:center;max-width:720px" href="/library/awards/2026/?utm_source=new-book#{k}">'
            f'<span style="font-size:28px" aria-hidden="true">🏆</span><span><b>{E(b["title"])} is up for Book of the Year 2026</b><br>'
            f'<small style="color:var(--muted)">And for the best new book on {NAMES[k]}. Vote in the Library Awards until 31 Dec.</small></span></a>')


# Raja's verdict (plan library-now.md item 5, L-131): 5 lettered questions he answers in about 2 minutes for a new book he has read.
# His answers live in library/data/new_verdicts.json as {"<slug>": {"read": "YYYY-MM-DD", "a": "ABACA", "note": "his own words, optional"}}.
# Nothing shows for a book until he has answered. Never written for him.
VQ = [("Worth your time?", ["Read all of it", "Read the parts that fit you", "Skim it", "Skip it"]),
      ("Who is it for?", ["Anyone", "New to the topic", "Already into the topic", "Fans of the author"]),
      ("Did it change what you do?", ["I changed a habit", "It changed how I think", "Nice to know", "No"]),
      ("How does it read?", ["Hard to put down", "Steady", "Slow in places", "A slog"]),
      ("Could it have been an article?", ["No, it needs the length", "Some chapters repeat", "Yes, mostly 1 idea"])]
VERDICTS = load("new_verdicts.json", {})
VSTARS = {"A": 5, "B": 4, "C": 3, "D": 2}


def verdict(b):
    v = VERDICTS.get(b["slug"]) or {}
    a = str(v.get("a", "")).upper()
    if len(a) != len(VQ) or any(c not in "ABCD"[:len(VQ[i][1])] for i, c in enumerate(a)): return "", None
    rows = "".join(f'<li><span>{E(q)}</span><b>{E(opts["ABCD".index(a[i])])}</b></li>' for i, (q, opts) in enumerate(VQ))
    note = f'<p class="nb-vnote">{E(DASH(v["note"]))}</p>' if v.get("note") else ""
    html = (f'<section class="nb-verdict card" data-visual aria-labelledby="vd-h"><h2 id="vd-h">Raja read it</h2>'
            f'<p class="nb-note">Raja runs The Useful Library and reads about 70 books a year. He finished this one on {nice(v["read"]) if v.get("read") else "his own copy"}. His answers, not a summary:</p>'
            f'<ol class="nb-vq">{rows}</ol>{note}</section>')
    review = {"@type": "Review", "author": {"@type": "Person", "name": "Raja"}, "reviewRating": {"@type": "Rating", "ratingValue": VSTARS[a[0]], "bestRating": 5, "worstRating": 1},
              "reviewBody": VQ[0][1]["ABCD".index(a[0])] + ". " + VQ[2][1]["ABCD".index(a[2])] + "."}
    return html, review


def book_page(b, related):
    ms = sorted(b["mentions"], key=lambda m: m["date"], reverse=True)
    shows = sorted({who(m) for m in ms})
    first = min(m["date"] for m in ms)
    path = f"/library/new/{b['slug']}/"
    au = ", ".join(b["authors"])
    title = f"{b['title']} by {au}: who is talking about it"
    desc = f"{b['title']} by {au}, out {nice(b['published'])}. Every podcast and creator who named it, newest first, with a link to the moment: {', '.join(shows[:3])}{' and more' if len(shows) > 3 else ''}."
    rel, rd = b["published"], b["published"]
    book_ld = {"@type": "Book", "name": b["title"], "author": [{"@type": "Person", "name": a} for a in b["authors"]], "datePublished": rd, "url": BASE + path}
    if b.get("isbn13"): book_ld["isbn"] = b["isbn13"]
    if b["cover"]: book_ld["image"] = BASE + b["cover"]
    vhtml, vreview = verdict(b)
    if vreview: book_ld["review"] = vreview
    faq = [(f"When did {b['title']} come out?", f"{nice(rd)}."),
           (f"Who is talking about {b['title']}?", f"{', '.join(shows)}. {len(ms)} {'mention' if len(ms) == 1 else 'mentions'} since {nice(first)}.")]
    # Reading time from the page count (L-131): average adult nonfiction speed, 275 words a page, as on the Reading Clock.
    pg = int(b.get("pages") or 0)
    rmin = round(pg * 275 / 238) if pg >= 60 else 0
    hm = lambda m: (f"{m // 60} hours" if m % 60 < 8 else f"{m // 60} h {m % 60} min") if m >= 60 else f"{m} min"
    if rmin:
        faq.append((f"How long does it take to read {b['title']}?", f"About {hm(rmin)} for the {pg}-page edition, at the adult average of 238 words a minute. At 20 minutes a day that is {-(-rmin // 20)} days."))
    rt = (f'<section class="nb-rt card" data-visual data-proof="tool" data-pages="{pg}" aria-labelledby="rt-h"><svg class="nb-rt-clock" width="56" height="56" viewBox="0 0 56 56" aria-hidden="true"><circle cx="28" cy="28" r="24" fill="none" stroke="currentColor" stroke-width="3"/><path d="M28 14v14l9 6" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>'
          f'<div><h2 id="rt-h">How long it takes to read</h2><p>About <b>{hm(rmin)}</b> for the {pg}-page edition at the adult average of 238 words a minute. At 20 minutes a day, that is <b>{-(-rmin // 20)} days</b>.</p>'
          f'<p class="nb-rt-you" data-rt-you hidden></p><a class="nb-t" href="/library/reading-speed-test/?utm_source=new-book&amp;utm_content={b["slug"]}">Test your own speed in 60 seconds</a></div></section>') if rmin else ""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": BASE + path, "url": BASE + path, "name": title, "description": desc, "dateModified": TODAY.isoformat(), "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}, "about": book_ld},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": "New books", "item": BASE + "/library/new/"}, {"@type": "ListItem", "position": 3, "name": b["title"], "item": BASE + path}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    rows = ""
    for i, m in enumerate(ms):
        src = f'<a class="nb-t" href="{E(m["url"], quote=True)}" rel="noopener">{PLAY} {cta(m)}</a>' if m.get("url") else ""
        rows += (f'<li{" class=nb-more" if i >= 6 else ""}><div class="nb-d"><b>{MON[int(m["date"][5:7]) - 1].upper()}</b><span>{int(m["date"][8:10])}</span></div>'
                 f'<div><div class="nb-who">{E(who(m))}{(" · " + E(m["show"])) if m.get("creator") and m["show"] != m["creator"] and not m["show"].startswith("@") else ""}</div><p class="nb-say">{E(line(m))}</p>{src}</div></li>')
    more = f'<button class="btn btn-line nb-all" type="button" data-nb-all>Show all {len(ms)}</button>' if len(ms) > 6 else ""
    img = f'<img src="{b["cover"]}" alt="{E(b["title"])} cover" width="132" height="198">' if b["cover"] else f'<span class="nb-nc nb-big" aria-hidden="true">{E(b["title"])}</span>'
    m3, d3, y3 = MON[int(rd[5:7]) - 1].upper(), int(rd[8:10]), rd[:4]
    rel_cards = "".join(card(r, f"Out {nice(r['published'])}") for r in related)
    cats = " · ".join([c for c in b.get("categories", []) if c not in ("Books", "Nonfiction")][:2])
    main = f'''<main id="main" class="wrap nb">
{crumbs(("Library", "/library/"), ("New books", "/library/new/"), (b["title"], None))}
<section class="nb-hero" data-visual><div class="nb-shelf rise">{img}</div>
<div><h1 class="rise d1">{E(b["title"])}</h1>{('<p class="nb-sub">' + E(DASH(b["subtitle"])) + "</p>") if b.get("subtitle") else ""}<p class="nb-by rise d2">{E(au)}</p>{('<p class="nb-cat">' + E(cats) + "</p>") if cats else ""}</div></section>
<div class="nb-facts" data-released="{rd}"><div class="nb-cal" aria-label="Released {nice(rd)}"><b>{m3}</b><span>{d3}</span><i>{y3}</i></div>
<div class="nb-fact">Voices<b>{len(shows)}</b></div><div class="nb-fact">First named<b>{short(first)}</b></div></div>
<div class="nb-count"><div class="nb-n">{len(ms)}</div><p>{"time" if len(ms) == 1 else "times"} a podcast or creator we follow named it since {nice(first)}. Newest first below.</p></div>
<section class="nb-tour"><h2>Who is talking about it</h2><ol class="nb-tl" data-nb-tl>{rows}</ol>{more}
<p class="nb-note">Lines come from the episode title or from what was said on the show. Tap through to hear it from them.</p></section>
{vhtml}
{rt}
<section class="nb-buy"><h2>Get it</h2><div class="nb-row2"><a class="btn btn-ink" href="{go(b["title"], au)}?s=library-new" rel="sponsored nofollow">Amazon</a>{('<a class="btn btn-line" href="' + b["apple_url"] + '" rel="noopener">Apple Books</a>') if b.get("apple_url") else ""}</div>
<p class="nb-note">As an Amazon Associate, The Useful Library earns from qualifying purchases.</p></section>
{vote(b)}
<section class="nb-faq"><h2 class="nb-h2">Questions</h2>{"".join(f'<details><summary>{E(q)}</summary><p>{E(x)}</p></details>' for q, x in faq)}</section>
{('<section><h2 class="nb-h2">More new books like this</h2><div class="nb-grid">' + rel_cards + "</div></section>") if rel_cards else ""}
{lead("new-" + b["slug"], "New nonfiction, every Monday")}
'''
    js = ('<script>(function(){var e=document.querySelector("[data-rt-you]"),s=document.querySelector("[data-pages]");if(!e||!s)return;var d;try{d=JSON.parse(localStorage.getItem("lib:clock")||"null")}catch(x){}'
          'if(!d||!d.wpm)return;var w=Math.max(80,Math.round(d.wpm*(d.comp==null?3:d.comp)/3)),m=Math.round(+s.getAttribute("data-pages")*275/w),n=d.mins||20;'
          'e.textContent="At your Reading Clock speed of "+w+" words a minute: about "+(m>=60?Math.floor(m/60)+" h "+(m%60)+" min":m+" min")+", or "+Math.ceil(m/n)+" days at "+n+" minutes a day.";e.hidden=false})()</script>')
    js += '<script>document.querySelectorAll("[data-nb-all]").forEach(function(b){b.addEventListener("click",function(){document.querySelectorAll(".nb-more").forEach(function(l){l.classList.remove("nb-more")});b.remove()})})</script>'
    write(path, head(title + " · The Useful Library", desc, path, ld) + "</head>" + C.body_top + main + "</main>" + js + C.foot)


def list_page(path, h1, title, desc, lede, items, sub, crumb, extra=""):
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": BASE + path, "url": BASE + path, "name": title, "description": desc, "dateModified": TODAY.isoformat(), "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + f"/library/new/{b['slug']}/", "item": {"@type": "Book", "name": b["title"], "author": [{"@type": "Person", "name": a} for a in b["authors"]], "datePublished": b["published"]}} for i, b in enumerate(items[:50])]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t, "item": BASE + u} for i, (t, u) in enumerate(crumb)]}]}
    mx = max([sub(b)[1] for b in items] + [1])
    covers = [b for b in items if b["cover"]][:7]
    fan = "".join(f'<img src="{b["cover"]}" alt="" width="90" height="135" style="--i:{i}">' for i, b in enumerate(covers))
    lis = "".join(f'<li>{card(b, sub(b)[0])}</li>' for b in items)
    cr = [(t, u) for t, u in crumb[:-1]] + [(crumb[-1][0], None)]
    main = f'''<main id="main" class="wrap nb">
{crumbs(*cr)}
<section class="nb-list-hero"><div class="nb-fan rise" data-visual aria-hidden="true">{fan}</div><h1 class="rise d1">{E(h1)}</h1><p class="lede rise d2">{E(lede)}</p></section>
{extra}
<ol class="nb-list">{lis}</ol>
{lead("new-books", "New nonfiction, every Monday")}
'''
    write(path, head(title + " · The Useful Library", desc, path, ld) + "</head>" + C.body_top + main + "</main>" + C.foot)


def main():
    radar, recs = load("radar.json", {"books": {}}), load("recs.json", {"people": []})
    blocked = load("radar_blocked.json", {}).get("blocked", {})
    books = []
    for slug, b in radar.get("books", {}).items():
        cats = set(b.get("categories", []))
        if slug in blocked or (POL & cats and slug not in ALLOW) or not (FIT & cats or slug in ALLOW) or not b.get("mentions"): continue
        if not b.get("published") or b["published"][:4] not in ("2025", "2026"): continue
        b = dict(b, slug=slug)
        b["cover"] = cover(b)
        b["last"] = max(m["date"] for m in b["mentions"])
        books.append(b)
    books.sort(key=lambda b: (b["last"], b["title"]), reverse=True)
    for b in books:
        cats = set(b.get("categories", [])) - {"Books", "Nonfiction"}
        rel = sorted([o for o in books if o is not b and cats & set(o.get("categories", []))], key=lambda o: -len(o["mentions"]))[:3]
        book_page(b, rel)
    # hub
    list_page("/library/new/", "New nonfiction books", "New nonfiction books of 2025 and 2026, and who is talking about them",
              f"{len(books)} new nonfiction books from 2025 and 2026 that podcasts and creators are naming, most recently named first, each with every mention linked.",
              f"{len(books)} nonfiction books out in 2025 or 2026 that podcasts and creators named. Each one checked against Apple Books and Open Library. Most recently named first.",
              books, lambda b: (f"Named {short(b['last'])} · {len(b['mentions'])} {'mention' if len(b['mentions']) == 1 else 'mentions'}", len(b["mentions"])),
              [("Library", "/library/"), ("New books", "/library/new/")],
              '<p class="nb-links"><a class="btn btn-line" href="/library/this-week/">This week</a> <a class="btn btn-line" href="/library/new/' + TODAY.strftime("%Y-%m") + '/">' + MON[TODAY.month - 1] + " " + str(TODAY.year) + "</a></p>")
    # this week: last 30 days, ranked by voices
    s30 = (TODAY - datetime.timedelta(days=29)).isoformat(); s7 = (TODAY - datetime.timedelta(days=6)).isoformat()
    wk = []
    for b in books:
        ms = [m for m in b["mentions"] if s30 <= m["date"] <= TODAY.isoformat()]
        if ms: wk.append(dict(b, v=len({who(m) for m in ms}), w7=sum(1 for m in ms if m["date"] >= s7), names=sorted({who(m) for m in ms})))
    wk.sort(key=lambda b: (-b["v"], -b["w7"], b["title"]))
    mx = max([b["v"] for b in wk] + [1])
    COL = ["#2F6B4F", "#8A4B2F", "#2F4F6B", "#6B2F5A", "#B8913A", "#4E8A6C", "#3C4A43", "#7A5C2E"]
    rack = "".join(f'<div class="nb-sp" style="height:{int(60 + 160 * b["v"] / mx)}px;background:{COL[i % len(COL)]};--i:{i}" title="{E(b["title"])}: {b["v"]}"><em>{E(b["title"])}</em></div>' for i, b in enumerate(wk[:8]))
    still = ""
    week = load("week.json", {})
    if week.get("still"):
        from library_kit import cov  # classics already in the Library have covers there
        tiles = []
        for r in week["still"][:6]:
            sl = re.sub(r"[^a-z0-9]+", "-", r["title"].lower()).strip("-")
            img = os.path.join(L, "img", "covers", sl + ".webp")
            src = f"/library/img/covers/{sl}.webp" if os.path.exists(img) else ""
            href = f"/library/books/{sl}/" if os.path.exists(os.path.join(L, "books", sl, "index.html")) else go(r["title"], r.get("author") or "")
            tiles.append(f'<a href="{href}">{("<img src=" + chr(34) + src + chr(34) + " alt=" + chr(34) + chr(34) + " width=76 height=114>") if src else "<span class=nb-nc></span>"}{E(r["title"])}<b>{r["n"]} {"voice" if r["n"] == 1 else "voices"}</b></a>')
        still = f'<section><h2 class="nb-h2">Older books named this week</h2><div class="nb-still">{"".join(tiles)}</div></section>'
    extra = (f'<div class="nb-rack" role="img" aria-label="How many podcasts and creators named each book in the last 30 days">{rack}</div>'
             f'<p class="nb-note">Spine height = how many different podcasts and creators named it in the last 30 days.</p>') if wk else '<p class="nb-note">No new books were named in the last 30 days. The list comes back as soon as one is.</p>'
    list_page("/library/this-week/", "New nonfiction books people are talking about", "New nonfiction books this week: what podcasts and creators are recommending",
              f"New nonfiction books podcasts and creators named in the last 30 days, ranked by how many of them named each one. Updated every day. Week of {nice(s7)}.",
              f"Books out in 2025 or 2026 that podcasts and creators named in the last 30 days, most voices first. Every one checked against Apple Books and Open Library. Updated every day.",
              wk, lambda b: (f"Named by {b['names'][0]}" + (f" and {b['v'] - 1} more" if b["v"] > 1 else ""), b["v"]),
              [("Library", "/library/"), ("This week", "/library/this-week/")], extra + still)
    # month page
    ym = TODAY.strftime("%Y-%m"); mname = f"{['January','February','March','April','May','June','July','August','September','October','November','December'][TODAY.month - 1]} {TODAY.year}"
    mo = [b for b in books if any(m["date"].startswith(ym) for m in b["mentions"])]
    list_page(f"/library/new/{ym}/", f"New nonfiction books, {mname}", f"New nonfiction books {mname}: what podcasts and creators are naming",
              f"New nonfiction books from 2025 and 2026 that podcasts and creators named in {mname}, with every mention linked. {len(mo)} so far.",
              f"Nonfiction books out in 2025 or 2026 that podcasts and creators named in {mname}. {len(mo)} so far, updated every day this month.",
              mo, lambda b: (f"Out {nice(b['published'])}", 1), [("Library", "/library/"), ("New books", "/library/new/"), (mname, f"/library/new/{ym}/")])
    json.dump({"updated": TODAY.isoformat(), "books": len(books), "this_week": len(wk), "month": len(mo)}, open(os.path.join(D, "new_books.json"), "w"))
    print(f"new books: {len(books)} pages, this week {len(wk)}, {mname} {len(mo)}")


if __name__ == "__main__":
    main()
