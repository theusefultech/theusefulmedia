"""Builds Library idea pages (/library/ideas/<slug>/) and Idea of the Day (/library/today/), Library parity item 6
(Raja, 10 Dec 2026), like App of the Day on The Useful Apps. Data: scripts/ideas_data.py.
Idea of the Day: 1 idea a day in IDEAS order from 10 Dec 2026, cycling. Only today and earlier days are shown.
The Library today workflow re-runs this script at 00:05 IST and commits, so the page turns over by itself.
Also adds the new ideas to the /library/ideas/ hub (idempotent, between <!--ideas2--> markers).
Usage: python3 scripts/build_ideas.py [YYYY-MM-DD]   (date defaults to today in IST)"""
import os, sys, json, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from library_kit import C, B, E, BASE, L, cov, ver, go, plural, reads
from ideas_data import IDEAS
START = datetime.date(2026, 12, 10)
TODAY = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)).date()
BY = {i["slug"]: i for i in IDEAS}
AREA = {"habits": "Habits", "focus": "Focus", "money": "Money", "mindset": "Mindset"}
def day_idea(d): return IDEAS[(d - START).days % len(IDEAS)]
def src(i):
    b = B[i["book"]]
    return f'{b["t"]}, {b["units"][i["unit"]][1].split(": ")[0]}' if i["unit"] is not None else b["t"]

def head(title, desc, path, ld, og):
    h = C.head_for(title, desc, path, ld, og)
    h = h.replace(f'<link rel="stylesheet" href="/library/compare/compare.css?v={ver("library/compare/compare.css")}">',
                  f'<link rel="stylesheet" href="/library/compare/compare.css?v={ver("library/compare/compare.css")}">\n<link rel="stylesheet" href="/library/today/today.css?v={ver("library/today/today.css")}">')
    return h + f'<script src="/library/today/today.js?v={ver("library/today/today.js")}" defer></script>\n'

def steps_html(i):
    return (f'<section class="card id-try" data-try="{i["slug"]}" data-proof="tool" aria-labelledby="try-h"><h2 id="try-h" style="font-size:28px">Try it today</h2><p class="id-sub">Tap each step when it&#39;s done. Saved on this device.</p><ol class="id-steps">'
            + "".join(f'<li><button type="button" aria-pressed="false" data-step="{n}"><span class="id-tick" aria-hidden="true"></span><span>{E(s)}</span></button></li>' for n, s in enumerate(i["steps"]))
            + '</ol><p class="id-done" data-done hidden>Done for today. Come back tomorrow for a new idea.</p></section>')

def rel_card(s):
    r = BY[s]; b = B[r["book"]]
    return f'<a class="cv-card lift" href="/library/ideas/{s}/"><span class="cv-mini"><img src="{cov(r["book"])}" alt="" width="44" height="66" loading="lazy"></span><span><b>{E(r["t"])}</b><small>{E(b["t"])}</small></span></a>'

def idea_page(i):
    b = B[i["book"]]; path = f"/library/ideas/{i['slug']}/"
    title = f"{i['t']}: what it is, an example, and how to try it today"
    desc = f"{i['def']} From {b['t']} by {b['by']}, with an example, why it works and 3 steps to try today."[:300]
    faq = [(f"What is {i['t'][0].lower() + i['t'][1:]}?", i["def"]),
           (f"What's an example?", i["example"]),
           (f"Which book is it from?", f"{b['t']} by {b['by']}" + (f", {b['units'][i['unit']][1].split(': ')[0]}." if i["unit"] is not None else ".") + f" Read {reads(b)} of its {len(b['units'])} {plural(b, 2)}. The book page says which.")]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": title, "description": desc, "url": BASE + path, "about": {"@type": "Book", "name": b["t"], "author": {"@type": "Person", "name": b["by"]}},
         "author": {"@id": BASE + "/library/about/#raja"}, "publisher": {"@id": BASE + "/#org"}, "datePublished": "2026-12-10", "dateModified": "2026-12-10", "image": BASE + cov(i["book"])},
        {"@type": "HowTo", "name": f"How to try {i['t'].lower()} today", "step": [{"@type": "HowToStep", "position": n + 1, "text": s} for n, s in enumerate(i["steps"])]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": "Ideas", "item": BASE + "/library/ideas/"}, {"@type": "ListItem", "position": 3, "name": i["t"]}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    o = i["other"]
    other = (f'<section class="card id-other" aria-labelledby="oth-h"><h2 id="oth-h" style="font-size:24px">What another book adds</h2><a class="cv-book" href="/library/books/{o[0]}/"><img src="{cov(o[0])}" alt="{E(B[o[0]]["t"])} cover" width="64" height="97" loading="lazy"><span><b>{E(B[o[0]]["t"])}</b><small>{E(B[o[0]]["by"])}</small></span></a><p>{E(o[1])}</p></section>') if o else ""
    main = f'''<main id="main" class="wrap id-page">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li><a href="/library/ideas/">Ideas</a></li><li aria-current="page">{E(i["t"])}</li></ol></nav>
<section class="id-hero" data-visual>
<a class="id-cover rise" href="/library/books/{i["book"]}/"><img src="{cov(i["book"])}" alt="{E(b["t"])} cover" width="150" height="227"></a>
<div><p class="id-src rise d1">{E(AREA[i["area"]])} · from {E(src(i))}</p><h1 class="rise d1">{E(i["t"])}</h1><p class="lede rise d2">{E(i["def"])}</p></div>
</section>
<section class="id-two">
<div class="card"><h2 style="font-size:24px">How it works</h2><p>{E(i["what"])}</p></div>
<div class="card id-ex"><h2 style="font-size:24px">An example</h2><p>{E(i["example"])}</p></div>
</section>
{steps_html(i)}
<section class="id-two">
<div class="card"><h2 style="font-size:24px">Why it works</h2><p>{E(i["why"])}</p></div>
<div class="card"><h2 style="font-size:24px">Where people go wrong</h2><ul class="id-ul">{"".join(f"<li>{E(m)}</li>" for m in i["mistakes"])}</ul></div>
</section>
{other}
<section class="card id-book" aria-labelledby="bk-h"><h2 id="bk-h" style="font-size:24px">Read the source</h2><a class="cv-book" href="/library/books/{i["book"]}/?utm_source=idea"><img src="{cov(i["book"])}" alt="" width="64" height="97" loading="lazy"><span><b>{E(b["t"])}</b><small>{E(b["by"])}, {b["year"]} · read {reads(b)} of {len(b["units"])} {plural(b, len(b["units"]))}</small></span></a>
<div class="bl-actions"><a class="btn btn-green" href="/library/books/{i["book"]}/?utm_source=idea">Which {plural(b, 2)} to read</a><a class="btn btn-line" href="{go(b["t"], b["by"])}" rel="sponsored nofollow">Get the book</a></div></section>
<section class="card" aria-labelledby="iq-h"><h2 id="iq-h" style="font-size:28px">Questions</h2>
{"".join(f'<details style="margin-top:14px"><summary style="font-weight:700;cursor:pointer;min-height:44px;display:flex;align-items:center">{E(q)}</summary><p style="margin-top:4px;color:var(--ink2)">{E(a)}</p></details>' for q, a in faq)}</section>
<section aria-labelledby="ir-h"><h2 id="ir-h" style="font-size:28px">Pairs well with</h2><div class="cv-list">{"".join(rel_card(s) for s in i["related"] if s in BY)}</div>
<p style="margin-top:12px"><a href="/library/today/?utm_source=idea">See today's Idea of the Day</a></p></section>
'''
    out = head(title + " · The Useful Library", desc, path, ld, f"/library/og/idea-{i['slug']}.png") + "</head>" + C.body_top + main + "</main>" + C.foot
    os.makedirs(os.path.join(ROOT, path.strip("/")), exist_ok=True)
    open(os.path.join(ROOT, path.strip("/"), "index.html"), "w").write(out)

for i in IDEAS: idea_page(i)

# Idea of the Day
t = day_idea(TODAY); tb = B[t["book"]]
past = [(TODAY - datetime.timedelta(days=k), day_idea(TODAY - datetime.timedelta(days=k))) for k in range(1, 7) if TODAY - datetime.timedelta(days=k) >= START]
fmt = lambda d: d.strftime("%a %-d %b")
path = "/library/today/"
ld = {"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "url": BASE + path, "name": "Idea of the Day", "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}, "dateModified": TODAY.isoformat(),
      "mainEntity": {"@type": "CreativeWork", "name": t["t"], "url": BASE + f"/library/ideas/{t['slug']}/", "about": {"@type": "Book", "name": tb["t"]}}}]}
main = f'''<main id="main" class="wrap id-page td-page">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li aria-current="page">Idea of the Day</li></ol></nav>
<section class="td-card rise" data-visual>
<p class="td-k">Idea of the Day · {E(TODAY.strftime("%A %-d %B"))}</p>
<div class="td-in"><img src="{cov(t["book"])}" alt="{E(tb["t"])} cover" width="140" height="212"><div><h1>{E(t["t"])}</h1><p class="lede">{E(t["def"])}</p><p class="id-src">from {E(src(t))}</p></div></div>
</section>
{steps_html(t)}
<div class="bl-actions"><a class="btn btn-green" href="/library/ideas/{t["slug"]}/?utm_source=today">The full idea, with an example</a><a class="btn btn-line" href="/library/game/?utm_source=today">Play today's Mystery Book</a></div>
{f'<section aria-labelledby="tdp-h"><h2 id="tdp-h" style="font-size:28px">Earlier this week</h2><div class="cv-list">' + "".join(f'<a class="cv-card lift" href="/library/ideas/{x["slug"]}/"><span class="cv-mini"><img src="{cov(x["book"])}" alt="" width="44" height="66" loading="lazy"></span><span><b>{E(x["t"])}</b><small>{fmt(d)} · {E(B[x["book"]]["t"])}</small></span></a>' for d, x in past) + "</div></section>" if past else ""}
<p class="ak-src" style="font-size:14px;color:var(--muted)">A new idea from a book we've broken down, every day at midnight IST. Our pick, never paid.</p>
'''
out = head(f"Idea of the Day: {t['t']} · The Useful Library", f"Today's idea: {t['def']} 3 steps to try it today.", path, ld, f"/library/og/idea-{t['slug']}.png") + "</head>" + C.body_top + main + "</main>" + C.foot
os.makedirs(os.path.join(L, "today"), exist_ok=True)
open(os.path.join(L, "today", "index.html"), "w").write(out)

# ideas hub: list the new idea pages
import re
hub = os.path.join(L, "ideas", "index.html"); s = open(hub).read()
s = re.sub(r"<!--ideas2-->.*?<!--/ideas2-->\n?", "", s, flags=re.S)
blk = ('<!--ideas2--><section class="reveal" aria-labelledby="ideas2-h" style="display:flex;flex-direction:column;gap:12px"><h2 id="ideas2-h" style="font-size:32px">Ideas from the books, with steps for today</h2><div class="cv-list" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:10px">'
       + "".join(f'<a class="card lift" style="padding:14px 18px;text-decoration:none;color:var(--text);display:flex;gap:14px;align-items:center" href="/library/ideas/{i["slug"]}/"><img src="{cov(i["book"])}" alt="" width="36" height="54" style="border-radius:3px;box-shadow:0 2px 6px rgba(28,43,36,.2)"><span><b>{E(i["t"])}</b><br><small style="color:var(--muted)">{E(AREA[i["area"]])} · {E(B[i["book"]]["t"])}</small></span></a>' for i in IDEAS)
       + '</div><p><a href="/library/today/">Idea of the Day</a></p></section><!--/ideas2-->\n')
m = "</main>"
s = s.replace(m, blk + m, 1)
open(hub, "w").write(s)
print("ideas ok:", len(IDEAS), "pages; today:", TODAY, t["slug"])

import library_leads; library_leads.run()  # parity row 16: lessons signup on every page type
import google_hold; google_hold.apply()  # L-978: rebuilt pages keep the Google hold tag
