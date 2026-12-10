"""Builds The Useful Library Awards 2026 (/library/awards/2026/), Library parity row 7 (Raja, 10 Dec 2026),
like The Usefuls awards and vote pages on The Useful Apps. Readers vote for the book that helped them most this year,
in 4 areas plus Book of the Year. Nominees: every book the Library has broken down chapter by chapter.
Votes: POST /library/api/want/vote and /want/tally (workers/kept/want.js, D1 lib_votes). 1 vote per device per
category, changeable until 31 Dec 2026 23:59 IST. Counts show only after you vote, so early votes don't sway later ones.
Search demand (Google autocomplete, 10 Dec 2026): "best self help books of 2026", "best self improvement books of 2026",
"best personal development books of 2026", "best productivity books 2026", "best personal finance books 2026".
Final: the Library awards workflow runs this with --final at 00:10 IST on 1 Jan 2027. It reads the closed tally and
bakes the winners into the page, so search engines and chatbots see them without JavaScript.
Usage: python3 scripts/build_awards.py [--final [tally.json]]"""
import os, sys, json, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from library_kit import C, B, E, BASE, L, cov, ver, go, plural, reads, lead

YEAR = 2026
PATH = f"/library/awards/{YEAR}/"
# Same lists as AWARDS in workers/kept/want.js. Order = shelf order on the page (the Library's ranked lists first).
CATS = [
 ("habits", "Best book on habits", "habits", ["atomic-habits", "tiny-habits", "the-power-of-habit", "the-7-habits-of-highly-effective-people", "the-willpower-instinct", "the-craving-mind"]),
 ("focus", "Best book on focus", "focus", ["deep-work", "indistractable", "digital-minimalism", "four-thousand-weeks", "essentialism", "the-one-thing", "rest", "make-time"]),
 ("money", "Best book on money", "personal-finance", ["the-psychology-of-money", "i-will-teach-you-to-be-rich", "your-money-or-your-life", "the-little-book-of-common-sense-investing", "the-total-money-makeover", "the-millionaire-next-door", "broke-millennial", "thinking-fast-and-slow"]),
 ("mindset", "Best book on mindset", "self-improvement", ["meditations", "the-obstacle-is-the-way", "mindset", "mans-search-for-meaning", "the-courage-to-be-disliked", "the-subtle-art-of-not-giving-a-f-ck"]),
]
CATS.append(("year", f"Book of the Year {YEAR}", None, [s for c in CATS for s in c[3]]))
assert len(CATS[-1][3]) == len(B) == 28, "a book is missing from the awards"
js = open(os.path.join(ROOT, "workers", "kept", "want.js")).read()
for k, _, _, books in CATS[:4]:
    assert all(f'"{s}"' in js for s in books), f"want.js AWARDS out of step for {k}"

final = None
if "--final" in sys.argv:
    i = sys.argv.index("--final")
    if len(sys.argv) > i + 1:
        final = json.load(open(sys.argv[i + 1]))
    else:
        rq = urllib.request.Request(BASE + "/library/api/want/tally", data=b'{"dev":""}', headers={"content-type": "application/json", "user-agent": "Mozilla/5.0 (library-awards build)", "origin": BASE})
        final = json.load(urllib.request.urlopen(rq, timeout=30))
    assert final.get("closed"), "voting is still open"

def winner(k):
    c = (final or {}).get("counts", {}).get(k) or {}
    if not c: return None
    s = max(c, key=lambda b: (c[b], -[x for x in CATS if x[0] == k][0][3].index(b)))
    return s, c[s], sum(c.values())

def tile(k, s, i):
    b = B[s]; n = len(b["units"])
    return (f'<li><button type="button" class="aw-t" data-book="{s}" aria-pressed="false" style="--i:{i}">'
            f'<span class="aw-c"><img src="{cov(s)}" alt="" width="96" height="145" loading="lazy"><span class="aw-ok" aria-hidden="true"></span></span>'
            f'<span class="aw-x"><b>{E(b["t"])}</b><small>{E(b["by"].split(",")[0])}</small>'
            f'<span class="aw-bar" aria-hidden="true"><i></i></span><em class="aw-pc" data-pc></em></span></button></li>')

def nosemi(t):
    import re
    return re.sub(r";\s+(\w)", lambda m: ". " + m.group(1).upper(), t or "")

def about(k, books):
    return ('<details class="aw-why"><summary>About the nominees</summary><ul>'
            + "".join(f'<li><a href="/library/books/{s}/?utm_source=awards"><b>{E(B[s]["t"])}</b></a> by {E(B[s]["by"])}, {B[s]["year"]}. '
                      f'Read {reads(B[s])} of its {len(B[s]["units"])} {plural(B[s], len(B[s]["units"]))}. {E(nosemi(B[s].get("verdict")))}</li>' for s in books)
            + "</ul></details>")

def section(k, h, best, books):
    w = winner(k)
    won = ""
    if w:
        s, n, tot = w; b = B[s]
        won = (f'<div class="aw-win" data-visual><img src="{cov(s)}" alt="{E(b["t"])} cover" width="110" height="167"><div><p class="aw-wk">Readers&#39; pick, {round(100 * n / tot)}% of {tot} votes</p>'
               f'<p class="aw-wt">{E(b["t"])}</p><p>{E(b["by"])}. <a href="/library/books/{s}/?utm_source=awards">Which {plural(b, 2)} to read</a></p></div></div>')
    more = f'<a href="/library/best/{best}/?utm_source=awards">Our ranked list for {E(h.split(" on ")[-1])}</a>' if best else '<a href="/library/books/?utm_source=awards">Every book in the Library</a>'
    big = " aw-all" if k == "year" else ""
    return (f'<section class="card aw-cat{big}" id="{k}" data-cat="{k}" aria-labelledby="aw-{k}-h">'
            f'<div class="aw-head"><h2 id="aw-{k}-h">{E(h)}</h2><p class="aw-st" data-state role="status" aria-live="polite">{"Voting closed" if final else "Tap the book that helped you most"}</p></div>'
            f'{won}<ul class="aw-grid" role="list">{"".join(tile(k, s, i) for i, s in enumerate(books))}</ul>'
            f'<p class="aw-more">{more}</p>{about(k, books) if k != "year" else ""}</section>')

n_votes = sum((final or {}).get("totals", {}).values()) if final else 0
title = f"Best self-help books of {YEAR}, voted by readers · The Useful Library Awards"
desc = (f"The Useful Library Awards {YEAR}: readers pick the book that helped them most this year in habits, focus, money and mindset, plus Book of the Year. "
        + ("Winners announced 1 Jan 2027." if final else "Vote until 31 Dec. Winners on 1 Jan 2027."))
lists = [{"@type": "ItemList", "name": h, "url": BASE + PATH + "#" + k, "numberOfItems": len(bs),
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Book", "name": B[s]["t"], "author": {"@type": "Person", "name": B[s]["by"]}, "url": BASE + f"/library/books/{s}/"}} for i, s in enumerate(bs)]}
         for k, h, _, bs in CATS]
faq = [("How do the awards work?", f"Readers vote for the book that helped them most in {YEAR}, in 4 areas (habits, focus, money and mindset) plus Book of the Year. 1 vote per category per device. You can change your vote until voting closes."),
       ("Which books can win?", "Every book The Useful Library has broken down chapter by chapter, old or new. The question isn't which book came out this year. It's which one helped you most this year."),
       ("When are the winners announced?", "Voting closes on 31 Dec 2026 at 23:59 IST. The winners go up on this page on 1 Jan 2027."),
       ("Can I see the results?", "Yes, right after you vote in a category. Counts stay hidden until then, so early votes don't sway yours."),
       ("Do you store my name or email?", "No. A vote is tied to a random id saved on your device. We store a scrambled version of it, never your name, email or IP address.")]
if final:
    faq[2] = ("Who won?", " ".join(f"{h}: {B[w[0]]['t']}." for k, h, _, _ in CATS if (w := winner(k))))
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebPage", "url": BASE + PATH, "name": f"The Useful Library Awards {YEAR}", "description": desc, "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"},
     "datePublished": "2026-12-10", "dateModified": "2027-01-01" if final else "2026-12-10", "publisher": {"@id": BASE + "/#org"}},
    *lists,
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": f"Awards {YEAR}"}]},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}

shelf = "".join(f'<img src="{cov(c[3][0])}" alt="" width="120" height="182" style="--r:{r}deg">' for c, r in zip(CATS[:4], (-8, -3, 3, 8)))
main = f'''<main id="main" class="wrap aw-page" data-proof="readers" data-awards data-close="2026-12-31T18:30:00Z" data-final="{1 if final else 0}">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li aria-current="page">Awards {YEAR}</li></ol></nav>
<section class="aw-hero">
<div><h1 class="rise">The Useful Library Awards {YEAR}</h1>
<p class="lede rise d1">{"The readers have voted. Here are the books that helped them most this year." if final else "Which book helped you most this year? Pick 1 in each area. Readers vote, we count, and the winners go up here on 1 Jan."}</p>
<p class="aw-meta rise d2" data-meta>{f"{n_votes} votes from readers in {len((final or {}).get('totals', {}))} categories." if final else "Voting closes 31 Dec, 23:59 IST."} <span data-left></span></p>
<p class="aw-prog rise d2" data-prog hidden></p></div>
<div class="aw-shelf rise d1" data-visual aria-hidden="true">{shelf}</div>
</section>
<nav class="aw-jump" aria-label="Categories">{"".join(f'<a href="#{k}">{E(h.replace("Best book on ", "").replace(f" {YEAR}", "").capitalize())}</a>' for k, h, _, _ in CATS)}</nav>
{"".join(section(*c) for c in CATS)}
<section class="card aw-share" data-share hidden aria-labelledby="aw-sh-h"><h2 id="aw-sh-h" style="font-size:24px">Get a friend to vote</h2><p data-share-t></p><div class="bl-actions"><button type="button" class="btn btn-green" data-share-btn>Share the awards</button></div></section>
<section class="card" aria-labelledby="aw-q-h"><h2 id="aw-q-h" style="font-size:28px">Questions</h2>
{"".join(f'<details style="margin-top:14px"><summary style="font-weight:700;cursor:pointer;min-height:44px;display:flex;align-items:center">{E(q)}</summary><p style="margin-top:4px;color:var(--ink2)">{E(a)}</p></details>' for q, a in faq)}</section>
{lead("awards-" + str(YEAR), "Want the chapters to read in each nominee?")}
'''
def head(title, desc, path, ld, og):
    h = C.head_for(title, desc, path, ld, og)
    return (h + f'<link rel="stylesheet" href="/library/awards/awards.css?v={ver("library/awards/awards.css")}">\n'
              f'<script src="/library/awards/awards.js?v={ver("library/awards/awards.js")}" defer></script>\n')
out = head(title, desc, PATH, ld, f"/library/og/awards-{YEAR}.png") + "</head>" + C.body_top + main + "</main>" + C.foot
os.makedirs(os.path.join(L, "awards", str(YEAR)), exist_ok=True)
open(os.path.join(L, "awards", str(YEAR), "index.html"), "w").write(out)
# /library/awards/ points to the current year
hub = C.head_for(f"The Useful Library Awards · readers' pick of the year", desc, "/library/awards/", {"@context": "https://schema.org", "@type": "WebPage", "url": BASE + "/library/awards/"}, f"/library/og/awards-{YEAR}.png")
hub = hub.replace(f'<link rel="canonical" href="{BASE}/library/awards/">', f'<link rel="canonical" href="{BASE}{PATH}"><meta http-equiv="refresh" content="0; url={PATH}">')
open(os.path.join(L, "awards", "index.html"), "w").write(hub + "</head>" + C.body_top + f'<main id="main" class="wrap"><h1>The Useful Library Awards</h1><p data-visual><a href="{PATH}"><img src="{cov("atomic-habits")}" alt="" width="60" height="91"> Go to the {YEAR} awards</a></p></main>' + C.foot)
print("awards ok:", "final" if final else "voting", PATH)

# Each nominee's book page gets a "Vote for it" block (idempotent, between <!--awd--> markers), while voting is open.
import re
for k, h, _, books in CATS[:4]:
    for s in books:
        f = os.path.join(L, "books", s, "index.html")
        if not os.path.exists(f): continue
        t = re.sub(r"<!--awd-->.*?<!--/awd-->\n?", "", open(f).read(), flags=re.S)
        if not final:
            blk = (f'<!--awd--><a class="card lift reveal" style="padding:16px 20px;text-decoration:none;color:var(--text);display:flex;gap:14px;align-items:center" href="{PATH}?utm_source=book#{k}">'
                   f'<img src="{cov(s)}" alt="" width="36" height="54" style="border-radius:3px;box-shadow:0 2px 6px rgba(28,43,36,.2)"><span><b>Did {E(B[s]["t"])} help you this year?</b><br>'
                   f'<small style="color:var(--muted)">Vote for it in the Library Awards {YEAR}: {E(h.lower())} and Book of the Year. Voting closes 31 Dec.</small></span></a><!--/awd-->\n')
            t = t.replace('<section id="signup"', blk + '<section id="signup"', 1)
        open(f, "w").write(t)

import library_leads; library_leads.run()  # parity row 16: lessons signup on every page type
