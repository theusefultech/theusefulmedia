#!/usr/bin/env python3
"""Dock or Delete pages on theusefulmedia.com (L-100, Raja 10 Dec 2026).

Builds:
  /dock-or-delete/                  subscribe page (stopgap until the full home page)
  /dock-or-delete/apple-ad-prices/  ad price sheet, from dock-or-delete/apple-ad-prices/prices.json

Refresh the sheet: re-check every outlet's own sponsor page, edit prices.json (prices, dates, buyers,
"checked"), run `python3 scripts/build_dod.py`. Header and footer are copied from /tech/ so they stay standard.
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOD = os.path.join(ROOT, "dock-or-delete")
SITE = "https://theusefulmedia.com"
LIST = "dockside"  # useful-signup list name for Beehiiv pub_b8351ed3 (kept on purpose, see L-100)

tech = open(os.path.join(ROOT, "tech", "index.html")).read()
HEADER = re.search(r'<header class="site-header">.*?</header>', tech, re.S).group(0).replace(' aria-current="page"', "")
FOOTER = re.search(r'<footer class="site-footer sf2">.*?</footer>', tech, re.S).group(0)
FOOTER = FOOTER.replace('id="email-footer"', 'id="email-footer-dod"').replace('for="email-footer"', 'for="email-footer-dod"')

E = html.escape
U = lambda src: f"utm_source=theusefulmedia&utm_medium=web&utm_campaign=dock-or-delete&utm_content={src}"


def head(title, desc, path, og, ld, extra_css=""):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>try{{var t=localStorage.getItem("tumc-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="The Useful Media Co">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FAFAF8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
{"".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' + chr(10) for x in ld)}<link rel="stylesheet" href="/assets/styles.css">
<link rel="stylesheet" href="/tech/tech.css">
<link rel="stylesheet" href="/dock-or-delete/dod.css?v=3">
<script src="/assets/ink.js?v=1" defer></script>
<script src="/assets/site.js" defer></script>
<script src="/tech/tech.js?v=20261214c" defer></script>
<script src="/dock-or-delete/dod.js?v=2" defer></script>
<script src="/apps/hit.js" defer></script>
<link rel="icon" href="/dock-or-delete/img/icon.svg" type="image/svg+xml">
</head>
<body class="nl dod">
<a class="skip" href="#main">Skip to content</a>
{HEADER}
'''


def tail():
    return f'''{FOOTER}
<div class="progress" aria-hidden="true"></div>
<div class="toast" role="status" aria-live="polite"></div>
</body>
</html>
'''


def form(src, label, fid):
    return f'''<div class="signup dod-signup">
      <form class="signup-form" data-signup data-list="{LIST}" data-source="dod-{src}" data-campaign="dock-or-delete" data-next="stay" novalidate>
        <label class="visually-hidden" for="{fid}">Email address</label>
        <input id="{fid}" type="email" name="email" inputmode="email" autocomplete="email" autocapitalize="off" spellcheck="false" placeholder="you@app.com" required>
        <input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
        <button type="submit"><span class="btn-label">{label}</span></button>
      </form>
      <div class="signup-msg" aria-live="polite"></div>
      <div class="ts-slot"></div>
    </div>'''


WORDMARK = ('<span class="dod-wm"><img class="only-light" src="/dock-or-delete/img/wordmark-light.svg" alt="Dock or Delete" width="777" height="210">'
            '<img class="only-dark" src="/dock-or-delete/img/wordmark-dark.svg" alt="Dock or Delete" width="777" height="210"></span>')
COVER = ('<figure class="dod-cover" data-visual>'
         '<img class="only-light" src="/dock-or-delete/img/cover.png" alt="Editorial illustration of a floating macOS Dock with minimalist ceramic app tiles, one purple hero tile, a grey tile tipping off the right edge, and Pinch peeking beside the dock" width="1200" height="550" fetchpriority="high">'
         '<img class="only-dark" src="/dock-or-delete/img/cover-dark.png" alt="Editorial illustration of a floating macOS Dock on pure black with dark slate app tiles, one purple hero tile, a tile tipping off the right edge, and Pinch peeking beside the dock" width="1200" height="550" loading="lazy"></figure>')

TOOLS = [
    ("Rejection Decoder", "/apps/developers/rejections/", "Paste your App Store rejection, get the fix and a reply to App Review."),
    ("Why people quit", "/apps/developers/why-people-quit/", "856 low-star App Store reviews sorted by the reason people left."),
    ("App pricing", "/apps/developers/app-pricing/", "Typical price of the top 100 paid apps in 14 categories and 14 countries."),
    ("Launch planner", "/apps/developers/launch-planner/", "See which days Apple events, iOS releases and the holiday review slowdown will bury a launch."),
    ("Where to submit", "/apps/developers/where-to-submit/", "16 places to submit a Mac or iPhone app, compared on cost, wait and audience."),
]


def tools_block(src):
    rows = "".join(f'<li><a href="{p}?{U(src)}"><b>{t}</b><span>{d}</span></a></li>' for t, p, d in TOOLS)
    return f'<ul class="dod-tools">{rows}</ul>'


# ---------------------------------------------------------------- price sheet
D = json.load(open(os.path.join(DOD, "apple-ad-prices", "prices.json")))
RATE = D["eur_usd"]
CHK = D["checked_label"]


def usd(o):
    return round(o["price"] * RATE) if o["currency"] == "EUR" else o["price"]


def money(n):
    return f"${n:,.0f}"


def listed(o):
    return (f"€{o['price']:,}" if o["currency"] == "EUR" else money(o["price"]))


rows = []
for o in D["outlets"]:
    o["usd"] = usd(o)
    o["per1k"] = int(o["usd"] / (o["per1k_base"] / 1000) + 0.5)
for o in sorted(D["outlets"], key=lambda o: -o["usd"]):
    if o["buyers"]:
        b = ", ".join(f'<a href="{x["url"]}" rel="noopener" target="_blank">{E(x["name"])}</a> ({x["date"]})' for x in o["buyers"])
        buyers = f'<p class="ad-buy"><b>Recent app buyers:</b> {b}</p>'
    elif o.get("buyers_text"):
        buyers = f'<p class="ad-buy"><b>Recent buyers:</b> <a href="{o["buyers_url"]}" rel="noopener" target="_blank">{E(o["buyers_text"])}</a></p>'
    else:
        buyers = '<p class="ad-buy"><b>Recent buyers:</b> not listed with dates on the pages we checked.</p>'
    note = f'<p class="ad-note">{E(o["note"])}</p>' if o["note"] else ""
    icon = f'/dock-or-delete/img/outlets/{o["icon"]}'
    conv = f'<span class="ad-conv">about {money(o["usd"])}</span>' if o["currency"] == "EUR" else ""
    who = "Apple users" if o["reach"] == "apple" else "Apple developers"
    rows.append(f'''<li class="ad-row" data-reach="{o["reach"]}" data-usd="{o["usd"]}" data-per1k="{o["per1k"]}">
  <details>
    <summary>
      <img src="{icon}" alt="" width="36" height="36" loading="lazy">
      <span class="ad-id"><b>{E(o["name"])}</b><span>{E(o["short"])}</span></span>
      <span class="ad-pr"><b>{listed(o)}</b><span>{"an" if o["unit"]=="issue" else "a"} {o["unit"]}{(" · about " + money(o["usd"])) if o["currency"]=="EUR" else ""}</span><span>{money(o["per1k"])} per 1,000<i class="ad-lab"> {o["per1k_label"]}</i></span></span>
      <span class="ad-chev" aria-hidden="true"></span>
    </summary>
    <div class="ad-more">
      <p>{E(o["format"])}</p>
      <p>Reaches {who}. {E(o["audience"])}</p>
      {buyers}{note}
      <p><a href="{o["sponsor_url"]}" rel="noopener" target="_blank">{E(o["name"])} sponsor page</a></p>
    </div>
  </details>
</li>''')

lo = min(D["outlets"], key=lambda o: o["usd"])
hi = max(D["outlets"], key=lambda o: o["usd"])
N = len(D["outlets"])
apple = [o for o in D["outlets"] if o["reach"] == "apple"]
dev = [o for o in D["outlets"] if o["reach"] == "dev"]
cheap_week = min(apple, key=lambda o: o["usd"])
cheap_dev = min(dev, key=lambda o: o["usd"])
art = lambda u: "an" if u == "issue" else "a"
answer = (f"{N} Apple outlets list an ad price on their own sponsor page. Their main sponsor slots run from {money(lo['usd'])} {art(lo['unit'])} {lo['unit']} "
          f"({lo['name']}) to {money(hi['usd'])} {art(hi['unit'])} {hi['unit']} ({hi['name']}). Checked on each page on {CHK}.")

FAQ = [
    ("How much does it cost to advertise an app on Daring Fireball?",
     f"{money(hi['price'])} for 1 week, the price Daring Fireball lists for 2027. That buys a sidebar ad on every page, a post in the RSS feed and a thank-you post. Weeks are sold through 28 Mar 2027 and the next open week starts 29 Mar (checked {CHK})."),
    ("What is the cheapest Apple blog to sponsor for a week?",
     f"{cheap_week['name']}, at {money(cheap_week['price'])} a week, of the {len(apple)} sites for Apple users that list a price. That is about {money(cheap_week['per1k'])} per 1,000 of the {cheap_week['per1k_label']} it states."),
    ("What is the cheapest way to reach iOS developers with an ad?",
     f"{cheap_dev['name']}, at {money(cheap_dev['price'])} an issue for the main slot, or $30 for a classified line. It states 3,200+ email subscribers."),
    ("How is price per 1,000 worked out?",
     "The listed price in dollars divided by the audience the outlet itself states on its sponsor page, per 1,000. Euro prices use the ECB rate of the check day. Weekly site slots and single newsletter issues are different formats, so compare within a format."),
]

ld_sheet = [
    {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{SITE}/#org", "name": "The Useful Media Co", "url": f"{SITE}/"},
        {"@type": "WebPage", "@id": f"{SITE}/dock-or-delete/apple-ad-prices/", "url": f"{SITE}/dock-or-delete/apple-ad-prices/",
         "name": "Where to advertise your app to Apple users, and what each slot costs", "description": answer,
         "dateModified": D["checked"], "publisher": {"@id": f"{SITE}/#org"}, "isPartOf": {"@id": f"{SITE}/dock-or-delete/#series"}},
        {"@type": "Dataset", "name": "Apple outlet ad prices", "description": answer, "dateModified": D["checked"],
         "creator": {"@id": f"{SITE}/#org"}, "license": "https://creativecommons.org/licenses/by/4.0/",
         "url": f"{SITE}/dock-or-delete/apple-ad-prices/",
         "distribution": {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE}/dock-or-delete/apple-ad-prices/prices.json"},
         "variableMeasured": ["listed price", "price unit", "stated audience", "price per 1,000"]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]},
    {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "Dock or Delete", "item": f"{SITE}/dock-or-delete/"},
        {"@type": "ListItem", "position": 3, "name": "Apple ad prices", "item": f"{SITE}/dock-or-delete/apple-ad-prices/"}]},
]

nop = ", ".join(f'<a href="{x["url"]}" rel="noopener" target="_blank">{x["name"]}</a>' for x in D["no_price"])
faq_html = "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in FAQ)

sheet = head("Where to advertise your app to Apple users, and what each slot costs",
             f"{N} Apple blogs and newsletters with their listed ad price, format, stated audience, price per 1,000 and recent app buyers. Main slots from {money(lo['usd'])} an issue to {money(hi['usd'])} a week. Checked {CHK}.",
             "/dock-or-delete/apple-ad-prices/", "/dock-or-delete/apple-ad-prices/og.jpg", ld_sheet) + f'''
<main id="main" class="dod-main">
<nav class="dod-crumb wrap" aria-label="Breadcrumb"><a class="dod-crumb-a" href="/dock-or-delete/">Dock or Delete</a> <span aria-hidden="true">/</span> Apple ad prices</nav>
<section class="wrap dod-hero dod-hero--sheet" aria-labelledby="sheet-title">
  <div class="dod-hero-copy">
    {WORDMARK}
    <h1 id="sheet-title">Where to advertise your app to Apple users, and what each slot costs</h1>
    <p class="dod-answer">{E(answer)}</p>
  </div>
  {COVER}
</section>

<section class="wrap dod-sheet" aria-labelledby="sheet-h">
  <div class="dod-sheet-main">
    <h2 id="sheet-h" class="visually-hidden">The {N} outlets</h2>
    <div class="dod-ctrl" role="group" aria-label="Sort and filter">
      <div class="seg" role="group" aria-label="Sort">
        <button type="button" data-sort="usd-desc" aria-pressed="true">Price, high to low</button><button type="button" data-sort="usd-asc" aria-pressed="false">Low to high</button><button type="button" data-sort="per1k" aria-pressed="false">Per 1,000</button>
      </div>
      <div class="seg" role="group" aria-label="Show">
        <button type="button" data-show="all" aria-pressed="true">All {N}</button><button type="button" data-show="apple" aria-pressed="false">Apple users</button><button type="button" data-show="dev" aria-pressed="false">Developers</button>
      </div>
    </div>
    <p class="visually-hidden" role="status" id="sort-status">Sorted by price, high to low. 7 shown.</p>
    <p class="ad-hint">Tap a row for the format, audience and recent buyers.</p>
    <ol class="ad-list" data-proof="measured">
{chr(10).join(rows)}
    </ol>
    <ul class="dod-fine">
      <li>Prices come from each outlet's own sponsor page on {CHK}, per week or per issue.</li>
      <li>The euro price is in dollars at the {D["eur_usd_note"]} (1 EUR = {RATE} USD).</li>
      <li>Per 1,000 is our maths: listed price divided by the audience the outlet states. Compare a weekly site slot with other weekly slots, and an issue with other issues.</li>
      <li>Not in the table: outlets that list no price on their sponsor page, such as {nop}.</li>
      <li>A price wrong? Email <a href="mailto:raja@theusefultech.com">raja@theusefultech.com</a> and we fix it from the source the same day.</li>
    </ul>
  </div>
  <aside class="dod-side" aria-label="Dock or Delete newsletter">
    <div class="dod-card dod-card--sub">
      <p class="dod-side-k">Free Monday newsletter</p>
      <h2>Get Dock or Delete</h2>
      <p>The money side of Apple apps, measured: what to ship, what to charge, how to keep users and where to promote.</p>
      {form("prices-side", "Subscribe free", "dod-e-side")}
      <p class="dod-side-fine">1 email every Monday. Unsubscribe in 1 click.</p>
    </div>
    <div class="dod-card dod-card--test">
      <div class="dod-test-head"><span class="dod-side-k">Smaller first test</span><b class="dod-test-price">$50</b></div>
      <h3>Featured launch on The Useful Apps</h3>
      <ul class="dod-test-pts">
        <li>14 days featured on home &amp; category</li>
        <li>Friday Useful Five spotlight (782 opens on 4 Dec)</li>
        <li>48-hour priority review</li>
      </ul>
      <a class="dod-test-btn" href="/apps/submit/?{U("prices-featured")}">Book a $50 Featured launch</a>
    </div>
  </aside>
</section>

<section class="wrap dod-sec" aria-labelledby="faq-h">
  <h2 id="faq-h">Questions developers ask</h2>
  <div class="dod-faq">{faq_html}</div>
</section>

<section class="wrap dod-sec" aria-labelledby="tools-h">
  <h2 id="tools-h">Free tools before you spend on ads</h2>
  {tools_block("prices-tools")}
</section>
</main>
''' + tail()
open(os.path.join(DOD, "apple-ad-prices", "index.html"), "w").write(sheet)

# ---------------------------------------------------------------- subscribe page
PARTS = [
    ("Ship by Friday 18 Dec", "4 checks before you submit, so a rejection doesn't eat Christmas week."),
    ("Price from what Black Friday showed", "How deep the sales we tracked went, how long they ran and what came after."),
    ("Keep the new users", "What 856 sorted low-star reviews say people quit over, and 1 fix for the paywall."),
    ("Promote in 7 places", f"Ad prices from {money(lo['usd'])} an issue to {money(hi['usd'])} a week, checked on each outlet's page."),
]
parts = "".join(f'<li><span class="dod-n" aria-hidden="true">{i}</span><div><b>{E(t)}</b><span>{E(d)}</span></div></li>' for i, (t, d) in enumerate(PARTS, 1))
ld_home = [
    {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{SITE}/#org", "name": "The Useful Media Co", "url": f"{SITE}/"},
        {"@type": "WebPage", "@id": f"{SITE}/dock-or-delete/", "url": f"{SITE}/dock-or-delete/", "name": "Dock or Delete",
         "description": "A free weekly email for people who make Apple apps.", "publisher": {"@id": f"{SITE}/#org"}},
        {"@type": "CreativeWorkSeries", "@id": f"{SITE}/dock-or-delete/#series", "name": "Dock or Delete", "url": f"{SITE}/dock-or-delete/", "publisher": {"@id": f"{SITE}/#org"},
         "description": "The money side of Apple apps, measured. 1 email every Monday: what to ship, what to charge, how to keep users and where to promote.",
         "isAccessibleForFree": True, "inLanguage": "en"}]},
    {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "Dock or Delete", "item": f"{SITE}/dock-or-delete/"}]},
]
home = head("Dock or Delete: the money side of Apple apps, measured",
            "A free email every Monday for people who make Apple apps: what to ship, what to charge, how to keep users and where to promote. Built on prices and reviews we collect ourselves.",
            "/dock-or-delete/", "/dock-or-delete/og.jpg", ld_home) + f'''
<main id="main" class="dod-main">
<section class="wrap dod-hero" aria-labelledby="dod-title">
  <div class="dod-hero-copy">
    {WORDMARK}
    <h1 id="dod-title">The money side of Apple apps, measured</h1>
    <p class="nl-lede">1 email every Monday for people who make Apple apps: what to ship, what to charge, how to keep users and where to promote. Free.</p>
    {form("page-top", "Get Monday's issue", "dod-e-top")}
    <p class="dod-proof" data-proof="measured">Built on data we collect ourselves: prices of 611 Apple apps we track every day, 856 sorted App Store reviews and ad prices from each outlet's own page.</p>
  </div>
  {COVER}
</section>

<section class="wrap dod-sec" aria-labelledby="i1-h">
  <h2 id="i1-h">Issue 1, Monday 14 Dec: your Christmas launch kit</h2>
  <ol class="dod-parts">{parts}</ol>
  <a class="dod-sheet-link" href="/dock-or-delete/apple-ad-prices/">
    <img src="/dock-or-delete/img/outlets/df.webp" alt="" width="40" height="40" loading="lazy"><img src="/dock-or-delete/img/outlets/512.webp" alt="" width="40" height="40" loading="lazy"><img src="/dock-or-delete/img/outlets/idw.webp" alt="" width="40" height="40" loading="lazy">
    <span><b>Read the ad price sheet now</b><span>{N} outlets, main slots from {money(lo['usd'])} an issue to {money(hi['usd'])} a week, with formats, audiences and recent app buyers.</span></span>
  </a>
</section>

<section class="wrap dod-sec" aria-labelledby="tools-h">
  <h2 id="tools-h">Free tools for app makers</h2>
  {tools_block("dod-tools")}
</section>

<section class="wrap" aria-labelledby="cta-title">
  <div class="nl-cta dod-cta">
    <h2 id="cta-title">Get issue 1 on Monday</h2>
    {form("page-bottom", "Subscribe free", "dod-e-bottom")}
    <p class="nl-cta-note">1 email a week. Unsubscribe in 1 click.</p>
  </div>
</section>
</main>
''' + tail()
open(os.path.join(DOD, "index.html"), "w").write(home)
print("built /dock-or-delete/ and /dock-or-delete/apple-ad-prices/:", N, "outlets,", money(lo["usd"]), "to", money(hi["usd"]))
