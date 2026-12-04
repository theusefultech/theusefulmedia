#!/usr/bin/env python3
"""Builds theusefulmedia.com/stats/ (Raja, 4 Dec 2026, "A").

Reads stats/data.json (Medium numbers for @theusefultech, written by the daily collector)
plus work-with-me/facts.json and work-with-me/sponsors.json (newsletter, audience, sponsor
count and icons, so every number matches the sponsor page), and writes stats/index.html.
Static HTML on purpose: every number is in the page for Google and AI chatbots.

    python3 stats/build.py
"""
import html, json, os
from datetime import datetime, date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, 'stats', 'data.json')))
F = json.load(open(os.path.join(ROOT, 'work-with-me', 'facts.json')))
S = json.load(open(os.path.join(ROOT, 'work-with-me', 'sponsors.json')))
E = html.escape
A = D['account']

def n(x): return f"{x:,}"
def short(x):
    if x >= 1_000_000: return f"{x/1_000_000:.2f}M".replace('.00M', 'M')
    if x >= 10_000: return f"{round(x/1000)}K"
    return n(x)
def cover(img, w=480, h=270): return f"https://miro.medium.com/v2/resize:fill:{w}:{h}/{img}"

upd = datetime.strptime(D['updated'][:10], '%Y-%m-%d').date()
upd_txt = f"{upd.day} {upd.strftime('%B %Y')}"
ratio = round(A['reads'] / A['views'] * 100, 1)
year12 = sum(m['views'] for m in D['months'])
first = datetime.strptime(A['first'], '%Y-%m-%d').date()
years = round((upd - first).days / 365.25, 1)

CATS = [
    ('mac-apps', 'Mac apps', '816bf6dde603'),
    ('iphone-apps', 'iPhone apps', 'e62d8ed32616'),
    ('mac-tips', 'Mac tips and settings', 'bd1c42439351'),
    ('iphone-tips', 'iPhone tips and settings', '19cdf5ecf3a9'),
    ('other-apple', 'iPad, Watch and AirPods', '261c2cf2a1e5'),
    ('ai', 'AI on Apple devices', None),
]
top_by_id = {p['id']: p for p in D['top']}
cats = []
for key, label, best in CATS:
    c = D['categories'].get(key)
    if not c: continue
    b = c.get('best') if isinstance(c.get('best'), dict) else None
    if not b and best and best in top_by_id:
        t = top_by_id[best]; b = {'t': t['title'], 'u': t['url'], 'v': t['views']}
    cats.append({'key': key, 'label': label, 'n': c['n'], 'avg': c['avg'], 'max': c['max'], 'total': c['v'], 'best': b})
cmax = max(c['avg'] for c in cats)

# Skyline: every top post as a tower, x by publish date, height by views.
t0, t1 = date(2019, 9, 1), upd
W, H = 640, 300
towers = []
vmax = max(p['views'] for p in D['top'])
for i, p in enumerate(sorted(D['top'], key=lambda p: p['date'])):
    d = datetime.strptime(p['date'], '%Y-%m-%d').date()
    x = 30 + (d - t0).days / (t1 - t0).days * (W - 60)
    h = max(18, p['views'] / vmax * (H - 40))
    towers.append((x, h, p))
years_axis = ''.join(
    f'<text x="{30 + (date(y,1,1) - t0).days / (t1 - t0).days * (W - 60):.0f}" y="{H + 28}" class="sk-yr">{y}</text>'
    for y in range(2020, upd.year + 1))
sky = []
for x, h, p in towers:
    sky.append(
        f'<a class="sk-t" href="{E(p["url"])}" target="_blank" rel="noopener" data-t="{E(p["title"])}" data-v="{n(p["views"])}" data-d="{p["date"][:4]}" data-img="{E(cover(p["img"], 320, 180))}">'
        f'<rect x="{x-11:.1f}" y="{H-h:.1f}" width="22" height="{h:.1f}" rx="4"/></a>')

# Lifetime views climbing over the last 12 months (running total backwards from today's total).
run = A['views']
pts = []
for m in reversed(D['months']):
    pts.append((m['month'], run))
    run -= m['views']
pts.reverse()
lo, hi = pts[0][1], A['views']
lw, lh = 600, 220
line = ' '.join(f"{20 + i*(lw-40)/(len(pts)-1):.1f},{lh-14 - (v-lo)/(hi-lo)*(lh-40):.1f}" for i, (_, v) in enumerate(pts))
mlab = lambda s: datetime.strptime(s, '%Y-%m').strftime('%b %Y')

sp = [s for s in S['sponsors'] if s.get('i')]
recent = sorted([s for s in sp if str(s.get('paid', '')).startswith('2026-1')], key=lambda s: s['paid'], reverse=True)[:12]
dock = ''.join(f'<img src="{E(s["i"])}" alt="{E(s["n"])}" title="{E(s["n"])}" width="56" height="56">' for s in recent)

desc = (f"Live Medium stats for The Useful Tech: {short(A['views'])} views, {n(A['followers'])} Medium followers, "
        f"{n(A['posts'])} stories since {A['first'][:4]}, {ratio}% read ratio. Updated daily from Medium.")
title = "The Useful Tech stats: Medium views, reads and followers, updated daily"

ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc,
       "url": "https://theusefulmedia.com/stats/", "dateModified": D['updated'],
       "about": {"@type": "Blog", "name": "The Useful Tech", "url": "https://medium.com/@theusefultech"}},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://theusefulmedia.com/"},
          {"@type": "ListItem", "position": 2, "name": "Stats", "item": "https://theusefulmedia.com/stats/"}]},
      {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
          {"@type": "Question", "name": "How many people read The Useful Tech?",
           "acceptedAnswer": {"@type": "Answer", "text": f"The Useful Tech has {n(A['followers'])} Medium followers and {n(A['views'])} lifetime views across {n(A['posts'])} stories, with a {ratio}% read ratio. The newsletter has {F['newsletterSubs']} subscribers."}},
          {"@type": "Question", "name": "Where do these numbers come from?",
           "acceptedAnswer": {"@type": "Answer", "text": "They are read from Medium's own stats for the @theusefultech account every day. Earnings and private per-reader data are never shown."}}]}]

cat_btns = ''.join(
    f'<button type="button" class="k-btn" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-k="{c["key"]}">{E(c["label"])}</button>'
    for i, c in enumerate(cats))
cat_rows = ''.join(
    f'<li data-k="{c["key"]}"{" class=is-on" if i == 0 else ""}><span class="kb-l">{E(c["label"])}</span>'
    f'<span class="kb-bar"><i style="width:{c["avg"]/cmax*100:.1f}%"></i></span><span class="kb-v">{n(c["avg"])}</span></li>'
    for i, c in enumerate(cats))
c0 = cats[0]

top_cards = ''.join(
    f'<li><a href="{E(p["url"])}" target="_blank" rel="noopener"><img src="{E(cover(p["img"]))}" alt="" width="480" height="270"{' loading="lazy"' if i > 2 else ''}>'
    f'<span class="tp-v">{n(p["views"])} views</span><span class="tp-t">{E(p["title"])}</span>'
    f'<span class="tp-m">{n(p["reads"])} reads · {n(p["claps"])} claps · {p["date"][:4]}</span></a></li>'
    for i, p in enumerate(D['top'][:9]))

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>try{{var t=localStorage.getItem("tumc-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="https://theusefulmedia.com/stats/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="The Useful Media Co">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="https://theusefulmedia.com/stats/">
<meta property="og:image" content="https://theusefulmedia.com/assets/og.png?v=3">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FAFAF8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/styles.css">
<script src="/assets/site.js" defer></script>
{''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)}
<script src="/apps/hit.js" defer></script>
<style>
.st {{ --card: color-mix(in srgb, var(--text) 4%, var(--bg)); }}
.st h2 {{ font-size: clamp(1.5rem, 3.4vw, 2.2rem); line-height: 1.1; letter-spacing: -0.02em; margin: 0 0 .6rem; font-weight: 700; }}
.st p {{ max-width: 62ch; }}
.st-sec {{ padding-block: clamp(2.5rem, 6vw, 4.5rem); }}
.st-alt {{ background: var(--card); }}
.odo {{ display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.4rem; padding-top: clamp(2.5rem, 7vw, 5rem); }}
.odo-n {{ font-size: clamp(3.4rem, 15vw, 9rem); font-weight: 700; line-height: .9; letter-spacing: -0.045em; font-variant-numeric: tabular-nums; margin: 0; }}
.odo-sub {{ font-size: clamp(1.1rem, 2.4vw, 1.45rem); color: var(--graphite); margin: 0; max-width: 40ch; }}
.odo-sub a {{ color: var(--text); }}
.facts4 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.2rem 1.5rem; margin: 1.2rem 0 0; padding: 0; list-style: none; }}
@media (min-width: 760px) {{ .facts4 {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }} }}
.facts4 b {{ display: block; font-size: clamp(1.6rem, 4vw, 2.3rem); letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }}
.facts4 span {{ color: var(--graphite); font-size: .95rem; }}
.upd {{ color: var(--graphite); font-size: .9rem; margin-top: 1rem; }}
.sky {{ width: 100%; max-width: 860px; height: auto; display: block; margin-top: 1.5rem; overflow: visible; }}
.sky rect {{ fill: color-mix(in srgb, var(--purple-strong) 55%, var(--bg)); transition: fill .15s; }}
.sk-t:hover rect, .sk-t:focus rect, .sk-t.is-on rect {{ fill: var(--purple-strong); }}
.sk-base {{ stroke: var(--rule); stroke-width: 2; }}
.sk-yr {{ fill: var(--graphite); font-size: 20px; text-anchor: middle; }}
.sk-card {{ display: grid; grid-template-columns: 112px minmax(0, 1fr); gap: 1rem; align-items: center; margin-top: 1.2rem; min-height: 64px; }}
.sk-card img {{ width: 112px; height: 63px; object-fit: cover; border-radius: 10px; background: var(--rule); }}
.sk-card b {{ display: block; font-size: 1.05rem; }}
.sk-card span {{ color: var(--graphite); font-size: .95rem; }}
.k-tabs {{ display: flex; gap: .5rem; overflow-x: auto; padding-bottom: .4rem; margin: 1.2rem 0; scrollbar-width: none; }}
.k-btn {{ flex: none; font: inherit; font-size: .95rem; border: 0; border-radius: 12px; padding: .7rem 1rem; min-height: 44px; background: var(--card); color: var(--text); cursor: pointer; }}
.st-alt .k-btn {{ background: var(--bg); }}
.k-btn[aria-selected="true"] {{ background: var(--purple-strong); color: #fff; }}
.k-out {{ display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.6rem; }}
@media (min-width: 900px) {{ .k-out {{ grid-template-columns: minmax(0, 1fr) minmax(0, 1.2fr); align-items: start; }} }}
.k-big {{ font-size: clamp(2.8rem, 9vw, 5rem); font-weight: 700; letter-spacing: -0.04em; line-height: 1; margin: 0; font-variant-numeric: tabular-nums; }}
.k-line {{ color: var(--graphite); margin: .5rem 0 0; }}
.k-best {{ margin-top: 1rem; }}
.k-best a {{ color: var(--text); font-weight: 700; }}
.kb {{ list-style: none; margin: 0; padding: 0; display: grid; gap: .7rem; }}
.kb li {{ display: grid; grid-template-columns: minmax(0, 9.5rem) minmax(0, 1fr) 4.2rem; gap: .7rem; align-items: center; font-size: .95rem; }}
.kb-bar {{ height: 14px; border-radius: 7px; background: var(--rule); overflow: hidden; }}
.kb-bar i {{ display: block; height: 100%; border-radius: 7px; background: color-mix(in srgb, var(--purple-strong) 45%, var(--bg)); transition: background .2s; }}
.kb li.is-on .kb-bar i {{ background: var(--purple-strong); }}
.kb li.is-on .kb-l {{ font-weight: 700; }}
.kb-v {{ text-align: right; font-variant-numeric: tabular-nums; }}
.grow {{ width: 100%; height: auto; display: block; margin-top: 1rem; }}
.grow polyline {{ fill: none; stroke: var(--purple-strong); stroke-width: 4; stroke-linejoin: round; stroke-linecap: round; }}
.grow text {{ fill: var(--graphite); font-size: 20px; }}
.two {{ display: grid; grid-template-columns: minmax(0, 1fr); gap: 2rem; }}
@media (min-width: 900px) {{ .two {{ grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); align-items: center; }} }}
.tp {{ list-style: none; margin: 1.4rem 0 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.4rem; }}
@media (min-width: 640px) {{ .tp {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
@media (min-width: 1000px) {{ .tp {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
.tp a {{ display: grid; grid-template-columns: 104px minmax(0, 1fr); grid-template-rows: auto auto 1fr; column-gap: .9rem; row-gap: .2rem; color: var(--text); text-decoration: none; }}
.tp img {{ grid-row: 1 / 4; width: 104px; height: auto; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 10px; background: var(--rule); }}
@media (min-width: 640px) {{ .tp a {{ grid-template-columns: minmax(0, 1fr); grid-template-rows: none; }} .tp img {{ grid-row: auto; width: 100%; border-radius: 14px; }} }}
.tp-v {{ font-weight: 700; color: var(--purple-strong); font-variant-numeric: tabular-nums; }}
.tp-t {{ font-weight: 700; line-height: 1.25; }}
.tp-m {{ color: var(--graphite); font-size: .9rem; }}
.dock {{ display: flex; flex-wrap: wrap; gap: .6rem; margin: 1.2rem 0; }}
.dock img {{ width: 56px; height: 56px; border-radius: 13px; }}
.cta {{ display: inline-flex; align-items: center; min-height: 48px; padding: .8rem 1.3rem; border-radius: 14px; background: var(--purple-strong); color: #fff; font-weight: 700; text-decoration: none; margin-top: .6rem; }}
.src {{ color: var(--graphite); font-size: .9rem; }}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/" aria-label="The Useful Media Co home"><img class="mark" src="/logo.svg" alt="" width="28" height="28" style="width:28px;height:28px;border-radius:7px"><span class="brand-name">The Useful Media Co</span></a>
    <div class="header-end">
      <nav class="nav" aria-label="Main"><a href="/tech/">Newsletter</a><a href="/library/">Library</a><a href="/free/">Free</a><a href="/products/">Guides</a><a href="/our-apps/">Our apps</a><a href="/apps/">Discover</a><a href="/work-with-me/">Work with me</a><a href="/about/">About</a><script src="/assets/menu.js?v=3"></script></nav>
      <button class="theme-toggle" type="button" data-mode="system" aria-label="Colour theme: match your device" data-cursor="Theme">
        <svg class="t-system" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path class="half" d="M12 4a8 8 0 0 1 0 16z"/></svg>
        <svg class="t-light" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><g class="rays"><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></g></svg>
        <svg class="t-dark" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>
      </button>
    </div>
  </div>
</header>
<main id="main" class="st">

<section class="wrap odo" aria-labelledby="st-h">
  <h1 id="st-h" class="odo-n">{n(A['views'])}</h1>
  <p class="odo-sub">story views on <a href="https://medium.com/@theusefultech" target="_blank" rel="noopener">The Useful Tech</a>, the Apple blog I've written on Medium since {first.strftime('%B %Y')}.</p>
  <ul class="facts4">
    <li><b><a href="https://medium.com/@theusefultech" target="_blank" rel="noopener" style="color:inherit;text-decoration:none">{n(A['followers'])}</a></b><span>Medium followers</span></li>
    <li><b>{n(A['reads'])}</b><span>reads, a {ratio}% read ratio</span></li>
    <li><b>{n(A['posts'])}</b><span>stories in {years} years</span></li>
    <li><b>{F['newsletterSubs']}</b><span>newsletter subscribers</span></li>
  </ul>
  <p class="upd">Read from Medium's own stats on {upd_txt}. Updated every morning.</p>
</section>

<section class="wrap st-sec" aria-labelledby="sk-h" data-visual>
  <h2 id="sk-h">{A['over10k']} stories passed 10,000 views. {A['over50k']} passed 50,000.</h2>
  <p>Each bar is one of the 12 most-read stories, placed by the year it went live. Tap one to see it.</p>
  <svg class="sky" viewBox="0 0 {W} {H + 36}" role="img" aria-label="The 12 most-read stories by year and views">
    <line class="sk-base" x1="10" y1="{H}" x2="{W - 10}" y2="{H}"/>
    {''.join(sky)}
    {years_axis}
  </svg>
  <div class="sk-card" aria-live="polite"><img src="{E(cover(D['top'][0]['img'], 320, 180))}" alt="" width="112" height="63"><div><b>{E(D['top'][0]['title'])}</b><span>{n(D['top'][0]['views'])} views · {D['top'][0]['date'][:4]}</span></div></div>
</section>

<section class="st-sec st-alt" aria-labelledby="k-h">
  <div class="wrap">
    <h2 id="k-h">How a post like yours does here</h2>
    <p>Average lifetime views per story, by what the story is about. Pick the one closest to your app.</p>
    <div class="k-tabs" role="tablist" aria-label="Kind of story">{cat_btns}</div>
    <div class="k-out" data-visual>
      <div>
        <p class="k-big" id="k-avg">{n(c0['avg'])}</p>
        <p class="k-line" id="k-line">average views across {c0['n']} stories about {E(c0['label'])}, {short(c0['total'])} in total.</p>
        <p class="k-best" id="k-best">Most read: <a href="{E(c0['best']['u'])}" target="_blank" rel="noopener">{E(c0['best']['t'])}</a>, {n(c0['best']['v'])} views.</p>
      </div>
      <ul class="kb">{cat_rows}</ul>
    </div>
  </div>
</section>

<section class="wrap st-sec two" aria-labelledby="g-h">
  <div>
    <h2 id="g-h">{short(year12)} views in the last 12 months</h2>
    <p>Old stories keep getting found through Google and Medium. The last 30 stories were each shown about {n(round(A['recentPresentations'], -2))} times in Medium feeds, search and email.</p>
  </div>
  <svg class="grow" viewBox="0 0 {lw} {lh + 30}" role="img" aria-label="Lifetime views from {mlab(pts[0][0])} to today" data-visual>
    <polyline points="{line}"/>
    <text x="20" y="{lh + 22}">{mlab(pts[0][0])}: {short(lo)}</text>
    <text x="{lw - 20}" y="{lh + 22}" text-anchor="end">Today: {short(hi)}</text>
  </svg>
</section>

<section class="st-sec st-alt" aria-labelledby="tp-h">
  <div class="wrap">
    <h2 id="tp-h">The most-read stories</h2>
    <ul class="tp">{top_cards}</ul>
  </div>
</section>

<section class="wrap st-sec" aria-labelledby="sp-h">
  <h2 id="sp-h">{F['sponsors']} apps paid for a spot since September</h2>
  <p>The latest ones, newest first. Screen Charm saw its first 2 sales within 2 days of its review going live.</p>
  <div class="dock" data-visual>{dock}</div>
  <p>{F['usShare']} of newsletter readers are in the United States. Each issue reaches {F['newsletterSubs']} subscribers at a {F['openRate']} open rate.</p>
  <a class="cta" href="/work-with-me/">See spots and prices</a>
  <p class="src">Medium numbers come from Medium's stats for <a href="https://medium.com/@theusefultech" target="_blank" rel="noopener">@theusefultech</a>. Newsletter numbers come from Beehiiv.</p>
</section>

</main>
<script>
(function () {{
  var C = {json.dumps({c['key']: c for c in cats}, ensure_ascii=False)};
  var fmt = function (x) {{ return x.toLocaleString('en-US'); }};
  var sh = function (x) {{ return x >= 1e6 ? (x / 1e6).toFixed(2).replace(/\\.00$/, '') + 'M' : x >= 1e4 ? Math.round(x / 1e3) + 'K' : fmt(x); }};
  var tabs = document.querySelectorAll('.k-btn'), rows = document.querySelectorAll('.kb li');
  function pick(k) {{
    var c = C[k]; if (!c) return;
    tabs.forEach(function (b) {{ b.setAttribute('aria-selected', b.dataset.k === k ? 'true' : 'false'); }});
    rows.forEach(function (r) {{ r.classList.toggle('is-on', r.dataset.k === k); }});
    document.getElementById('k-avg').textContent = fmt(c.avg);
    document.getElementById('k-line').textContent = 'average views across ' + c.n + ' stories about ' + c.label + ', ' + sh(c.total) + ' in total.';
    var b = document.getElementById('k-best');
    b.innerHTML = '';
    if (c.best) {{ b.append('Most read: '); var a = document.createElement('a'); a.href = c.best.u; a.target = '_blank'; a.rel = 'noopener'; a.textContent = c.best.t; b.append(a, ', ' + fmt(c.best.v) + ' views.'); }}
    else b.textContent = 'Most read: ' + fmt(c.max) + ' views.';
  }}
  tabs.forEach(function (b) {{ b.addEventListener('click', function () {{ pick(b.dataset.k); }}); }});
  rows.forEach(function (r) {{ r.addEventListener('click', function () {{ pick(r.dataset.k); }}); }});
  var card = document.querySelector('.sk-card'), ts = document.querySelectorAll('.sk-t');
  function show(t) {{
    ts.forEach(function (x) {{ x.classList.toggle('is-on', x === t); }});
    card.querySelector('img').src = t.dataset.img;
    card.querySelector('b').textContent = t.dataset.t;
    card.querySelector('span').textContent = t.dataset.v + ' views · ' + t.dataset.d;
  }}
  ts.forEach(function (t) {{
    t.addEventListener('mouseenter', function () {{ show(t); }});
    t.addEventListener('focus', function () {{ show(t); }});
    t.addEventListener('click', function (e) {{ if (!t.classList.contains('is-on')) {{ e.preventDefault(); show(t); }} }});
  }});
}})();
</script>
"""

foot = open(os.path.join(ROOT, 'contact', 'index.html')).read()
foot = foot[foot.index('<footer'):]
open(os.path.join(ROOT, 'stats', 'index.html'), 'w').write(page + foot)
print('wrote stats/index.html', len(page + foot))
