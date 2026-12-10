"""Builds /library/best/ ("the best books for X"), Library parity item 4 (Raja, 10 Dec 2026).
Topics and ranked picks: scripts/best_books_data.py (Google autocomplete checked 10 Dec 2026).
Each page: ranked picks with the 1 situation each fits, the chapter to start with, chapters worth reading,
creators on our bookshelves who recommend it, live Applied score, Amazon links, a "which one fits you" picker,
books not broken down yet with "Break this one down" votes, ItemList + FAQ schema.
Also links each topic from its /library/problems/ pages (idempotent, between <!--best--> markers).
Usage: python3 scripts/build_best_books.py"""
import re, os, json, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from library_kit import C, B, E, BASE, L, cov, ver, slugify, go, plural, reads
from best_books_data import T
TODAY = "2026-12-10"

# creators on our bookshelves who recommend each book (library/data/recs.json, from the YouTube transcript engine)
_recs = json.load(open(os.path.join(L, "data", "recs.json")))
_norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace("the ", ""))
_who = {}
for r in _recs["ranking"]: _who.setdefault(_norm(r["title"]), set()).update(r["people"])
def recd(slug): return len(_who.get(_norm(B[slug]["t"]), ()))

def head(title, desc, path, ld, og):
    h = C.head_for(title, desc, path, ld, og)
    h = h.replace(f'<link rel="stylesheet" href="/library/compare/compare.css?v={ver("library/compare/compare.css")}">',
                  f'<link rel="stylesheet" href="/library/compare/compare.css?v={ver("library/compare/compare.css")}">\n<link rel="stylesheet" href="/library/books-like/books-like.css?v={ver("library/books-like/books-like.css")}">\n<link rel="stylesheet" href="/library/best/best.css?v={ver("library/best/best.css")}">')
    return h + f'<script src="/library/books-like/books-like.js?v={ver("library/books-like/books-like.js")}" defer></script>\n'

def strip(b):
    u = b["units"]
    return f'<div class="cv-strip" aria-hidden="true">{"".join(f"<i class=v-{x[0].lower()} title=\"{E(x[1])}: {x[0].lower()}\"></i>" for x in u)}</div>'

def pick(i, p):
    slug, fit, why, start = p; b = B[slug]; n = recd(slug)
    st = b["units"][start][1].split(": ")[0]
    return f'''<article class="bl-pick bb-pick reveal" id="{slug}" data-fit="{E(fit)}">
<div class="bl-num" aria-hidden="true">{i}</div>
<a class="cv-book" href="/library/books/{slug}/"><img src="{cov(slug)}" alt="{E(b["t"])} cover" width="120" height="181" loading="lazy"><span><b>{E(b["t"])}</b><small>{E(b["by"])}, {b["year"]}</small></span></a>
<p class="bl-liked">Best for: <b>{E(fit)}</b></p>
<p class="bl-adds">{E(why)}</p>
<p class="bb-start"><span>Start with</span>{E(st)}</p>
{strip(b)}
<p class="cv-n"><b>Read {reads(b)} of {len(b["units"])} {plural(b, len(b["units"]))}</b>, skim or skip the rest</p>
<div class="bb-sig">{f'<a href="/library/recommended/?utm_source=best">Recommended by {n} creator{"s" if n != 1 else ""} on our bookshelves</a>' if n else ""}
<div class="cv-applied bl-applied" data-proof="readers" data-applied="{slug}"><p class="mono">Applied score</p><p class="cv-score" data-score>Loading</p><p class="cv-sub" data-sub></p></div></div>
<div class="bl-actions"><a class="btn btn-green" href="/library/books/{slug}/?utm_source=best">Which {plural(b, 2)} to read</a><a class="btn btn-line" href="{go(b["t"], b["by"])}" rel="sponsored nofollow">Get the book</a></div>
</article>'''

def outrow(o):
    title, by, line = o; k = slugify(title + " " + by)
    return f'''<div class="bl-out reveal"><div><b>{E(title)}</b><small>{E(by)}</small><p>{E(line)}</p></div>
<div class="bl-out-act"><button type="button" class="bl-want" data-want="{k}" aria-pressed="false"><span>Break this one down</span><em data-wn></em></button><a class="bl-buy" href="{go(title, by)}" rel="sponsored nofollow">Get it</a></div></div>'''

def card(t):
    d = T[t]
    minis = "".join(f'<img src="{cov(p[0])}" alt="" width="44" height="66" loading="lazy">' for p in d["picks"][:3])
    return (f'<a class="cv-card lift" href="/library/best/{t}/"><span class="cv-mini bl-mini">{minis}</span>'
            f'<span><b>Best books for {E(d["h"])}</b><small>{len(d["picks"])} ranked, starting with {E(B[d["picks"][0][0]]["t"])}</small></span></a>')

def title_of(t): return f"The best books for {T[t]['h']}"

def page(t):
    d = T[t]; picks = d["picks"]; path = f"/library/best/{t}/"; h = d["h"]
    title = f"{title_of(t)}, ranked (and which chapters to read)"
    first = B[picks[0][0]]
    short = min(picks, key=lambda p: reads(B[p[0]]))
    desc = f"{len(picks)} books for {h}, ranked: {first['t']} first. Each says which situation it fits, the chapter to start with, and how much of it is worth reading."
    faq = [(f"What is the best book for {h}?", f"{first['t']} by {first['by']}, if your problem is {picks[0][1].lower()}. {picks[0][2]}"),
           (f"Which book on {h} should I read first?", " ".join(f"For {p[1][0].lower() + p[1][1:]}, {B[p[0]]['t']}." for p in picks)),
           (f"What's the shortest read on this list?", f"{B[short[0]]['t']}: only {reads(B[short[0]])} of its {len(B[short[0]]['units'])} {plural(B[short[0]], 2)} are worth reading in full. Start with {B[short[0]]['units'][short[3]][1].split(": ")[0]}."),
           ("How are these ranked?", "By how directly each book fixes the problem, then by how little of it you need to read. Every book here has been broken down chapter by chapter, so each pick links to a page that says what to read, skim or skip.")]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": BASE + path, "url": BASE + path, "name": title, "description": desc, "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"},
         "author": {"@id": BASE + "/library/about/#raja"}, "publisher": {"@id": BASE + "/#org"}, "datePublished": TODAY, "dateModified": TODAY},
        {"@type": "ItemList", "name": title_of(t), "itemListOrder": "https://schema.org/ItemListOrderAscending", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": BASE + f"/library/books/{p[0]}/", "name": B[p[0]]["t"]} for i, p in enumerate(picks)]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": "Best books", "item": BASE + "/library/best/"}, {"@type": "ListItem", "position": 3, "name": title_of(t)}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    row = "".join(f'<img src="{cov(p[0])}" alt="" width="96" height="145" style="--i:{i}">' for i, p in enumerate(picks))
    chips = "".join(f'<button type="button" class="bb-chip" data-go="{p[0]}">{E(p[1])}</button>' for p in picks)
    probs = "".join(f'<a class="cv-card lift" href="/library/problems/{s}/"><span><b>{E(s.replace("-", " ").capitalize())}</b><small>3 fixes from 3 books, with steps for today</small></span></a>' for s in d["problems"] if os.path.exists(os.path.join(L, "problems", s, "index.html")))
    bl = [p[0] for p in picks if os.path.exists(os.path.join(L, "books-like", p[0], "index.html"))]
    main = f'''<main id="main" class="wrap" data-bl data-bb>
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li><a href="/library/best/">Best books</a></li><li aria-current="page">{E(h.capitalize())}</li></ol></nav>
<section class="bb-hero" data-visual>
<h1 class="rise">{E(title_of(t))}</h1>
<p class="lede rise d1">{len(picks)} books, ranked by how directly they fix {E(h)} and how little of each you need to read. Pick your situation to jump to the one that fits.</p>
<div class="bb-row rise d2" aria-hidden="true">{row}</div>
<div class="bb-chips rise d3" role="group" aria-label="Jump to the book for your situation" data-proof="tool">{chips}</div>
</section>
<section class="bl-picks bb-picks" aria-label="{E(title_of(t))}, ranked">{"".join(pick(i + 1, p) for i, p in enumerate(picks))}</section>
<p class="cv-legend bl-legend"><span class="v-read"></span>Read<span class="v-skim"></span>Skim<span class="v-skip"></span>Skip · Each square is 1 chapter or part. The Applied score is the share of readers still using the book's idea 30 days later. It shows once 10 readers have answered.</p>
{f'<section class="card" aria-labelledby="blo-h"><h2 id="blo-h" style="font-size:28px">Not broken down yet</h2><p style="color:var(--soft);font-size:16px;margin-top:6px">Well-known books on {E(h)} the Library hasn\'t covered chapter by chapter. Tap the ones you want next, and the most asked-for get a page first.</p><div class="bl-outs">{"".join(outrow(o) for o in d["out"])}</div></section>' if d["out"] else ""}
{f'<section aria-labelledby="bbp-h"><h2 id="bbp-h" style="font-size:28px">Try a fix today</h2><div class="cv-list">{probs}</div></section>' if probs else ""}
{f'<section aria-labelledby="bbl-h"><h2 id="bbl-h" style="font-size:28px">Finished 1 of these?</h2><div class="cv-list">{"".join(f"<a class=\"cv-card lift\" href=\"/library/books-like/{s}/\"><span class=\"cv-mini\"><img src=\"{cov(s)}\" alt=\"\" width=\"44\" height=\"66\" loading=\"lazy\"></span><span><b>Books like {E(B[s][chr(116)])}</b><small>What to read next, and which chapters you can skip</small></span></a>" for s in bl)}</div></section>' if bl else ""}
<section class="cv-next" aria-label="Next steps">
<div class="dark"><p class="mono">Before you start</p><h2 style="font-size:28px;color:var(--bg)">How long will {E(first["t"])} take you?</h2><p style="color:#CFD8D2;font-size:16px">A 2-minute test of your real reading speed, then a finish date for any book.</p><a class="btn btn-green" href="/library/reading-speed-test/?utm_source=best">Take the reading speed test</a></div>
<div class="card"><p class="mono">12 books, 12 changes</p><h2 style="font-size:28px">The Useful Reading Challenge 2027</h2><p style="color:var(--soft);font-size:16px">1 nonfiction book a month, only the chapters that matter, and 1 idea tested for 30 days. $29 until 31 Dec.</p><a class="btn btn-line" href="/library/challenge/?utm_source=best">See the challenge</a></div>
</section>
<section class="card" aria-labelledby="bbf-h"><h2 id="bbf-h" style="font-size:32px">Questions</h2>
{"".join(f'<details style="margin-top:14px"><summary style="font-weight:700;cursor:pointer;min-height:44px;display:flex;align-items:center">{E(q)}</summary><p style="margin-top:4px;color:var(--ink2)">{E(a)}</p></details>' for q, a in faq)}
</section>
<section aria-labelledby="bbm-h"><h2 id="bbm-h" style="font-size:28px">More best-of lists</h2><div class="cv-list">{"".join(card(x) for x in T if x != t)}</div></section>
'''
    out = head(title + " · The Useful Library", desc, path, ld, f"/library/og/best-{t}.png") + "</head>" + C.body_top + main + "</main>" + C.foot
    os.makedirs(os.path.join(ROOT, path.strip("/")), exist_ok=True)
    open(os.path.join(ROOT, path.strip("/"), "index.html"), "w").write(out)
    return path

paths = [page(t) for t in T]
path = "/library/best/"
ld = {"@context": "https://schema.org", "@graph": [{"@type": "CollectionPage", "url": BASE + path, "name": "The best nonfiction books for the problem you want to fix", "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}},
      {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + x, "name": title_of(t)} for i, (t, x) in enumerate(zip(T, paths))]}]}
main = f'''<main id="main" class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li aria-current="page">Best books</li></ol></nav>
<section><h1 class="rise">The best books for what you want to fix</h1><p class="lede rise d1" style="margin-top:12px">Ranked lists for 1 problem each, from overthinking to getting out of debt. Every book on them is broken down chapter by chapter, so you also get the chapter to start with.</p></section>
<section class="cv-list cv-list-big" data-visual>{"".join(card(t) for t in T)}</section>
<p style="color:var(--soft);font-size:16px">Not sure how long a book will take you? <a data-proof="tool" href="/library/reading-speed-test/?utm_source=best">Test your reading speed</a> and get a finish date.</p>
'''
out = head("The best nonfiction books for overthinking, focus, habits, money and more · The Useful Library",
           "Ranked book lists for 1 problem each: overthinking, procrastination, focus, discipline, habits, personal finance, debt, investing, people pleasing, productivity, dopamine and self improvement.", path, ld, "/library/og/best.png") + "</head>" + C.body_top + main + "</main>" + C.foot
open(os.path.join(L, "best", "index.html"), "w").write(out)

# link each topic from its problem pages
links = {}
for t, d in T.items():
    for s in d["problems"]: links.setdefault(s, []).append(t)
marker = '<section class="reveal" style="display:flex;flex-direction:column;gap:16px"><h2 style="font-size:36px">Your next 3</h2>'
for s, ts in links.items():
    f = os.path.join(L, "problems", s, "index.html")
    if not os.path.exists(f): print("no problem page", s); continue
    s2 = re.sub(r"<!--best-->.*?<!--/best-->\n?", "", open(f).read(), flags=re.S)
    blk = ('<!--best--><section class="reveal" aria-labelledby="best-h" style="display:flex;flex-direction:column;gap:12px"><h2 id="best-h" style="font-size:32px">Want the whole book?</h2>'
           + "".join(f'<a class="card lift" style="padding:16px 20px;text-decoration:none;color:var(--text);display:flex;gap:14px;align-items:center" href="/library/best/{t}/"><span style="display:flex;flex:none">'
                     + "".join(f'<img src="{cov(p[0])}" alt="" width="36" height="54" style="border-radius:3px;{"margin-left:-12px;" if i else ""}box-shadow:0 2px 6px rgba(28,43,36,.2)">' for i, p in enumerate(T[t]["picks"][:3]))
                     + f'</span><span><b>{E(title_of(t))}</b><br><small style="color:var(--muted)">{len(T[t]["picks"])} ranked, with the chapter to start with</small></span></a>' for t in ts)
           + "</section><!--/best-->\n")
    if marker in s2: open(f, "w").write(s2.replace(marker, blk + marker, 1))
    else: print("no marker on problem", s)
print("best ok:", len(paths), "pages")

import library_leads; library_leads.run()  # parity row 16: lessons signup on every page type
