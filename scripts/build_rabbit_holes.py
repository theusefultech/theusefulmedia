#!/usr/bin/env python3
"""Builds /library/rabbit-holes/ (parity row 13): 1 idea traced through 3 books, what each adds, in reading order.
Data: scripts/rabbit_holes_data.py. Free, no Claude. Usage: python3 scripts/build_rabbit_holes.py"""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from library_kit import C, B, E, BASE, L, cov, lead  # noqa: E402
from rabbit_holes_data import HOLES  # noqa: E402

TODAY = datetime.date.today().isoformat()
CSS = """<style>
.rh-hero{display:grid;gap:22px;align-items:center}
.rh-trail{position:relative;height:190px;max-width:360px}
.rh-trail img{position:absolute;width:104px;height:157px;object-fit:cover;border-radius:4px 6px 6px 4px;box-shadow:0 12px 26px rgba(28,43,36,.28);transition:transform .5s var(--ease)}
.rh-trail img:nth-of-type(1){left:0;top:24px;transform:rotate(-6deg)}
.rh-trail img:nth-of-type(2){left:118px;top:6px;transform:rotate(2deg)}
.rh-trail img:nth-of-type(3){left:236px;top:28px;transform:rotate(7deg)}
.rh-trail:hover img{transform:none}
.rh-trail svg{position:absolute;left:30px;top:150px;width:290px;height:40px}
.rh-steps{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:16px;counter-reset:rh}
.rh-step{display:grid;grid-template-columns:92px minmax(0,1fr);gap:16px;background:var(--card);border-radius:22px;padding:18px;box-shadow:0 1px 0 var(--line);position:relative}
.rh-step img{width:92px;height:139px;object-fit:cover;border-radius:4px 6px 6px 4px;box-shadow:0 8px 18px rgba(28,43,36,.22)}
.rh-step h2{font-size:22px;line-height:1.15;font-weight:700;padding-right:34px}.rh-step h2 a{color:var(--text);text-decoration:none}.rh-step h2 a:hover{color:var(--green)}
.rh-by{font-size:14px;color:var(--muted);margin-top:2px}
.rh-says{margin-top:10px;font-size:16px;color:var(--ink2)}
.rh-adds{margin-top:10px;font-size:16px;background:var(--mint);border-radius:12px;padding:10px 12px}
.rh-adds b{color:var(--green)}
.rh-n{position:absolute;right:14px;top:12px;width:28px;height:28px;border-radius:50%;background:var(--text);color:var(--bg);font-size:15px;font-weight:700;display:grid;place-items:center}
.rh-today{background:var(--text);color:var(--bg);border-radius:22px;padding:20px}
.rh-today h2{font-size:22px;font-weight:700;margin-bottom:6px}
.rh-more{display:flex;flex-wrap:wrap;gap:10px}
.rh-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.rh-card{display:flex;gap:14px;align-items:center;background:var(--card);border-radius:20px;padding:14px;box-shadow:0 1px 0 var(--line);text-decoration:none;color:var(--text);transition:transform .25s var(--ease)}
.rh-card:hover{transform:translateY(-2px)}.rh-card:active{transform:scale(.98)}
.rh-mini{position:relative;width:88px;height:84px;flex:none}
.rh-mini img{position:absolute;width:48px;height:72px;object-fit:cover;border-radius:3px;box-shadow:0 4px 10px rgba(28,43,36,.22)}
.rh-mini img:nth-child(1){left:0;top:8px;transform:rotate(-6deg)}.rh-mini img:nth-child(2){left:20px;top:2px}.rh-mini img:nth-child(3){left:40px;top:10px;transform:rotate(6deg)}
.rh-card b{display:block;font-size:18px}.rh-card small{color:var(--muted);font-size:14px}
@media (max-width:420px){.rh-step{grid-template-columns:72px minmax(0,1fr);gap:12px;padding:14px}.rh-step img{width:72px;height:109px}.rh-trail{transform:scale(.92);transform-origin:left top}}
</style>"""
ARROW = '<svg viewBox="0 0 290 40" aria-hidden="true"><path d="M8 20 C 70 40, 110 0, 145 20 S 220 40, 282 18" fill="none" stroke="var(--brass)" stroke-width="2.5" stroke-dasharray="6 7" stroke-linecap="round"/><path d="M272 10 L284 18 L272 26" fill="none" stroke="var(--brass)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def crumbs(*items):
    li = "".join(f'<li><a href="{u}">{E(t)}</a></li>' if u else f'<li aria-current="page">{E(t)}</li>' for t, u in items)
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{li}</ol></nav>'


def page(h, others):
    path = f"/library/rabbit-holes/{h['slug']}/"
    books = [B[s[0]] for s in h["steps"]]
    names = ", ".join(b["t"] for b in books[:2]) + " and " + books[2]["t"]
    desc = f"{h['idea']} in 3 books: {names}. What each one adds, the order to read them, and 1 thing to try today."
    faq = [(f"What is the best book on {h['idea'].lower()}?", f"Start with {books[0]['t']} by {books[0]['by']}. {h['steps'][0][3]}"),
           (f"Which books teach {h['idea'].lower()}?", f"{names}. " + " ".join(f"{b['t']}: {s[3]}" for b, s in zip(books, h["steps"]))),
           ("What can I try today?", h["today"])]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": BASE + path, "url": BASE + path, "name": h["title"], "description": desc, "datePublished": TODAY, "dateModified": TODAY,
         "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}, "author": {"@id": BASE + "/library/about/#raja"}},
        {"@type": "ItemList", "name": h["h1"], "itemListOrder": "https://schema.org/ItemListOrderAscending", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": BASE + f"/library/books/{s[0]}/", "item": {"@type": "Book", "name": B[s[0]]["t"], "author": {"@type": "Person", "name": B[s[0]]["by"]}, "datePublished": str(B[s[0]]["year"])}} for i, s in enumerate(h["steps"])]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": "Rabbit holes", "item": BASE + "/library/rabbit-holes/"}, {"@type": "ListItem", "position": 3, "name": h["idea"], "item": BASE + path}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    trail = "".join(f'<img src="{cov(s[0])}" alt="{E(B[s[0]]["t"])} cover" width="104" height="157">' for s in h["steps"])
    steps = ""
    for i, (slug, where, says, adds) in enumerate(h["steps"]):
        b = B[slug]
        steps += (f'<li class="rh-step"><span class="rh-n" aria-hidden="true">{i + 1}</span><a href="/library/books/{slug}/"><img src="{cov(slug)}" alt="{E(b["t"])} cover" width="92" height="139" loading="lazy"></a>'
                  f'<div><h2><a href="/library/books/{slug}/">{E(b["t"])}</a></h2><p class="rh-by">{E(b["by"])}, {b["year"]} · {E(where)}</p>'
                  f'<p class="rh-says">{E(says)}</p><p class="rh-adds"><b>What it adds:</b> {E(adds)}</p></div></li>')
    more = "".join(card(o) for o in others[:3])
    main = f'''<main id="main" class="wrap">
{crumbs(("Library", "/library/"), ("Rabbit holes", "/library/rabbit-holes/"), (h["idea"], None))}
<section class="rh-hero"><div class="rh-trail rise" data-visual aria-hidden="true">{trail}{ARROW}</div>
<div><h1 class="rise d1" style="font-size:clamp(36px,6vw,60px)">{E(h["h1"])}</h1><p class="lede rise d2" style="margin-top:12px">{E(h["lede"])}</p></div></section>
<section aria-label="The 3 books in reading order"><ol class="rh-steps">{steps}</ol></section>
<section class="rh-today"><h2>Try it today</h2><p>{E(h["today"])}</p></section>
<section class="rh-more"><a class="btn btn-line" href="{h["idea_page"]}">The idea on 1 page</a><a class="btn btn-line" href="{h["best"]}">More books on this</a></section>
<section><h2 style="font-size:26px;font-weight:700;margin-bottom:12px">More rabbit holes</h2><div class="rh-grid">{more}</div></section>
{lead("rabbit-" + h["slug"])}
'''
    out = C.head_for(h["title"] + " · The Useful Library", desc, path, ld) + CSS + "</head>" + C.body_top + main + "</main>" + C.foot
    os.makedirs(os.path.join(L, "rabbit-holes", h["slug"]), exist_ok=True)
    open(os.path.join(L, "rabbit-holes", h["slug"], "index.html"), "w", encoding="utf-8").write(out)


def card(h):
    imgs = "".join(f'<img src="{cov(s[0])}" alt="" width="48" height="72" loading="lazy">' for s in h["steps"])
    return f'<a class="rh-card" href="/library/rabbit-holes/{h["slug"]}/"><span class="rh-mini" aria-hidden="true">{imgs}</span><span><b>{E(h["idea"])}</b><small>{" → ".join(E(B[s[0]]["t"]) for s in h["steps"])}</small></span></a>'


def hub():
    path = "/library/rabbit-holes/"
    title = "Rabbit holes: 1 idea, 3 books, what each adds"
    desc = f"{len(HOLES)} ideas traced through 3 nonfiction books each, in the order to read them: the habit loop, time blocking, pay yourself first, saying no and more."
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": BASE + path, "url": BASE + path, "name": title, "description": desc, "dateModified": TODAY, "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + f"/library/rabbit-holes/{h['slug']}/", "name": h["h1"]} for i, h in enumerate(HOLES)]},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": "Rabbit holes", "item": BASE + path}]}]}
    trail = "".join(f'<img src="{cov(s[0])}" alt="" width="104" height="157">' for s in HOLES[0]["steps"])
    main = f'''<main id="main" class="wrap">
{crumbs(("Library", "/library/"), ("Rabbit holes", None))}
<section class="rh-hero"><div class="rh-trail rise" data-visual aria-hidden="true">{trail}{ARROW}</div>
<div><h1 class="rise d1" style="font-size:clamp(36px,6vw,60px)">Rabbit holes</h1><p class="lede rise d2" style="margin-top:12px">1 idea, followed through 3 books. Each book adds something the others miss, so read them in this order. Every step links to the chapter-by-chapter page for that book.</p></div></section>
<section><div class="rh-grid">{"".join(card(h) for h in HOLES)}</div></section>
{lead("rabbit-holes")}
'''
    out = C.head_for(title + " · The Useful Library", desc, path, ld) + CSS + "</head>" + C.body_top + main + "</main>" + C.foot
    open(os.path.join(L, "rabbit-holes", "index.html"), "w", encoding="utf-8").write(out)


if __name__ == "__main__":
    for i, h in enumerate(HOLES):
        page(h, [o for o in HOLES[i + 1:] + HOLES[:i] if o["area"] == h["area"]] + [o for o in HOLES[i + 1:] + HOLES[:i] if o["area"] != h["area"]])
    hub()
    print(f"rabbit holes: {len(HOLES)} pages + hub")
