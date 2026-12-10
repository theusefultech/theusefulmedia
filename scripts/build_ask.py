"""Builds /library/ask/ ("Is there a book for that?"), Library parity item 5 (Raja, 10 Dec 2026), like
/apps/is-there-an-app/ on The Useful Apps. Data: scripts/ask_data.py (real Reddit questions, answered only with
Library books). Readers can ask their own (POST /library/api/want/ask, D1 lib_asks). QAPage + ItemList schema.
Usage: python3 scripts/build_ask.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from library_kit import C, B, E, BASE, L, cov, ver, slugify, go, plural, reads
from ask_data import Q
TODAY = "2026-12-10"
HUB = "/library/ask/"
def url(q): return f"https://www.reddit.com/r/{q['sub']}/comments/{q['id']}/"
def fmt(d): import datetime; return datetime.date.fromisoformat(d).strftime("%-d %b %Y")

def head(title, desc, path, ld, og="/library/og/ask.png"):
    h = C.head_for(title, desc, path, ld, og)
    h = h.replace(f'<link rel="stylesheet" href="/library/compare/compare.css?v={ver("library/compare/compare.css")}">',
                  f'<link rel="stylesheet" href="/library/compare/compare.css?v={ver("library/compare/compare.css")}">\n<link rel="stylesheet" href="/library/books-like/books-like.css?v={ver("library/books-like/books-like.css")}">\n<link rel="stylesheet" href="/library/ask/ask.css?v={ver("library/ask/ask.css")}">')
    return (h + f'<script src="/library/books-like/books-like.js?v={ver("library/books-like/books-like.js")}" defer></script>\n'
              f'<script src="/library/ask/ask.js?v={ver("library/ask/ask.js")}" defer></script>\n')

FORM = '''<form class="ak-form" data-ask novalidate><label for="ak-q">Your question</label>
<textarea id="ak-q" name="q" rows="3" maxlength="300" placeholder="A book that helps me stop checking my phone first thing in the morning"></textarea>
<button class="btn btn-green" type="submit">Ask it</button><p class="ak-msg" role="status" aria-live="polite"></p>
<p class="ak-fine">We answer only with books we've broken down chapter by chapter. The best questions get their own page. No email needed.</p></form>'''

def row(q):
    a = q["answers"]
    minis = "".join(f'<img src="{cov(s)}" alt="" width="40" height="60" loading="lazy">' for s, _ in a[:3])
    return f'<a class="cv-card lift ak-row" href="{HUB}{q["slug"]}/"><span class="cv-mini bl-mini">{minis}</span><span><b>{E(q["h"])}</b><small>{E(q["reply"])} From r/{E(q["sub"])}, {q["replies"]} repl{"ies" if q["replies"] != 1 else "y"}</small></span></a>'

def page(q):
    path = f"{HUB}{q['slug']}/"
    A = [(B[s], n) for s, n in q["answers"]]
    more = [x for x in Q if x is not q][:4]
    ans_text = q["reply"] + " " + " ".join(f"{b['t']}: {n}" for b, n in A)
    title = f"{q['h']}? {', '.join(b['t'] for b, _ in A[:3])} · The Useful Library"
    desc = (q["need"] + " Our answer: " + ", ".join(b["t"] for b, _ in A) + ".")[:300]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "QAPage", "url": BASE + path, "mainEntity": {"@type": "Question", "name": q["h"] + "?", "text": q["need"], "answerCount": 1, "dateCreated": q["asked"],
          "acceptedAnswer": {"@type": "Answer", "text": ans_text, "url": BASE + path, "author": {"@type": "Organization", "name": "The Useful Library"}}}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": "Is there a book for that?", "item": BASE + HUB}, {"@type": "ListItem", "position": 3, "name": q["h"]}]}]}
    cards = "".join(f'''<div class="ak-card" style="--d:{i}"><a href="/library/books/{b["slug"]}/?utm_source=ask"><img src="{cov(b["slug"])}" alt="{E(b["t"])} cover" width="64" height="97" loading="lazy"></a>
<div><a class="ak-t" href="/library/books/{b["slug"]}/?utm_source=ask"><b>{E(b["t"])}</b><small>{E(b["by"])}</small></a><p>{E(n)}</p>
<p class="ak-meta">Read {reads(b)} of {len(b["units"])} {plural(b, len(b["units"]))} · <a href="{go(b["t"], b["by"])}" rel="sponsored nofollow">Get the book</a></p></div></div>''' for i, (b, n) in enumerate(A))
    outs = "".join(f'''<div class="bl-out"><div><b>{E(t)}</b><small>{E(by)}</small><p>{E(n)}</p></div><div class="bl-out-act"><button type="button" class="bl-want" data-want="{slugify(t + " " + by)}" aria-pressed="false"><span>Break this one down</span><em data-wn></em></button><a class="bl-buy" href="{go(t, by)}" rel="sponsored nofollow">Get it</a></div></div>''' for t, by, n in q["out"])
    tool = {"reading-speed-test": ('<a class="btn btn-line" href="/library/reading-speed-test/?utm_source=ask">How long will each take you? Test your reading speed</a>'),
            "challenge": ('<a class="btn btn-line" href="/library/challenge/?utm_source=ask">Want a book a month with a plan? The Reading Challenge 2027</a>'),
            "gift": ('<a class="btn btn-line" href="/library/gift/?utm_source=ask">Pick by who it is for: the Library gift finder</a>')}.get(q.get("tool"), "")
    best = q.get("best")
    main = f'''<main id="main" class="wrap ak-q" data-bl>
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li><a href="{HUB}">Is there a book for that?</a></li><li aria-current="page">{E(q["h"])}</li></ol></nav>
<h1 class="rise">{E(q["h"])}</h1>
<section class="ak-thread rise d1" data-visual aria-label="The question and our answer">
<p class="ak-who">A reader on r/{E(q["sub"])} asked</p>
<p class="ak-b ak-them">{E(q["src_title"])}</p>
<p class="ak-need">{E(q["need"])}</p>
<p class="ak-who ak-r">The Useful Library</p>
<p class="ak-b ak-us">{E(q["reply"])}</p>
{cards}
</section>
{f'<p>{tool}</p>' if tool else ""}
{f'<a class="cv-card lift" href="/library/best/{best}/"><span><b>The full ranked list</b><small>More books for this, with the chapter to start with</small></span></a>' if best else ""}
{f'<section class="card" aria-labelledby="ako-h"><h2 id="ako-h" style="font-size:24px">Not broken down yet</h2><div class="bl-outs">{outs}</div></section>' if outs else ""}
<p class="ak-src">Real question from <a href="{url(q)}" rel="nofollow noopener" target="_blank">r/{E(q["sub"])}</a>, asked {fmt(q["asked"])}, {q["replies"]} repl{"ies" if q["replies"] != 1 else "y"}. We answer only with books we've broken down chapter by chapter.</p>
<section class="card ak-askmore" aria-labelledby="aka-h" data-proof="tool"><h2 id="aka-h" style="font-size:28px">Got your own?</h2>{FORM}</section>
<section aria-labelledby="akm-h"><h2 id="akm-h" style="font-size:28px">More questions</h2><div class="cv-list">{"".join(row(x) for x in more)}</div><p style="margin-top:10px"><a href="{HUB}">All questions</a></p></section>
'''
    out = head(title, desc, path, ld) + "</head>" + C.body_top + main + "</main>" + C.foot
    os.makedirs(os.path.join(ROOT, path.strip("/")), exist_ok=True)
    open(os.path.join(ROOT, path.strip("/"), "index.html"), "w").write(out)
    return path

paths = [page(q) for q in Q]
p0 = Q[0]
art = (f'<div class="ak-art" data-visual aria-hidden="true"><p class="ak-b ak-them">{E(p0["h"])}?</p><p class="ak-b ak-us">{E(p0["reply"])}</p>'
       + "".join(f'<p class="ak-mini"><img src="{cov(s)}" alt="" width="30" height="45"><b>{E(B[s]["t"])}</b></p>' for s, _ in p0["answers"][:2]) + "</div>")
ld = {"@context": "https://schema.org", "@graph": [{"@type": "CollectionPage", "url": BASE + HUB, "name": "Is there a book for that?", "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}},
      {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + x, "name": q["h"]} for i, (q, x) in enumerate(zip(Q, paths))]}]}
main = f'''<main id="main" class="wrap ak-hub">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li aria-current="page">Is there a book for that?</li></ol></nav>
<section class="ak-top"><div><h1 class="rise">Is there a book for that?</h1><p class="lede rise d1" style="margin-top:12px">Real questions from readers on Reddit, answered with the books that fix them, and which chapters to read.</p></div>{art}</section>
<section class="card" aria-labelledby="akf-h" data-proof="tool"><h2 id="akf-h" style="font-size:24px">Ask yours</h2>{FORM}</section>
<section aria-labelledby="akl-h"><h2 id="akl-h" style="font-size:28px">Answered</h2><div class="cv-list">{"".join(row(q) for q in Q)}</div></section>
<p class="ak-src">Questions come from r/booksuggestions, r/getdisciplined, r/Stoicism and readers here. Answers use only books in the Library. Checked {fmt(TODAY)}.</p>
'''
out = head("Is there a book for that? Real reader questions, answered · The Useful Library",
           f"{len(Q)} real questions from readers, answered with the books that fix them: " + ", ".join(q["h"].lower() for q in Q[:4]) + " and more.", HUB, ld) + "</head>" + C.body_top + main + "</main>" + C.foot
os.makedirs(os.path.join(L, "ask"), exist_ok=True)
open(os.path.join(L, "ask", "index.html"), "w").write(out)
print("ask ok:", len(paths), "pages")

import library_leads; library_leads.run()  # parity row 16: lessons signup on every page type
