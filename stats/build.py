#!/usr/bin/env python3
"""Builds theusefulmedia.com/stats/, the page that sells a sponsored spot (upgraded 8 Dec 2026, L-045).

Goal (Raja's words): convince any sponsor landing from a cold email that featuring their app across
The Useful Tech (Medium), the newsletter, and The Useful Apps is an instant yes, showing only our
strongest verified live numbers.

Sources, so every number matches the rest of the site:
  stats/data.json             Medium numbers, read from Medium every morning (stats/collect.py)
  stats/proof.json            hand-checked sponsor outcomes, quotes, gallery, AI discovery proof
  work-with-me/facts.json     newsletter, audience, Useful Apps live traffic, sponsor count
  work-with-me/slots.json     days already booked (names private)
  work-with-me/sponsors.json  sponsor app icons for the Trust Strip and macOS Dock

    python3 stats/build.py            -> stats/index.html
    python3 stats/build.py --preview  -> stats/preview/index.html (noindex, for Raja to review)
"""
import html, json, os, re, sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: json.load(open(os.path.join(ROOT, *p)))
D, P, F = J('stats', 'data.json'), J('stats', 'proof.json'), J('work-with-me', 'facts.json')
SP = J('work-with-me', 'sponsors.json')
WM = J('stats', 'worldmap.json')
PREVIEW = '--preview' in sys.argv
if '--auto' in sys.argv:  # daily job: live once stats/APPROVED exists
    PREVIEW = not os.path.exists(os.path.join(ROOT, 'stats', 'APPROVED'))
E = html.escape
A = D['account']


def n(x): return f"{int(x):,}"
def cover(img, w=640, h=360): return f"https://miro.medium.com/v2/resize:fill:{w}:{h}/{img}"
def pct(s): return float(str(s).rstrip('%'))


def best_icon(rel_path):
    """Prefer WebP version of a local sponsor icon when it exists on disk."""
    if not rel_path:
        return ''
    if rel_path.endswith('.jpg'):
        wp = rel_path[:-4] + '.webp'
        if os.path.exists(os.path.join(ROOT, wp.lstrip('/'))):
            return wp
    return rel_path


upd = datetime.strptime(D['updated'][:10], '%Y-%m-%d').date()
upd_txt = f"{upd.day} {upd.strftime('%B %Y')}"
ratio = round(A['reads'] / A['views'] * 100, 1)
per = A.get('avgImpressions12m') or A['recentPresentations']
per_r = int(round(per, -3))
imp = A.get('impressions') or 0
imp_m = round(imp / 1_000_000, 2)
subs = A['emailSubscribers']
nl = F['newsletterSubs']  # 15 Dec 2026 (Raja A, L-202 item A): sponsors see the live Useful Tech count, never the 2-newsletter total
apps_listed = F.get('appsListed', '663')
sponsors_total = F.get('sponsorsTotal', F.get('sponsors', '54'))
site_visitors = F.get('siteVisitors', '4,486')
app_clicks = F.get('appClicks', str(P['apps']['clicks']))
DISC = P.get('discovery', {})
disc_google = int(DISC.get('google', 737))
disc_ai = int(DISC.get('chatgpt', 255)) + int(DISC.get('perplexity', 11))
disc_chatgpt = int(DISC.get('chatgpt', 255))
disc_perp = int(DISC.get('perplexity', 11))
disc_mjtsai = int(DISC.get('mjtsai', 102))
disc_pv = int(DISC.get('pageviews', 7487))
disc_start = int(DISC.get('dailyStart', 46))
disc_peak = int(DISC.get('dailyPeak', 436))
BM = P['benchmarkOpen']
BOOK = '#book'


def cu(value, text):
    return f'<b class="ink">{E(text)}</b>'


ICON = {
    'feed': '<path d="M4 6h16M4 12h16M4 18h10"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>',
    'news': '<path d="M5 4h11l3 3v13H5z"/><path d="M8 10h8M8 14h8M8 18h5"/>',
    'apps': '<rect x="4" y="4" width="7" height="7" rx="2"/><rect x="13" y="4" width="7" height="7" rx="2"/><rect x="4" y="13" width="7" height="7" rx="2"/><rect x="13" y="13" width="7" height="7" rx="2"/>',
    'google': '<circle cx="11" cy="11" r="6"/><path d="m20 20-4.5-4.5"/>',
    'eye': '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    'cal': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    'link': '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    'quote': '<path d="M7 7h4v4c0 3-1.5 5-4 6M15 7h4v4c0 3-1.5 5-4 6"/>',
    'check': '<path d="M5 13l4 4L19 7"/>',
    'doc': '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h4"/>',
}
def ic(k): return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>'


# Marquee wall: top 36 distinct hit covers (18 per row, doubled seamlessly) with real descriptive alt text
# so seo_pass.py never injects raw filenames and the browser never fires 200+ offscreen CDN requests.
HITS_ALL = [h for h in D.get('hits', []) if h.get('img')]
HITS_WALL = HITS_ALL[:36]
def wall_row(hs):
    imgs = ''.join(
        f'<a href="https://medium.com/p/{E(h["id"])}" target="_blank" rel="noopener" tabindex="-1">'
        f'<img src="{E(cover(h["img"], 240, 135))}" alt="Popular Apple post on The Useful Tech" width="240" height="135" loading="lazy" decoding="async" onerror="this.parentNode.style.display=\'none\'"></a>'
        for h in hs
    )
    return f'<div class="mq"><div class="mq-t">{imgs}{imgs}</div></div>'
wall = wall_row(HITS_WALL[0::2]) + wall_row(HITS_WALL[1::2])
odo = f'<span class="ink">{imp_m}M</span>'

# Fixed World Map viewBox: WM['w'] is 720 and max Y coordinate in WM['g']/WM['h'] is 323.4 (height = 330).
# Previously viewBox accidentally printed WM['h'] (the SVG path string!), collapsing the entire map.
wm_ys = [float(m) for k in ('g', 'h') for m in re.findall(r'M[\d.]+ ([\d.]+)', WM[k])]
wm_height = int(round(max(wm_ys) + 7)) if wm_ys else 330
world = (
    f'<svg class="world" viewBox="0 0 {WM["w"]} {wm_height}" role="img" '
    f'aria-label="Reader map highlighting the United States, United Kingdom, Australia, Germany and India">'
    f'<path class="wg" d="{WM["g"]}"/><path class="wh" d="{WM["h"]}"/></svg>'
)

# Hero 5-brand Trust Strip (immediately visible above the fold)
TRUST_NAMES = ['MacPaw', 'Craft', 'CleanShot X', 'Bartender', 'SaneBox']
sp_by_name = {x['n']: x for x in SP['sponsors'] if x.get('i')}
trust_icons = ''.join(
    f'<img src="{E(best_icon(sp_by_name[nm]["i"]))}" alt="{E(nm)}" width="36" height="36">'
    for nm in TRUST_NAMES if nm in sp_by_name
)

PHONE_SB = (
    '<span class="sb" aria-hidden="true"><b>9:41</b><svg viewBox="0 0 64 12">'
    '<path d="M2 9h2v2H2zM6 7h2v4H6zM10 5h2v6h-2zM14 3h2v8h-2z"/>'
    '<path d="M27 10.5a1.2 1.2 0 1 0 .01 0M23.5 7.2a5 5 0 0 1 7 0M20.8 4.6a9 9 0 0 1 12.4 0" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>'
    '<rect x="41" y="2" width="19" height="9" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.2" opacity=".5"/>'
    '<rect x="42.6" y="3.6" width="15.8" height="5.8" rx="1.5"/>'
    '<path d="M61.5 5v3" stroke="currentColor" stroke-width="1.2" opacity=".5"/></svg></span>'
)
def phone(inner, cls=''):
    return f'<div class="ph-f {cls}"><div class="ph-s">{PHONE_SB}<span class="ph-n" aria-hidden="true"></span>{inner}</div></div>'

def frame(kind, src, alt, w, h, extra='', label='medium.com/@theusefultech'):
    img = f'<img src="{src}" alt="{E(alt)}" width="{w}" height="{h}" loading="lazy">'
    if kind == 'phone':
        return f'<div class="ph-wrap">{phone(img)}{extra}</div>'
    return f'<div class="br-f"><div class="br-b" aria-hidden="true"><i></i><i></i><i></i><span>{E(label)}</span></div><div class="br-s">{img}</div>{extra}</div>'


mails = ''.join(
    f'<li style="--i:{i}"><img src="{E(cover(g["img"], 96, 96))}" alt="" width="48" height="48" loading="lazy"><span><b>The Useful Tech</b><em>{E(g["title"])}</em><i>New story from The Useful Tech, sent to you by Medium</i></span></li>'
    for i, g in enumerate(P['gallery'])
)
inbox = (
    '<div class="ph-wrap">'
    + phone('<div class="mail-s" role="img" aria-label="Medium emails of sponsored posts landing in a reader inbox"><p class="mail-h">Inbox</p><ul class="mail">' + mails + '</ul></div>')
    + f'<span class="tick">{ic("mail")}<b>{n(subs)}</b> inboxes</span></div>'
)

stations = [
    ('feed', 'Medium feeds and search', cu(per_r, n(per_r)),
     f"times Medium shows each post, averaged over all {A.get('posts12m', 170)} posts from the last 12 months.",
     frame('browser', '/stats/img/medium-post.webp', 'A sponsored roundup on The Useful Tech, live on Medium', 720, 660,
           f'<span class="tick" aria-hidden="true">{ic("eye")}<b>{n(per_r)}</b> impressions</span>')),
    ('mail', 'Medium email subscribers', cu(subs, n(subs)),
     "readers get every new post in their inbox the day it goes live, sponsor and all.",
     inbox),
    ('news', 'The Useful Tech newsletter', f'<b class="ink">{E(nl)}</b>',
     "Useful Tech readers. Sponsors get a dedicated feature block inside the Friday issue.",
     frame('phone', '/stats/img/newsletter-issue.webp', 'A sponsored app feature in The Useful Tech newsletter', 600, 1191,
           f'<div class="race" aria-label="Open rate {E(F["openRate"])} against a {E(BM["v"])} average"><span><b>Us</b><i style="--w:{pct(F["openRate"])}%"></i><em>{E(F["openRate"])}</em></span><span><b>Avg</b><i class="o" style="--w:{pct(BM["v"])}%"></i><em>{E(BM["v"])}</em></span><small>Open rate vs Beehiiv\u2019s 2025 average</small></div>')),
    ('apps', 'The Useful Apps directory', cu(int(str(app_clicks).replace(',', '')), str(app_clicks)),
     f"clicks sent straight to app stores and developer sites from {site_visitors} visitors ({n(disc_pv)} page views). The #1 spot and the dedicated review include a Featured launch and permanent listing next to {apps_listed} Apple apps.",
     frame('phone', '/stats/img/useful-apps-listing.webp', 'An app listing on The Useful Apps', 600, 1191,
           f'<span class="tick t2" aria-hidden="true">{ic("link")}<b>{E(str(app_clicks))}</b> clicks out</span>')),
    ('google', 'Google, ChatGPT and evergreen search', cu(A['over10k'], n(A['over10k'])),
     "posts past 10,000 views. Posts stay up for good, so readers still find and click your app months later.",
     frame('browser', '/stats/img/medium-old-post.webp', 'An older post on The Useful Tech, still live on Medium', 750, 660,
           '<svg class="stamp" viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="54" fill="none" stroke="currentColor" stroke-width="4"/><circle cx="60" cy="60" r="44" fill="none" stroke="currentColor" stroke-width="1.5"/><text x="60" y="56" text-anchor="middle" font-size="17" font-weight="700" fill="currentColor" font-family="-apple-system, BlinkMacSystemFont, system-ui, sans-serif">STILL</text><text x="60" y="77" text-anchor="middle" font-size="17" font-weight="700" fill="currentColor" font-family="-apple-system, BlinkMacSystemFont, system-ui, sans-serif">LIVE</text></svg>')),
]
track = ''.join(
    f'<li class="stn" style="--d:{i}"><div class="stn-t">{ic(k)}<span class="rm-where">{E(w)}</span>{big}<p>{E(t)}</p></div><div class="stn-v">{v}</div></li>'
    for i, (k, w, big, t, v) in enumerate(stations)
)

# AI Search & Discovery proof bars (Apple Screen Time style proportion bars, not a generic card stack)
disc_max = max(disc_google, disc_ai, disc_mjtsai, 1)
disc_rows = ''.join(
    f'<li><span class="ds-lbl"><b>{E(lbl)}</b><small>{E(sub)}</small></span>'
    f'<b class="ds-val">{n(val)}</b>'
    f'<span class="ds-bar" aria-hidden="true"><i style="--w:{val / disc_max * 100:.1f}%"></i></span></li>'
    for lbl, sub, val in [
        ('Google Search', 'Apple buyers searching for apps and alternatives', disc_google),
        ('ChatGPT and Perplexity', f'{n(disc_chatgpt)} from ChatGPT plus {n(disc_perp)} from Perplexity', disc_ai),
        ('Michael Tsai (mjtsai.com)', 'Mac developers and power users clicking through', disc_mjtsai),
    ]
)

# ---------- sponsors: MacPaw timeline, Distinct Mail thread, Dock ----------
ST = P['star']
Q = P['quotes']
FQ = P.get('flipQuote', Q[0])
mp_steps = [
    (cover(ST['cover'], 480, 270), 'October', 'Eney campaign', 'A full review and a dedicated newsletter issue.'),
    (cover(P['gallery'][3]['img'], 480, 270), 'November', 'CleanMyMac deal', 'A spot in the Black Friday deals post.'),
    (None, 'Then', '\u201cPresented by\u201d spot', 'Their name on top of a post, booked straight after.'),
]
mp_cards = ''.join(
    (f'<li style="--i:{i}"><span class="mp-cv">'
     + (f'<img src="{E(c)}" alt="MacPaw sponsored feature on The Useful Tech" width="480" height="270" loading="lazy">'
        if c else f'<span class="mp-pb"><img src="{E(best_icon(ST["icon"]))}" alt="" width="64" height="64"><b>Presented by MacPaw</b></span>')
     + f'</span><span class="mp-when">{E(w)}</span><b>{E(t)}</b><span>{E(d)}</span></li>')
    for i, (c, w, t, d) in enumerate(mp_steps)
)
mail_list = ''.join(
    f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-i="{i}">'
    f'<span class="mt-av">{ic("mail")}</span><span><b>{E(x["who"])} · {E(x["app"])}</b><span>{E(x["q"])}</span></span></button>'
    for i, x in enumerate(Q)
)
mail_json = json.dumps([{'q': x['q'], 'who': x['who'], 'app': x['app']} for x in Q], ensure_ascii=False)
dock_apps = [x for x in SP['sponsors'] if x.get('i')][:22]
dock = ''.join(
    f'<li><img src="{E(best_icon(x["i"]))}" alt="{E(x["n"])}" width="56" height="56" loading="lazy"><span class="tip">{E(x["n"])}</span></li>'
    for x in dock_apps
)

# ---------- gallery: placement switcher with real screenshots (zero ticket price tags!) ----------
GT = [
    ('review', 'Dedicated review', '$500', '/stats/img/gal-eney.webp', 'MacPaw, for Eney',
     'A whole post built around 1 app. Readers saw Eney sort 850 files from 1 sentence.', ST['link'], None, 'review'),
    ('top', '#1 spot in a roundup', '$400', '/stats/img/gal-secrets.webp', 'Secrets',
     'The first app readers meet, plus a newsletter feature and Featured launch on The Useful Apps.', 'https://medium.com/p/472d1c1ec8db', None, 'top'),
    ('spot', 'Featured spot in a roundup', '$200', '/stats/img/gal-vinaa.webp', 'Vinaa, in the Black Friday roundup',
     'Your own section with real screenshots and your link. Readers highlight the lines that sell it.', 'https://medium.com/p/1b9f829052f9', Q[0]['q'], 'spot'),
    ('deal', 'Deal in a seasonal roundup', '$200', '/stats/img/gal-cleanmymac.webp', 'MacPaw, for CleanMyMac',
     'Your discount in front of Apple buyers who opened the post ready to buy.', 'https://medium.com/p/1b9f829052f9', None, 'spot'),
    ('nl', 'Newsletter feature', '+$50', '/stats/img/newsletter-issue.webp', 'Apps by Mo, in the Black Friday issue',
     f'Your app in the newsletter, opened by {F["openRate"]} of readers. Included with the #1 spot and the review.', 'https://newsletter.theusefultech.com/', None, 'top'),
    ('apps', 'The Useful Apps launch', 'Included', '/stats/img/useful-apps-listing.webp', 'CleanMyMac on The Useful Apps',
     f'A Featured launch and permanent page next to {apps_listed} other Apple apps. Included with the #1 spot and the dedicated review.', '/apps/app/cleanmymac/', None, 'top'),
]
gtabs = ''.join(
    f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-i="{i}">'
    f'<span class="gx-tn">{E(t)}</span><span class="gx-pr">{E(pr)}</span></button>'
    for i, (k, t, pr, img, who, what, url, q, bk) in enumerate(GT)
)
gal_json = json.dumps([
    {
        't': t, 'img': img, 'who': who, 'what': what, 'url': url, 'q': q or '', 'bk': bk,
        'ph': k in ('nl', 'apps'),
        'sp': {'apps': [24, 68]}.get(k, [9, 38]) if k in ('nl', 'apps') else [1.5, 47],
        'host': {'nl': 'newsletter.theusefultech.com', 'apps': 'theusefulmedia.com/apps'}.get(k, 'medium.com/the-useful-tech')
    }
    for (k, t, pr, img, who, what, url, q, bk) in GT
], ensure_ascii=False)

# ---------- proof flip cards ----------
pfx = [
    ('eye', 'Count my followers yourself', 'Tap to see it',
     f'<img src="/stats/img/medium-profile.webp" alt="The Useful Tech profile on Medium showing 78K followers" width="606" height="300" loading="lazy"><a href="https://medium.com/@theusefultech" target="_blank" rel="noopener">Open my Medium profile</a>'),
    ('cal', 'Read from Medium every morning', 'Tap to see the last reading',
     f'<span class="cal-p" aria-hidden="true"><i>{upd.strftime("%b")}</i><b>{upd.day}</b></span><p>A script reads my Medium stats dashboard each morning and rebuilds this page automatically.</p>'),
    ('link', 'Your own UTM links count every click', 'Tap for an example',
     '<code class="url">yourapp.com/?utm_source=<mark>theusefultech</mark></code><p>Send separate tracked links for Medium, the newsletter and The Useful Apps. Every click shows in your own analytics.</p>'),
    ('quote', 'Sponsors put it in writing', 'Tap to read 1',
     f'<p class="fq">\u201c{E(FQ["q"])}\u201d</p><p>{E(FQ["who"])}, {E(FQ["app"])}. Copied word for word, name left off.</p>'),
]
flip_html = ''.join(
    f'<li><button type="button" class="pfc" aria-pressed="false">'
    f'<span class="fl-f">{ic(k)}<b>{E(t)}</b><small>{E(h)}</small></span>'
    f'<span class="fl-b">{b}</span></button></li>'
    for k, t, h, b in pfx
)

# ---------- who reads it: drawn devices ----------
devs = (
    f'<figure class="dev" style="--v:{pct(F["macShare"])}%"><div class="dv-box"><div class="mbp" aria-hidden="true"><div class="mbp-lid"><div class="mbp-scr"><i class="lvl"></i></div><span class="mbp-cam"></span></div><div class="mbp-base"><span></span></div></div></div>'
    f'<figcaption><b class="ink">{E(F["macShare"])}</b>of site visitors are on a Mac</figcaption></figure>'
    f'<figure class="dev" style="--v:{pct(F["iphoneShare"])}%"><div class="dv-box">' + phone('<i class="lvl"></i>', 'phmini') + '</div>'
    f'<figcaption><b class="ink">{E(F["iphoneShare"])}</b>are on an iPhone</figcaption></figure>'
    f'<figure class="dev env"><div class="dv-box envs" aria-hidden="true">'
    f'<span class="envl" style="--v:{pct(F["openRate"])}%"><span class="env-c"><i class="lvl"></i><svg viewBox="0 0 100 70" preserveAspectRatio="none"><path d="M2 3 50 40 98 3"/></svg></span><em>Us {E(F["openRate"])}</em></span>'
    f'<span class="envl o" style="--v:{pct(BM["v"])}%"><span class="env-c"><i class="lvl"></i><svg viewBox="0 0 100 70" preserveAspectRatio="none"><path d="M2 3 50 40 98 3"/></svg></span><em>Average {E(BM["v"])}</em></span></div>'
    f'<figcaption><b class="ink">{E(F["openRate"])}</b>open my newsletter. {E(BM["src"])} is {E(BM["v"])}.</figcaption></figure>'
)

# ---------- FAQ as an iMessage thread (answering real sponsor questions from this week) ----------
title = "Sponsor The Useful Tech: reach, results and booking"
desc = (
    f"Put your Mac or iPhone app in front of {n(A['followers'])} Medium followers. "
    f"Each post is shown about {n(per_r)} times, emailed to {n(subs)} readers and featured to {nl} Useful Tech readers. "
    f"Book a spot from $200."
)
canon = "https://theusefulmedia.com/stats/"
faq = [
    ("How many people see a sponsored post on The Useful Tech?",
     f"Medium shows each post about {n(per_r)} times in feeds and search (the 12-month average), emails it to {n(subs)} readers, and the newsletter reaches {nl} Useful Tech readers with a {F['openRate']} open rate. The #1 spot ($400) and the dedicated review ($500) also include a Featured launch and permanent listing on The Useful Apps."),
    ("Can non-Medium subscribers read the article?",
     "By default, posts stay member-only so Medium recommends them to paying readers. If you want anyone outside Medium to read it without a paywall, tick the free Friend Link box when booking and I will make it free for everyone."),
    ("Do I have to create my Useful Apps listing or use 1 link?",
     "No. I write the post, capture real screenshots of your app, and build your Useful Apps listing for you. You can also send a separate tracked UTM link for the Medium post, the newsletter, and The Useful Apps."),
    ("What happens after I pay?",
     "Your draft lands in your inbox within 5 days. You review and approve every line before anything goes live on the date you picked, and the post stays up permanently."),
    ("How do I know the numbers are real?",
     f"My follower count is public on Medium. The rest is read automatically from Medium's dashboard and rebuilt onto this page (last reading: {upd_txt}). Your own UTM links count every click and sale in your analytics."),
    ("Can I see numbers for a single sponsor's post?",
     "Per-post numbers stay private for every sponsor, the same way yours will. Your own tracked links give you full numbers for your campaign."),
]
faq_msgs = ''.join(
    f'<li><button type="button" class="q-b" aria-expanded="false">{E(q)}</button>'
    f'<p class="a-b" hidden data-a="{E(a)}"></p></li>'
    for q, a in faq
)

ld = [
    {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": canon,
     "dateModified": D['updated'], "about": {"@type": "Blog", "name": "The Useful Tech", "url": "https://medium.com/@theusefultech"}},
    {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://theusefulmedia.com/"},
        {"@type": "ListItem", "position": 2, "name": "Work with me", "item": "https://theusefulmedia.com/work-with-me/"},
        {"@type": "ListItem", "position": 3, "name": "Stats", "item": canon}]},
    {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
    {"@context": "https://schema.org", "@type": "OfferCatalog", "name": "Sponsored spots and Brand Partner Retainers on The Useful Tech", "itemListElement": [
        {"@type": "Offer", "name": nm, "price": pr, "priceCurrency": "USD", "availability": "https://schema.org/InStock"} for nm, pr in [
            ("Featured spot in a roundup", "200"),
            ("Featured launch (The Useful Apps)", "50"),
            ("#1 spot in a roundup", "400"),
            ("Indie Full Launch & Review (The Useful Apps)", "449"),
            ("Dedicated review", "500"),
            ("All-In Apple Brand Partner Retainer (Monthly)", "1500"),
            ("All-In Apple Brand Partner Retainer (Quarterly, Save $900)", "3600"),
        ]]},
]

CSS = """
.st {
  --card: color-mix(in srgb, var(--text) 4%, var(--bg));
  --panel: var(--bg);
  --soft: color-mix(in srgb, var(--purple-strong) 11%, var(--bg));
  --accent-fill: var(--purple-btn, #6A47F5);
  --ease: cubic-bezier(.2,.8,.2,1);
}
:root[data-theme="dark"] .st {
  --card: #0D0D11;
  --panel: #141419;
  --soft: color-mix(in srgb, #7C5CFC 22%, #000000);
  --accent-fill: #6A47F5;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) .st {
    --card: #0D0D11;
    --panel: #141419;
    --soft: color-mix(in srgb, #7C5CFC 22%, #000000);
    --accent-fill: #6A47F5;
  }
}
.st h2 { font-size: clamp(1.65rem, 4vw, 2.6rem); line-height: 1.08; letter-spacing: -0.025em; margin: 0 0 .6rem; font-weight: 700; max-width: 24ch; }
.st h3 { font-size: 1.2rem; margin: .8rem 0 .2rem; letter-spacing: -0.01em; }
.st p { max-width: 60ch; }
.sec { padding-block: clamp(2.4rem, 6vw, 4.8rem); }
.alt { background: var(--card); }
.btn { display: inline-flex; align-items: center; justify-content: center; gap: .5rem; min-height: 48px; padding: .8rem 1.35rem; border-radius: 14px; background: var(--accent-fill); color: #fff; font: inherit; font-weight: 700; text-decoration: none; border: 0; cursor: pointer; transition: transform .15s var(--ease), filter .15s; }
.btn:hover { filter: brightness(1.08); }
.btn:active { transform: scale(.97); }
.btn svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2.2; transition: transform .2s var(--ease); flex: none; }
.btn:hover svg { transform: translateX(3px); }
.btn-ghost { background: var(--panel); color: var(--text); outline: 2px solid var(--rule); outline-offset: -2px; }
.btn-ghost:hover { outline-color: var(--purple-strong); filter: none; }
.tlink { color: var(--text); font-weight: 700; text-underline-offset: 3px; }
.lift { transition: transform .25s var(--ease); }
@media (hover: hover) { .lift:hover { transform: translateY(-4px); } }
/* Keep header solid, crisp dark-mode navbar CTA, and only show floating back-to-top where wide outer margin exists */
.site-header { background: var(--bg) !important; -webkit-backdrop-filter: none !important; backdrop-filter: none !important; } /* slop-ok: solid bar so headings never show through */
.site-header .tmn-cta { background: var(--purple-btn, #6A47F5) !important; color: #fff !important; }
@media (max-width: 1439px) { .to-top { display: none !important; } }
/* hero */
.hero { padding-top: clamp(2rem, 5.5vw, 3.6rem); padding-bottom: clamp(2rem, 5vw, 3.4rem); }
.hero-g { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2.2rem; align-items: center; }
@media (min-width: 960px) { .hero-g { grid-template-columns: minmax(0, 1.05fr) minmax(0, .95fr); gap: 3.6rem; } }
.hero h1 { font-size: clamp(2.25rem, 6vw, 4.1rem); line-height: 1.02; letter-spacing: -0.035em; margin: 0 0 .9rem; font-weight: 700; max-width: 14ch; }
.hero h1 .hl { color: var(--purple-strong); font-variant-numeric: tabular-nums; }
.hero .lead { font-size: clamp(1.05rem, 2.1vw, 1.25rem); color: var(--graphite); margin: 0 0 1.4rem; max-width: 44ch; }
.hero-cta { display: flex; flex-wrap: wrap; gap: .9rem 1.3rem; align-items: center; }
.trust-strip { display: flex; flex-wrap: wrap; align-items: center; gap: .75rem 1rem; margin-top: 1.4rem; }
.trust-icons { display: flex; align-items: center; }
.trust-icons img { width: 34px; height: 34px; border-radius: 9px; border: 2px solid var(--bg); margin-left: -8px; background: var(--panel); transition: transform .22s var(--ease); }
.trust-icons img:first-child { margin-left: 0; }
.trust-icons:hover img { transform: translateY(-2px); }
.trust-strip p { margin: 0; font-size: .92rem; color: var(--graphite); line-height: 1.35; }
.trust-strip b { color: var(--text); }
.hero-col-r { display: grid; gap: .8rem; max-width: 500px; margin-inline: auto; width: 100%; }
.stage { position: relative; padding: 1.4rem .4rem 2.1rem; }
.post { display: block; background: var(--panel); border-radius: 22px; padding: .8rem .8rem 1.05rem; box-shadow: 0 1px 2px rgb(0 0 0 / .08), 0 6px 18px rgb(0 0 0 / .08); color: var(--text); text-decoration: none; transform: rotate(-1.2deg); transition: transform .35s var(--ease); }
.post:hover { transform: rotate(0deg) scale(1.01); }
.post-cv { width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 14px; display: block; background: var(--rule); }
.post-by { display: flex; gap: .5rem; align-items: center; font-size: .88rem; color: var(--graphite); margin: .8rem .3rem 0; }
.post-by img { width: 24px; height: 24px; border-radius: 50%; }
.post-t { display: block; font-size: 1.15rem; font-weight: 700; line-height: 1.2; margin: .35rem .3rem .85rem; letter-spacing: -0.015em; }
.post-you { display: grid; grid-template-columns: 48px minmax(0, 1fr); gap: .85rem; align-items: center; background: var(--soft); border-radius: 15px; padding: .75rem; }
.post-you .ph { width: 48px; height: 48px; border-radius: 12px; background: var(--accent-fill); display: grid; place-items: center; color: #fff; font-weight: 700; font-size: 1.1rem; }
.post-you b { display: block; overflow-wrap: anywhere; }
.post-you span span { color: var(--graphite); font-size: .88rem; }
.float { position: absolute; z-index: 2; display: grid; grid-template-columns: 32px auto; gap: .5rem; align-items: center; background: var(--panel); color: var(--text); border-radius: 14px; padding: .5rem .75rem .5rem .5rem; box-shadow: 0 1px 2px rgb(0 0 0 / .12), 0 6px 16px rgb(0 0 0 / .12); font-size: .8rem; line-height: 1.15; }
.float svg { width: 32px; height: 32px; padding: 7px; border-radius: 9px; background: var(--accent-fill); fill: none; stroke: #fff; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.float b { display: block; font-size: 1rem; font-variant-numeric: tabular-nums; }
.f1 { top: -.1rem; right: -.15rem; } .f2 { bottom: .2rem; left: -.25rem; } .f3 { top: 41%; right: -.55rem; }
@media (max-width: 560px) { .f3 { display: none; } .float { font-size: .75rem; } }
.sticker { position: absolute; z-index: 3; left: -.4rem; top: -.1rem; width: 78px; height: 78px; transform: rotate(-12deg); }
@media (prefers-reduced-motion: no-preference) {
  .float { animation: bob 6s ease-in-out infinite; } .f2 { animation-delay: -2s; } .f3 { animation-delay: -4s; }
  .sticker { animation: wob 7s ease-in-out infinite; }
}
@keyframes bob { 50% { transform: translateY(-6px); } }
@keyframes wob { 50% { transform: rotate(-6deg) scale(1.04); } }
.try-app { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: .5rem; align-items: center; background: var(--card); border-radius: 14px; padding: .35rem .45rem .35rem .85rem; outline: 2px solid var(--rule); }
.try-app:focus-within { outline-color: var(--purple-strong); }
.try-app input { font: inherit; font-size: .94rem; border: 0; background: transparent; color: var(--text); min-height: 40px; min-width: 0; outline: 0; }
.try-app input::placeholder { color: var(--graphite); }
.try-note { font-size: .82rem; font-weight: 700; color: var(--purple-strong); padding: 0 .45rem; white-space: nowrap; }
/* cover wall + fixed world map */
.numsec { overflow: hidden; }
.wall { display: grid; gap: 10px; margin: 1.4rem 0 2.1rem; }
.mq { overflow: hidden; }
.mq-t { display: flex; gap: 10px; width: max-content; animation: mq 110s linear infinite; }
.mq + .mq .mq-t { animation-direction: reverse; animation-duration: 128s; }
.wall:hover .mq-t { animation-play-state: paused; }
.mq img { width: 190px; height: 107px; object-fit: cover; border-radius: 12px; display: block; background: var(--rule); transition: transform .3s var(--ease); }
@media (min-width: 900px) { .mq img { width: 228px; height: 128px; } }
.mq a:hover img { transform: scale(1.05) rotate(-1deg); }
@keyframes mq { to { transform: translateX(-50%); } }
.duo { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.1rem; }
@media (min-width: 900px) { .duo { grid-template-columns: minmax(0, .9fr) minmax(0, 1.1fr); } }
.duo-c { background: var(--panel); border-radius: 22px; padding: clamp(1.2rem, 2.8vw, 1.85rem); position: relative; overflow: hidden; }
.duo-big { font-size: clamp(3.6rem, 11vw, 6.8rem); font-weight: 700; letter-spacing: -0.05em; line-height: .95; margin: 0; color: var(--purple-strong); font-variant-numeric: tabular-nums; }
.duo-big.sm { font-size: clamp(2.4rem, 6.5vw, 3.8rem); color: var(--text); margin-top: .5rem; }
.duo-l { margin: .65rem 0 0; font-size: 1.02rem; color: var(--graphite); }
.duo-l b { color: var(--text); }
.world { width: 100%; height: auto; display: block; margin: -.2rem 0 .4rem; }
.wg { stroke: var(--rule); stroke-width: 4.4; stroke-linecap: round; fill: none; }
.wh { stroke: var(--purple-strong); stroke-width: 4.4; stroke-linecap: round; fill: none; transition: opacity .8s var(--ease) .15s; }
.js .map:not(.in) .wh { opacity: 0; } /* slop-ok: reader countries light up as a map state, not a section fade-in */
/* track: 1 booking, 5 places */
.trk { position: relative; margin-top: 2rem; --p: 0; }
.trk-line { position: absolute; left: 21px; top: 0; bottom: 0; width: 3px; border-radius: 2px; background: var(--rule); }
.trk-line i { position: absolute; inset: 0 0 auto 0; height: calc(var(--p) * 100%); background: var(--accent-fill); border-radius: 2px; }
.token { position: absolute; left: -4px; top: calc(var(--p) * (100% - 52px)); z-index: 3; width: 52px; height: 52px; border-radius: 16px; background: var(--accent-fill); color: #fff; font-weight: 700; font-size: .66rem; line-height: 1.05; display: grid; place-items: center; text-align: center; padding: 4px; overflow: hidden; box-shadow: 0 4px 14px rgb(0 0 0 / .2); transform: rotate(-5deg); }
.stns { list-style: none; margin: 0; padding: 0 0 0 64px; display: grid; gap: clamp(2.4rem, 6.5vw, 4.8rem); }
.stn { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.3rem; align-items: center; }
.stn-t > svg { width: 42px; height: 42px; padding: 9px; border-radius: 13px; background: var(--soft); fill: none; stroke: var(--purple-strong); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; display: block; margin-bottom: .6rem; }
.stn-t .rm-where { display: block; color: var(--graphite); font-size: .95rem; }
.stn-t > b { display: block; font-size: clamp(2.3rem, 5.5vw, 3.6rem); letter-spacing: -0.04em; line-height: 1; margin: .15rem 0 .45rem; font-variant-numeric: tabular-nums; }
.stn-t p { margin: 0; color: var(--graphite); font-size: 1rem; max-width: 36ch; }
.stn-v { position: relative; display: flex; justify-content: center; }
@media (min-width: 960px) {
  .trk-line { left: 50%; margin-left: -1.5px; }
  .token { left: 50%; margin-left: -26px; }
  .stns { padding: 0; }
  .stn { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 6.5rem; }
  .stn:nth-child(even) .stn-t { order: 2; }
  .stn:nth-child(odd) .stn-t { text-align: right; justify-self: end; }
  .stn:nth-child(odd) .stn-t > svg { margin-left: auto; }
}
.br-f { position: relative; width: 100%; max-width: 500px; background: var(--panel); border-radius: 16px; box-shadow: 0 1px 2px rgb(0 0 0 / .08), 0 8px 24px rgb(0 0 0 / .1); }
.br-b { display: flex; align-items: center; gap: 6px; height: 32px; padding: 0 12px; border-bottom: 2px solid var(--rule); }
.br-b i { width: 10px; height: 10px; border-radius: 50%; background: var(--rule); }
.br-b span { margin-left: 10px; font-size: .75rem; color: var(--graphite); }
.br-s img { display: block; width: 100%; height: auto; border-radius: 0 0 16px 16px; }
.ph-wrap { position: relative; display: flex; justify-content: center; width: 100%; }
.ph-f { position: relative; width: min(260px, 100%); padding: 3.2%; background: #1d1d1f; border-radius: 16.8% / 7.9%; box-shadow: inset 0 0 0 1.5px #48484a, inset 0 0 0 3px #1d1d1f, 0 10px 24px rgb(0 0 0 / .18); box-sizing: border-box; }
.ph-s { position: relative; aspect-ratio: 393 / 852; border-radius: 14.4% / 6.65%; overflow: hidden; background: var(--bg); }
.ph-n { position: absolute; z-index: 3; top: 1.3%; left: 50%; width: 32%; height: 4.35%; transform: translateX(-50%); border-radius: 20px; background: #000; }
.sb { position: absolute; z-index: 2; top: 0; left: 0; right: 0; height: 6.4%; display: flex; align-items: center; justify-content: space-between; padding: 0 7% 0 9%; font-size: .62rem; color: var(--text); background: var(--bg); }
.sb b { font-weight: 700; } .sb svg { width: 24%; height: auto; fill: currentColor; }
.ph-s > img { position: absolute; top: 6.4%; left: 0; width: 100%; height: auto; display: block; }
.ph-f.phmini { width: 70px; box-shadow: inset 0 0 0 1.5px #48484a, 0 6px 14px rgb(0 0 0 / .15); }
.ph-f.phmini .sb { display: none; }
.tick { position: absolute; right: -6px; bottom: -16px; display: flex; gap: .45rem; align-items: center; background: var(--text); color: var(--bg); padding: .55rem .85rem; border-radius: 14px; font-size: .88rem; box-shadow: 0 6px 16px rgb(0 0 0 / .2); }
.tick svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; }
.tick b { font-size: 1.12rem; font-variant-numeric: tabular-nums; }
.tick.t2 { right: auto; left: -6px; bottom: 12%; }
.race { position: absolute; left: 0; bottom: -18px; width: 220px; background: var(--panel); border-radius: 16px; padding: .75rem .85rem; box-shadow: 0 6px 18px rgb(0 0 0 / .16); display: grid; gap: .4rem; }
.race span { display: grid; grid-template-columns: 2.3rem minmax(0, 1fr) 2.5rem; gap: .45rem; align-items: center; font-size: .84rem; }
.race i { height: 10px; border-radius: 5px; background: var(--accent-fill); width: var(--w); transition: width .9s var(--ease) .15s; }
.race i.o { background: color-mix(in srgb, var(--text) 28%, var(--bg)); }
.race em { font-style: normal; font-weight: 700; font-variant-numeric: tabular-nums; }
.race small { color: var(--graphite); font-size: .74rem; }
.js .stn:not(.in) .race i { width: 0; }
.stamp { position: absolute; right: -8px; top: 18%; width: 104px; height: 104px; color: var(--purple-strong); transform: rotate(-14deg); transition: transform .45s cubic-bezier(.3,1.6,.5,1) .25s; }
.js .stn:not(.in) .stamp { transform: rotate(-14deg) scale(0); }
@media (max-width: 520px) { .stamp { width: 80px; height: 80px; right: -4px; } .race { width: 196px; left: -4px; } }
/* drawn inbox */
.mail-s { position: absolute; inset: 6.4% 0 0 0; padding: 6% 5% 0; overflow: hidden; }
.mail-h { font-size: 1.45rem; font-weight: 700; margin: 0 0 .5rem 4px; }
.mail { list-style: none; margin: 0; padding: 0; display: grid; gap: 2px; }
.mail li { display: grid; grid-template-columns: 42px minmax(0, 1fr); gap: .55rem; padding: .55rem .25rem; border-bottom: 2px solid var(--rule); transition: transform .45s var(--ease) calc(var(--i) * .12s); }
.js .stn:not(.in) .mail li { transform: translateX(110%); }
.mail img { width: 42px; height: 42px; border-radius: 10px; object-fit: cover; }
.mail b { display: flex; justify-content: space-between; font-size: .8rem; }
.mail em { display: block; font-style: normal; font-size: .76rem; font-weight: 700; line-height: 1.25; margin: .1rem 0; }
.mail i { display: block; font-style: normal; font-size: .7rem; color: var(--graphite); line-height: 1.3; }
/* AI search & discovery strip */
.disc { margin-top: clamp(2.4rem, 5vw, 3.6rem); background: var(--card); border-radius: 24px; padding: clamp(1.3rem, 3.5vw, 2.2rem); display: grid; gap: 1.5rem 2.4rem; align-items: center; }
@media (min-width: 900px) { .disc { grid-template-columns: minmax(0, .92fr) minmax(0, 1.08fr); } }
.disc h3 { font-size: clamp(1.35rem, 2.8vw, 1.85rem); margin: 0 0 .5rem; line-height: 1.12; letter-spacing: -0.02em; }
.disc p { margin: 0 0 1rem; color: var(--graphite); }
.disc-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 1rem; }
.disc-list li { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: .35rem .9rem; align-items: center; }
.ds-lbl b { display: block; font-size: 1rem; }
.ds-lbl small { display: block; color: var(--graphite); font-size: .86rem; }
.ds-val { font-size: 1.45rem; font-variant-numeric: tabular-nums; letter-spacing: -0.02em; color: var(--purple-strong); }
.ds-bar { grid-column: 1 / -1; height: 10px; border-radius: 5px; background: var(--rule); overflow: hidden; }
.ds-bar i { display: block; height: 100%; border-radius: 5px; background: var(--accent-fill); width: var(--w); transition: width .9s var(--ease) .15s; }
.js .disc:not(.in) .ds-bar i { width: 0; }
/* ink numbers (snappy 0.55s draw so fast scrollers never see hollow outlines) */
.ink-s { display: inline-block; vertical-align: -0.12em; overflow: visible; }
.ink-s text { font-family: -apple-system, BlinkMacSystemFont, system-ui, sans-serif; font-size: 100px; font-weight: 700; letter-spacing: -4px; fill: currentColor; stroke: currentColor; stroke-width: 2.2; stroke-dasharray: 900; stroke-dashoffset: 0; }
.ink-s .swipe { fill: none; stroke: var(--purple-strong); stroke-width: 14; stroke-linecap: round; opacity: .28; stroke-dasharray: 1; stroke-dashoffset: 0; }
.js .ink:not(.in) .ink-s text { fill: transparent; stroke-dashoffset: 900; }
.js .ink:not(.in) .ink-s .swipe { stroke-dashoffset: 1; }
.ink .ink-s text { transition: stroke-dashoffset .55s cubic-bezier(.5,.1,.3,1), fill .28s ease .32s; }
.ink .ink-s .swipe { transition: stroke-dashoffset .4s var(--ease) .5s; }
/* MacPaw timeline + mail thread + Dock */
.mp { margin-top: 1.4rem; }
.mp-head { display: flex; gap: .95rem; align-items: center; }
.mp-head img { width: 52px; height: 52px; border-radius: 13px; }
.mp-head p { margin: 0; font-size: 1.12rem; max-width: 46ch; }
.x3 { font-size: 2.4rem; color: var(--purple-strong); margin-right: .25rem; }
.mp-tl { list-style: none; margin: 1.4rem 0 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.1rem; position: relative; }
@media (min-width: 860px) { .mp-tl { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.3rem; } .mp-tl::before { content: ""; position: absolute; left: 6%; right: 6%; top: 34%; height: 3px; background: color-mix(in srgb, var(--purple-strong) 35%, var(--bg)); } } /* slop-ok: 3 steps in time order, not identical cards */
.mp-tl li { position: relative; display: grid; gap: .25rem; background: var(--panel); border-radius: 20px; padding: .8rem .8rem 1rem; transition: transform .5s var(--ease) calc(var(--i) * .12s); }
.js .mp:not(.in) .mp-tl li { transform: translateY(18px) rotate(calc((var(--i) - 1) * 2.5deg)); }
.mp-tl li:nth-child(2) { transform: rotate(-1deg); }
.mp-cv { display: block; aspect-ratio: 16 / 9; border-radius: 14px; overflow: hidden; background: var(--soft); margin-bottom: .45rem; }
.mp-cv img { width: 100%; height: 100%; object-fit: cover; display: block; }
.mp-pb { height: 100%; display: grid; place-items: center; align-content: center; gap: .45rem; }
.mp-pb img { width: 52px; height: 52px; border-radius: 12px; }
.mp-pb b { font-size: 1.05rem; }
.mp-when { color: var(--purple-strong); font-weight: 700; font-size: .88rem; }
.mp-tl li > span:last-child { color: var(--graphite); font-size: .94rem; }
.mt { margin-top: 2rem; background: var(--panel); border-radius: 18px; box-shadow: 0 1px 2px rgb(0 0 0 / .06), 0 8px 18px rgb(0 0 0 / .08); overflow: hidden; }
.mt-bar { display: flex; align-items: center; gap: 6px; height: 36px; padding: 0 14px; background: var(--card); }
.mt-bar i { width: 11px; height: 11px; border-radius: 50%; background: var(--rule); }
.mt-bar i:nth-child(1) { background: #ff5f57; } .mt-bar i:nth-child(2) { background: #febc2e; } .mt-bar i:nth-child(3) { background: #28c840; }
.mt-bar span { margin-left: 10px; font-size: .8rem; color: var(--graphite); }
.mt-g { display: grid; grid-template-columns: minmax(0, 1fr); }
@media (min-width: 860px) { .mt-g { grid-template-columns: minmax(0, .9fr) minmax(0, 1.1fr); min-height: 290px; } }
.mt-list { display: flex; flex-direction: column; background: var(--card); }
.mt-list button { font: inherit; text-align: left; border: 0; background: transparent; color: var(--text); padding: .8rem 1rem; display: grid; grid-template-columns: 34px minmax(0, 1fr); gap: .7rem; cursor: pointer; border-bottom: 2px solid var(--rule); transition: background .2s; }
.mt-list button[aria-selected="true"] { background: var(--accent-fill); color: #fff; }
.mt-list button[aria-selected="true"] span span { color: rgb(255 255 255 / .88); }
.mt-av svg { width: 34px; height: 34px; padding: 8px; border-radius: 10px; background: var(--panel); fill: none; stroke: var(--purple-strong); stroke-width: 2; }
.mt-list b { display: block; font-size: .85rem; }
.mt-list span span { display: block; color: var(--graphite); font-size: .85rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.mt-read { padding: clamp(1.2rem, 3.5vw, 2.2rem); display: grid; align-content: center; }
.mt-from { color: var(--graphite); margin: 0 0 .5rem; }
.mt-q { margin: 0; font-size: clamp(1.35rem, 3.2vw, 2rem); font-weight: 700; line-height: 1.2; letter-spacing: -0.02em; }
.mt-q.swap { animation: mtin .4s var(--ease); }
@keyframes mtin { from { transform: translateY(10px); clip-path: inset(0 0 100% 0); } to { clip-path: inset(0); } }
.mt-note { color: var(--graphite); font-size: .85rem; margin: .9rem 0 0; }
.also { margin: 2.2rem 0 .8rem; font-size: 1.15rem; }
.dock { list-style: none; margin: .8rem 0 0; padding: 10px 14px; display: flex; gap: 8px; align-items: flex-end; width: fit-content; max-width: 100%; overflow-x: auto; background: color-mix(in srgb, var(--text) 8%, var(--bg)); border-radius: 22px; }
.dock li { position: relative; flex: none; --s: 1; transition: transform .12s ease-out, margin .12s ease-out; transform: scale(var(--s)); transform-origin: bottom center; margin: 0 calc((var(--s) - 1) * 18px); }
.dock img { width: 46px; height: 46px; border-radius: 11px; display: block; }
.dock .tip { position: absolute; bottom: calc(100% + 8px); left: 50%; transform: translateX(-50%); background: var(--text); color: var(--bg); font-size: .72rem; padding: .25rem .5rem; border-radius: 6px; white-space: nowrap; opacity: 0; pointer-events: none; transition: opacity .15s; }
.dock li:hover .tip, .dock li:focus-within .tip { opacity: 1; }
.js .dock:not(.in) li { transform: translateY(30px); }
/* placement switcher (clean tabular prices, zero ticket tags, zero badge overlap) */
.gx { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.8rem; margin-top: 1.4rem; align-items: start; }
@media (min-width: 900px) { .gx { grid-template-columns: minmax(0, .82fr) minmax(0, 1.18fr); } }
.gx-tabs { display: grid; gap: .5rem; }
@media (max-width: 899px) { .gx-tabs { grid-template-columns: repeat(2, minmax(0, 1fr)); } .gx-tabs button { flex-direction: column; align-items: flex-start; justify-content: center; gap: .25rem; font-size: .9rem; padding: .7rem .85rem; } }
.gx-tabs button { font: inherit; display: flex; justify-content: space-between; align-items: center; gap: .8rem; text-align: left; border: 0; background: var(--card); color: var(--text); padding: .82rem 1rem; border-radius: 14px; min-height: 52px; cursor: pointer; font-weight: 700; transition: background .2s, transform .15s var(--ease); }
.gx-tabs button:active { transform: scale(.98); }
.gx-tabs button[aria-selected="true"] { background: var(--accent-fill); color: #fff; }
.gx-pr { font-size: .88rem; font-weight: 700; font-variant-numeric: tabular-nums; color: var(--purple-strong); white-space: nowrap; flex: none; padding: .2rem .55rem; border-radius: 8px; background: var(--soft); }
.gx-tabs button[aria-selected="true"] .gx-pr { background: rgb(255 255 255 / .2); color: #fff; }
.gx-v { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.4rem; align-items: center; }
@media (min-width: 640px) { .gx-v { grid-template-columns: minmax(0, 420px) minmax(0, 1fr); } }
.gx-frames { width: 100%; display: flex; justify-content: center; }
.gx-ph { width: min(280px, 100%); }
.gx-ph[hidden], .gx-br[hidden] { display: none; }
.gx-br { max-width: 420px; }
.gx-bs { position: relative; overflow: hidden; border-radius: 0 0 16px 16px; }
.gx-bs img { display: block; width: 100%; height: auto; }
.gx-br.swap .gx-bs img, .gx-ph.swap .ph-s img { animation: gsw .45s var(--ease); }
@keyframes gsw { 0% { transform: translateY(0); } 30% { transform: translateY(-10%); filter: blur(2px); } 31% { transform: translateY(10%); } 100% { transform: none; filter: none; } }
.yspot { position: absolute; z-index: 1; top: 9%; left: 3%; right: 3%; height: 38%; border: 3px solid var(--accent-fill); border-radius: 12px; pointer-events: none; transition: top .45s var(--ease), height .45s var(--ease); }
.gx-bs .yspot { top: 1.5%; }
.yspot b { position: absolute; top: 8px; right: 8px; background: var(--accent-fill); color: #fff; font-size: .72rem; padding: .18rem .55rem; border-radius: 7px; box-shadow: 0 2px 6px rgb(0 0 0 / .22); }
.gx-who { font-weight: 700; font-size: 1.18rem; margin: 0 0 .3rem; }
.gx-t p { margin: 0 0 .85rem; }
.gx-t blockquote { margin: 0 0 .95rem; font-weight: 700; font-size: 1.05rem; border-left: 4px solid var(--purple-strong); padding-left: .8rem; }
.gx-acts { display: flex; flex-wrap: wrap; gap: .75rem 1.1rem; align-items: center; margin-top: .4rem; }
/* zero-work 3-step timeline */
.steps { list-style: none; margin: 1.6rem 0 2.4rem; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.2rem; position: relative; }
@media (min-width: 860px) { .steps { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.6rem; } .steps::before { content: ""; position: absolute; left: 22px; right: 22px; top: 21px; height: 2px; background: var(--rule); } } /* slop-ok: chronological 3-day timeline, not equal feature cards */
.steps li { position: relative; display: grid; grid-template-columns: 42px minmax(0, 1fr); gap: .9rem; align-items: start; }
@media (min-width: 860px) { .steps li { grid-template-columns: minmax(0, 1fr); gap: .7rem; } }
.step-n { width: 42px; height: 42px; border-radius: 13px; background: var(--accent-fill); color: #fff; font-weight: 700; font-size: .95rem; display: grid; place-items: center; position: relative; font-variant-numeric: tabular-nums; }
.steps h3 { margin: 0 0 .3rem; font-size: 1.12rem; }
.steps p { margin: 0; color: var(--graphite); font-size: .95rem; }
/* proof flip cards + team share bar */
.pfx { list-style: none; margin: 1.4rem 0 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1rem; }
@media (min-width: 700px) { .pfx { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (min-width: 1100px) { .pfx { grid-template-columns: 1.15fr 1fr 1fr 1.15fr; } }
.pfc { font: inherit; color: var(--text); width: 100%; min-height: 150px; border: 0; background: none; padding: 0; cursor: pointer; display: grid; text-align: left; }
.fl-f, .fl-b { grid-area: 1 / 1; border-radius: 20px; padding: 1.2rem; background: var(--panel); transition: transform .22s ease-in .22s, visibility 0s linear .44s; display: grid; align-content: start; gap: .5rem; min-width: 0; }
.fl-f { transform: scaleX(1); transition: transform .22s ease-out .22s; align-content: space-between; }
.fl-b { transform: scaleX(0); visibility: hidden; align-content: center; transition: transform .22s ease-in, visibility 0s linear .22s; }
.pfc[aria-pressed="true"] .fl-f { transform: scaleX(0); transition: transform .22s ease-in; }
.pfc[aria-pressed="true"] .fl-b { transform: scaleX(1); visibility: visible; transition: transform .22s ease-out .22s, visibility 0s linear .22s; }
@media (hover: hover) { .pfc:hover .fl-f { transform: scaleX(0); transition: transform .22s ease-in; } .pfc:hover .fl-b { transform: scaleX(1); visibility: visible; transition: transform .22s ease-out .22s, visibility 0s linear .22s; } }
.fl-f svg { width: 44px; height: 44px; padding: 10px; border-radius: 13px; background: var(--soft); fill: none; stroke: var(--purple-strong); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.fl-f b { font-size: clamp(1.25rem, 2.2vw, 1.5rem); line-height: 1.15; letter-spacing: -0.015em; }
.fl-f small { color: var(--purple-strong); font-weight: 700; }
.fl-f small::after { content: " \21bb"; }
@media (max-width: 699px) { .fl-f { grid-template-columns: 44px minmax(0, 1fr); align-content: center; column-gap: .9rem; } .fl-f svg { grid-row: span 2; } }
@media (min-width: 700px) { .pfc { min-height: 215px; } }
.pfx.in li:first-child .fl-f { animation: peek 1s var(--ease) .4s; }
@keyframes peek { 30% { transform: scaleX(.84) rotate(-1deg); } 60% { transform: scaleX(1.02); } }
.fl-b img { width: 100%; height: auto; border-radius: 12px; display: block; }
.fl-b a { color: var(--text); font-weight: 700; }
.fl-b p { margin: 0; color: var(--graphite); font-size: .92rem; }
.fl-b .fq { color: var(--text); font-weight: 700; font-size: 1.08rem; }
.cal-p { width: 82px; display: grid; border-radius: 14px; overflow: hidden; text-align: center; box-shadow: 0 2px 8px rgb(0 0 0 / .14); }
.cal-p i { background: #ff3b30; color: #fff; font-style: normal; font-weight: 700; font-size: .78rem; padding: .2rem; }
.cal-p b { font-size: 2.2rem; background: var(--panel); line-height: 1.25; }
.url { display: block; font-family: -apple-system, BlinkMacSystemFont, system-ui, sans-serif; background: var(--card); padding: .6rem .75rem; border-radius: 10px; font-size: .84rem; overflow-wrap: anywhere; word-break: break-word; max-width: 100%; }
.url mark { background: var(--soft); color: var(--purple-strong); font-weight: 700; padding: 0 .2rem; border-radius: 4px; }
.share-bar { margin-top: 1.6rem; background: var(--panel); border-radius: 18px; padding: 1.1rem 1.35rem; display: flex; flex-wrap: wrap; gap: .9rem 1.4rem; align-items: center; justify-content: space-between; }
.share-bar p { margin: 0; color: var(--graphite); font-size: .96rem; }
.share-bar b { color: var(--text); display: block; }
.share-bar .btn { max-width: 100%; white-space: normal; text-align: center; }  /* 10 Dec 2026: the Media Kit button stuck out by 15px at 390px on wider fonts */
/* calc */
.calc { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.8rem; align-items: center; margin-top: 1.4rem; }
@media (min-width: 900px) { .calc { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); } }
.seg { display: flex; gap: .5rem; flex-wrap: wrap; margin: 0 0 1.2rem; }
.seg button { font: inherit; border: 0; border-radius: 12px; padding: .68rem .95rem; min-height: 46px; background: var(--card); color: var(--text); cursor: pointer; transition: transform .15s var(--ease); }
.seg button:active { transform: scale(.96); }
.seg button[aria-pressed="true"] { background: var(--accent-fill); color: #fff; font-weight: 700; }
.calc label { display: block; font-weight: 700; margin-bottom: .45rem; }
.calc input[type=range] { width: 100%; accent-color: var(--accent-fill); height: 32px; }
.price { font-size: 1.45rem; font-weight: 700; font-variant-numeric: tabular-nums; }
.calc .ck { display: flex; gap: .6rem; align-items: center; margin-top: .9rem; font-weight: 400; }
.ck input { width: 22px; height: 22px; accent-color: var(--accent-fill); }
.out { background: var(--card); border-radius: 22px; padding: 1.5rem; }
.out-n { font-size: clamp(3.2rem, 10vw, 5.4rem); font-weight: 700; letter-spacing: -0.045em; line-height: 1; font-variant-numeric: tabular-nums; margin: 0; display: inline-block; }
.out-n.pop { animation: stpop .3s var(--ease); }
@keyframes stpop { 40% { transform: scale(1.1); } }
.out-l { color: var(--graphite); margin: .45rem 0 1rem; }
.rcpt { display: flex; flex-wrap: wrap; gap: 5px; margin: 0 0 .9rem; min-height: 28px; }
.rcpt svg { width: 19px; height: 25px; animation: rin .3s var(--ease) both; }
.rcpt svg path { fill: var(--panel); stroke: var(--purple-strong); stroke-width: 1.6; }
.rcpt svg line { stroke: var(--purple-strong); stroke-width: 1.4; }
.rcpt .more { font-weight: 700; align-self: center; margin-left: .3rem; }
@keyframes rin { from { transform: translateY(-6px) scale(.65); } }
.odds { font-weight: 700; margin: 0 0 1.1rem; }
/* two-tier booking hub */
.mode-bar { display: inline-flex; flex-wrap: wrap; gap: .4rem; padding: .35rem; background: var(--panel); border-radius: 16px; margin: 1.2rem 0 .4rem; outline: 2px solid var(--rule); }
.mode-tab { font: inherit; font-weight: 700; font-size: .95rem; border: 0; background: transparent; color: var(--graphite); padding: .65rem 1.05rem; min-height: 44px; border-radius: 12px; cursor: pointer; transition: background .18s, color .18s, transform .15s var(--ease); }
.mode-tab:active { transform: scale(.97); }
.mode-tab[aria-selected="true"] { background: var(--accent-fill); color: #fff; }
.bk-panel[hidden] { display: none; }
.bk { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.8rem; margin-top: 1.4rem; align-items: start; }
@media (min-width: 960px) { .bk { grid-template-columns: minmax(0, 1.25fr) minmax(0, .75fr); } }
.opts { display: grid; grid-template-columns: minmax(0, 1fr); gap: .8rem; }
@media (min-width: 640px) { .opts { grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr) minmax(0, 1fr); } }
.opt { font: inherit; text-align: left; color: var(--text); background: var(--panel); border: 0; border-radius: 18px; padding: 1rem; cursor: pointer; display: grid; gap: .3rem; align-content: start; outline: 2px solid transparent; transition: outline-color .2s, transform .15s var(--ease); }
.opt:active { transform: scale(.98); }
.opt[aria-pressed="true"] { outline-color: var(--purple-strong); }
.opt .mini { height: 50px; display: grid; gap: 5px; align-content: center; margin-bottom: .25rem; }
.mini i { display: block; height: 10px; border-radius: 4px; background: var(--rule); }
.mini i.y { background: var(--accent-fill); }
.mini i.w { height: 26px; }
.opt b { font-size: 1.55rem; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
.opt .on { font-weight: 700; }
.opt small { color: var(--graphite); font-size: .88rem; line-height: 1.35; }
.addon[hidden] { display: none; }
.addon { display: flex; align-items: center; gap: .65rem; margin-top: .85rem; font-weight: 400; font-size: .95rem; }
.addon input { width: 22px; height: 22px; accent-color: var(--accent-fill); flex: none; }
.fl { display: grid; gap: .85rem; margin-top: 1.25rem; }
@media (min-width: 640px) { .fl-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.fl label { font-weight: 700; display: grid; gap: .35rem; font-size: .94rem; }
.fl input, .fl select, .fl textarea { font: inherit; font-weight: 400; padding: .75rem .9rem; border-radius: 12px; border: 0; background: var(--panel); color: var(--text); min-height: 46px; outline: 2px solid var(--rule); width: 100%; }
.fl input:focus, .fl select:focus, .fl textarea:focus { outline-color: var(--purple-strong); }
.days-h { font-weight: 700; margin: 1.25rem 0 .45rem; font-size: .95rem; }
.days { display: grid; grid-auto-flow: column; grid-auto-columns: 72px; gap: .45rem; overflow-x: auto; padding: .2rem .1rem .55rem; scroll-snap-type: x proximity; }
.days button { font: inherit; scroll-snap-align: start; border: 0; border-radius: 14px; background: var(--panel); color: var(--text); padding: .5rem .2rem; cursor: pointer; display: grid; gap: .08rem; justify-items: center; min-height: 68px; transition: transform .15s var(--ease); }
.days button small { color: var(--graphite); font-size: .76rem; }
.days button b { font-size: 1.3rem; font-variant-numeric: tabular-nums; }
.days button:active { transform: scale(.94); }
.days button[aria-pressed="true"] { background: var(--accent-fill); color: #fff; }
.days button[aria-pressed="true"] small { color: rgb(255 255 255 / .9); }
.days button:disabled { opacity: .38; cursor: not-allowed; text-decoration: line-through; }
.days.nudge { animation: nudge .4s; }
@keyframes nudge { 25% { transform: translateX(-6px); } 75% { transform: translateX(6px); } }
/* sponsor pass summary */
.tkt { position: sticky; top: 86px; display: grid; background: var(--panel); border-radius: 22px; overflow: hidden; box-shadow: 0 2px 6px rgb(0 0 0 / .08), 0 10px 26px rgb(0 0 0 / .1); }
.tkt-m { padding: 1.25rem 1.35rem 1.45rem; position: relative; }
.tkt-s { padding: 1.25rem 1.35rem 1.35rem; border-top: 2px dashed var(--rule); }
.tkt-h { display: flex; align-items: center; gap: .5rem; font-weight: 700; margin: 0 0 .95rem; }
.tkt-h img { width: 22px; height: 22px; border-radius: 6px; }
.tkt-h span { margin-left: auto; color: var(--purple-strong); font-size: .82rem; }
.tkt dl { margin: 0; display: grid; grid-template-columns: auto minmax(0, 1fr); gap: .5rem 1rem; }
.tkt dt { color: var(--graphite); font-size: .86rem; align-self: center; }
.tkt dd { margin: 0; font-weight: 700; text-align: right; font-size: .98rem; overflow-wrap: anywhere; }
.tkt dd.ph { color: var(--graphite); font-weight: 400; }
.stampd { position: absolute; right: 14px; bottom: -14px; z-index: 2; border: 2.5px solid var(--purple-strong); color: var(--purple-strong); font-weight: 700; font-size: .8rem; padding: .22rem .55rem; border-radius: 9px; transform: rotate(-6deg) scale(0); background: var(--panel); }
.stampd.on { animation: tkstamp .4s cubic-bezier(.3,1.6,.5,1) forwards; }
@keyframes tkstamp { from { transform: rotate(-6deg) scale(1.9); opacity: 0; } to { transform: rotate(-6deg) scale(1); opacity: 1; } }
.tkt .tot { font-size: 2.45rem; font-weight: 700; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; margin: 0 0 .15rem; display: inline-block; }
.tkt .tot.pop { animation: stpop .3s var(--ease); }
.tkt .btn { width: 100%; margin-top: .55rem; }
.tkt .note { color: var(--graphite); font-size: .86rem; margin: .65rem 0 0; }
.tkt .status { color: var(--purple-strong); font-weight: 700; min-height: 1.25em; margin: .5rem 0 0; font-size: .92rem; }
.tkt .done-box { margin-top: .75rem; padding: .85rem 1rem; border-radius: 14px; background: var(--soft); font-size: .92rem; }
.tkt .done-box b { display: block; margin-bottom: .2rem; color: var(--text); }
.tkt-links { display: grid; gap: .5rem; margin-top: .75rem; text-align: center; }
.alt-btn { font: inherit; font-weight: 700; font-size: .92rem; color: var(--text); background: transparent; border: 0; cursor: pointer; text-decoration: underline; text-underline-offset: 3px; padding: .35rem; }
.alt-l { display: block; text-align: center; color: var(--graphite); font-size: .88rem; font-weight: 700; text-underline-offset: 3px; }
.ts-slot { margin-top: .6rem; min-height: 0; }
/* brand partner retainer panel */
.ret-grid { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.6rem; margin-top: 1.4rem; align-items: start; }
@media (min-width: 900px) { .ret-grid { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); } }
.ret-card { background: var(--panel); border-radius: 22px; padding: 1.45rem; }
.ret-card h3 { margin: 0 0 .45rem; font-size: 1.35rem; }
.ret-card p { margin: 0 0 1rem; color: var(--graphite); }
.ret-ul { list-style: none; margin: 0 0 1.2rem; padding: 0; display: grid; gap: .6rem; }
.ret-ul li { display: grid; grid-template-columns: 22px minmax(0, 1fr); gap: .55rem; align-items: start; font-size: .95rem; }
.ret-ul svg { width: 20px; height: 20px; stroke: var(--purple-strong); fill: none; stroke-width: 2.4; stroke-linecap: round; stroke-linejoin: round; margin-top: 2px; }
.ret-plans { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem; margin-bottom: 1rem; }
.ret-plan { font: inherit; text-align: left; border: 0; border-radius: 14px; padding: .85rem .95rem; background: var(--card); color: var(--text); cursor: pointer; outline: 2px solid transparent; transition: outline-color .2s; }
.ret-plan[aria-pressed="true"] { outline-color: var(--purple-strong); background: var(--soft); }
.ret-plan b { display: block; font-size: 1.35rem; font-variant-numeric: tabular-nums; }
.ret-plan small { color: var(--graphite); font-size: .84rem; }
.bk-foot { margin-top: 1.4rem; font-size: .92rem; color: var(--graphite); }
.bk-foot a { color: var(--text); font-weight: 700; }
/* who reads it */
.devs { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.8rem 1.2rem; margin-top: 1.6rem; max-width: 980px; align-items: start; }
@media (min-width: 860px) { .devs { grid-template-columns: 1.2fr .8fr 1.2fr; } }
.devs .env { grid-column: 1 / -1; }
@media (min-width: 860px) { .devs .env { grid-column: auto; } }
.dev { margin: 0; display: grid; gap: .8rem; }
.dv-box { height: 145px; display: flex; align-items: flex-end; justify-content: flex-start; }
@media (min-width: 860px) { .dv-box { height: 180px; } }
.lvl { position: absolute; left: 0; right: 0; bottom: 0; height: var(--v); background: var(--accent-fill); transition: height 1s var(--ease) .15s; }
.js .devs:not(.in) .lvl { height: 0; }
.dev .ph-s .lvl { z-index: 1; }
.mbp { width: min(100%, 210px); }
.mbp-lid { position: relative; margin: 0 7%; padding: 2.4% 2.4% 3.2%; background: #1d1d1f; border-radius: 6% 6% 2% 2% / 9% 9% 3% 3%; box-shadow: inset 0 0 0 1.5px #48484a; }
.mbp-scr { position: relative; aspect-ratio: 3024 / 1964; border-radius: 3.5% / 5.4%; overflow: hidden; background: var(--card); }
.mbp-cam { position: absolute; top: 2.4%; left: 50%; width: 11%; height: 6%; transform: translateX(-50%); background: #1d1d1f; border-radius: 0 0 5px 5px; }
.mbp-base { position: relative; height: 9px; background: color-mix(in srgb, var(--text) 22%, var(--bg)); border-radius: 2px 2px 10px 10px / 2px 2px 7px 7px; }
.mbp-base span { position: absolute; top: 0; left: 50%; width: 15%; height: 4px; transform: translateX(-50%); background: color-mix(in srgb, var(--text) 38%, var(--bg)); border-radius: 0 0 5px 5px; }
.envs { gap: 14px; align-items: flex-end; }
.envl { display: grid; gap: .4rem; justify-items: center; width: 46%; max-width: 145px; }
.env-c { position: relative; width: 100%; aspect-ratio: 1.42; border: 2.5px solid var(--text); border-radius: 12px; overflow: hidden; background: var(--card); box-sizing: border-box; }
.env-c svg { position: absolute; inset: 0; width: 100%; height: 100%; z-index: 2; }
.env-c path { fill: none; stroke: var(--text); stroke-width: 2.5; vector-effect: non-scaling-stroke; stroke-linejoin: round; }
.envl.o .lvl { background: color-mix(in srgb, var(--text) 28%, var(--bg)); }
.envl em { font-style: normal; font-weight: 700; font-size: .84rem; }
.dev figcaption { color: var(--graphite); }
.dev figcaption b { display: block; color: var(--text); font-size: clamp(2.1rem, 4.8vw, 2.85rem); letter-spacing: -0.03em; line-height: 1.05; margin-bottom: .2rem; }
/* FAQ thread */
.thread { list-style: none; margin: 1.2rem 0 1.4rem; padding: 0; display: grid; gap: .75rem; max-width: 720px; }
.q-b { font: inherit; text-align: left; border: 0; cursor: pointer; background: color-mix(in srgb, var(--text) 10%, var(--bg)); color: var(--text); padding: .78rem 1.05rem; border-radius: 20px 20px 20px 6px; max-width: 88%; font-weight: 700; transition: transform .15s var(--ease); }
.q-b:active { transform: scale(.97); }
.q-b[aria-expanded="true"] { background: color-mix(in srgb, var(--text) 16%, var(--bg)); }
.thread li { display: grid; }
.a-b { justify-self: end; margin: .45rem 0 0; background: var(--accent-fill); color: #fff; padding: .8rem 1.05rem; border-radius: 20px 20px 6px 20px; max-width: 88%; width: fit-content; }
.a-b.typing { width: 64px; height: 38px; position: relative; }
.a-b.typing::after { content: ""; position: absolute; left: 16px; top: 15px; width: 8px; height: 8px; border-radius: 50%; background: #fff; box-shadow: 13px 0 #fff, 26px 0 #fff; animation: dots 1s infinite; } /* slop-ok: iMessage typing indicator shown briefly */
@keyframes dots { 50% { opacity: .35; } }
.st ~ .site-footer, main + .sticky + script + script + .site-footer { margin-top: 0; }
.livestrip { background: var(--accent-fill); color: #fff; padding: .9rem 0; font-size: .92rem; }
.livestrip .wrap { display: flex; flex-wrap: wrap; gap: .4rem 1.5rem; }
.livestrip span:first-child { font-weight: 700; }
.src { color: var(--graphite); font-size: .9rem; }
.sticky { position: fixed; left: 12px; right: 12px; bottom: 12px; z-index: 30; display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: .55rem .55rem .55rem 1.05rem; border-radius: 18px; background: var(--text); color: var(--bg); box-shadow: 0 2px 8px rgb(0 0 0 / .24); transform: translateY(140%); transition: transform .25s; }
.sticky.on { transform: none; }
.sticky span { font-weight: 700; font-size: .95rem; }
.sticky a { min-height: 44px; padding: .55rem 1rem; border-radius: 12px; background: var(--accent-fill); color: #fff; font-weight: 700; text-decoration: none; display: inline-flex; align-items: center; }
@media (min-width: 900px) { .sticky { display: none; } }
@media (max-width: 899px) { body { padding-bottom: 76px; } }
@media (prefers-reduced-motion: reduce) { .st *, .sticky { transition: none !important; animation: none !important; } .js .disc:not(.in) .ds-bar i { width: var(--w); } }
"""

JS = r"""
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var io = 'IntersectionObserver' in window; // slop-ok: triggers ink/chart animations once, no section fade-ins
  var once = function (sel, fn) {
    var els = document.querySelectorAll(sel);
    if (!io || reduce) { els.forEach(function (e) { e.classList.add('in'); }); return; }
    var ob = new IntersectionObserver(function (es) { // slop-ok: draws charts and ink numbers once, no section fade-in
      es.forEach(function (e) {
        if (e.isIntersecting) { ob.unobserve(e.target); e.target.classList.add('in'); if (fn) fn(e.target); }
      });
    }, { threshold: .12 });
    els.forEach(function (e) { ob.observe(e); });
  };
  /* Ink numbers: outline draws, fills, and underlines crisply */
  var NS = 'http://www.w3.org/2000/svg';
  function inkify(el) {
    var t = el.textContent.trim(), svg = document.createElementNS(NS, 'svg'), tx = document.createElementNS(NS, 'text');
    svg.setAttribute('class', 'ink-s'); svg.setAttribute('aria-hidden', 'true'); tx.textContent = t; svg.appendChild(tx);
    el.setAttribute('aria-label', t); el.textContent = ''; el.appendChild(svg);
    var bb = tx.getBBox(); if (!bb.width) { el.textContent = t; return; }
    svg.setAttribute('viewBox', (bb.x - 3) + ' ' + (bb.y - 3) + ' ' + (bb.width + 6) + ' ' + (bb.height + 6));
    svg.style.width = ((bb.width + 6) / 100) + 'em'; svg.style.height = ((bb.height + 6) / 100) + 'em';
    var sw = document.createElementNS(NS, 'path'); sw.setAttribute('class', 'swipe'); sw.setAttribute('pathLength', '1');
    var y = bb.y + bb.height * .9;
    sw.setAttribute('d', 'M' + (bb.x + 2) + ' ' + y + ' C' + (bb.x + bb.width * .3) + ' ' + (y - 6) + ' ' + (bb.x + bb.width * .7) + ' ' + (y + 5) + ' ' + (bb.x + bb.width - 2) + ' ' + (y - 3));
    svg.insertBefore(sw, tx);
  }
  if (!reduce) document.querySelectorAll('.ink').forEach(inkify);
  once('.ink'); once('.pfx'); once('.map'); once('.stn'); once('.mp'); once('.devs'); once('.dock'); once('.disc');

  /* Scroll-follow track token */
  var trk = document.querySelector('.trk'), ticking = false;
  function prog() {
    ticking = false; if (!trk) return;
    var r = trk.getBoundingClientRect(), vh = window.innerHeight;
    var p = Math.max(0, Math.min(1, (vh * 0.55 - r.top) / r.height));
    trk.style.setProperty('--p', p.toFixed(4));
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(prog); } }, { passive: true });
  prog();

  /* Mail thread of sponsor quotes */
  var mtl = document.querySelectorAll('.mt-list button'), mFrom = document.querySelector('.mt-from'), mQ = document.querySelector('.mt-q');
  function showMail(i) {
    mtl.forEach(function (b) { b.setAttribute('aria-selected', b.dataset.i == i ? 'true' : 'false'); });
    mFrom.textContent = MAIL[i].who + ', ' + MAIL[i].app;
    mQ.textContent = '\u201c' + MAIL[i].q + '\u201d';
    mQ.classList.remove('swap'); void mQ.offsetWidth; mQ.classList.add('swap');
  }
  mtl.forEach(function (b) { b.addEventListener('click', function () { showMail(+b.dataset.i); }); });
  if (mtl.length) showMail(0);

  /* macOS Dock magnification */
  var dk = document.querySelector('.dock');
  if (dk && window.matchMedia('(hover: hover)').matches && !reduce) {
    var items = dk.querySelectorAll('li');
    dk.addEventListener('mousemove', function (e) {
      items.forEach(function (li) {
        var r = li.getBoundingClientRect(), d = Math.abs(e.clientX - (r.left + r.width / 2));
        li.style.setProperty('--s', Math.max(1, 1.65 - d / 130).toFixed(3));
      });
    });
    dk.addEventListener('mouseleave', function () { items.forEach(function (li) { li.style.setProperty('--s', 1); }); });
  }

  /* Placement preview switcher */
  var gtb = document.querySelectorAll('.gx-tabs button'), gImg = document.getElementById('gx-img'),
      gPImg = document.getElementById('gx-pimg'), gPh = document.querySelector('.gx-ph'),
      gBr = document.querySelector('.gx-br'), gHost = document.getElementById('gx-host'),
      gBook = document.getElementById('gx-book');
  function showGal(i) {
    var g = GAL[i];
    gtb.forEach(function (b) { b.setAttribute('aria-selected', b.dataset.i == i ? 'true' : 'false'); });
    var fr = g.ph ? gPh : gBr, im = g.ph ? gPImg : gImg;
    gPh.hidden = !g.ph; gBr.hidden = g.ph; gHost.textContent = g.host;
    fr.classList.remove('swap'); void fr.offsetWidth; fr.classList.add('swap');
    setTimeout(function () { im.src = g.img; im.alt = g.t + ': ' + g.who; }, reduce ? 0 : 140);
    var ys = fr.querySelector('.yspot');
    if (ys && g.sp) { ys.style.top = g.sp[0] + '%'; ys.style.height = g.sp[1] + '%'; }
    document.getElementById('gx-who').textContent = g.who;
    document.getElementById('gx-what').textContent = g.what;
    var q = document.getElementById('gx-q');
    q.hidden = !g.q; q.textContent = g.q ? '\u201c' + g.q + '\u201d The developer, after the post ran.' : '';
    document.getElementById('gx-url').href = g.url;
    if (gBook) gBook.dataset.pick = g.bk || 'top';
  }
  gtb.forEach(function (b) { b.addEventListener('click', function () { showGal(+b.dataset.i); }); });
  if (gPh) gPh.hidden = true;

  /* Proof flip cards */
  document.querySelectorAll('.pfc').forEach(function (f) {
    f.addEventListener('click', function (e) {
      if (e.target.closest('a')) return;
      f.setAttribute('aria-pressed', f.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
    });
  });

  /* FAQ iMessage thread */
  document.querySelectorAll('.q-b').forEach(function (q) {
    q.addEventListener('click', function () {
      var a = q.nextElementSibling, open = q.getAttribute('aria-expanded') === 'true';
      q.setAttribute('aria-expanded', open ? 'false' : 'true');
      if (open) { a.hidden = true; return; }
      a.hidden = false; var txt = a.dataset.a;
      if (reduce) { a.textContent = txt; return; }
      a.classList.add('typing'); a.textContent = '';
      setTimeout(function () {
        a.classList.remove('typing'); var i = 0;
        (function tick() { i = Math.min(txt.length, i + 4); a.textContent = txt.slice(0, i); if (i < txt.length) setTimeout(tick, 10); })();
      }, 420);
    });
  });

  /* Payback calculator */
  var place = 400, price = 29.99, cut = 0.85;
  var segs = document.querySelectorAll('.seg button'), r = document.getElementById('c-price'), pv = document.getElementById('c-pv'),
      web = document.getElementById('c-web'), out = document.getElementById('c-n'), line = document.getElementById('c-line');
  function money(x) { return '$' + (Math.round(x * 100) / 100).toFixed(2).replace(/\.00$/, ''); }
  function pop(el) { el.classList.remove('pop'); void el.offsetWidth; el.classList.add('pop'); }
  function draw(p) {
    var k = Math.ceil(place / (price * cut));
    pv.textContent = money(price);
    if (out.textContent !== String(k)) { out.textContent = k.toLocaleString('en-US'); if (p) pop(out); }
    var rc = document.getElementById('c-rc'), odds = document.getElementById('c-odds'), per = +out.dataset.per, show = Math.min(k, 48), h = '';
    var R = '<svg viewBox="0 0 20 26"><path d="M2 1h16v24l-2.7-2-2.6 2-2.7-2-2.7 2-2.6-2L2 25z"/><line x1="6" y1="8" x2="14" y2="8"/><line x1="6" y1="12" x2="14" y2="12"/><line x1="6" y1="16" x2="11" y2="16"/></svg>';
    for (var q = 0; q < show; q++) h += R;
    if (k > show) h += '<span class="more">+' + (k - show).toLocaleString('en-US') + '</span>';
    rc.innerHTML = h;
    odds.textContent = 'That\u2019s 1 buyer for every ' + Math.round(per / k).toLocaleString('en-US') + ' people Medium shows the post to.';
    line.textContent = (k === 1 ? 'sale' : 'sales') + ' at ' + money(price) + ' pays for a ' + money(place) + ' spot, after ' + (cut === 0.85 ? "Apple's 15% Small Business Program cut." : 'about 5% in payment fees.');
  }
  segs.forEach(function (b) {
    b.addEventListener('click', function () {
      segs.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      place = +b.dataset.p; draw(true); setMode('indie'); pick(b.dataset.k);
    });
  });
  r.addEventListener('input', function () { price = +r.value - 0.01; draw(true); });
  web.addEventListener('change', function () { cut = web.checked ? 0.95 : 0.85; draw(true); });
  draw(false);

  /* Shared Turnstile loader for silent checkout logging, inline invoice requests, and inline retainer inquiries */
  var tsEl = document.getElementById('stTs'), tsId = null, tsToken = '', tsLook = 'interaction-only';
  function tsLoad() {
    if (!tsEl || tsId !== null) return;
    if (window.turnstile && turnstile.render) {
      try {
        tsId = turnstile.render(tsEl, {
          sitekey: tsEl.dataset.sitekey,
          appearance: tsLook,
          callback: function (tok) { tsToken = tok || ''; },
          'expired-callback': function () { tsToken = ''; }
        });
      } catch (e) {}
      return;
    }
    if (!document.querySelector('script[src*="challenges.cloudflare.com/turnstile"]')) {
      var s = document.createElement('script');
      s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
      s.async = true; document.head.appendChild(s);
    }
    setTimeout(tsLoad, 250);
  }
  var bookSec = document.getElementById('book');
  if (bookSec) bookSec.addEventListener('focusin', tsLoad, { once: true });
  async function waitTs() {
    tsLoad();
    for (var i = 0; i < 30 && !tsToken; i++) await new Promise(function (res) { setTimeout(res, 200); });
    return tsToken;
  }
  function normUrl(u) { u = (u || '').trim(); return !u ? '' : (/^https?:\/\//i.test(u) ? u : 'https://' + u); }
  function validMail(s) { return /^[^\s@]{1,64}@[^\s@]{1,190}\.[a-z]{2,}$/i.test((s || '').trim()); }
  function esc(s) { var d = document.createElement('div'); d.textContent = s || ''; return d.innerHTML; }

  /* Two-Tier mode switcher inside #book (Indie vs Funded Brand Partner) */
  var modeTabs = document.querySelectorAll('.mode-tab');
  var pIndie = document.getElementById('panel-indie'), pRet = document.getElementById('panel-retainer');
  function setMode(m) {
    modeTabs.forEach(function (t) { t.setAttribute('aria-selected', t.dataset.mode === m ? 'true' : 'false'); });
    if (pIndie) pIndie.hidden = m !== 'indie';
    if (pRet) pRet.hidden = m !== 'retainer';
  }
  modeTabs.forEach(function (t) { t.addEventListener('click', function () { setMode(t.dataset.mode); tsLoad(); }); });

  /* Indie self-serve booking + silent checkout logger + inline invoice request */
  var PRICE = { top: 400, spot: 200, review: 500 };
  var NICE = { top: '#1 spot in a roundup', spot: 'Featured spot in a roundup', review: 'Dedicated review' };
  var PAY = {
    top: 'https://www.paypal.com/ncp/payment/PLB-9VYCYVT3YHVS',
    spot: 'https://www.paypal.com/ncp/payment/PLB-N66ZPEUYJJH7',
    review: 'https://www.paypal.com/ncp/payment/PLB-Q72ESGPN5WMV'
  };
  var PAY_NL = 'https://www.paypal.com/ncp/payment/PLB-PLYHJBWS3F3D';
  var BUY = { top: 'med-top', spot: 'med-spot', review: 'med-review' };
  var chosen = 'top', nl = false, day = '', dayIso = '';
  var opts = document.querySelectorAll('.opt'), add = document.getElementById('b-nl'), addRow = document.getElementById('b-nlrow'),
      freeLink = document.getElementById('b-free'),
      app = document.getElementById('b-app'), site = document.getElementById('b-site'), emailIn = document.getElementById('b-email'),
      days = document.getElementById('b-days'),
      sPlace = document.getElementById('s-place'), sApp = document.getElementById('s-app'), sDay = document.getElementById('s-day'),
      tot = document.getElementById('s-tot'), pay = document.getElementById('b-pay'), payT = document.getElementById('b-payt'),
      invBtn = document.getElementById('b-inv'), status = document.getElementById('b-status'), doneBox = document.getElementById('b-done');

  /* Hero live app-name preview + ?app= URL prefill */
  var tryIn = document.getElementById('try-app-in'), heroApp = document.getElementById('hero-app-name'), tokEl = document.getElementById('trk-tok');
  function mirrorApp(val, fromHero) {
    var clean = (val || '').trim();
    if (heroApp) heroApp.textContent = clean || 'Your app goes here';
    if (tokEl) tokEl.innerHTML = clean ? esc(clean.length > 7 ? clean.slice(0, 6) + '\u2026' : clean) : 'Your<br>app';
    if (fromHero && app && app.value !== val) app.value = val;
    if (!fromHero && tryIn && tryIn.value !== val) tryIn.value = val;
    var rApp = document.getElementById('r-app');
    if (rApp && !rApp.value && clean) rApp.value = clean;
    sync();
  }
  if (tryIn) tryIn.addEventListener('input', function () { mirrorApp(tryIn.value, true); });

  function priceOf() { return PRICE[chosen] + (chosen === 'spot' && nl ? 50 : 0); }
  function link() { return chosen === 'spot' && nl ? PAY_NL : PAY[chosen]; }
  function dd(el, v, ph) { el.textContent = v || ph; el.classList.toggle('ph', !v); }
  var last = '';
  function sync() {
    dd(sPlace, NICE[chosen] + (chosen === 'spot' && nl ? ' + newsletter' : ''), '');
    document.getElementById('s-inc').textContent = chosen === 'spot' ? 'Your own section and link' : 'Featured launch on The Useful Apps';
    dd(sApp, app.value.trim(), 'Add your app');
    dd(sDay, day, 'Pick a day');
    var stp = document.getElementById('s-stamp');
    if (stp && stp.textContent !== day) {
      stp.textContent = day; stp.classList.remove('on');
      if (day) { void stp.offsetWidth; stp.classList.add('on'); }
    }
    var t = '$' + priceOf();
    if (t !== last) { tot.textContent = t; if (last) pop(tot); last = t; }
    addRow.hidden = chosen !== 'spot';
    payT.textContent = 'Pay ' + t + ' and book';
    pay.href = link(); pay.setAttribute('data-buy', BUY[chosen]);
  }
  function pick(k) {
    if (!PRICE[k]) k = 'top';
    chosen = k;
    opts.forEach(function (o) { o.setAttribute('aria-pressed', o.dataset.k === k ? 'true' : 'false'); });
    segs.forEach(function (x) { x.setAttribute('aria-pressed', x.dataset.k === k ? 'true' : 'false'); });
    place = PRICE[k]; draw(false); sync();
  }
  opts.forEach(function (o) { o.addEventListener('click', function () { pick(o.dataset.k); status.textContent = ''; }); });
  add.addEventListener('change', function () { nl = add.checked; sync(); });
  app.addEventListener('input', function () { mirrorApp(app.value, false); });
  site.addEventListener('input', sync);

  /* Go-live calendar: next 28 days starting 6 days out, real booked dates crossed out */
  var D = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'], M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function iso(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function paint(booked) {
    var h = '', d = new Date(); d.setHours(12); d.setDate(d.getDate() + 6);
    for (var i = 0; i < 28; i++) {
      var k = iso(d), taken = booked.indexOf(k) > -1;
      h += '<button type="button" aria-pressed="false" data-iso="' + k + '" data-txt="' + D[d.getDay()] + ' ' + d.getDate() + ' ' + M[d.getMonth()] + '"' + (taken ? ' disabled aria-label="' + k + ' booked"' : '') + '><small>' + D[d.getDay()] + '</small><b>' + d.getDate() + '</b><small>' + M[d.getMonth()] + '</small></button>';
      d.setDate(d.getDate() + 1);
    }
    days.innerHTML = h;
  }
  paint(BOOKED_INIT);
  fetch('/work-with-me/slots.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (j) {
    var b = (j.booked || []).map(function (x) { return typeof x === 'string' ? x : x.day || x.date; });
    if (b.length) {
      paint(b);
      if (dayIso) {
        var s = days.querySelector('[data-iso="' + dayIso + '"]');
        if (s && !s.disabled) s.setAttribute('aria-pressed', 'true'); else { day = dayIso = ''; sync(); }
      }
    }
  }).catch(function () {});
  days.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b || b.disabled) return;
    days.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    day = b.dataset.txt; dayIso = b.dataset.iso; status.textContent = ''; sync();
  });

  /* Silent checkout logger on PayPal click */
  pay.addEventListener('click', function (e) {
    var need = !app.value.trim() ? app : !day ? days : null;
    if (need) {
      e.preventDefault();
      status.textContent = need === app ? 'Add your app name first.' : 'Pick a go-live day first.';
      need.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
      if (need === app) app.focus(); else { days.classList.remove('nudge'); void days.offsetWidth; days.classList.add('nudge'); }
      return;
    }
    var emNow = emailIn ? emailIn.value.trim() : '';
    var freeTxt = freeLink && freeLink.checked ? ' | Free Friend Link requested' : '';
    try {
      localStorage.setItem('tut-booking', JSON.stringify({
        what: NICE[chosen] + (chosen === 'spot' && nl ? ' with a newsletter feature' : ''),
        app: app.value.trim(), link: site.value.trim(), email: emNow, day: day, price: priceOf(), ref: 'stats', at: Date.now()
      }));
    } catch (er) {}
    if (validMail(emNow) && tsToken) {
      try {
        fetch('/apps/api/submit', {
          method: 'POST', keepalive: true, headers: { 'content-type': 'application/json' },
          body: JSON.stringify({
            kind: 'advertise', src: 'stats-checkout', name: app.value.trim(), url: normUrl(site.value),
            email: emNow, budget: '$' + priceOf(),
            why: 'Clicked PayPal checkout on /stats/: ' + NICE[chosen] + ' ($' + priceOf() + ') | Go-live: ' + day + (chosen === 'spot' && nl ? ' | +$50 newsletter' : '') + freeTxt,
            token: tsToken
          })
        }).catch(function () {});
      } catch (er) {}
    }
  });

  /* Inline PayPal invoice request (replaces desktop mailto dead-end) */
  if (invBtn) {
    invBtn.addEventListener('click', function () {
      var an = app.value.trim(), em = emailIn ? emailIn.value.trim() : '';
      if (doneBox) doneBox.hidden = true;
      if (an.length < 2) { status.textContent = 'Add your app name first.'; app.focus(); return; }
      if (!validMail(em)) { status.textContent = 'Add your work email so I can send the invoice.'; emailIn.focus(); return; }
      invBtn.disabled = true; status.textContent = 'Sending invoice request\u2026';
      waitTs().then(function (tok) {
        if (!tok) {
          if (window.turnstile && turnstile.render && tsLook !== 'always') {
            try { if (tsId !== null) turnstile.remove(tsId); } catch (er) {}
            tsId = null; tsLook = 'always'; tsEl.innerHTML = ''; tsLoad();
            throw new Error('Tick the quick security box below, then press Request PayPal invoice again.');
          }
          throw new Error('Your privacy blocker paused this form. Copy raja@theusefultech.com in the footer to request an invoice.');
        }
        var freeTxt = freeLink && freeLink.checked ? ' | Free Friend Link requested' : '';
        return fetch('/apps/api/submit', {
          method: 'POST', headers: { 'content-type': 'application/json' },
          body: JSON.stringify({
            kind: 'advertise', src: 'stats-invoice', name: an, url: normUrl(site.value), email: em,
            budget: '$' + priceOf(),
            why: 'PayPal invoice request from /stats/: ' + NICE[chosen] + ' ($' + priceOf() + ')' + (day ? ' | Target day: ' + day : '') + (chosen === 'spot' && nl ? ' | +$50 newsletter' : '') + freeTxt,
            token: tok
          })
        }).then(function (r) { return r.json(); }).then(function (j) {
          if (!j || !j.ok) throw new Error((j && j.error) || 'Could not send right now. Email raja@theusefultech.com directly.');
          status.textContent = '';
          if (doneBox) {
            doneBox.innerHTML = '<b>Invoice request sent.</b>I will email your $' + priceOf() + ' PayPal invoice to <b>' + esc(em) + '</b> within 1 working day.';
            doneBox.hidden = false;
          }
          if (window.turnstile && tsId !== null) try { turnstile.reset(tsId); tsToken = ''; } catch (er) {}
        });
      }).catch(function (err) {
        status.textContent = (err && err.message) || 'Could not send right now. Email raja@theusefultech.com directly.';
      }).finally(function () { invBtn.disabled = false; });
    });
  }

  /* Inline Brand Partner Retainer inquiry ($1,500/mo or $3,600/quarter) */
  var retPlanBtns = document.querySelectorAll('.ret-plan'), retPlanVal = 'retainer-quarterly-3600';
  retPlanBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      retPlanBtns.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      retPlanVal = b.dataset.plan;
    });
  });
  var retForm = document.getElementById('ret-form'), retStatus = document.getElementById('r-status'),
      retDone = document.getElementById('r-done'), retBtn = document.getElementById('r-btn');
  if (retForm) {
    retForm.addEventListener('submit', function (e) {
      e.preventDefault();
      var an = document.getElementById('r-app').value.trim(),
          su = document.getElementById('r-site').value.trim(),
          em = document.getElementById('r-email').value.trim(),
          nt = document.getElementById('r-goal').value.trim();
      if (retDone) retDone.hidden = true;
      if (an.length < 2) { retStatus.textContent = 'Add your brand or app name first.'; document.getElementById('r-app').focus(); return; }
      if (!validMail(em)) { retStatus.textContent = 'Add your work email so I can reply with open dates.'; document.getElementById('r-email').focus(); return; }
      retBtn.disabled = true; retStatus.textContent = 'Sending request\u2026';
      waitTs().then(function (tok) {
        if (!tok) {
          if (window.turnstile && turnstile.render && tsLook !== 'always') {
            try { if (tsId !== null) turnstile.remove(tsId); } catch (er) {}
            tsId = null; tsLook = 'always'; tsEl.innerHTML = ''; tsLoad();
            throw new Error('Tick the quick security box below, then press Request open dates again.');
          }
          throw new Error('Your privacy blocker paused this form. Copy raja@theusefultech.com in the footer.');
        }
        return fetch('/apps/api/submit', {
          method: 'POST', headers: { 'content-type': 'application/json' },
          body: JSON.stringify({
            kind: 'advertise', src: 'stats-retainer', name: an, url: normUrl(su), email: em,
            budget: retPlanVal, goal: nt,
            why: 'Brand Partner Retainer inquiry from /stats/: ' + retPlanVal + (nt ? ' | Notes: ' + nt : ''),
            token: tok
          })
        }).then(function (r) { return r.json(); }).then(function (j) {
          if (!j || !j.ok) throw new Error((j && j.error) || 'Could not send right now. Email raja@theusefultech.com directly.');
          retStatus.textContent = '';
          if (retDone) {
            retDone.innerHTML = '<b>Retainer request received.</b>I will email <b>' + esc(em) + '</b> within 1 working day with open dates and category availability.';
            retDone.hidden = false;
          }
          if (window.turnstile && tsId !== null) try { turnstile.reset(tsId); tsToken = ''; } catch (er) {}
        });
      }).catch(function (err) {
        retStatus.textContent = (err && err.message) || 'Could not send right now. Email raja@theusefultech.com directly.';
      }).finally(function () { retBtn.disabled = false; });
    });
  }

  document.querySelectorAll('[data-pick]').forEach(function (a) {
    a.addEventListener('click', function () { setMode('indie'); pick(a.dataset.pick); });
  });

  /* Read ?app= and ?spot= query params for personalized cold-email links */
  try {
    var qp = new URLSearchParams(location.search);
    var qApp = qp.get('app');
    if (qApp) mirrorApp(qApp.slice(0, 48), true);
    var qSpot = (qp.get('spot') || '').toLowerCase();
    if (qSpot === 'retainer' || qSpot === 'brand') setMode('retainer');
    else if (PRICE[qSpot]) pick(qSpot);
  } catch (e) {}
  sync();

  /* Sticky booking bar on phones */
  var st = document.querySelector('.sticky'), hero = document.querySelector('.hero'), end = document.getElementById('book');
  if (st && hero && end && io) {
    var seen = { h: true, e: false }, lastY = window.scrollY, up = true;
    function sticky() { st.classList.toggle('on', !seen.h && !seen.e && up); }
    window.addEventListener('scroll', function () {
      var y = window.scrollY;
      if (Math.abs(y - lastY) > 8) { up = y < lastY; lastY = y; sticky(); }
    }, { passive: true });
    var ob2 = new IntersectionObserver(function (es) { es.forEach(function (e) { seen[e.target === hero ? 'h' : 'e'] = e.isIntersecting; }); sticky(); }); // slop-ok: shows mobile booking bar
    ob2.observe(hero); ob2.observe(end);
  }
})();
"""

STICKER = (
    '<svg class="sticker" viewBox="0 0 100 100" aria-hidden="true">'
    '<path d="M50 4 58 14 71 9 74 22 88 24 84 37 95 46 85 55 90 68 77 71 75 85 62 82 53 94 45 84 32 90 28 77 14 75 17 62 6 53 16 44 11 31 24 28 27 15 40 18z" fill="var(--accent-fill)"/>'
    '<text x="50" y="50" text-anchor="middle" font-size="25" font-weight="700" fill="#fff" font-family="-apple-system, BlinkMacSystemFont, system-ui, sans-serif">#1</text>'
    '<text x="50" y="68" text-anchor="middle" font-size="11" font-weight="700" fill="#fff" font-family="-apple-system, BlinkMacSystemFont, system-ui, sans-serif">spot</text></svg>'
)
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
EX = P['gallery'][1]

slots_data = J('work-with-me', 'slots.json')
booked_init = json.dumps(
    [x if isinstance(x, str) else (x.get('day') or x.get('date') or '') for x in slots_data.get('booked', [])]
)

head_extra = '<meta name="robots" content="noindex">' if PREVIEW else ''
k0 = int(-(-400 // (29.99 * 0.85)))

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>document.documentElement.classList.add("js");try{{var t=localStorage.getItem("tumc-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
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
      <nav class="nav" aria-label="Main"><a href="/tech/">Newsletter</a><a href="/library/">Library</a><a href="/free/">Free</a><a href="/products/">Shop</a><a href="/our-apps/">My apps</a><a href="/apps/">The Useful Apps</a><a href="/work-with-me/">Sponsor a post</a><a href="/about/">About</a><script src="/assets/menu.js?v=11"></script></nav>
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
      <h1 id="h1">Put your app in front of <span class="hl">{n(A['followers'])}</span> Apple fans.</h1>
      <p class="lead">Every post on The Useful Tech is shown about {n(per_r)} times on Medium, lands in {n(subs)} inboxes and goes out in my newsletters. {E(sponsors_total)} apps have booked a spot. Pick yours below and pay in 1 step.</p>
      <div class="hero-cta">
        <a class="btn" href="{BOOK}">Book a spot, from $200 {ARROW}</a>
        <a class="tlink" href="#gallery">See real sponsored posts</a>
      </div>
      <div class="trust-strip">
        <div class="trust-icons" aria-label="Featured Apple sponsors">{trust_icons}</div>
        <p><b>{E(sponsors_total)} Apple apps featured</b> including MacPaw, Craft, CleanShot X, Bartender and SaneBox. You approve every line before publishing.</p>
      </div>
    </div>
    <div class="hero-col-r">
      <div class="stage" data-visual>
        {STICKER}
        <a class="post" href="{E(EX['url'])}" target="_blank" rel="noopener">
          <img class="post-cv" src="{E(cover(EX['img'], 860, 484))}" alt="Cover of a sponsored roundup on The Useful Tech" width="860" height="484">
          <span class="post-by"><img src="/logo.svg" alt="" width="28" height="28">The Useful Tech</span>
          <span class="post-t">{E(EX['title'])}</span>
          <span class="post-you"><span class="ph">#1</span><span><b id="hero-app-name">Your app goes here</b><span>Your own section, real screenshots and your tracked link</span></span></span>
        </a>
        <span class="float f1">{ic('feed')}<span><b>{n(per_r)}</b>impressions a post</span></span>
        <span class="float f3">{ic('mail')}<span><b>{n(subs)}</b>inboxes</span></span>
        <span class="float f2">{ic('news')}<span><b>{E(F['openRate'])}</b>newsletter opens</span></span>
      </div>
      <form class="try-app" onsubmit="return false" aria-label="Preview your app in the #1 spot">
        <label class="visually-hidden" for="try-app-in">Type your app name to preview it at #1</label>
        <input id="try-app-in" type="text" autocomplete="off" maxlength="48" placeholder="Type your app name to preview it at #1...">
        <span class="try-note" aria-hidden="true">Live preview</span>
      </form>
    </div>
  </div>
</section>

<section class="sec alt numsec" aria-labelledby="n-h">
  <div class="wrap">
    <h2 id="n-h">{n(len(HITS_ALL))} posts past 10,000 views.</h2>
  </div>
  <div class="wall" data-visual>{wall}</div>
  <div class="wrap">
    <div class="duo" data-proof="measured">
      <div class="duo-c">
        <p class="duo-big">{odo}</p>
        <p class="duo-l">times Medium has shown my posts to readers. Each post gets about <b>{n(per_r)}</b>, the average over every post from the last 12 months.</p>
        <p class="src">Read from Medium on {upd_txt}.</p>
      </div>
      <div class="duo-c map">
        {world}
        <p class="duo-big sm">{cu(A['followers'], n(A['followers']))}</p>
        <p class="duo-l">Medium followers. {E(F['usShare'])} of my readers are in the US, then the UK, Australia, Germany and India.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec wrap trk-s" aria-labelledby="fl-h">
  <h2 id="fl-h">1 booking, 5 places your app shows up</h2>
  <p>Scroll down and follow your app.</p>
  <div class="trk">
    <span class="trk-line" aria-hidden="true"><i></i></span>
    <span class="token" id="trk-tok" aria-hidden="true">Your<br>app</span>
    <ol class="stns">{track}</ol>
  </div>
  <div class="disc" data-visual>
    <div>
      <h3>Where buyers keep finding your app months later</h3>
      <p>Your listing on <a class="tlink" href="/apps/">The Useful Apps</a> stays live for Google and AI search answers. Daily traffic grew from {disc_start} to {disc_peak} visitors a day over the last 28 days ({n(disc_pv)} page views).</p>
      <a class="tlink" href="/apps/">Browse The Useful Apps ({E(apps_listed)} Apple apps)</a>
    </div>
    <ul class="disc-list" aria-label="28-day search and AI referral visitors">{disc_rows}</ul>
  </div>
</section>

<section class="sec alt" id="results" aria-labelledby="r-h">
  <div class="wrap">
    <h2 id="r-h">Sponsors come back, and they write to say why</h2>
    <div class="mp">
      <div class="mp-head"><img src="{E(best_icon(ST['icon']))}" alt="MacPaw" width="56" height="56"><p><b class="ink x3">3\u00d7</b> MacPaw, the makers of CleanMyMac and Setapp, booked 3 times in 4 weeks.</p></div>
      <ol class="mp-tl">{mp_cards}</ol>
    </div>
    <div class="mt" data-visual>
      <div class="mt-bar" aria-hidden="true"><i></i><i></i><i></i><span>Inbox · from sponsors</span></div>
      <div class="mt-g">
        <div class="mt-list" role="tablist" aria-label="Messages from sponsors">{mail_list}</div>
        <div class="mt-read" role="tabpanel" aria-live="polite"><p class="mt-from"></p><blockquote class="mt-q"></blockquote><p class="mt-note">Copied word for word from sponsor emails.</p></div>
      </div>
    </div>
    <h3 class="also">Apps that booked a spot</h3>
    <ul class="dock" aria-label="Sponsors">{dock}</ul>
  </div>
</section>

<section class="sec wrap" id="gallery" aria-labelledby="g-h">
  <h2 id="g-h">Pick a placement and see how it ran</h2>
  <div class="gx" data-visual>
    <div class="gx-tabs" role="tablist" aria-label="Placements">{gtabs}</div>
    <div class="gx-v" role="tabpanel" aria-live="polite">
      <div class="gx-frames">
        <div class="br-f gx-br"><div class="br-b" aria-hidden="true"><i></i><i></i><i></i><span id="gx-host">medium.com/the-useful-tech</span></div><div class="br-s gx-bs"><img id="gx-img" src="{GT[0][3]}" alt="MacPaw Eney sponsored review on The Useful Tech" width="606" height="785"><span class="yspot" aria-hidden="true"><b>Your spot</b></span></div></div>
        {phone(f'<img id="gx-pimg" src="{GT[4][3]}" alt="Sponsored newsletter feature on The Useful Tech" loading="lazy" width="600" height="1191"><span class="yspot" aria-hidden="true"><b>Your spot</b></span>', 'gx-ph')}
      </div>
      <div class="gx-t">
        <p class="gx-who" id="gx-who">{E(GT[0][4])}</p>
        <p id="gx-what">{E(GT[0][5])}</p>
        <blockquote id="gx-q" hidden></blockquote>
        <div class="gx-acts">
          <a class="tlink" id="gx-url" href="{GT[0][6]}" target="_blank" rel="noopener">Read it live</a>
          <a class="btn" id="gx-book" href="{BOOK}" data-pick="review">Book this spot {ARROW}</a>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="sec alt" aria-labelledby="v-h">
  <div class="wrap">
    <h2 id="v-h">Zero work for you. Every number open to check.</h2>
    <ol class="steps">
      <li><span class="step-n">1</span><div><h3>Day 1 · Pay and drop your link</h3><p>Pick your go-live date and drop your App Store or website link. You can send separate UTM links for Medium, the newsletter and The Useful Apps.</p></div></li>
      <li><span class="step-n">2</span><div><h3>Day 3 to 5 · Approve every line</h3><p>I test your app, capture real screenshots, write the feature and build your <a class="tlink" href="/apps/">Useful Apps</a> listing for you. Nothing publishes until you approve every word.</p></div></li>
      <li><span class="step-n">3</span><div><h3>Launch day · Live for good</h3><p>Published permanently on Medium (member-only or free non-paywall Friend Link on request), emailed to {n(subs)} inboxes, featured in the newsletter and live on The Useful Apps.</p></div></li>
    </ol>
    <ul class="pfx" data-visual>{flip_html}</ul>
    <div class="share-bar">
      <p><b>Need sign-off from your team lead or founder?</b>Send them a clean 1-page summary of reach, past sponsors and rates.</p>
      <a class="btn btn-ghost" href="/media-kit/" target="_blank" rel="noopener">{ic('doc')} Download 1-page Media Kit PDF</a>
    </div>
  </div>
</section>

<section class="sec wrap" aria-labelledby="c-h">
  <h2 id="c-h">How many sales pay for your spot?</h2>
  <p>Move the slider to your app\u2019s price. Subscriptions pay it back faster, because each buyer keeps renewing.</p>
  <div class="calc" data-visual data-proof="tool">
    <div>
      <div class="seg" role="group" aria-label="Placement">
        <button type="button" data-p="200" data-k="spot" aria-pressed="false">Featured spot $200</button>
        <button type="button" data-p="400" data-k="top" aria-pressed="true">#1 spot $400</button>
        <button type="button" data-p="500" data-k="review" aria-pressed="false">Review $500</button>
      </div>
      <label for="c-price">Your app\u2019s price: <span class="price" id="c-pv">$29.99</span></label>
      <input id="c-price" type="range" min="1" max="100" step="1" value="30">
      <label class="ck"><input id="c-web" type="checkbox"> I sell it on my own site, not the App Store</label>
    </div>
    <div class="out" aria-live="polite">
      <p class="out-n" id="c-n" data-per="{per_r}">{k0}</p>
      <p class="out-l" id="c-line">sales at $29.99 pays for a $400 spot, after Apple's 15% Small Business Program cut.</p>
      <div class="rcpt" id="c-rc" aria-hidden="true"></div>
      <p class="odds" id="c-odds">That\u2019s 1 buyer for every {round(per_r / k0):,} people Medium shows the post to.</p>
      <a class="btn" href="{BOOK}">Book this spot {ARROW}</a>
    </div>
  </div>
</section>

<section class="sec alt" id="book" aria-labelledby="b-h"><div class="wrap">
  <h2 id="b-h">Book your spot now</h2>
  <p>Pick a placement and a go-live day, then pay with PayPal or request an invoice inline. Your draft arrives within 5 days and nothing goes live until you approve every line.</p>
  <div class="mode-bar" role="tablist" aria-label="Booking type">
    <button type="button" class="mode-tab" role="tab" data-mode="indie" aria-selected="true">Indie app spots ($200 to $500)</button>
    <button type="button" class="mode-tab" role="tab" data-mode="retainer" aria-selected="false">Brand Partner Retainer ($1,500/mo)</button>
  </div>

  <div class="bk-panel" id="panel-indie">
    <div class="bk">
      <div>
        <div class="opts" role="group" aria-label="Placement">
          <button type="button" class="opt" data-k="spot" aria-pressed="false"><span class="mini" aria-hidden="true"><i></i><i class="y"></i><i></i></span><b>$200</b><span class="on">Featured spot in a roundup</span><small>Your own section with real screenshots and your link. The post stays up for good.</small></button>
          <button type="button" class="opt" data-k="top" aria-pressed="true"><span class="mini" aria-hidden="true"><i class="y"></i><i></i><i></i></span><b>$400</b><span class="on">#1 spot in a roundup</span><small>The first app readers meet, a newsletter feature, plus a Featured launch and permanent listing on The Useful Apps.</small></button>
          <button type="button" class="opt" data-k="review" aria-pressed="false"><span class="mini" aria-hidden="true"><i class="y w"></i><i class="y"></i></span><b>$500</b><span class="on">Dedicated review</span><small>A whole post built around your app, a newsletter feature, plus a Featured launch and permanent listing on The Useful Apps.</small></button>
        </div>
        <label class="addon" id="b-nlrow" hidden><input id="b-nl" type="checkbox"> Add a newsletter feature for $50</label>
        <div class="fl fl-2">
          <label>App name<input id="b-app" type="text" autocomplete="off" placeholder="e.g. CleanMyMac"></label>
          <label>Work email (for draft approval)<input id="b-email" type="email" autocomplete="email" placeholder="you@yourapp.com"></label>
        </div>
        <div class="fl">
          <label>App Store or website link (UTM links welcome)<input id="b-site" type="url" autocomplete="url" placeholder="https://"></label>
        </div>
        <label class="addon"><input id="b-free" type="checkbox"> Make the Medium post free to read outside the paywall (Friend Link)</label>
        <p class="days-h" id="days-l">Go-live day</p>
        <div class="days" id="b-days" role="group" aria-labelledby="days-l"></div>
      </div>
      <aside class="tkt" aria-live="polite">
        <div class="tkt-m">
          <p class="tkt-h"><img src="/logo.svg" alt="" width="22" height="22">The Useful Tech <span>Sponsor pass</span></p>
          <dl>
            <dt>Placement</dt><dd id="s-place">#1 spot in a roundup</dd>
            <dt>Included</dt><dd id="s-inc">Featured launch on The Useful Apps</dd>
            <dt>App</dt><dd id="s-app" class="ph">Add your app</dd>
            <dt>Go-live</dt><dd id="s-day" class="ph">Pick a day</dd>
          </dl>
          <span class="stampd" id="s-stamp" aria-hidden="true"></span>
        </div>
        <div class="tkt-s">
          <p class="tot" id="s-tot">$400</p>
          <a class="btn" id="b-pay" href="https://www.paypal.com/ncp/payment/PLB-9VYCYVT3YHVS" target="_blank" rel="noopener" data-buy="med-top"><span id="b-payt">Pay $400 and book</span> {ARROW}</a>
          <p class="status" id="b-status" role="status"></p>
          <div class="done-box" id="b-done" hidden></div>
          <p class="note">The price you see is the price you pay. Card or PayPal balance.</p>
          <div class="tkt-links">
            <button type="button" class="alt-btn" id="b-inv">Need a PayPal invoice first?</button>
            <a class="alt-l" href="/media-kit/" target="_blank" rel="noopener">Download 1-page Media Kit PDF</a>
          </div>
        </div>
      </aside>
    </div>
  </div>

  <div class="bk-panel" id="panel-retainer" hidden>
    <div class="ret-grid">
      <div class="ret-card">
        <h3>All-In Apple Brand Partner Retainer</h3>
        <p>Built for funded Apple software teams that want category ownership every month across Medium, the newsletter and The Useful Apps.</p>
        <ul class="ret-ul">
          <li>{ic('check')}<span><b>1 monthly #1 Medium roundup placement</b> with full draft approval before publishing</span></li>
          <li>{ic('check')}<span><b>4 Friday newsletter features</b> every month to {E(nl)} Useful Tech readers ({E(F['openRate'])} open rate)</span></li>
          <li>{ic('check')}<span><b>Sitewide Sponsor Bar, Home Spotlight and Competitor Alternatives Takeover</b> across rival apps on <a class="tlink" href="/apps/">The Useful Apps</a></span></li>
          <li>{ic('check')}<span><b>Separate UTM links per channel</b> plus a dedicated Featured launch page</span></li>
        </ul>
        <a class="tlink" href="/media-kit/" target="_blank" rel="noopener">Download 1-page Media Kit PDF for your team</a>
      </div>
      <form class="ret-card" id="ret-form" novalidate>
        <div class="ret-plans" role="group" aria-label="Retainer plan">
          <button type="button" class="ret-plan" data-plan="retainer-quarterly-3600" aria-pressed="true"><b>$3,600/qtr</b><small>Save $900 (3 months)</small></button>
          <button type="button" class="ret-plan" data-plan="retainer-monthly-1500" aria-pressed="false"><b>$1,500/mo</b><small>Flexible monthly</small></button>
        </div>
        <div class="fl">
          <label>Brand or app name<input id="r-app" type="text" autocomplete="off" placeholder="e.g. CleanShot X"></label>
          <label>Website link<input id="r-site" type="url" autocomplete="url" placeholder="https://"></label>
          <label>Work email<input id="r-email" type="email" autocomplete="email" placeholder="you@company.com"></label>
          <label>Target start month or category (optional)<input id="r-goal" type="text" placeholder="e.g. January 2027, Mac utilities"></label>
        </div>
        <button type="submit" class="btn" id="r-btn" style="width:100%;margin-top:1rem">Request open retainer dates {ARROW}</button>
        <p class="status" id="r-status" role="status" style="color:var(--purple-strong);font-weight:700;margin:.55rem 0 0;min-height:1.25em"></p>
        <div class="done-box" id="r-done" hidden style="margin-top:.7rem;padding:.85rem 1rem;border-radius:14px;background:var(--soft)"></div>
      </form>
    </div>
  </div>

  <div class="ts-slot" id="stTs" data-sitekey="0x4AAAAAAFViFXFljYt1RcrW"></div>
  <p class="bk-foot">Looking for directory-only listings on The Useful Apps? See <a href="/apps/developers/#featured">paid spots ($29 to $449)</a> · Need a custom 72-hour app film? See <a href="/launch-video/">Launch Video Sprint ($599 / $999)</a> · Or <a href="/ai-visibility/">AI Search Visibility Sprint ($750)</a>.</p>
</div></section>

<section class="sec" aria-labelledby="a-h">
  <div class="wrap">
    <h2 id="a-h">Who reads it</h2>
    <p>People who buy Apple apps for themselves. {E(F['usShare'])} are in the United States.</p>
    <div class="devs" data-visual>{devs}</div>
  </div>
</section>

<section class="sec alt faq" aria-labelledby="f-h"><div class="wrap">
  <h2 id="f-h">What sponsors ask before booking</h2>
  <p>Tap a question.</p>
  <ul class="thread">{faq_msgs}</ul>
  <p><a class="btn" href="{BOOK}">Book a spot {ARROW}</a></p>
</div></section>

<div class="livestrip"><div class="wrap"><span>Live numbers, read from Medium on {upd_txt}</span><span>{n(A['followers'])} followers</span><span>{n(subs)} email subscribers</span><span>{imp_m}M impressions</span><span>{E(sponsors_total)} sponsors</span></div></div>

</main>
<div class="sticky"><span>Spots from $200</span><a href="{BOOK}">Book a spot</a></div>
<script>var MAIL = {mail_json}, GAL = {gal_json}, BOOKED_INIT = {booked_init};</script>
<script>{JS}</script>
"""

foot = open(os.path.join(ROOT, 'contact', 'index.html')).read()
foot = foot[foot.index('<footer'):]
# Raja standing rule (8 Dec 2026): no LinkedIn anywhere or X, only Instagram (alongside YouTube & Medium)
foot = re.sub(r'<a[^>]+href="https?://(?:www\.)?(?:x\.com|twitter\.com|linkedin\.com)[^"]*"[^>]*>.*?</a>', '', foot, flags=re.S)

out_dir = os.path.join(ROOT, 'stats', 'preview') if PREVIEW else os.path.join(ROOT, 'stats')
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, 'index.html'), 'w').write(page + foot)
print('wrote', os.path.relpath(out_dir, ROOT) + '/index.html')
