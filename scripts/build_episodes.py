"""Episode shelves for The Useful Library (Library parity row 8, Raja, 10 Dec 2026), like the podcast and YouTube
stacks on The Useful Apps. "Books mentioned on <show>": every episode with the books named in it, newest first,
from the YouTube transcript engine (library/data/recs.json "episodes", pulled daily by library_recs_pull.py).
New episodes land the day the engine transcribes them (the Mac fetches each show's RSS feed; pods.py LIBRARY_SHOWS).
Search demand (Google autocomplete, 10 Dec 2026): "books mentioned on joe rogan", "books mentioned on shawn ryan show",
"books mentioned on the rest is history", "huberman book recommendations", "tim ferriss book recommendations",
"diary of a ceo book recommendations".
Facts only: titles and authors as the engine read them, a short paraphrase of what was said, the moment in the video.
Covers: Open Library, only on an exact title (and author) match, English edition first, no blank scans
(10 Dec 2026: 8 wrong or blank covers set to 0 by hand after a look at all 55; set a key to 0 in covers.json to block one), cached in library/img/ext/ (library/data/covers.json).
A show page needs 3+ books. Usage: python3 scripts/build_episodes.py [--no-covers]"""
import os, sys, re, json, html, datetime, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from library_kit import C, B, E, BASE, L, cov, ver, slugify, go

SHOWS = [  # slug, full name, short name, channel names in the engine
 ("joe-rogan", "The Joe Rogan Experience", "Joe Rogan", ["The Joe Rogan Experience", "@joerogan", "PowerfulJRE", "@PowerfulJRE", "JRE Clips", "@JREClips"]),
 ("shawn-ryan-show", "Shawn Ryan Show", "Shawn Ryan Show", ["Shawn Ryan Show", "@ShawnRyanShow"]),
 ("the-rest-is-history", "The Rest Is History", "The Rest Is History", ["The Rest Is History", "@TheRestIsHistory", "@restishistorypod"]),
 ("huberman-lab", "Huberman Lab", "Huberman Lab", ["Huberman Lab", "@hubermanlab"]),
 ("tim-ferriss", "The Tim Ferriss Show", "Tim Ferriss", ["The Tim Ferriss Show", "@timferriss"]),
 ("diary-of-a-ceo", "The Diary Of A CEO", "Diary of a CEO", ["The Diary Of A CEO with Steven Bartlett", "@TheDiaryOfACEO"]),
 ("my-first-million", "My First Million", "My First Million", ["My First Million", "@MyFirstMillionPod"]),
 ("lex-fridman", "Lex Fridman Podcast", "Lex Fridman", ["Lex Fridman Podcast", "@lexfridman"]),
]
MIN_BOOKS = 3
DATA = json.load(open(os.path.join(L, "data", "recs.json")))
# no em dashes in page text (check_static.py): "#892: Jason Fried — The Case..." becomes "#892: Jason Fried: The Case..."
_dash = lambda t: re.sub(r"\s*[—–]\s*", ": ", t) if isinstance(t, str) else t
for _e in DATA.get("episodes", []):
    _e["title"] = _dash(_e.get("title"))
    for _b in _e.get("books", []): _b["note"] = _dash(_b.get("note"))
CV = os.path.join(L, "data", "covers.json")
covers = json.load(open(CV)) if os.path.exists(CV) else {}
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()
OWN = {norm(b["t"]): s for s, b in B.items()}
mmss = lambda t: (f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}")
def nice(d): x = datetime.date.fromisoformat(d); return f"{x.day} {x.strftime('%b %Y')}"
def key_title(t):  # same episode on YouTube and as a podcast: "#890: X / Guest" vs "X"
    t = re.sub(r"^#\d+\s*[:.-]\s*", "", t or ""); t = re.split(r"\s+/\s+", t)[0]
    return norm(t)[:48]

def cover_for(b):
    """Library cover if the Library has the book, else a cached Open Library cover on an exact match, else None."""
    s = OWN.get(norm(b["title"]))
    if s: return cov(s), f"/library/books/{s}/?utm_source=episodes", s
    k = slugify(b["title"] + " " + (b["author"] or ""))[:80]
    c = covers.get(k)
    if c is None and "--no-covers" not in sys.argv:
        c = covers[k] = fetch_cover(b, k)
    return ((f"/library/img/ext/{k}.webp?v={ver('library/img/ext/' + k + '.webp')}" if c else None), None, None)

def fetch_cover(b, k):
    try:
        q = {"title": b["title"], "limit": 3, "lang": "en", "fields": "title,author_name,cover_i"}
        if b["author"]: q["author"] = b["author"]
        r = json.load(urllib.request.urlopen(urllib.request.Request("https://openlibrary.org/search.json?" + urllib.parse.urlencode(q), headers={"user-agent": "useful-library/1 (theusefulmedia.com)"}), timeout=20))
        for d in r.get("docs", []):
            if norm(d.get("title")) != norm(b["title"]) or not d.get("cover_i"): continue
            if b["author"] and not any(norm(b["author"]).split()[-1] in norm(a) for a in d.get("author_name", [])): continue
            raw = urllib.request.urlopen(urllib.request.Request(f"https://covers.openlibrary.org/b/id/{d['cover_i']}-M.jpg", headers={"user-agent": "useful-library/1"}), timeout=30).read()
            if len(raw) < 3000: return 0
            from PIL import Image; import io
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            if im.width < 120 or im.height < im.width: return 0  # not a real cover
            from PIL import ImageStat
            if max(ImageStat.Stat(im.convert("L")).stddev) < 28: return 0  # blank or faded library scan, not a printed cover
            im.thumbnail((200, 300)); os.makedirs(os.path.join(L, "img", "ext"), exist_ok=True)
            im.save(os.path.join(L, "img", "ext", k + ".webp"), "WEBP", quality=82)
            return d["cover_i"]
        return 0
    except Exception as e:
        print("cover miss", b["title"], e); return None  # retry next run

def episodes_for(names):
    eps = [e for e in DATA.get("episodes", []) if e["channel"] in names and e.get("title") and len(e["books"]) >= 1]
    merged = {}
    for e in sorted(eps, key=lambda e: (e["id"].startswith("pod-"), e["date"])):  # YouTube first: its moments link
        k = key_title(e["title"])
        if k in merged:
            m = merged[k]; seen = {norm(b["title"]) for b in m["books"]}
            m["books"] += [dict(b, ts=0) if e["id"].startswith("pod-") else b for b in e["books"] if norm(b["title"]) not in seen]
            m["date"] = min(m["date"], e["date"])
        else:
            merged[k] = dict(e, books=list(e["books"]))
    return sorted(merged.values(), key=lambda e: e["date"], reverse=True)

def link(e, b):
    if e["id"].startswith("pod-") or not b["ts"]: return None
    return f"https://www.youtube.com/watch?v={e['id']}&amp;t={int(b['ts'])}s"

SWAP = [(r"\breally\s+", ""), (r"\bharnessing\b", "using"), (r"\bharnessed\b", "used"), (r"\bharnesses\b", "uses"), (r"\bharness\b", "use"), (r"\bexcited to\b", "keen to"), (r"\bcan help\b", "helps"), (r";\s+(\w)", None)]
def clean_note(t):
    """Engine notes are our paraphrases: keep them free of the banned words (docs/ai-slop-banned.md)."""
    for a, b in SWAP:
        t = re.sub(a, (lambda m: ". " + m.group(1).upper()) if b is None else b, t, flags=re.I)
    return t

def book_row(e, b, i):
    img, own, s = cover_for(b)
    by = f' <small>by {E(b["author"])}</small>' if b["author"] else ""
    who = f'{E(b["person"])}: ' if b["person"] else ""
    at = link(e, b)
    moment = f' <a class="ep-at" href="{at}" rel="nofollow noopener" target="_blank">at {mmss(int(b["ts"]))}</a>' if at else ""
    pic = f'<img src="{img}" alt="" width="52" height="78" loading="lazy">' if img else f'<span class="ep-nocov" aria-hidden="true">{E(b["title"][:1].upper())}</span>'
    buy = f'<a class="ep-buy" href="{own}">Which chapters to read</a>' if own else f'<a class="ep-buy" href="{go(b["title"], b["author"] or "book")}" rel="sponsored nofollow">Get it</a>'
    return f'<li style="--i:{i}">{pic}<div><b>{E(b["title"])}</b>{by}<p>{who}{E(clean_note(b["note"]))}{moment}</p>{buy}</div></li>'

def minis(eps):
    cs = [c for e in eps for b in e["books"] for c in [cover_for(b)[0]] if c][:3]
    return '<span class="cv-mini bl-mini">' + "".join(f'<img src="{c}" alt="" width="40" height="60" loading="lazy">' for c in cs) + "</span>" if cs else ""
EPS = {}

def show_page(slug, name, short, eps):
    path = f"/library/episodes/{slug}/"
    nb = sum(len(e["books"]) for e in eps)
    title = f"Books mentioned on {short}: every episode, updated daily · The Useful Library"
    desc = f"{nb} books mentioned on {name} across {len(eps)} episode{'s' if len(eps) != 1 else ''}, with who mentioned each one and what they said. Newest: {eps[0]['title'][:90]}."[:300]
    covers_top = [cover_for(b)[0] for e in eps for b in e["books"] if cover_for(b)[0]][:4]
    art = "".join(f'<img src="{c}" alt="" width="96" height="144" style="--r:{r}deg">' for c, r in zip(covers_top, (-7, -2, 3, 8)))
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "url": BASE + path, "name": f"Books mentioned on {name}", "dateModified": eps[0]["date"], "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Book", "name": b["title"], **({"author": {"@type": "Person", "name": b["author"]}} if b["author"] else {})}}
                                                  for i, b in enumerate([b for e in eps for b in e["books"]][:100])]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": "Episode shelves", "item": BASE + "/library/episodes/"}, {"@type": "ListItem", "position": 3, "name": name}]}]}
    blocks = "".join(f'''<section class="card ep" id="ep-{slugify(key_title(e["title"]))[:50]}" aria-labelledby="h-{i}">
<p class="ep-d">{nice(e["date"])} · {len(e["books"])} book{"s" if len(e["books"]) != 1 else ""}</p><h2 id="h-{i}">{E(e["title"])}</h2>
<ol class="ep-books">{"".join(book_row(e, b, j) for j, b in enumerate(e["books"]))}</ol></section>''' for i, e in enumerate(eps))
    others = [s for s in built if s[0] != slug]
    main = f'''<main id="main" class="wrap ep-page" data-proof="measured">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li><a href="/library/episodes/">Episode shelves</a></li><li aria-current="page">{E(short)}</li></ol></nav>
<section class="ep-hero"><div><h1 class="rise">Books mentioned on {E(name)}</h1>
<p class="lede rise d1">Every book named on the show, episode by episode, with who said it and what they said. A new episode lands here the day it&#39;s transcribed.</p>
<p class="ep-meta rise d2"><b>{nb}</b> books · <b>{len(eps)}</b> episode{"s" if len(eps) != 1 else ""} · updated {nice(DATA["updated"])}</p></div>
<div class="ep-art rise d1" data-visual aria-hidden="true">{art}</div></section>
{blocks}
<p class="ep-src"><!-- proof: measured --> Found by The Useful Library&#39;s transcript engine, which reads each episode and notes every book by name. Notes are short paraphrases, never quotes. Spotted a wrong title? <a href="/contact/">Tell us</a>.</p>
{f'<section aria-labelledby="epo-h"><h2 id="epo-h" style="font-size:28px">More shows</h2><div class="cv-list">' + "".join(f'<a class="cv-card lift" href="/library/episodes/{s}/">{minis(EPS[s])}<span><b>Books mentioned on {E(sh)}</b><small>{n} books</small></span></a>' for s, _, sh, n in others) + "</div></section>" if others else ""}
'''
    h = C.head_for(title, desc, path, ld, "/library/og/episodes.png") + f'<link rel="stylesheet" href="/library/episodes/episodes.css?v={ver("library/episodes/episodes.css")}">\n'
    os.makedirs(os.path.join(L, "episodes", slug), exist_ok=True)
    open(os.path.join(L, "episodes", slug, "index.html"), "w").write(h + "</head>" + C.body_top + main + "</main>" + C.foot)
    return path, nb

built = []
plan = []
for slug, name, short, names in SHOWS:
    eps = episodes_for(names)
    n = sum(len(e["books"]) for e in eps)
    if n >= MIN_BOOKS: plan.append((slug, name, short, eps)); built.append((slug, name, short, n)); EPS[slug] = eps
for slug, name, short, eps in plan: show_page(slug, name, short, eps)
json.dump(covers, open(CV, "w"), indent=0, sort_keys=True)

# hub
path = "/library/episodes/"
waiting = [sh for s, _, sh, _ in SHOWS if s not in {b[0] for b in built}]
ld = {"@context": "https://schema.org", "@type": "CollectionPage", "url": BASE + path, "name": "Books mentioned on podcasts",
      "hasPart": [{"@type": "CollectionPage", "name": f"Books mentioned on {n}", "url": BASE + f"/library/episodes/{s}/"} for s, n, _, _ in built]}
top = [cover_for(b)[0] for _, _, _, eps in plan for e in eps[:1] for b in e["books"] if cover_for(b)[0]][:4]
main = f'''<main id="main" class="wrap ep-page" data-proof="measured">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li aria-current="page">Episode shelves</li></ol></nav>
<section class="ep-hero"><div><h1 class="rise">Books mentioned on podcasts</h1><p class="lede rise d1">Every book named on the biggest shows, episode by episode, the day each one is transcribed.</p></div>
<div class="ep-art rise d1" data-visual aria-hidden="true">{"".join(f'<img src="{c}" alt="" width="96" height="144" style="--r:{r}deg">' for c, r in zip(top, (-7, -2, 3, 8)))}</div></section>
<div class="cv-list">{"".join(f'<a class="cv-card lift" href="/library/episodes/{s}/">{minis(EPS[s])}<span><b>Books mentioned on {E(n)}</b><small>{c} books · {len(EPS[s])} episodes</small></span></a>' for s, n, _, c in built)}</div>
{f'<p class="ep-src">Coming as episodes are transcribed: {E(", ".join(waiting))}.</p>' if waiting else ""}
<p><a href="/library/people/">Bookshelves: the books each creator recommends</a></p>
'''
h = C.head_for("Books mentioned on podcasts: Joe Rogan, Huberman, Tim Ferriss and more · The Useful Library",
               "Every book mentioned on " + ", ".join(n for _, n, _, _ in built) + ", episode by episode, updated daily.", path, ld, "/library/og/episodes.png")
h += f'<link rel="stylesheet" href="/library/episodes/episodes.css?v={ver("library/episodes/episodes.css")}">\n'
open(os.path.join(L, "episodes", "index.html"), "w").write(h + "</head>" + C.body_top + main + "</main>" + C.foot)

# sitemap: add any show page not listed yet
sm = os.path.join(ROOT, "sitemap.xml"); s = open(sm).read()
for p in [path] + [f"/library/episodes/{b[0]}/" for b in built]:
    if f"{BASE}{p}<" not in s:
        s = s.replace("</urlset>", f"  <url><loc>{BASE}{p}</loc><lastmod>{DATA['updated']}</lastmod></url>\n</urlset>")
open(sm, "w").write(s)
import library_leads; library_leads.run()
print("episodes ok:", [(b[0], b[3]) for b in built])
