#!/usr/bin/env python3
"""Builds theusefulmedia.com/stats/, the proof page sponsors check before booking (Raja, 4 Dec 2026, "A").

Sources, so every number matches the rest of the site:
  stats/data.json             Medium numbers, read from Medium every morning (stats/collect.py)
  stats/proof.json            hand-checked sponsor outcomes (no prices, no per-post numbers)
  work-with-me/facts.json     newsletter, audience, sponsor count, The Useful Apps numbers
  work-with-me/sponsors.json  sponsor icons

    python3 stats/build.py            -> stats/index.html
    python3 stats/build.py --preview  -> stats/preview/index.html (noindex, for Raja to review)
"""
import html, json, os, sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: json.load(open(os.path.join(ROOT, *p)))
D, P, F, S = J('stats', 'data.json'), J('stats', 'proof.json'), J('work-with-me', 'facts.json'), J('work-with-me', 'sponsors.json')
PREVIEW = '--preview' in sys.argv
E = html.escape
A = D['account']

def n(x): return f"{x:,}"
def short(x):
    if x >= 1_000_000: return f"{x/1_000_000:.2f}M".replace('.00M', 'M')
    if x >= 10_000: return f"{round(x/1000)}K"
    return n(x)
def cover(img, w=640, h=360): return f"https://miro.medium.com/v2/resize:fill:{w}:{h}/{img}"
def pct(s): return float(str(s).rstrip('%'))

upd = datetime.strptime(D['updated'][:10], '%Y-%m-%d').date()
upd_txt = f"{upd.day} {upd.strftime('%B %Y')}"
ratio = round(A['reads'] / A['views'] * 100, 1)
shows = round(A['recentPresentations'], -2)
subs = A.get('emailSubscribers')
nl = F['newsletterSubs']
BOOK = '/work-with-me/#book'

# Reach map: where one sponsored post shows up.
nodes = [
    ('feed', 'Medium feeds and search', f"About {n(shows)}", "impressions per post, the times Medium shows it to someone, averaged over my last 30 posts"),
    ('mail', 'Followers’ inboxes', n(subs) if subs else n(A['followers']), f"of my {n(A['followers'])} Medium followers get every post by email" if subs else "Medium followers"),
    ('news', 'My newsletter', nl, f"subscribers, and {F['openRate']} of them open each issue"),
    ('apps', 'The Useful Apps', F['siteVisitors'], f"{F['siteVisitorsLabel']}. Your app gets its own listing there, next to {F['appsListed']} others"),
    ('google', 'Long after launch', n(A['over10k']), "of my posts have passed 10,000 views. Posts never come down, so yours keeps its link for good"),
]
ICON = {
    'feed': '<path d="M4 6h16M4 12h16M4 18h10"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>',
    'news': '<path d="M5 4h11l3 3v13H5z"/><path d="M8 10h8M8 14h8M8 18h5"/>',
    'apps': '<rect x="4" y="4" width="7" height="7" rx="2"/><rect x="13" y="4" width="7" height="7" rx="2"/><rect x="4" y="13" width="7" height="7" rx="2"/><rect x="13" y="13" width="7" height="7" rx="2"/>',
    'google': '<circle cx="11" cy="11" r="6"/><path d="m20 20-4.5-4.5"/>',
}
reach = ''.join(
    f'<li class="rm-n"><svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg><div><span class="rm-where">{E(w)}</span>'
    f'<b>{E(big)}</b><span class="rm-what">{E(what)}.</span></div></li>' for k, w, big, what in nodes)

ST = P['star']
star = (f'<div class="star"><a class="star-cv" href="{E(ST["link"])}" target="_blank" rel="noopener"><img src="{E(cover(ST["cover"], 860, 484))}" alt="Cover of the sponsored Eney review" width="860" height="484"></a>'
        f'<div><img class="star-ic" src="{E(ST["icon"])}" alt="{E(ST["name"])}" width="56" height="56"><h3>{E(ST["big"])}</h3><p>{E(ST["line"])}</p>'
        f'<blockquote>\u201c{E(ST["quote"])}\u201d<cite>{E(ST["who"])}</cite></blockquote>'
        f'<a class="tlink" href="{E(ST["link"])}" target="_blank" rel="noopener">{E(ST["linkText"])}</a></div></div>')
names = ''.join(f'<li><img src="{E(x["icon"])}" alt="" width="48" height="48"><div><b>{E(x["name"])}</b><span>{E(x["line"])}</span></div></li>' for x in P['names'])
EX = P.get('example') or {'id': '1b9f829052f9', 'title': '6 Mac Apps I\u2019d Actually Pay for This Black Friday', 'img': '1*ibBNwxij3znZtqnHiBEcyw.png', 'url': 'https://medium.com/p/1b9f829052f9'}
sp = [s for s in S['sponsors'] if s.get('i') and str(s.get('paid', '')).startswith('2026-1')]
dock = ''.join(f'<img src="{E(s["i"])}" alt="{E(s["n"])}" title="{E(s["n"])}" width="52" height="52">'
               for s in sorted(sp, key=lambda s: s['paid'], reverse=True)[:14])

old = [p for p in D['top'] if p['date'] < '2025-12-01'][:4]
old_cards = ''.join(
    f'<li><a href="{E(p["url"])}" target="_blank" rel="noopener"><img src="{E(cover(p["img"]))}" alt="" width="640" height="360"{""}>'
    f'<span class="ok-v">{n(p["views"])} views</span><span class="ok-t">{E(p["title"])}</span><span class="ok-y">Published {p["date"][:4]}</span></a></li>'
    for i, p in enumerate(old))

aud = [
    (pct(F['usShare']), F['usShare'], 'of newsletter readers are in the United States. The UK, Australia, Germany and India come next.'),
    (pct(F['appleShare']), F['appleShare'], f"of newsletter site visitors use a Mac or iPhone, {F['macShare']} on a Mac and {F['iphoneShare']} on an iPhone (last 3 months)."),
    (ratio, f'{ratio}%', 'of post views turn into reads. Medium counts a read after about 30 seconds of real reading.'),
]
aud_rows = ''.join(f'<li><b>{E(v)}</b><span class="au-bar" aria-hidden="true"><i style="width:{w:.1f}%"></i></span><span>{E(t)}</span></li>' for w, v, t in aud)

title = "The Useful Tech stats: audience, reach and sponsor results"
desc = (f"Live numbers for The Useful Tech: {n(A['followers'])} Medium followers, about {n(shows)} showings per post, "
        f"{nl} newsletter subscribers, and what happened for sponsors like MacPaw and Craft.")
canon = "https://theusefulmedia.com/stats/"
faq = [
    ("How many people see a sponsored post on The Useful Tech?",
     f"Each post is shown about {n(shows)} times in Medium feeds and search, emailed to {n(subs) if subs else n(A['followers'])} Medium followers, and featured in the newsletter, which goes to {nl} subscribers with a {F['openRate']} open rate. Your app also gets a listing on The Useful Apps."),
    ("Can I see numbers for a single post?",
     "Per-post numbers stay private for every sponsor, the same way yours will. This page shows the account totals, read from Medium every morning, and your own tracked link shows every click and sale your post sends you."),
    ("How do I know if the post sold anything?",
     "Send a UTM link or an App Store campaign link when you book. Every click, install and sale then shows up in your own analytics."),
    ("Where do these numbers come from?",
     f"Medium numbers come from Medium's own stats for @theusefultech, last read on {upd_txt}. Newsletter numbers come from Beehiiv and The Useful Apps numbers from the site's own analytics."),
]
faq_html = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq)
ld = [
    {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": canon,
     "dateModified": D['updated'], "about": {"@type": "Blog", "name": "The Useful Tech", "url": "https://medium.com/@theusefultech"}},
    {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://theusefulmedia.com/"},
        {"@type": "ListItem", "position": 2, "name": "Work with me", "item": "https://theusefulmedia.com/work-with-me/"},
        {"@type": "ListItem", "position": 3, "name": "Stats", "item": canon}]},
    {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
]

CSS = """
.st { --card: color-mix(in srgb, var(--text) 4%, var(--bg)); --soft: color-mix(in srgb, var(--purple-strong) 12%, var(--bg)); }
.st h2 { font-size: clamp(1.7rem, 4.2vw, 2.7rem); line-height: 1.08; letter-spacing: -0.025em; margin: 0 0 .7rem; font-weight: 700; max-width: 22ch; }
.st h3 { font-size: 1.25rem; margin: .9rem 0 .2rem; letter-spacing: -0.01em; }
.st p { max-width: 60ch; }
.sec { padding-block: clamp(3rem, 8vw, 6rem); }
.alt { background: var(--card); }
.btn { display: inline-flex; align-items: center; justify-content: center; min-height: 50px; padding: .85rem 1.4rem; border-radius: 14px; background: var(--purple-strong); color: #fff; font-weight: 700; text-decoration: none; }
.btn:hover { filter: brightness(1.08); }
.tlink { color: var(--text); font-weight: 700; }
.hero { padding-top: clamp(2.5rem, 7vw, 5rem); padding-bottom: clamp(2.5rem, 6vw, 4rem); }
.hero-g { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2.4rem; align-items: center; }
@media (min-width: 960px) { .hero-g { grid-template-columns: minmax(0, 1.1fr) minmax(0, .9fr); gap: 4rem; align-items: start; } .hero { padding-top: 3.5rem; } }
.hero h1 { font-size: clamp(2.3rem, 6vw, 4rem); line-height: 1.02; letter-spacing: -0.035em; margin: 0 0 1rem; font-weight: 700; max-width: 15ch; }
.hero .lead { font-size: clamp(1.1rem, 2.3vw, 1.3rem); color: var(--graphite); margin: 0 0 1.6rem; max-width: 44ch; }
.hero-cta { display: flex; flex-wrap: wrap; gap: 1rem 1.4rem; align-items: center; }
.post { display: block; background: var(--bg); border-radius: 22px; padding: .8rem .8rem 1.1rem; box-shadow: 0 1px 2px rgb(0 0 0 / .08), 0 4px 14px rgb(0 0 0 / .06); color: var(--text); text-decoration: none; max-width: 480px; transform: rotate(-1.2deg); }
.post-cv { width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 14px; display: block; background: var(--rule); }
.post-by { display: flex; gap: .5rem; align-items: center; font-size: .88rem; color: var(--graphite); margin: .9rem .3rem 0; }
.post-by img { width: 24px; height: 24px; border-radius: 50%; }
.post-t { display: block; font-size: 1.25rem; font-weight: 700; line-height: 1.2; margin: .4rem .3rem .9rem; letter-spacing: -0.015em; }
.post-you { display: grid; grid-template-columns: 52px minmax(0, 1fr); gap: .9rem; align-items: center; background: var(--soft); border-radius: 16px; padding: .8rem; }
.post-you .ph { width: 52px; height: 52px; border-radius: 12px; background: var(--purple-strong); display: grid; place-items: center; color: #fff; font-weight: 700; font-size: 1.15rem; }
.post-you b { display: block; }
.post-you span span { color: var(--graphite); font-size: .9rem; }
@media (prefers-reduced-motion: no-preference) { .post { transition: transform .3s; } .post:hover { transform: rotate(0deg); } }
.flow-s { padding-top: clamp(2.5rem, 6vw, 4rem); }
.flow { list-style: none; margin: 2.2rem 0 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.8rem; position: relative; }
.flow::before { content: ""; position: absolute; left: 21px; top: 22px; bottom: 22px; width: 2px; background: color-mix(in srgb, var(--purple-strong) 35%, var(--bg)); }
@media (min-width: 960px) {
  .flow { grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 1.4rem; }
  .flow::before { left: 22px; right: 22px; top: 21px; bottom: auto; width: auto; height: 2px; }
}
.rm-n { display: grid; grid-template-columns: 44px minmax(0, 1fr); gap: 1rem; align-items: start; position: relative; }
@media (min-width: 960px) { .rm-n { grid-template-columns: minmax(0, 1fr); gap: .9rem; } }
.rm-n svg { width: 44px; height: 44px; padding: 10px; border-radius: 50%; background: var(--purple-strong); fill: none; stroke: #fff; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; position: relative; }
.rm-where { display: block; font-size: .92rem; color: var(--graphite); }
.rm-n b { display: block; font-size: clamp(1.7rem, 3vw, 2.2rem); letter-spacing: -0.025em; font-variant-numeric: tabular-nums; line-height: 1.1; margin: .1rem 0 .2rem; }
.rm-what { font-size: .95rem; color: var(--graphite); }
.big3 { list-style: none; margin: 1.6rem 0 2.4rem; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.4rem; }
@media (min-width: 760px) { .big3 { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
.big3 b { display: block; font-size: clamp(3rem, 8vw, 4.6rem); letter-spacing: -0.045em; line-height: 1; font-variant-numeric: tabular-nums; color: var(--purple-strong); }
.big3 span { display: block; margin-top: .4rem; font-size: 1.05rem; max-width: 22ch; }
.star { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.6rem; background: var(--bg); border-radius: 24px; padding: 1.2rem; align-items: center; }
@media (min-width: 900px) { .star { grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); padding: 1.6rem; gap: 2.4rem; } }
.star-cv img { width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 16px; display: block; background: var(--rule); }
.star-ic { width: 56px; height: 56px; border-radius: 13px; }
.star h3 { font-size: clamp(1.6rem, 3.4vw, 2.2rem); margin: .8rem 0 .5rem; letter-spacing: -0.02em; }
.star p { margin: 0 0 1rem; }
.star blockquote { margin: 0 0 1.1rem; font-size: 1.35rem; font-weight: 700; }
.star cite { display: block; font-style: normal; font-weight: 400; font-size: .92rem; color: var(--graphite); margin-top: .2rem; }
.also { margin: 2.6rem 0 1rem; font-size: 1.2rem; }
.names { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.1rem 2rem; }
@media (min-width: 640px) { .names { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (min-width: 1000px) { .names { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
.names li { display: grid; grid-template-columns: 48px minmax(0, 1fr); gap: .9rem; align-items: center; }
.names img { width: 48px; height: 48px; border-radius: 11px; }
.names b { display: block; }
.names span { color: var(--graphite); font-size: .95rem; }
.dock { display: flex; flex-wrap: wrap; gap: .55rem; margin: 2rem 0 .6rem; }
.dock img { width: 52px; height: 52px; border-radius: 12px; }
.calc { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2rem; align-items: center; margin-top: 1.6rem; }
@media (min-width: 900px) { .calc { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); } }
.seg { display: flex; gap: .5rem; flex-wrap: wrap; margin: 0 0 1.4rem; }
.seg button { font: inherit; border: 0; border-radius: 12px; padding: .7rem 1rem; min-height: 46px; background: var(--card); color: var(--text); cursor: pointer; }
.seg button[aria-pressed="true"] { background: var(--purple-strong); color: #fff; font-weight: 700; }
.calc label { display: block; font-weight: 700; margin-bottom: .5rem; }
.calc input[type=range] { width: 100%; accent-color: var(--purple-strong); height: 32px; }
.price { font-size: 1.5rem; font-weight: 700; font-variant-numeric: tabular-nums; }
.calc .chk { display: flex; gap: .6rem; align-items: center; margin-top: 1rem; font-weight: 400; }
.chk input { width: 22px; height: 22px; accent-color: var(--purple-strong); }
.out { background: var(--card); border-radius: 22px; padding: 1.6rem; }
.out-n { font-size: clamp(3.5rem, 11vw, 6rem); font-weight: 700; letter-spacing: -0.045em; line-height: 1; font-variant-numeric: tabular-nums; margin: 0; }
.out-l { color: var(--graphite); margin: .5rem 0 1.2rem; }
.au { list-style: none; margin: 1.8rem 0 0; padding: 0; display: grid; gap: 1.3rem; max-width: 760px; }
.au li { display: grid; grid-template-columns: 5.5rem minmax(0, 1fr); gap: .3rem 1rem; align-items: center; }
.au b { font-size: 1.8rem; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; grid-row: span 2; }
.au-bar { height: 12px; border-radius: 6px; background: var(--rule); overflow: hidden; }
.au-bar i { display: block; height: 100%; border-radius: 6px; background: var(--purple-strong); }
.au li > span:last-child { color: var(--graphite); font-size: .95rem; }
.oks { list-style: none; margin: 1.8rem 0 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.4rem; }
@media (min-width: 640px) { .oks { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (min-width: 1100px) { .oks { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
.oks a { display: grid; gap: .3rem; color: var(--text); text-decoration: none; }
.oks img { width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 14px; background: var(--rule); margin-bottom: .4rem; }
.ok-v { font-weight: 700; color: var(--purple-strong); font-variant-numeric: tabular-nums; }
.ok-t { font-weight: 700; line-height: 1.25; }
.ok-y { color: var(--graphite); font-size: .9rem; }
.live { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.4rem; list-style: none; padding: 0; margin: 1.4rem 0 .8rem; }
@media (min-width: 760px) { .live { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
.live b { display: block; font-size: clamp(1.6rem, 4vw, 2.2rem); letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
.live span { color: var(--graphite); font-size: .95rem; }
.src { color: var(--graphite); font-size: .92rem; }
.prices { list-style: none; margin: 1.6rem 0 1.4rem; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1rem; max-width: 980px; }
@media (min-width: 760px) { .prices { grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr) minmax(0, 1fr); } }
.prices li { background: var(--bg); border-radius: 18px; padding: 1.2rem; display: grid; gap: .25rem; align-content: start; }
.prices li:nth-child(2) { outline: 2px solid var(--purple-strong); }
.prices b { font-size: 2rem; letter-spacing: -0.02em; }
.prices .pn { font-weight: 700; }
.prices li > span:last-child { color: var(--graphite); font-size: .95rem; }
.faq details { background: var(--card); border-radius: 16px; padding: .4rem 1.2rem; margin-bottom: .7rem; max-width: 760px; }
.faq summary { font-weight: 700; cursor: pointer; font-size: 1.08rem; min-height: 44px; display: flex; align-items: center; }
.faq details p { margin: 0 0 1rem; color: var(--graphite); }
.sticky { position: fixed; left: 12px; right: 12px; bottom: 12px; z-index: 30; display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: .6rem .6rem .6rem 1.1rem; border-radius: 18px; background: var(--text); color: var(--bg); box-shadow: 0 2px 8px rgb(0 0 0 / .2); transform: translateY(140%); transition: transform .25s; }
.sticky.on { transform: none; }
.sticky span { font-weight: 700; font-size: .98rem; }
.sticky a { min-height: 44px; padding: .6rem 1rem; border-radius: 12px; background: var(--purple-strong); color: #fff; font-weight: 700; text-decoration: none; display: inline-flex; align-items: center; }
@media (min-width: 900px) { .sticky { display: none; } }
@media (max-width: 899px) { body { padding-bottom: 76px; } }
@media (prefers-reduced-motion: reduce) { .sticky { transition: none; } }
"""

JS = """
(function () {
  var place = 200, price = 29.99, cut = 0.85;
  var segs = document.querySelectorAll('.seg button'), r = document.getElementById('c-price'), pv = document.getElementById('c-pv'),
      web = document.getElementById('c-web'), out = document.getElementById('c-n'), line = document.getElementById('c-line'), book = document.getElementById('c-book');
  function f(x) { return '$' + (Math.round(x * 100) / 100).toFixed(2).replace(/\\.00$/, ''); }
  function draw() {
    var k = Math.ceil(place / (price * cut));
    pv.textContent = f(price);
    out.textContent = k.toLocaleString('en-US');
    line.textContent = (k === 1 ? 'sale' : 'sales') + ' at ' + f(price) + ' pays for a ' + f(place) + ' spot, after ' + (cut === 0.85 ? "Apple's 15% Small Business Program cut." : 'about 5% in payment fees.');
    book.textContent = 'Book the ' + f(place) + ' spot';
  }
  segs.forEach(function (b) { b.addEventListener('click', function () {
    segs.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    place = +b.dataset.p; draw(); }); });
  r.addEventListener('input', function () { price = +r.value - 0.01; draw(); });
  web.addEventListener('change', function () { cut = web.checked ? 0.95 : 0.85; draw(); });
  draw();
  var st = document.querySelector('.sticky'), hero = document.querySelector('.hero'), end = document.getElementById('end'); // slop-ok: shows the booking bar, not a fade-in
  if (st && hero && end && 'IntersectionObserver' in window) {
    var seen = { hero: true, end: false };
    new IntersectionObserver(function (es) {
      es.forEach(function (e) { seen[e.target === hero ? 'hero' : 'end'] = e.isIntersecting; });
      st.classList.toggle('on', !seen.hero && !seen.end);
    }).observe(hero);
    new IntersectionObserver(function (es) {
      es.forEach(function (e) { seen.end = e.isIntersecting; });
      st.classList.toggle('on', !seen.hero && !seen.end);
    }).observe(end);
  }
})();
"""

head_extra = '<meta name="robots" content="noindex">' if PREVIEW else ''
k0 = -(-200 // (29.99 * 0.85))
page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>try{{var t=localStorage.getItem("tumc-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{head_extra}
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="The Useful Media Co">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="https://theusefulmedia.com/work-with-me/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FAFAF8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/styles.css">
<script src="/assets/site.js" defer></script>
{''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)}
<script src="/apps/hit.js" defer></script>
<style>{CSS}</style>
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

<section class="wrap hero" aria-labelledby="h1">
  <div class="hero-g">
    <div>
      <h1 id="h1">1 post on The Useful Tech. 5 places your app shows up.</h1>
      <p class="lead">What a sponsored spot gets you, with real numbers read from Medium’s own stats on {upd_txt}. {F['sponsors']} apps have booked since {F['sponsorsSince'].split()[0]}.</p>
      <div class="hero-cta"><a class="btn" href="{BOOK}">Book a spot, from $200</a><a class="tlink" href="#results">See what sponsors got</a></div>
    </div>
    <a class="post" href="{E(EX['url'])}" target="_blank" rel="noopener" data-visual>
      <img class="post-cv" src="{E(cover(EX['img'], 860, 484))}" alt="Cover of a sponsored roundup on The Useful Tech" width="860" height="484">
      <span class="post-by"><img src="/logo.svg" alt="" width="28" height="28">The Useful Tech</span>
      <span class="post-t">{E(EX['title'])}</span>
      <span class="post-you"><span class="ph">#1</span><span><b>Your app goes here</b><span>Your own section, your screenshots and your tracked link</span></span></span>
    </a>
  </div>
</section>

<section class="sec flow-s" aria-labelledby="fl-h">
  <div class="wrap">
    <h2 id="fl-h">Where your post goes once it’s live</h2>
    <ol class="flow" data-visual data-proof="measured">{reach}</ol>
  </div>
</section>

<section class="sec alt" id="results" aria-labelledby="r-h">
  <div class="wrap">
    <h2 id="r-h">Who pays for a spot</h2>
    <ul class="big3" data-visual>
      <li><b>{F['sponsors']}</b><span>apps paid for a spot since {F['sponsorsSince'].split()[0]}</span></li>
      <li><b>$2,000</b><span>MacPaw&#8217;s campaign, the biggest so far</span></li>
      <li><b>{F['topPostViews']}</b><span>views on my most-read app roundup</span></li>
    </ul>
    {star}
    <h3 class="also">Other names that booked</h3>
    <ul class="names">{names}</ul>
    <div class="dock" aria-label="Recent sponsors">{dock}</div>
    <p class="src"><a class="tlink" href="/work-with-me/#cal">See who booked each month</a></p>
  </div>
</section>

<section class="sec wrap" aria-labelledby="c-h">
  <h2 id="c-h">How many sales pay for your spot?</h2>
  <p>Move the slider to your app’s price. Subscriptions pay it back faster, because each one keeps paying.</p>
  <div class="calc" data-visual data-proof="tool">
    <div>
      <div class="seg" role="group" aria-label="Placement">
        <button type="button" data-p="200" aria-pressed="true">Featured spot $200</button>
        <button type="button" data-p="400" aria-pressed="false">#1 spot $400</button>
        <button type="button" data-p="500" aria-pressed="false">Review $500</button>
      </div>
      <label for="c-price">Your app’s price: <span class="price" id="c-pv">$29.99</span></label>
      <input id="c-price" type="range" min="1" max="100" step="1" value="30">
      <label class="chk"><input id="c-web" type="checkbox"> I sell it on my own site, not the App Store</label>
    </div>
    <div class="out" aria-live="polite">
      <p class="out-n" id="c-n">{int(k0)}</p>
      <p class="out-l" id="c-line">sales at $29.99 pays for a $200 spot, after Apple's 15% Small Business Program cut.</p>
      <a class="btn" id="c-book" href="{BOOK}">Book the $200 spot</a>
    </div>
  </div>
</section>

<section class="sec alt" aria-labelledby="a-h">
  <div class="wrap">
    <h2 id="a-h">Who reads it</h2>
    <p>People who buy Apple apps for themselves. No developer tools, no business software.</p>
    <ul class="au" data-visual>{aud_rows}</ul>
  </div>
</section>

<section class="sec wrap" aria-labelledby="o-h">
  <h2 id="o-h">Posts stay up for good</h2>
  <p>My most-read roundups went up years ago and are still live, with every link working. A sponsored post stays up the same way.</p>
  <ul class="oks">{old_cards}</ul>
</section>

<section class="sec alt" aria-labelledby="l-h">
  <div class="wrap">
    <h2 id="l-h">The account in numbers</h2>
    <ul class="live" data-visual>
      <li><b><a href="https://medium.com/@theusefultech" target="_blank" rel="noopener" style="color:inherit;text-decoration:none">{n(A['followers'])}</a></b><span>Medium followers</span></li>
      <li><b>{short(A['views'])}</b><span>views on {n(A['posts'])} posts since {A['first'][:4]}</span></li>
      <li><b>{short(A['reads'])}</b><span>reads, {ratio}% of views</span></li>
      <li><b>{n(A['over50k'])}</b><span>posts past 50,000 views</span></li>
    </ul>
    <p class="src">Read from Medium’s own stats for <a href="https://medium.com/@theusefultech" target="_blank" rel="noopener">@theusefultech</a> on {upd_txt}. Newsletter numbers come from Beehiiv.</p>
  </div>
</section>

<section class="sec wrap faq" aria-labelledby="f-h">
  <h2 id="f-h">What sponsors ask about these numbers</h2>
  {faq_html}
</section>

<section class="sec alt" id="end" aria-labelledby="e-h">
  <div class="wrap">
    <h2 id="e-h">Pick a spot and a day</h2>
    <ul class="prices">
      <li><b>$200</b><span class="pn">Featured spot in a roundup</span><span>Your own section, screenshots, your link and a listing on The Useful Apps.</span></li>
      <li><b>$400</b><span class="pn">#1 spot in a roundup</span><span>The top of the post, a newsletter feature and a listing on The Useful Apps.</span></li>
      <li><b>$500</b><span class="pn">Dedicated review</span><span>A full post about your app, a newsletter feature, X and LinkedIn posts.</span></li>
    </ul>
    <p>Pay when you book, get the draft within 5 days, and approve every line before it goes live.</p>
    <a class="btn" href="{BOOK}">See open days</a>
  </div>
</section>

</main>
<div class="sticky"><span>Spots from $200</span><a href="{BOOK}">Book a spot</a></div>
<script>{JS}</script>
"""

foot = open(os.path.join(ROOT, 'contact', 'index.html')).read()
foot = foot[foot.index('<footer'):]
out_dir = os.path.join(ROOT, 'stats', 'preview') if PREVIEW else os.path.join(ROOT, 'stats')
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, 'index.html'), 'w').write(page + foot)
print('wrote', os.path.relpath(out_dir, ROOT) + '/index.html')
