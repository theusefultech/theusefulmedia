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
# Rebuilt 10 Dec 2026 (Raja "A", plans/library-now.md item 4): nominees are 2026 nonfiction releases (12 Nov 2025 to
# 10 Nov 2026) that podcasts and creators named (library/data/radar.json, 2-source verified). 4 areas by Apple Books
# genre, top 5 each by how many times they were named (ties: earlier release first). Nothing padded.
# Same lists must be in AWARDS in workers/kept/want.js (written there by this script).
import re as _re
radar = json.load(open(os.path.join(L, "data", "radar.json")))["books"]
WIN0, WIN1 = "2025-11-12", "2026-11-10"
def area(b):
    c = [x for x in b.get("categories", []) if x not in ("Books", "Nonfiction")]
    p = c[0] if c else ""
    if {"Diet & Nutrition", "Medical", "Sports & Outdoors"} & set(c) or p == "Health, Mind & Body": return "health"
    if p in ("Computers & Internet", "Business & Personal Finance", "Management & Leadership", "Finance", "Industries & Professions", "Careers") or (p == "Biographies & Memoirs" and "Business & Personal Finance" in c): return "work"
    if p in ("Science & Nature", "Nature", "Mathematics", "Parenting") or (p == "Biographies & Memoirs" and "Science & Nature" in c): return "science"
    return "mind"
NB = {}
for slug, b in radar.items():
    if os.path.exists(os.path.join(L, "new", slug, "index.html")) and WIN0 <= b.get("published", "") <= WIN1:
        NB[slug] = dict(b, slug=slug, area=area(b), cover=f"/library/img/new/{slug}.webp" if os.path.exists(os.path.join(L, "img", "new", slug + ".webp")) else "")
pick = lambda a: [x["slug"] for x in sorted([x for x in NB.values() if x["area"] == a], key=lambda x: (-len(x["mentions"]), x["published"], x["title"]))[:5]]
CATS = [
 ("mind", "Best new book on mind and meaning", "self-improvement", pick("mind")),
 ("health", "Best new book on health and the body", None, pick("health")),
 ("work", "Best new book on work, money and tech", "productivity", pick("work")),
 ("science", "Best new book on science and big ideas", None, pick("science")),
]
CATS = [c for c in CATS if c[3]]
FROZEN = os.path.join(L, "data", f"awards_{YEAR}.json")
if os.path.exists(FROZEN) and "--repick" not in sys.argv:  # nominees stay fixed while voting is open
    fz = json.load(open(FROZEN)); CATS = [(k, h, b, fz[k]) for k, h, b, _ in CATS if k in fz]
CATS.append(("year", f"Book of the Year {YEAR}", None, [s for c in CATS for s in c[3]]))
json.dump({k: v for k, _, _, v in CATS}, open(os.path.join(L, "data", f"awards_{YEAR}.json"), "w"), indent=1)
wp = os.path.join(ROOT, "workers", "kept", "want.js")
js = open(wp).read()
aw = "const AWARDS = {\n" + "".join(f"  {k}: {json.dumps(v)},\n" for k, _, _, v in CATS[:-1]) + "};\nAWARDS.year = [].concat(" + ", ".join(f"AWARDS.{k}" for k, _, _, _ in CATS[:-1]) + ");"
js2 = _re.sub(r"const AWARDS = \{.*?\};\nAWARDS\.year = \[\]\.concat\([^)]*\);", lambda m: aw, js, flags=_re.S)
if js2 != js: open(wp, "w").write(js2)
B2 = NB  # nominee data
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
    b = B2[s]
    return (f'<li><button type="button" class="aw-t" data-book="{s}" aria-pressed="false" style="--i:{i}">'
            f'<span class="aw-c"><img src="{b["cover"]}" alt="" width="96" height="145" loading="lazy"><span class="aw-ok" aria-hidden="true"></span></span>'
            f'<span class="aw-x"><b>{E(b["title"])}</b><small>{E(b["authors"][0])}</small>'
            f'<span class="aw-bar" aria-hidden="true"><i></i></span><em class="aw-pc" data-pc></em></span></button></li>')

def nosemi(t):
    import re
    return re.sub(r";\s+(\w)", lambda m: ". " + m.group(1).upper(), t or "")

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
def about(k, books):
    def one(s):
        b = B2[s]; ms = b["mentions"]; who = sorted({m.get("creator") or m["show"] for m in ms})
        d = b["published"]
        return (f'<li><a href="/library/new/{s}/?utm_source=awards"><b>{E(b["title"])}</b></a> by {E(", ".join(b["authors"]))}, out {int(d[8:10])} {MON[int(d[5:7]) - 1]} {d[:4]}. '
                f'Named {len(ms)} {"time" if len(ms) == 1 else "times"} by {E(", ".join(who[:3]))}{" and more" if len(who) > 3 else ""}.</li>')
    return '<details class="aw-why"><summary>About the nominees</summary><ul>' + "".join(one(s) for s in books) + "</ul></details>"

def section(k, h, best, books):
    w = winner(k)
    won = ""
    if w:
        s, n, tot = w; b = B2[s]
        won = (f'<div class="aw-win" data-visual><img src="{b["cover"]}" alt="{E(b["title"])} cover" width="110" height="167"><div><p class="aw-wk">Readers&#39; pick, {round(100 * n / tot)}% of {tot} votes</p>'
               f'<p class="aw-wt">{E(b["title"])}</p><p>{E(", ".join(b["authors"]))}. <a href="/library/new/{s}/?utm_source=awards">Who is talking about it</a></p></div></div>')
    more = '<a href="/library/new/?utm_source=awards">Every new book podcasts and creators named</a>'
    big = " aw-all" if k == "year" else ""
    return (f'<section class="card aw-cat{big}" id="{k}" data-cat="{k}" aria-labelledby="aw-{k}-h">'
            f'<div class="aw-head"><h2 id="aw-{k}-h">{E(h)}</h2><p class="aw-st" data-state role="status" aria-live="polite">{"Voting closed" if final else "Tap the one you think is best"}</p></div>'
            f'{won}<ul class="aw-grid" role="list">{"".join(tile(k, s, i) for i, s in enumerate(books))}</ul>'
            f'<p class="aw-more">{more}</p>{about(k, books) if k != "year" else ""}</section>')

n_votes = sum((final or {}).get("totals", {}).values()) if final else 0
title = f"Best nonfiction books of {YEAR}, voted by readers · The Useful Library Awards"
desc = (f"The Useful Library Awards {YEAR}: readers vote for the best new nonfiction of {YEAR}, picked from the books podcasts and creators named most, in 4 areas plus Book of the Year. "
        + ("Winners announced 1 Jan 2027." if final else "Vote until 31 Dec. Winners on 1 Jan 2027."))
lists = [{"@type": "ItemList", "name": h, "url": BASE + PATH + "#" + k, "numberOfItems": len(bs),
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Book", "name": B2[s]["title"], "author": [{"@type": "Person", "name": a} for a in B2[s]["authors"]], "datePublished": B2[s]["published"], "url": BASE + f"/library/new/{s}/"}} for i, s in enumerate(bs)]}
         for k, h, _, bs in CATS]
faq = [("How do the awards work?", f"Readers vote for the best new nonfiction book of {YEAR} in 4 areas (mind and meaning, health and the body, work, money and tech, science and big ideas) plus Book of the Year. 1 vote per category per device. You can change your vote until voting closes."),
       ("Which books can win?", f"Nonfiction books released between 12 Nov 2025 and 10 Nov 2026 that the podcasts and creators we follow named. Each one is checked against Apple Books and Open Library. In each area, the 5 named most often are the nominees."),
       ("When are the winners announced?", "Voting closes on 31 Dec 2026 at 23:59 IST. The winners go up on this page on 1 Jan 2027."),
       ("Can I see the results?", "Yes, right after you vote in a category. Counts stay hidden until then, so early votes don't sway yours."),
       ("Do you store my name or email?", "No. A vote is tied to a random id saved on your device. We store a scrambled version of it, never your name, email or IP address.")]
if final:
    faq[2] = ("Who won?", " ".join(f"{h}: {B2[w[0]]['title']}." for k, h, _, _ in CATS if (w := winner(k))))
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebPage", "url": BASE + PATH, "name": f"The Useful Library Awards {YEAR}", "description": desc, "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"},
     "datePublished": "2026-12-10", "dateModified": "2027-01-01" if final else "2026-12-10", "publisher": {"@id": BASE + "/#org"}},
    *lists,
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": f"Awards {YEAR}"}]},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}

shelf = "".join(f'<img src="{B2[c[3][0]]["cover"]}" alt="" width="120" height="182" style="--r:{r}deg">' for c, r in zip(CATS[:4], (-8, -3, 3, 8)))
main = f'''<main id="main" class="wrap aw-page" data-proof="readers" data-awards data-close="2026-12-31T18:30:00Z" data-final="{1 if final else 0}">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li aria-current="page">Awards {YEAR}</li></ol></nav>
<section class="aw-hero">
<div><h1 class="rise">The Useful Library Awards {YEAR}</h1>
<p class="lede rise d1">{f"The readers have voted. Here is the best new nonfiction of {YEAR}." if final else f"The best new nonfiction of {YEAR}, picked from the books podcasts and creators named most. Pick 1 in each area. Readers vote, we count, and the winners go up here on 1 Jan."}</p>
<p class="aw-meta rise d2" data-meta>{f"{n_votes} votes from readers in {len((final or {}).get('totals', {}))} categories." if final else "Voting closes 31 Dec, 23:59 IST."} <span data-left></span></p>
<p class="aw-prog rise d2" data-prog hidden></p></div>
<div class="aw-shelf rise d1" data-visual aria-hidden="true">{shelf}</div>
</section>
<nav class="aw-jump" aria-label="Categories">{"".join(f'<a href="#{k}">{E(h.replace("Best new book on ", "").replace(f" {YEAR}", "").capitalize())}</a>' for k, h, _, _ in CATS)}</nav>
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

# 10 Dec 2026 rebuild: classic book pages lose their old vote block; new-book pages show theirs (build_new_books.py
# reads library/data/awards_2026.json).
import re, glob as _glob
for f in _glob.glob(os.path.join(L, "books", "*", "index.html")):
    t0 = open(f).read(); t = re.sub(r"<!--awd-->.*?<!--/awd-->\n?", "", t0, flags=re.S)
    if t != t0: open(f, "w").write(t)

import library_leads; library_leads.run()  # parity row 16: lessons signup on every page type
import google_hold; google_hold.apply()  # L-978: rebuilt pages keep the Google hold tag
