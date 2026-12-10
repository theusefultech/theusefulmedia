"""Builds /library/books-like/ ("books like X" and "what to read after X") from the Library's own page chrome and book data.
Raja, Library queue item 3, 10 Dec 2026. Targets and picks: scripts/books_like_data.py (Google autocomplete checked 10 Dec).
Each page: the picks in reading order, what each adds, which of its chapters repeat the book you just read
(a "I've read it" switch greys them out), live Applied scores, Amazon links, books not broken down yet with a
"Break this one down" vote (/library/api/want/*), FAQ and ItemList schema.
Also adds a "Books like this" link to each target book page (idempotent, between <!--blk--> markers).
Usage: python3 scripts/build_books_like.py   (re-run after the Library chrome or book pages are rebuilt)"""
import re, os, json, html, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import types
C = types.SimpleNamespace()  # reuses build_compare.py's chrome, covers and book data without rebuilding the compare pages
_src = open(os.path.join(ROOT, "scripts", "build_compare.py")).read()
_ns = {"__file__": os.path.join(ROOT, "scripts", "build_compare.py"), "__name__": "build_compare_lib"}
exec(_src[:_src.index("paths = [page(p) for p in PAIRS]")], _ns)
C.__dict__.update(_ns)
from books_like_data import T
B, E, BASE, L, cov, ver = C.B, html.escape, C.BASE, C.L, C.cov, C.ver
TODAY = "2026-12-10"

def name(slug): return T[slug].get("name") or B[slug]["t"]
def slugify(s): return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("'", "")).strip("-")
def go(title, by): return "/go/" + slugify(title + " " + by.split(",")[0].split(" and ")[0])
def plural(b, n): u = b["unit"].lower(); return u + ("s" if n != 1 else "")

def head(title, desc, path, ld, og="/library/og.png"):
    h = C.head_for(title, desc, path, ld, og)
    h = h.replace(f'<link rel="stylesheet" href="/library/compare/compare.css?v={ver("library/compare/compare.css")}">',
                  f'<link rel="stylesheet" href="/library/compare/compare.css?v={ver("library/compare/compare.css")}">\n<link rel="stylesheet" href="/library/books-like/books-like.css?v={ver("library/books-like/books-like.css")}">')
    return h + f'<script src="/library/books-like/books-like.js?v={ver("library/books-like/books-like.js")}" defer></script>\n'

def strip(b, ov):
    u = b["units"]
    cells = "".join(f'<i class="v-{x[0].lower()}{" ov" if i in ov else ""}" title="{E(x[1])}: {"already covered" if i in ov else x[0].lower()}"></i>' for i, x in enumerate(u))
    n_all = sum(x[0] == "READ" for x in u); n_new = sum(x[0] == "READ" and i not in ov for i, x in enumerate(u))
    return (f'<div class="cv-strip bl-strip" aria-hidden="true">{cells}</div>'
            f'<p class="cv-n" data-nall="Read {n_all} of {len(u)} {plural(b, len(u))}" data-nnew="Read {n_new} of {len(u)} {plural(b, len(u))}, {len(ov)} already covered">'
            f'<b>Read {n_new if ov else n_all} of {len(u)} {plural(b, len(u))}</b>{f", {len(ov)} already covered" if ov else ""}</p>')

def pick(i, t, p):
    slug, liked, adds, ov, note = p; b = B[slug]
    return f'''<article class="bl-pick reveal" id="{slug}">
<div class="bl-num" aria-hidden="true">{i}</div>
<a class="cv-book" href="/library/books/{slug}/"><img src="{cov(slug)}" alt="{E(b["t"])} cover" width="120" height="181" loading="lazy"><span><b>{E(b["t"])}</b><small>{E(b["by"])}, {b["year"]}</small></span></a>
<p class="bl-liked">If you liked: <b>{E(liked)}</b></p>
<p class="bl-adds">{E(adds)}</p>
{strip(b, ov)}
{f'<p class="bl-note"><b>Already covered in {E(name(t))}</b>{E(note)}</p>' if ov else f'<p class="bl-note bl-fresh"><b>No repeats</b>None of its chapters retread {E(name(t))}.</p>'}
<div class="cv-applied bl-applied" data-proof="readers" data-applied="{slug}"><p class="mono">Applied score</p><p class="cv-score" data-score>Loading</p><p class="cv-sub" data-sub></p></div>
<div class="bl-actions"><a class="btn btn-green" href="/library/books/{slug}/?utm_source=books-like">Which {plural(b, 2)} to read</a><a class="btn btn-line" href="{go(b["t"], b["by"])}" rel="sponsored nofollow" data-out="{slug}">Get the book</a></div>
</article>'''

def outrow(t, o):
    title, by, line = o; k = slugify(title + " " + by)
    return f'''<div class="bl-out reveal"><div><b>{E(title)}</b><small>{E(by)}</small><p>{E(line)}</p></div>
<div class="bl-out-act"><button type="button" class="bl-want" data-want="{k}" aria-pressed="false"><span>Break this one down</span><em data-wn></em></button><a class="bl-buy" href="{go(title, by)}" rel="sponsored nofollow">Get it</a></div></div>'''

def card(t):
    picks = T[t]["picks"]
    minis = "".join(f'<img src="{cov(p[0])}" alt="" width="44" height="66" loading="lazy">' for p in picks[:3])
    return (f'<a class="cv-card lift" href="/library/books-like/{t}/"><span class="cv-mini bl-mini"><img src="{cov(t)}" alt="" width="44" height="66" loading="lazy">{minis}</span>'
            f'<span><b>Books like {E(name(t))}</b><small>{len(picks)} picks in reading order, starting with {E(B[picks[0][0]]["t"])}</small></span></a>')

def page(t):
    d, tb = T[t], B[t]; nm = name(t); picks = d["picks"]
    path = f"/library/books-like/{t}/"
    title = f"Books like {nm}, and what to read after it"
    first = B[picks[0][0]]
    desc = f"{len(picks)} books like {nm} in reading order, starting with {first['t']}: what each adds, which chapters you can skip because {nm} already covered them, and how many readers still apply each one."
    skips = [f"In {B[p[0]]['t']}, skim {', '.join(B[p[0]]['units'][i][1] for i in p[3])}." for p in picks if p[3]]
    faq = [(f"What should I read after {nm}?", f"{first['t']} by {first['by']}. {picks[0][2]}"),
           (f"What books are like {nm}?", "In reading order: " + ", ".join(B[p[0]]["t"] for p in picks) + ". Books we haven't broken down yet: " + ", ".join(o[0] for o in d["out"]) + "."),
           (f"Which chapters can I skip if I've read {nm}?", " ".join(skips) if skips else f"None of these picks repeats {nm} chapter for chapter, so read each one's own best chapters."),
           ("How are these picked?", f"Each pick takes 1 idea from {nm} further, or covers what it leaves out. We only rank books we've broken down chapter by chapter, so every pick links to a page that says which chapters to read.")]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": BASE + path, "url": BASE + path, "name": title, "description": desc, "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"},
         "about": {"@type": "Book", "name": tb["t"], "author": {"@type": "Person", "name": tb["by"]}, "image": BASE + cov(t)},
         "author": {"@id": BASE + "/library/about/#raja"}, "publisher": {"@id": BASE + "/#org"}, "datePublished": TODAY, "dateModified": TODAY},
        {"@type": "ItemList", "name": f"Books like {nm}", "itemListOrder": "https://schema.org/ItemListOrderAscending", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": BASE + f"/library/books/{p[0]}/", "name": B[p[0]]["t"]} for i, p in enumerate(picks)]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": "Books like", "item": BASE + "/library/books-like/"}, {"@type": "ListItem", "position": 3, "name": f"Books like {nm}"}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    fan = "".join(f'<img src="{cov(p[0])}" alt="" width="96" height="145" style="--i:{i}">' for i, p in enumerate(picks))
    cmp = [p for p in C.PAIRS if t in (p["a"], p["b"])]
    cmp_html = "".join(C.card(p) for p in cmp)
    others = [x for x in T if x != t]
    main = f'''<main id="main" class="wrap" data-bl data-target="{E(nm)}">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li><a href="/library/books-like/">Books like</a></li><li aria-current="page">{E(nm)}</li></ol></nav>
<section class="cv-hero bl-hero" data-visual>
<div class="bl-stack rise" aria-hidden="true"><img class="bl-main" src="{cov(t)}" alt="" width="150" height="227"><div class="bl-fan">{fan}</div></div>
<div><h1 class="rise d1">Books like {E(nm)}</h1><p class="lede rise d2" style="margin-top:12px">{len(picks)} books that pick up where {E(nm)} stops, in the order to read them. Each says what it adds, and which of its chapters you can skim because {E(nm)} already covered them.</p>
<button type="button" class="bl-read rise d3" data-bl-read data-proof="tool" aria-pressed="true"><span class="bl-tog" aria-hidden="true"></span>I've read {E(nm)}</button></div>
</section>
<section class="bl-picks" aria-label="Books like {E(nm)}, in reading order">{"".join(pick(i + 1, t, p) for i, p in enumerate(picks))}</section>
<p class="cv-legend bl-legend"><span class="v-read"></span>Read<span class="v-skim"></span>Skim<span class="v-skip"></span>Skip<span class="v-read ov"></span>Already covered · Each square is 1 chapter or part. The Applied score is the share of readers still using the book's idea 30 days later. It shows once 10 readers have answered.</p>
<section class="card" aria-labelledby="blo-h"><h2 id="blo-h" style="font-size:28px">Not broken down yet</h2><p style="color:var(--soft);font-size:16px;margin-top:6px">More books in the same lane as {E(nm)}. Tap the ones you want next, and the most asked-for get a chapter-by-chapter page first.</p>
<div class="bl-outs">{"".join(outrow(t, o) for o in d["out"])}</div></section>
{f'<section aria-labelledby="blc-h"><h2 id="blc-h" style="font-size:28px">Torn between 2?</h2><div class="cv-list">{cmp_html}</div></section>' if cmp else ""}
<section class="cv-next" aria-label="Next steps">
<div class="dark"><p class="mono">Before you start</p><h2 style="font-size:28px;color:var(--bg)">How long will {E(first["t"])} take you?</h2><p style="color:#CFD8D2;font-size:16px">A 2-minute test of your real reading speed, then a finish date for any book.</p><a class="btn btn-green" href="/library/reading-speed-test/?utm_source=books-like">Take the reading speed test</a></div>
<div class="card"><p class="mono">12 books, 12 changes</p><h2 style="font-size:28px">The Useful Reading Challenge 2027</h2><p style="color:var(--soft);font-size:16px">1 nonfiction book a month, only the chapters that matter, and 1 idea tested for 30 days. $29 until 31 Dec.</p><a class="btn btn-line" href="/library/challenge/?utm_source=books-like">See the challenge</a></div>
</section>
<section class="card" aria-labelledby="blf-h"><h2 id="blf-h" style="font-size:32px">Questions</h2>
{"".join(f'<details style="margin-top:14px"><summary style="font-weight:700;cursor:pointer;min-height:44px;display:flex;align-items:center">{E(q)}</summary><p style="margin-top:4px;color:var(--ink2)">{E(a)}</p></details>' for q, a in faq)}
</section>
<section aria-labelledby="blm-h"><h2 id="blm-h" style="font-size:28px">More books like</h2><div class="cv-list">{"".join(card(x) for x in others)}</div></section>
'''
    out = head(title + " · The Useful Library", desc, path, ld, f"/library/og/books-like-{t}.png") + "</head>" + C.body_top + main + "</main>" + C.foot
    os.makedirs(os.path.join(ROOT, path.strip("/")), exist_ok=True)
    open(os.path.join(ROOT, path.strip("/"), "index.html"), "w").write(out)
    return path

paths = [page(t) for t in T]

# hub
path = "/library/books-like/"
ld = {"@context": "https://schema.org", "@graph": [{"@type": "CollectionPage", "url": BASE + path, "name": "Books like the book you just finished", "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}},
      {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + x, "name": f"Books like {name(t)}"} for i, (t, x) in enumerate(zip(T, paths))]}]}
main = f'''<main id="main" class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li aria-current="page">Books like</li></ol></nav>
<section><h1 class="rise">What to read next</h1><p class="lede rise d1" style="margin-top:12px">Pick the book you just finished. You get the next books in reading order, and which of their chapters you can skim because you've already read the ideas.</p></section>
<section class="cv-list cv-list-big" data-visual>{"".join(card(t) for t in T)}</section>
<p style="color:var(--soft);font-size:16px">Not sure how long the next one will take? <a data-proof="tool" href="/library/reading-speed-test/?utm_source=books-like">Test your reading speed</a> and get a finish date.</p>
'''
out = head("Books like Atomic Habits, Deep Work and The Psychology of Money: what to read next · The Useful Library",
           "Finished a nonfiction book? Get the next ones in reading order, what each adds, and which chapters you can skip because you've read the ideas already.", path, ld, "/library/og/books-like.png") + "</head>" + C.body_top + main + "</main>" + C.foot
open(os.path.join(L, "books-like", "index.html"), "w").write(out)

# "Books like this" block on each target book page
for t in T:
    f = os.path.join(L, "books", t, "index.html")
    if not os.path.exists(f): print("no book page", t); continue
    s2 = open(f).read()
    s2 = re.sub(r"<!--blk-->.*?<!--/blk-->\n?", "", s2, flags=re.S)
    picks = T[t]["picks"]
    blk = ('<!--blk--><section class="reveal" aria-labelledby="blk-h" style="display:flex;flex-direction:column;gap:12px"><h2 id="blk-h" style="font-size:32px">Finished it?</h2>'
           f'<a class="card lift" style="padding:16px 20px;text-decoration:none;color:var(--text);display:flex;gap:14px;align-items:center" href="/library/books-like/{t}/"><span style="display:flex;flex:none">'
           + "".join(f'<img src="{cov(p[0])}" alt="" width="36" height="54" style="border-radius:3px;{"margin-left:-12px;" if i else ""}box-shadow:0 2px 6px rgba(28,43,36,.2)">' for i, p in enumerate(picks[:3]))
           + f'</span><span><b>Books like {E(name(t))}</b><br><small style="color:var(--muted)">{len(picks)} picks in reading order, and which chapters you can skip</small></span></a></section><!--/blk-->\n')
    marker = '<section class="reveal" style="display:flex;flex-direction:column;gap:16px"><h2 style="font-size:36px">Your next 3</h2>'
    if marker in s2:
        s2 = s2.replace(marker, blk + marker, 1); open(f, "w").write(s2)
    else:
        print("no marker on", t)
print("books-like ok:", len(paths), "pages")
