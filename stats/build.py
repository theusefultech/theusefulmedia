#!/usr/bin/env python3
"""Builds theusefulmedia.com/stats/, the page that sells a sponsored spot (Raja, 4 Dec 2026).

Goal (Raja's words): convince a sponsor it is worth paying to feature their app across the blog,
the newsletter, the site and everywhere else, showing only our strongest true numbers.

Sources, so every number matches the rest of the site:
  stats/data.json             Medium numbers, read from Medium every morning (stats/collect.py)
  stats/proof.json            hand-checked sponsor outcomes, quotes, gallery, The Useful Apps numbers
  work-with-me/facts.json     newsletter, audience, sponsor count
  work-with-me/slots.json     days already booked (names private)

    python3 stats/build.py            -> stats/index.html
    python3 stats/build.py --preview  -> stats/preview/index.html (noindex, for Raja to review)
"""
import html, json, os, sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: json.load(open(os.path.join(ROOT, *p)))
D, P, F = J('stats', 'data.json'), J('stats', 'proof.json'), J('work-with-me', 'facts.json')
PREVIEW = '--preview' in sys.argv
if '--auto' in sys.argv:  # daily job: a new design only goes live after Raja approves it (touch stats/APPROVED)
    PREVIEW = not os.path.exists(os.path.join(ROOT, 'stats', 'APPROVED'))
E = html.escape
A = D['account']

def n(x): return f"{x:,}"
def cover(img, w=640, h=360): return f"https://miro.medium.com/v2/resize:fill:{w}:{h}/{img}"
def pct(s): return float(str(s).rstrip('%'))

upd = datetime.strptime(D['updated'][:10], '%Y-%m-%d').date()
upd_txt = f"{upd.day} {upd.strftime('%B %Y')}"
ratio = round(A['reads'] / A['views'] * 100, 1)
per = A.get('avgImpressions12m') or A['recentPresentations']
per_r = int(round(per, -3))
imp = A.get('impressions') or 0
imp_m = round(imp / 1_000_000, 2)
subs = A['emailSubscribers']
nl = F['newsletterReadersTotal']
AP = P['apps']
BM = P['benchmarkOpen']
BOOK = '#book'

def cu(value, text, dec=0, suf=''):
    """A number that counts up when it scrolls into view. The real value is in the HTML, so it reads right without JS."""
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
}
def ic(k): return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>'

WM = J('stats', 'worldmap.json')
HITS = [h for h in D.get('hits', []) if h.get('img')]
def wall_row(hs):
    imgs = ''.join(f'<a href="https://medium.com/p/{E(h["id"])}" target="_blank" rel="noopener" tabindex="-1"><img src="{E(cover(h["img"], 240, 135))}" alt="" width="240" height="135" loading="lazy"></a>' for h in hs)
    return f'<div class="mq"><div class="mq-t">{imgs}{imgs}</div></div>'  # the row is doubled so the loop has no seam
wall = wall_row(HITS[0::2]) + wall_row(HITS[1::2])
odo = f'<span class="ink">{imp_m}M</span>'
world = (f'<svg class="world" viewBox="0 0 {WM["w"]} {WM["h"]}" aria-hidden="true"><path class="wg" d="{WM["g"]}"/><path class="wh" d="{WM["h"]}"/></svg>')

# Where 1 sponsored post shows up.
nodes = [
    ('feed', 'Medium feeds and search', f"{n(per_r)}", f"times Medium shows each post, averaged over all {A.get('posts12m', 30)} posts from the last 12 months"),
    ('mail', 'Inboxes', n(subs), "readers get every new post by email the day it goes live"),
    ('news', 'My newsletters', nl, f"subscribers, and {F['openRate']} open each issue. {BM['src']} is {BM['v']}"),
    ('apps', 'The Useful Apps', n(AP['views']), f"page views in its first month, and {AP['clicks']} clicks out to app stores and developer sites. Your app gets a listing there"),
    ('google', 'Long after launch', n(A['over10k']), "of my posts have passed 10,000 views. Posts never come down, so yours keeps working"),
]
reach = ''.join(
    f'<li class="rm-n" style="--d:{i}">{ic(k)}<div><span class="rm-where">{E(w)}</span>'
    f'<b>{E(big)}</b><span class="rm-what">{E(what)}.</span></div></li>' for i, (k, w, big, what) in enumerate(nodes))


PHONE_SB = '<span class="sb" aria-hidden="true"><b>9:41</b><svg viewBox="0 0 64 12"><path d="M2 9h2v2H2zM6 7h2v4H6zM10 5h2v6h-2zM14 3h2v8h-2z"/><path d="M27 10.5a1.2 1.2 0 1 0 .01 0M23.5 7.2a5 5 0 0 1 7 0M20.8 4.6a9 9 0 0 1 12.4 0" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><rect x="41" y="2" width="19" height="9" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.2" opacity=".5"/><rect x="42.6" y="3.6" width="15.8" height="5.8" rx="1.5"/><path d="M61.5 5v3" stroke="currentColor" stroke-width="1.2" opacity=".5"/></svg></span>'
def phone(inner, cls=''):
    return f'<div class="ph-f {cls}"><div class="ph-s">{PHONE_SB}<span class="ph-n" aria-hidden="true"></span>{inner}</div></div>'
def frame(kind, src, alt, w, h, extra='', label='medium.com/@theusefultech'):
    img = f'<img src="{src}" alt="{E(alt)}" width="{w}" height="{h}" loading="lazy">'
    if kind == 'phone':
        return f'<div class="ph-wrap">{phone(img)}{extra}</div>'
    return f'<div class="br-f"><div class="br-b" aria-hidden="true"><i></i><i></i><i></i><span>{E(label)}</span></div><div class="br-s">{img}</div>{extra}</div>'
mails = ''.join(
    f'<li style="--i:{i}"><img src="{E(cover(g["img"], 96, 96))}" alt="" width="48" height="48" loading="lazy"><span><b>The Useful Tech</b><em>{E(g["title"])}</em><i>New story from The Useful Tech, sent to you by Medium</i></span></li>'
    for i, g in enumerate(P['gallery']))
inbox = ('<div class="ph-wrap">' + phone('<div class="mail-s" role="img" aria-label="Medium emails of sponsored posts landing in a reader inbox"><p class="mail-h">Inbox</p><ul class="mail">' + mails + '</ul></div>')
         + f'<span class="tick">{ic("mail")}<b>{n(subs)}</b> inboxes</span></div>')
stations = [
    ('feed', 'Medium feeds and search', cu(per_r, n(per_r)), f"times Medium shows each post, averaged over all {A.get('posts12m', 170)} posts from the last 12 months.",
     frame('browser', '/stats/img/medium-post.webp', 'A sponsored roundup on The Useful Tech, live on Medium', 720, 660,
           f'<span class="tick" aria-hidden="true">{ic("eye")}<b>{n(per_r)}</b> impressions</span>')),
    ('mail', 'Inboxes', cu(subs, n(subs)), "readers get every new post by email the day it goes live, sponsor and all.",
     inbox),
    ('news', 'My newsletters', f'<b class="ink">{E(nl)}</b>', f"subscribers. Sponsors get a feature in the issue, like this Black Friday one.",
     frame('phone', '/stats/img/newsletter-issue.webp', 'A sponsored app feature in The Useful Tech newsletter', 600, 1191,
           f'<div class="race" aria-label="Open rate {E(F["openRate"])} against a {E(BM["v"])} average"><span><b>Us</b><i style="--w:{pct(F["openRate"])}%"></i><em>{E(F["openRate"])}</em></span><span><b>Avg</b><i class="o" style="--w:{pct(BM["v"])}%"></i><em>{E(BM["v"])}</em></span><small>Open rate vs Beehiiv’s 2025 average</small></div>')),
    ('apps', 'The Useful Apps', cu(AP['clicks'], n(AP['clicks'])), f"clicks out to app stores and developer sites in its first month, from {n(AP['views'])} page views. Your app gets a page like this one.",
     frame('phone', '/stats/img/useful-apps-listing.webp', 'An app listing on The Useful Apps', 600, 1191,
           f'<span class="tick t2" aria-hidden="true">{ic("link")}<b>{AP["clicks"]}</b> clicks out</span>')),
    ('google', 'Long after launch', cu(A['over10k'], n(A['over10k'])), "posts past 10,000 views. This one went up in April 2025 and readers still clap, comment and highlight it.",
     frame('browser', '/stats/img/medium-old-post.webp', 'An older post on The Useful Tech, still live on Medium', 750, 660,
           '<svg class="stamp" viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="54" fill="none" stroke="currentColor" stroke-width="4"/><circle cx="60" cy="60" r="44" fill="none" stroke="currentColor" stroke-width="1.5"/><text x="60" y="56" text-anchor="middle" font-size="17" font-weight="700" fill="currentColor" font-family="-apple-system, BlinkMacSystemFont, system-ui, sans-serif">STILL</text><text x="60" y="77" text-anchor="middle" font-size="17" font-weight="700" fill="currentColor" font-family="-apple-system, BlinkMacSystemFont, system-ui, sans-serif">LIVE</text></svg>')),
]
track = ''.join(f'<li class="stn" style="--d:{i}"><div class="stn-t">{ic(k)}<span class="rm-where">{E(w)}</span>{big}<p>{E(t)}</p></div><div class="stn-v">{v}</div></li>'
                for i, (k, w, big, t, v) in enumerate(stations))

ST = P['star']
star = (f'<div class="star"><a class="star-cv lift" href="{E(ST["link"])}" target="_blank" rel="noopener"><img src="{E(cover(ST["cover"], 860, 484))}" alt="Cover of the sponsored Eney review" width="860" height="484" loading="lazy"></a>'
        f'<div><div class="star-top"><img class="star-ic" src="{E(ST["icon"])}" alt="{E(ST["name"])}" width="56" height="56"><span class="tally" aria-label="3 bookings"><i></i><i></i><i></i></span></div>'
        f'<h3>{E(ST["big"])}</h3><p>{E(ST["line"])}</p>'
        f'<blockquote>“{E(ST["quote"])}”<cite>{E(ST["who"])}</cite></blockquote>'
        f'<a class="tlink" href="{E(ST["link"])}" target="_blank" rel="noopener">{E(ST["linkText"])}</a></div></div>')

Q = P['quotes']
quotes = (f'<figure class="q-big">{ic("quote")}<blockquote>{E(Q[0]["q"])}</blockquote><figcaption>{E(Q[0]["who"])}, {E(Q[0]["app"])}</figcaption></figure>'
          '<ul class="q-row" data-hrow>' + ''.join(
              f'<li><blockquote>“{E(x["q"])}”</blockquote><span>{E(x["who"])}, {E(x["app"])}</span></li>' for x in Q[1:]) + '</ul>')
names = ''.join(f'<li><img src="{E(x["icon"])}" alt="" width="48" height="48" loading="lazy"><div><b>{E(x["name"])}</b><span>{E(x["line"])}</span></div></li>' for x in P['names'])

gal = ''.join(
    f'<li><a class="g-card lift" href="{E(g["url"])}" target="_blank" rel="noopener"><span class="g-cv"><img src="{E(cover(g["img"], 720, 405))}" alt="Cover of a sponsored post: {E(g["title"])}" width="720" height="405" loading="lazy"></span>'
    f'<span class="g-k">{E(g["kind"])} <em>{E(g["price"])}</em></span><span class="g-t">{E(g["title"])}</span>'
    f'<span class="g-w"><img src="{E(g["icon"])}" alt="" width="24" height="24" loading="lazy">{E(g["who"])}</span><span class="g-x">{E(g["what"])}</span></a></li>' for g in P['gallery'])
# 2 placements with no Medium cover: drawn from the real layouts.
gal += (
    '<li><a class="g-card lift" href="/tech/"><span class="g-cv g-draw" data-visual aria-hidden="true">'
    '<span class="mailw"><span class="mw-h"><img src="/logo.svg" alt="" width="22" height="22">The Useful Tech<small>to you</small></span>'
    '<span class="mw-l"></span><span class="mw-l s"></span><span class="mw-app"><span class="you" style="width:40px;height:40px">Y</span><span><b>Your app</b><i></i></span></span><span class="mw-l"></span></span></span>'
    f'<span class="g-k">Newsletter feature <em>$50 add-on</em></span><span class="g-t">Your app in the weekly issue, opened by {E(F["openRate"])} of readers</span>'
    '<span class="g-x">Included with the #1 spot and the review.</span></a></li>'
    '<li><a class="g-card lift" href="/apps/"><span class="g-cv g-draw" data-visual aria-hidden="true">'
    '<span class="lst"><span class="you" style="width:52px;height:52px">Y</span><span><b>Your app</b><i></i><i class="s"></i></span><span class="lst-b">Get</span></span>'
    '<span class="lst o"><img src="/work-with-me/icons/craft.jpg" alt="" width="64" height="64"><span><b></b><i></i><i class="s"></i></span></span></span>'
    f'<span class="g-k">The Useful Apps listing <em>included</em></span><span class="g-t">A page for your app next to {E(F["appsListed"])} others readers pick from</span>'
    '<span class="g-x">Comes with every spot from $200.</span></a></li>')

aud = [
    (pct(F['usShare']), F['usShare'], 'of newsletter readers are in the United States. The UK, Australia, Germany and India come next.'),
    (pct(F['appleShare']), F['appleShare'], f"of site visitors use a Mac or iPhone, {F['macShare']} on a Mac and {F['iphoneShare']} on an iPhone."),
    (pct(F['openRate']), F['openRate'], f"open rate on the newsletter. {BM['src']} is {BM['v']}."),
    (ratio, f'{ratio}%', 'of Medium post views turn into full reads. Medium counts a read after about 30 seconds of real reading.'),
]
aud_rows = ''.join(f'<li><b>{E(v)}</b><span class="au-bar" aria-hidden="true"><i style="--w:{w:.1f}%"></i></span><span>{E(t)}</span></li>' for w, v, t in aud)

checks = [
    ('eye', 'Count my followers yourself', f'My follower count is public on <a href="https://medium.com/@theusefultech" target="_blank" rel="noopener">my Medium profile</a>. It should read {n(A["followers"])} or more.'),
    ('cal', 'Updated from Medium every week', f'My Medium stats dashboard is refreshed every Monday and rebuilt onto this page. Last reading: {upd_txt}.'),
    ('link', 'Your own link counts every click', 'Send a UTM link or an App Store campaign link when you book. Clicks, installs and sales then show in your own analytics, not mine.'),
    ('quote', 'Sponsors said it in writing', 'The quotes on this page are copied word for word from sponsors’ emails. Only the names are left off.'),
]
check_rows = ''.join(f'<li>{ic(k)}<div><b>{E(t)}</b><p>{x}</p></div></li>' for k, t, x in checks)

title = "Sponsor The Useful Tech: reach, results and booking"
desc = (f"Put your Mac or iPhone app in front of {n(A['followers'])} Medium followers. Each post is shown about {n(per_r)} times, "
        f"emailed to {n(subs)} readers and featured to {nl} newsletter subscribers. Book a spot from $200.")
canon = "https://theusefulmedia.com/stats/"
faq = [
    ("How many people see a sponsored post on The Useful Tech?",
     f"Medium shows each post about {n(per_r)} times in feeds and search (the average for every post from the last 12 months), emails it to {n(subs)} readers, and the newsletters reach {nl} subscribers with a {F['openRate']} open rate. Your app also gets a listing on The Useful Apps."),
    ("How do I know the numbers are real?",
     f"The follower count is public on the Medium profile. The rest is refreshed from Medium's own stats dashboard every week, last on {upd_txt}. Your own tracked link shows every click and sale your post sends."),
    ("Can I see numbers for a single post?",
     "Per-post numbers stay private for every sponsor, the same way yours will. Your tracked link gives you your own numbers."),
    ("What happens after I pay?",
     "You get the draft within 5 days, approve every line, and it goes live on the day you picked. The post stays up for good."),
    ("Is the post free to read?",
     "Sponsored posts are member-only, like the rest of the blog, so Medium keeps recommending them to its paying readers. If you want yours free for everyone, say so when you book and it will be."),
]

# ---------- sponsors: MacPaw timeline, Mail thread, Dock ----------
SP = J('work-with-me', 'sponsors.json')
mp_steps = [
    (cover(ST['cover'], 480, 270), 'October', 'Eney campaign', 'A full review and a dedicated newsletter issue.'),
    (cover(P['gallery'][3]['img'], 480, 270), 'November', 'CleanMyMac deal', 'A spot in the Black Friday deals post.'),
    (None, 'Then', '“Presented by” spot', 'Their name on top of a post, booked straight after.'),
]
mp_cards = ''.join(
    (f'<li style="--i:{i}"><span class="mp-cv">' + (f'<img src="{E(c)}" alt="" width="480" height="270" loading="lazy">' if c else f'<span class="mp-pb"><img src="{E(ST["icon"])}" alt="" width="64" height="64"><b>Presented by MacPaw</b></span>') +
     f'</span><span class="mp-when">{E(w)}</span><b>{E(t)}</b><span>{E(d)}</span></li>') for i, (c, w, t, d) in enumerate(mp_steps))
mail_list = ''.join(
    f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-i="{i}"><span class="mt-av">{ic("mail")}</span><span><b>{E(x["who"])} · {E(x["app"])}</b><span>{E(x["q"])}</span></span></button>'
    for i, x in enumerate(Q))
mail_json = json.dumps([{'q': x['q'], 'who': x['who'], 'app': x['app']} for x in Q], ensure_ascii=False)
dock_apps = [x for x in SP['sponsors'] if x.get('i')][:22]
dock = ''.join(f'<li><img src="{E(x["i"])}" alt="{E(x["n"])}" width="56" height="56" loading="lazy"><span class="tip">{E(x["n"])}</span></li>' for x in dock_apps)

# ---------- gallery: placement switcher with real screenshots ----------
GT = [
    ('review', 'Dedicated review', '$500', '/stats/img/gal-eney.webp', 'MacPaw, for Eney', 'A whole post built around 1 app. Readers saw Eney sort 850 files from 1 sentence.', ST['link'], None),
    ('top', '#1 spot in a roundup', '$400', '/stats/img/gal-secrets.webp', 'Secrets', 'The first app readers meet, plus a newsletter feature.', 'https://medium.com/p/472d1c1ec8db', None),
    ('spot', 'Featured spot in a roundup', '$200', '/stats/img/gal-vinaa.webp', 'Vinaa, in the Black Friday roundup', 'Your own section with screenshots and your link. Readers highlight the lines that sell it.', 'https://medium.com/p/1b9f829052f9', Q[0]['q']),
    ('deal', 'Deal in a seasonal roundup', '$200', '/stats/img/gal-cleanmymac.webp', 'MacPaw, for CleanMyMac', 'Your discount in front of readers who came to buy.', 'https://medium.com/p/1b9f829052f9', None),
    ('nl', 'Newsletter feature', '+$50', '/stats/img/newsletter-issue.webp', 'Apps by Mo, in the Black Friday issue', f'Your app in the issue, opened by {F["openRate"]} of readers. Included with the #1 spot and the review.', 'https://newsletter.theusefultech.com/', None),
    ('apps', 'The Useful Apps listing', 'Included', '/stats/img/useful-apps-listing.webp', 'CleanMyMac on The Useful Apps', f'A page for your app next to {F["appsListed"]} others. Comes with every spot from $200.', '/apps/app/cleanmymac/', None),
]
gtabs = ''.join(
    f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-i="{i}"><span>{E(t)}</span><span class="ptag" aria-hidden="true"><svg viewBox="0 0 64 30"><path d="M8 1h54v28H8L1 15z"/><circle cx="10" cy="15" r="2.4"/></svg><b>{E(pr)}</b></span></button>'
    for i, (k, t, pr, img, who, what, url, q) in enumerate(GT))
gal_json = json.dumps([{'t': t, 'img': img, 'who': who, 'what': what, 'url': url, 'q': q or '', 'ph': k in ('nl', 'apps'), 'sp': {'apps': [24, 70]}.get(k, [9, 38]) if k in ('nl', 'apps') else [1.5, 47], 'host': {'nl': 'newsletter.theusefultech.com', 'apps': 'theusefulmedia.com/apps'}.get(k, 'medium.com/the-useful-tech')} for (k, t, pr, img, who, what, url, q) in GT], ensure_ascii=False)

# ---------- proof flip cards ----------
pfx = [
    ('eye', 'Count my followers yourself', 'Tap to see it', f'<img src="/stats/img/medium-profile.webp" alt="The Useful Tech profile on Medium showing 78K followers" width="606" height="300" loading="lazy"><a href="https://medium.com/@theusefultech" target="_blank" rel="noopener">Open my profile</a>'),
    ('cal', 'Read from Medium every morning', 'Tap to see the last reading', f'<span class="cal-p" aria-hidden="true"><i>{upd.strftime("%b")}</i><b>{upd.day}</b></span><p>A script reads my Medium stats dashboard each day and rebuilds this page.</p>'),
    ('link', 'Your own link counts every click', 'Tap for an example', '<code class="url">yourapp.com/?utm_source=<mark>theusefultech</mark></code><p>Clicks, installs and sales show in your own analytics, not mine.</p>'),
    ('quote', 'Sponsors said it in writing', 'Tap to read 1', f'<p class="fq">“{E(Q[1]["q"])}”</p><p>{E(Q[1]["who"])}, {E(Q[1]["app"])}. Copied word for word, name left off.</p>'),
]
flip_html = ''.join(f'<li><button type="button" class="pfc" aria-pressed="false"><span class="fl-f">{ic(k)}<b>{E(t)}</b><small>{E(h)}</small></span><span class="fl-b">{b}</span></button></li>' for k, t, h, b in pfx)

# ---------- who reads it: drawn devices ----------
devs = (
    f'<figure class="dev" style="--v:{pct(F["macShare"])}%"><div class="dv-box"><div class="mbp" aria-hidden="true"><div class="mbp-lid"><div class="mbp-scr"><i class="lvl"></i></div><span class="mbp-cam"></span></div><div class="mbp-base"><span></span></div></div></div>'
    f'<figcaption><b class="ink">{E(F["macShare"])}</b>of site visitors are on a Mac</figcaption></figure>'
    f'<figure class="dev" style="--v:{pct(F["iphoneShare"])}%"><div class="dv-box">' + phone('<i class="lvl"></i>', 'phmini') + '</div>'
    f'<figcaption><b class="ink">{E(F["iphoneShare"])}</b>are on an iPhone</figcaption></figure>'
    f'<figure class="dev env"><div class="dv-box envs" aria-hidden="true">'
    f'<span class="envl" style="--v:{pct(F["openRate"])}%"><span class="env-c"><i class="lvl"></i><svg viewBox="0 0 100 70" preserveAspectRatio="none"><path d="M2 3 50 40 98 3"/></svg></span><em>Us {E(F["openRate"])}</em></span>'
    f'<span class="envl o" style="--v:{pct(BM["v"])}%"><span class="env-c"><i class="lvl"></i><svg viewBox="0 0 100 70" preserveAspectRatio="none"><path d="M2 3 50 40 98 3"/></svg></span><em>Average {E(BM["v"])}</em></span></div>'
    f'<figcaption><b class="ink">{E(F["openRate"])}</b>open my newsletter. {E(BM["src"])} is {E(BM["v"])}.</figcaption></figure>')

# ---------- FAQ as a message thread ----------
faq_msgs = ''.join(f'<li><button type="button" class="q-b" aria-expanded="false">{E(q)}</button><p class="a-b" hidden data-a="{E(a)}"></p></li>' for q, a in faq)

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
    {"@context": "https://schema.org", "@type": "OfferCatalog", "name": "Sponsored spots & Brand Partner Retainers on The Useful Tech", "itemListElement": [
        {"@type": "Offer", "name": nm, "price": pr, "priceCurrency": "USD"} for nm, pr in
        [("Featured spot in a roundup", "200"), ("Indie Featured Launch (The Useful Apps)", "249"), ("#1 spot in a roundup", "400"), ("Indie Full Launch & Review (The Useful Apps)", "449"), ("Dedicated review", "500"), ("All-In Apple Brand Partner Retainer (Monthly)", "1500"), ("All-In Apple Brand Partner Retainer (Quarterly, Save $900)", "3600")]]},
]

CSS = """
.st { --card: color-mix(in srgb, var(--text) 4%, var(--bg)); --soft: color-mix(in srgb, var(--purple-strong) 12%, var(--bg)); --ease: cubic-bezier(.2,.8,.2,1); }
.st h2 { font-size: clamp(1.7rem, 4.2vw, 2.7rem); line-height: 1.08; letter-spacing: -0.025em; margin: 0 0 .7rem; font-weight: 700; max-width: 22ch; }
.st h3 { font-size: 1.25rem; margin: .9rem 0 .2rem; letter-spacing: -0.01em; }
.st p { max-width: 60ch; }
.sec { padding-block: clamp(3rem, 8vw, 6rem); }
.alt { background: var(--card); }
.btn { display: inline-flex; align-items: center; justify-content: center; gap: .5rem; min-height: 50px; padding: .85rem 1.4rem; border-radius: 14px; background: var(--purple-strong); color: #fff; font-weight: 700; text-decoration: none; border: 0; font: inherit; font-weight: 700; cursor: pointer; transition: transform .15s var(--ease), filter .15s; }
.btn:hover { filter: brightness(1.08); }
.btn:active { transform: scale(.97); }
.btn svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2.2; transition: transform .2s var(--ease); }
.btn:hover svg { transform: translateX(3px); }
.tlink { color: var(--text); font-weight: 700; }
.lift { transition: transform .25s var(--ease); }
@media (hover: hover) { .lift:hover { transform: translateY(-4px); } }
/* hero */
.hero { padding-top: clamp(2.5rem, 7vw, 5rem); padding-bottom: clamp(2.5rem, 6vw, 4rem); }
.hero-g { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2.6rem; align-items: center; }
@media (min-width: 960px) { .hero-g { grid-template-columns: minmax(0, 1.05fr) minmax(0, .95fr); gap: 4rem; } .hero { padding-top: 3.5rem; } }
.hero h1 { font-size: clamp(2.4rem, 6.4vw, 4.3rem); line-height: 1.02; letter-spacing: -0.035em; margin: 0 0 1rem; font-weight: 700; max-width: 14ch; }
.hero h1 .hl { color: var(--purple-strong); font-variant-numeric: tabular-nums; }
.hero .lead { font-size: clamp(1.1rem, 2.3vw, 1.3rem); color: var(--graphite); margin: 0 0 1.6rem; max-width: 44ch; }
.hero-cta { display: flex; flex-wrap: wrap; gap: 1rem 1.4rem; align-items: center; }
.stage { position: relative; max-width: 500px; margin-inline: auto; padding: 1.6rem .4rem 2.4rem; }
.post { display: block; background: var(--bg); border-radius: 22px; padding: .8rem .8rem 1.1rem; box-shadow: 0 1px 2px rgb(0 0 0 / .08), 0 6px 18px rgb(0 0 0 / .08); color: var(--text); text-decoration: none; transform: rotate(-1.5deg); transition: transform .35s var(--ease); }
.post:hover { transform: rotate(0deg) scale(1.01); }
.post-cv { width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 14px; display: block; background: var(--rule); }
.post-by { display: flex; gap: .5rem; align-items: center; font-size: .88rem; color: var(--graphite); margin: .9rem .3rem 0; }
.post-by img { width: 24px; height: 24px; border-radius: 50%; }
.post-t { display: block; font-size: 1.2rem; font-weight: 700; line-height: 1.2; margin: .4rem .3rem .9rem; letter-spacing: -0.015em; }
.post-you { display: grid; grid-template-columns: 52px minmax(0, 1fr); gap: .9rem; align-items: center; background: var(--soft); border-radius: 16px; padding: .8rem; }
.post-you .ph { width: 52px; height: 52px; border-radius: 12px; background: var(--purple-strong); display: grid; place-items: center; color: #fff; font-weight: 700; font-size: 1.15rem; }
.post-you b { display: block; }
.post-you span span { color: var(--graphite); font-size: .9rem; }
.float { position: absolute; z-index: 2; display: grid; grid-template-columns: 34px auto; gap: .55rem; align-items: center; background: var(--bg); color: var(--text); border-radius: 14px; padding: .55rem .8rem .55rem .55rem; box-shadow: 0 1px 2px rgb(0 0 0 / .1), 0 6px 16px rgb(0 0 0 / .1); font-size: .82rem; line-height: 1.15; }
.float svg { width: 34px; height: 34px; padding: 8px; border-radius: 10px; background: var(--purple-strong); fill: none; stroke: #fff; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.float b { display: block; font-size: 1.05rem; font-variant-numeric: tabular-nums; }
.f1 { top: 0; right: -.2rem; } .f2 { bottom: .4rem; left: -.4rem; } .f3 { top: 42%; right: -.8rem; }
@media (max-width: 520px) { .f3 { display: none; } .float { font-size: .76rem; } }
.sticker { position: absolute; z-index: 3; left: -.6rem; top: .2rem; width: 86px; height: 86px; transform: rotate(-12deg); }
@media (prefers-reduced-motion: no-preference) {
  .float { animation: bob 6s ease-in-out infinite; } .f2 { animation-delay: -2s; } .f3 { animation-delay: -4s; }
  .sticker { animation: wob 7s ease-in-out infinite; }
}
@keyframes bob { 50% { transform: translateY(-7px); } }
@keyframes wob { 50% { transform: rotate(-6deg) scale(1.04); } }
/* number strip */
.nums { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.8rem 1.4rem; }
@media (min-width: 900px) { .nums { grid-template-columns: 1.3fr 1fr 1fr 1fr; } }
.nums b { display: block; font-size: clamp(2.3rem, 6vw, 3.6rem); letter-spacing: -0.04em; line-height: 1; font-variant-numeric: tabular-nums; }
.nums li:first-child b { color: var(--purple-strong); font-size: clamp(2.8rem, 8vw, 4.6rem); }
.nums span { display: block; margin-top: .45rem; color: var(--graphite); font-size: .98rem; max-width: 24ch; }
.nums-src { margin-top: 1.4rem; font-size: .9rem; color: var(--graphite); }
/* flow */
.flow { list-style: none; margin: 2.2rem 0 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.8rem; position: relative; }
.flow::before { content: ""; position: absolute; left: 21px; top: 22px; bottom: 22px; width: 2px; background: color-mix(in srgb, var(--purple-strong) 40%, var(--bg)); transform-origin: top; }
@media (min-width: 960px) { .flow { grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 1.4rem; } .flow::before { left: 22px; right: 22px; top: 21px; bottom: auto; width: auto; height: 2px; transform-origin: left; } }
.rm-n { display: grid; grid-template-columns: 44px minmax(0, 1fr); gap: 1rem; align-items: start; position: relative; }
@media (min-width: 960px) { .rm-n { grid-template-columns: minmax(0, 1fr); gap: .9rem; } }
.rm-n > svg { width: 44px; height: 44px; padding: 10px; border-radius: 50%; background: var(--purple-strong); fill: none; stroke: #fff; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; position: relative; }
.rm-where { display: block; font-size: .92rem; color: var(--graphite); }
.rm-n b { display: block; font-size: clamp(1.7rem, 3vw, 2.2rem); letter-spacing: -0.025em; font-variant-numeric: tabular-nums; line-height: 1.1; margin: .1rem 0 .2rem; }
.rm-what { font-size: .95rem; color: var(--graphite); }
.js .flow::before { transform: scaleY(0); transition: transform 1.2s var(--ease); }
@media (min-width: 960px) { .js .flow::before { transform: scaleX(0); } }
.js .flow.in::before { transform: none; }
.js .flow .rm-n > svg { transform: scale(.4); transition: transform .45s var(--ease) calc(var(--d) * .18s); }
.js .flow.in .rm-n > svg { transform: none; }
/* star + quotes */
.star { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.6rem; background: var(--bg); border-radius: 24px; padding: 1.2rem; align-items: center; margin-top: 1.6rem; }
@media (min-width: 900px) { .star { grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); padding: 1.6rem; gap: 2.4rem; } }
.star-cv { display: block; }
.star-cv img { width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 16px; display: block; background: var(--rule); }
.star-top { display: flex; align-items: center; gap: 1rem; }
.star-ic { width: 56px; height: 56px; border-radius: 13px; }
.tally { display: flex; gap: 6px; }
.tally i { width: 12px; height: 34px; border-radius: 4px; background: var(--purple-strong); transform-origin: bottom; }
.js .tally i { transform: scaleY(0); transition: transform .4s var(--ease); }
.js .tally.in i { transform: none; } .tally i:nth-child(2) { transition-delay: .15s; } .tally i:nth-child(3) { transition-delay: .3s; }
.star h3 { font-size: clamp(1.6rem, 3.4vw, 2.2rem); margin: .8rem 0 .5rem; letter-spacing: -0.02em; }
.star p { margin: 0 0 1rem; }
.star blockquote { margin: 0 0 1.1rem; font-size: 1.3rem; font-weight: 700; }
.star cite { display: block; font-style: normal; font-weight: 400; font-size: .92rem; color: var(--graphite); margin-top: .2rem; }
.q-big { margin: 3rem 0 1.4rem; display: grid; grid-template-columns: 48px minmax(0, 1fr); gap: 0 1rem; max-width: 900px; }
.q-big svg { width: 48px; height: 48px; fill: none; stroke: var(--purple-strong); stroke-width: 2.4; stroke-linecap: round; grid-row: span 2; }
.q-big blockquote { margin: 0; font-size: clamp(1.6rem, 4vw, 2.5rem); font-weight: 700; line-height: 1.15; letter-spacing: -0.02em; }
.q-big figcaption { color: var(--graphite); margin-top: .6rem; }
.q-row { list-style: none; margin: 0; padding: 0 0 .4rem; display: grid; grid-auto-flow: column; grid-auto-columns: minmax(250px, 78%); gap: 1rem; overflow-x: auto; scroll-snap-type: x mandatory; }
@media (min-width: 900px) { .q-row { grid-auto-flow: row; grid-template-columns: repeat(2, minmax(0, 1fr)); overflow: visible; } }
.q-row li { scroll-snap-align: start; background: var(--bg); border-radius: 18px; padding: 1.2rem; display: grid; gap: .6rem; align-content: space-between; }
.q-row blockquote { margin: 0; font-weight: 700; font-size: 1.08rem; line-height: 1.3; }
.q-row span { color: var(--graphite); font-size: .9rem; }
.also { margin: 2.6rem 0 1rem; font-size: 1.2rem; }
.names { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.1rem 2rem; }
@media (min-width: 640px) { .names { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.names li { display: grid; grid-template-columns: 48px minmax(0, 1fr); gap: .9rem; align-items: center; }
.names img { width: 48px; height: 48px; border-radius: 11px; transition: transform .3s var(--ease); }
.names li:hover img { transform: rotate(-8deg) scale(1.08); }
.names b { display: block; }
.names span { color: var(--graphite); font-size: .95rem; }
/* gallery */
.gal { list-style: none; margin: 1.8rem 0 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.6rem 1.4rem; }
@media (min-width: 640px) { .gal { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (min-width: 1100px) { .gal { grid-template-columns: 1.3fr 1fr 1fr; } }
.g-card { display: grid; gap: .35rem; color: var(--text); text-decoration: none; }
.g-cv { display: block; overflow: hidden; border-radius: 16px; background: var(--rule); aspect-ratio: 16 / 9; margin-bottom: .5rem; }
.g-cv img { width: 100%; height: 100%; object-fit: cover; display: block; transition: transform .5s var(--ease); }
@media (hover: hover) { .g-card:hover .g-cv > img { transform: scale(1.05); } }
.g-k { font-weight: 700; color: var(--purple-strong); }
.g-k em { font-style: normal; color: var(--graphite); font-weight: 400; margin-left: .3rem; }
.g-t { font-weight: 700; font-size: 1.1rem; line-height: 1.25; }
.g-w { display: flex; gap: .5rem; align-items: center; font-size: .92rem; }
.g-w img { width: 24px; height: 24px; border-radius: 6px; }
.g-x { color: var(--graphite); font-size: .92rem; }
.g-draw { background: var(--soft); display: grid; place-items: center; padding: 1rem; }
.mailw { width: 82%; background: var(--bg); border-radius: 12px; padding: .8rem; display: grid; gap: .45rem; box-shadow: 0 2px 10px rgb(0 0 0 / .08); transition: transform .4s var(--ease); }
.g-card:hover .mailw { transform: translateY(-4px) rotate(-1deg); }
.mw-h { display: flex; align-items: center; gap: .45rem; font-weight: 700; font-size: .82rem; }
.mw-h img { width: 22px; height: 22px; border-radius: 6px; }
.mw-h small { margin-left: auto; color: var(--graphite); font-weight: 400; }
.mw-l { height: 7px; border-radius: 4px; background: var(--rule); } .mw-l.s { width: 60%; }
.mw-app { display: grid; grid-template-columns: 40px minmax(0, 1fr); gap: .6rem; align-items: center; background: var(--soft); border-radius: 10px; padding: .45rem; outline: 2px solid var(--purple-strong); }
.you { display: grid; place-items: center; border-radius: 11px; background: var(--purple-strong); color: #fff; font-weight: 700; font-size: 1.2rem; }
.mw-app img { width: 40px; height: 40px; border-radius: 9px; }
.mw-app b { font-size: .85rem; display: block; } .mw-app i { display: block; height: 6px; width: 80%; border-radius: 3px; background: color-mix(in srgb, var(--purple-strong) 35%, var(--bg)); margin-top: 5px; }
.lst { width: 84%; display: grid; grid-template-columns: 52px minmax(0, 1fr) auto; gap: .7rem; align-items: center; background: var(--bg); border-radius: 14px; padding: .6rem; box-shadow: 0 2px 10px rgb(0 0 0 / .08); transition: transform .4s var(--ease); }
.lst.o { opacity: .55; transform: scale(.94); margin-top: -.6rem; box-shadow: none; } /* slop-ok: the 2nd listing sits behind the 1st to show a list, not a decorative layer */
.g-card:hover .lst:not(.o) { transform: translateY(-4px); }
.lst img { width: 52px; height: 52px; border-radius: 12px; }
.lst b { display: block; font-size: .9rem; min-height: 1em; } .lst i { display: block; height: 6px; border-radius: 3px; background: var(--rule); margin-top: 6px; } .lst i.s { width: 55%; }
.lst-b { background: var(--purple-strong); color: #fff; font-weight: 700; font-size: .8rem; padding: .35rem .8rem; border-radius: 10px; }
/* proof */
.chk { list-style: none; margin: 1.8rem 0 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.6rem 2.4rem; }
@media (min-width: 800px) { .chk { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.chk li { display: grid; grid-template-columns: 48px minmax(0, 1fr); gap: 1rem; align-items: start; }
.chk svg { width: 48px; height: 48px; padding: 11px; border-radius: 14px; background: var(--soft); fill: none; stroke: var(--purple-strong); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.chk b { display: block; font-size: 1.1rem; }
.chk p { margin: .25rem 0 0; color: var(--graphite); }
.chk a { color: var(--text); font-weight: 700; }
/* calc */
.calc { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2rem; align-items: center; margin-top: 1.6rem; }
@media (min-width: 900px) { .calc { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); } }
.seg { display: flex; gap: .5rem; flex-wrap: wrap; margin: 0 0 1.4rem; }
.seg button { font: inherit; border: 0; border-radius: 12px; padding: .7rem 1rem; min-height: 46px; background: var(--card); color: var(--text); cursor: pointer; transition: transform .15s var(--ease); }
.seg button:active { transform: scale(.96); }
.seg button[aria-pressed="true"] { background: var(--purple-strong); color: #fff; font-weight: 700; }
.calc label { display: block; font-weight: 700; margin-bottom: .5rem; }
.calc input[type=range] { width: 100%; accent-color: var(--purple-strong); height: 32px; }
.price { font-size: 1.5rem; font-weight: 700; font-variant-numeric: tabular-nums; }
.calc .ck { display: flex; gap: .6rem; align-items: center; margin-top: 1rem; font-weight: 400; }
.ck input { width: 22px; height: 22px; accent-color: var(--purple-strong); }
.out { background: var(--card); border-radius: 22px; padding: 1.6rem; }
.out-n { font-size: clamp(3.5rem, 11vw, 6rem); font-weight: 700; letter-spacing: -0.045em; line-height: 1; font-variant-numeric: tabular-nums; margin: 0; display: inline-block; }
.out-n.pop { animation: stpop .3s var(--ease); }
@keyframes stpop { 40% { transform: scale(1.12); } }
.out-l { color: var(--graphite); margin: .5rem 0 1.2rem; }
/* audience */
.au { list-style: none; margin: 1.8rem 0 0; padding: 0; display: grid; gap: 1.3rem; max-width: 760px; }
.au li { display: grid; grid-template-columns: 5.5rem minmax(0, 1fr); gap: .3rem 1rem; align-items: center; }
.au b { font-size: 1.8rem; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; grid-row: span 2; }
.au-bar { height: 12px; border-radius: 6px; background: var(--rule); overflow: hidden; }
.au-bar i { display: block; height: 100%; border-radius: 6px; background: var(--purple-strong); width: var(--w); }
.js .au-bar i { width: 0; transition: width 1s var(--ease); }
.js .au.in .au-bar i { width: var(--w); }
.au li > span:last-child { color: var(--graphite); font-size: .95rem; }

/* cover wall */
.numsec { overflow: hidden; }
.wall { display: grid; gap: 12px; margin: 1.8rem 0 2.6rem; }
.mq { overflow: hidden; }
.mq-t { display: flex; gap: 12px; width: max-content; animation: mq 140s linear infinite; }
.mq + .mq .mq-t { animation-direction: reverse; animation-duration: 160s; }
.wall:hover .mq-t { animation-play-state: paused; }
.mq img { width: 200px; height: 112px; object-fit: cover; border-radius: 12px; display: block; background: var(--rule); transition: transform .3s var(--ease); }
@media (min-width: 900px) { .mq img { width: 240px; height: 135px; } }
.mq a:hover img { transform: scale(1.06) rotate(-1deg); }
@keyframes mq { to { transform: translateX(-50%); } }
.duo { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.2rem; }
@media (min-width: 900px) { .duo { grid-template-columns: minmax(0, .9fr) minmax(0, 1.1fr); } }
.duo-c { background: var(--bg); border-radius: 24px; padding: clamp(1.3rem, 3vw, 2rem); position: relative; overflow: hidden; }
.duo-big { font-size: clamp(4rem, 13vw, 7.5rem); font-weight: 700; letter-spacing: -0.05em; line-height: .95; margin: 0; color: var(--purple-strong); font-variant-numeric: tabular-nums; }
.duo-big.sm { font-size: clamp(2.6rem, 7vw, 4rem); color: var(--text); margin-top: .4rem; }
.duo-l { margin: .7rem 0 0; font-size: 1.05rem; color: var(--graphite); }
.duo-l b { color: var(--text); }
.odo { display: inline-flex; overflow: hidden; height: 1em; line-height: 1; }
.odo .dg { display: inline-block; height: 1em; overflow: hidden; }
.odo .dg span { display: flex; flex-direction: column; transition: transform 1.6s var(--ease); }
.odo .dg span b { display: block; height: 1em; font-weight: 700; }
.world { width: 100%; height: auto; display: block; margin: -.4rem 0 .2rem; }
.wg { stroke: var(--rule); stroke-width: 4.4; stroke-linecap: round; fill: none; }
.wh { stroke: var(--purple-strong); stroke-width: 4.4; stroke-linecap: round; fill: none; transition: opacity 1.4s var(--ease) .3s; }
.js .map:not(.in) .wh { opacity: 0; } /* slop-ok: the reader countries light up, a map state, not a fade-in */
/* track */
.trk { position: relative; margin-top: 2.4rem; --p: 0; }
.trk-line { position: absolute; left: 21px; top: 0; bottom: 0; width: 3px; border-radius: 2px; background: var(--rule); }
.trk-line i { position: absolute; inset: 0 0 auto 0; height: calc(var(--p) * 100%); background: var(--purple-strong); border-radius: 2px; }
.token { position: absolute; left: -4px; top: calc(var(--p) * (100% - 52px)); z-index: 3; width: 52px; height: 52px; border-radius: 16px; background: var(--purple-strong); color: #fff; font-weight: 700; font-size: .68rem; line-height: 1.05; display: grid; place-items: center; text-align: center; box-shadow: 0 4px 14px rgb(0 0 0 / .18); transform: rotate(-6deg); }
.stns { list-style: none; margin: 0; padding: 0 0 0 68px; display: grid; gap: clamp(3.5rem, 9vw, 6.5rem); }
.stn { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.6rem; align-items: center; }
.stn-t > svg { width: 44px; height: 44px; padding: 10px; border-radius: 14px; background: var(--soft); fill: none; stroke: var(--purple-strong); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; display: block; margin-bottom: .7rem; }
.stn-t .rm-where { display: block; color: var(--graphite); }
.stn-t > b { display: block; font-size: clamp(2.6rem, 6vw, 4rem); letter-spacing: -0.04em; line-height: 1; margin: .2rem 0 .5rem; font-variant-numeric: tabular-nums; }
.stn-t p { margin: 0; color: var(--graphite); font-size: 1.05rem; max-width: 34ch; }
.stn-v { position: relative; display: flex; justify-content: center; }
@media (min-width: 960px) {
  .trk-line { left: 50%; margin-left: -1.5px; }
  .token { left: 50%; margin-left: -26px; }
  .stns { padding: 0; }
  .stn { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 7rem; }
  .stn:nth-child(even) .stn-t { order: 2; }
  .stn:nth-child(odd) .stn-t { text-align: right; justify-self: end; }
  .stn:nth-child(odd) .stn-t > svg { margin-left: auto; }
}
.br-f { position: relative; width: 100%; max-width: 520px; background: var(--bg); border-radius: 16px; box-shadow: 0 1px 2px rgb(0 0 0 / .08), 0 8px 24px rgb(0 0 0 / .1); }
.br-b { display: flex; align-items: center; gap: 6px; height: 32px; padding: 0 12px; border-bottom: 2px solid var(--rule); }
.br-b i { width: 10px; height: 10px; border-radius: 50%; background: var(--rule); }
.br-b span { margin-left: 10px; font-size: .75rem; color: var(--graphite); }
.br-s img { display: block; width: 100%; height: auto; border-radius: 0 0 16px 16px; }
.ph-wrap { position: relative; display: flex; justify-content: center; width: 100%; }
.ph-f { position: relative; width: min(280px, 100%); padding: 3.2%; background: #1d1d1f; border-radius: 16.8% / 7.9%; box-shadow: inset 0 0 0 1.5px #48484a, inset 0 0 0 3px #1d1d1f, 0 10px 24px rgb(0 0 0 / .18); box-sizing: border-box; }
.ph-s { position: relative; aspect-ratio: 393 / 852; border-radius: 14.4% / 6.65%; overflow: hidden; background: var(--bg); }
.ph-n { position: absolute; z-index: 3; top: 1.3%; left: 50%; width: 32%; height: 4.35%; transform: translateX(-50%); border-radius: 20px; background: #000; }
.sb { position: absolute; z-index: 2; top: 0; left: 0; right: 0; height: 6.4%; display: flex; align-items: center; justify-content: space-between; padding: 0 7% 0 9%; font-size: .62rem; color: var(--text); background: var(--bg); }
.sb b { font-weight: 700; } .sb svg { width: 24%; height: auto; fill: currentColor; }
.ph-s > img { position: absolute; top: 6.4%; left: 0; width: 100%; height: auto; display: block; }
.ph-f.phmini { width: 70px; box-shadow: inset 0 0 0 1.5px #48484a, 0 6px 14px rgb(0 0 0 / .15); }
.ph-f.phmini .sb { display: none; }
.tick { position: absolute; right: -8px; bottom: -18px; display: flex; gap: .5rem; align-items: center; background: var(--text); color: var(--bg); padding: .6rem .9rem; border-radius: 14px; font-size: .9rem; box-shadow: 0 6px 16px rgb(0 0 0 / .2); }
.tick svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 2; }
.tick b { font-size: 1.2rem; font-variant-numeric: tabular-nums; }
.tick.t2 { right: auto; left: -10px; bottom: 12%; }
.race { position: absolute; left: 0; bottom: -22px; width: 230px; background: var(--bg); border-radius: 16px; padding: .8rem .9rem; box-shadow: 0 6px 18px rgb(0 0 0 / .16); display: grid; gap: .45rem; }
.race span { display: grid; grid-template-columns: 2.4rem minmax(0, 1fr) 2.6rem; gap: .5rem; align-items: center; font-size: .85rem; }
.race i { height: 10px; border-radius: 5px; background: var(--purple-strong); width: var(--w); transition: width 1.2s var(--ease) .2s; }
.race i.o { background: color-mix(in srgb, var(--text) 30%, var(--bg)); }
.race em { font-style: normal; font-weight: 700; font-variant-numeric: tabular-nums; }
.race small { color: var(--graphite); font-size: .75rem; }
.js .stn:not(.in) .race i { width: 0; }
.stamp { position: absolute; right: -10px; top: 18%; width: 112px; height: 112px; color: var(--purple-strong); transform: rotate(-14deg); transition: transform .5s cubic-bezier(.3,1.6,.5,1) .4s; }
.js .stn:not(.in) .stamp { transform: rotate(-14deg) scale(0); }
@media (max-width: 520px) { .stamp { width: 84px; height: 84px; right: -4px; } .race { width: 200px; left: -6px; } }
/* drawn inbox */
.mail-s { position: absolute; inset: 6.4% 0 0 0; padding: 6% 5% 0; overflow: hidden; }
.mail-h { font-size: 1.6rem; font-weight: 700; margin: 0 0 .6rem 4px; }
.mail { list-style: none; margin: 0; padding: 0; display: grid; gap: 2px; }
.mail li { display: grid; grid-template-columns: 44px minmax(0, 1fr); gap: .6rem; padding: .6rem .3rem; border-bottom: 2px solid var(--rule); transition: transform .5s var(--ease) calc(var(--i) * .15s); }
.js .stn:not(.in) .mail li { transform: translateX(110%); }
.mail img { width: 44px; height: 44px; border-radius: 10px; object-fit: cover; }
.mail b { display: flex; justify-content: space-between; font-size: .82rem; }
.mail small { color: var(--graphite); font-weight: 400; }
.mail em { display: block; font-style: normal; font-size: .78rem; font-weight: 700; line-height: 1.25; margin: .1rem 0; }
.mail i { display: block; font-style: normal; font-size: .72rem; color: var(--graphite); line-height: 1.3; }
/* calculator receipts */
.rcpt { display: flex; flex-wrap: wrap; gap: 5px; margin: 0 0 1rem; min-height: 30px; }
.rcpt svg { width: 20px; height: 26px; animation: rin .35s var(--ease) both; }
.rcpt svg path { fill: var(--bg); stroke: var(--purple-strong); stroke-width: 1.6; }
.rcpt svg line { stroke: var(--purple-strong); stroke-width: 1.4; }
.rcpt .more { font-weight: 700; align-self: center; margin-left: .3rem; }
@keyframes rin { from { transform: translateY(-8px) scale(.6); } }
.odds { font-weight: 700; margin: 0 0 1.2rem; }
/* ink numbers */
.ink-s { display: inline-block; vertical-align: -0.12em; overflow: visible; }
.ink-s text { font-family: -apple-system, BlinkMacSystemFont, system-ui, sans-serif; font-size: 100px; font-weight: 700; letter-spacing: -4px; fill: currentColor; stroke: currentColor; stroke-width: 2.4; stroke-dasharray: 900; stroke-dashoffset: 0; }
.ink-s .swipe { fill: none; stroke: var(--purple-strong); stroke-width: 14; stroke-linecap: round; opacity: .28; stroke-dasharray: 1; stroke-dashoffset: 0; }
.js .ink:not(.in) .ink-s text { fill: transparent; stroke-dashoffset: 900; }
.js .ink:not(.in) .ink-s .swipe { stroke-dashoffset: 1; }
.ink .ink-s text { transition: stroke-dashoffset 1.5s cubic-bezier(.6,.1,.3,1), fill .5s ease 1.15s; }
.ink .ink-s .swipe { transition: stroke-dashoffset .6s var(--ease) 1.5s; }
/* MacPaw timeline */
.mp { margin-top: 1.6rem; }
.mp-head { display: flex; gap: 1rem; align-items: center; }
.mp-head img { width: 56px; height: 56px; border-radius: 13px; }
.mp-head p { margin: 0; font-size: 1.15rem; max-width: 46ch; }
.x3 { font-size: 2.6rem; color: var(--purple-strong); margin-right: .3rem; }
.mp-tl { list-style: none; margin: 1.6rem 0 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.2rem; position: relative; }
@media (min-width: 860px) { .mp-tl { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.4rem; } .mp-tl::before { content: ""; position: absolute; left: 6%; right: 6%; top: 34%; height: 3px; background: color-mix(in srgb, var(--purple-strong) 35%, var(--bg)); } } /* slop-ok: 3 steps in time order, not identical cards */
.mp-tl li { position: relative; display: grid; gap: .25rem; background: var(--bg); border-radius: 20px; padding: .8rem .8rem 1.1rem; transition: transform .6s var(--ease) calc(var(--i) * .15s); }
.js .mp:not(.in) .mp-tl li { transform: translateY(24px) rotate(calc((var(--i) - 1) * 3deg)); }
.mp-tl li:nth-child(2) { transform: rotate(-1deg); }
.mp-cv { display: block; aspect-ratio: 16 / 9; border-radius: 14px; overflow: hidden; background: var(--soft); margin-bottom: .5rem; }
.mp-cv img { width: 100%; height: 100%; object-fit: cover; display: block; }
.mp-pb { height: 100%; display: grid; place-items: center; align-content: center; gap: .5rem; }
.mp-pb img { width: 56px; height: 56px; border-radius: 13px; }
.mp-pb b { font-size: 1.1rem; }
.mp-when { color: var(--purple-strong); font-weight: 700; font-size: .9rem; }
.mp-tl li > span:last-child { color: var(--graphite); font-size: .95rem; }
/* mail thread */
.mt { margin-top: 2.4rem; background: var(--bg); border-radius: 18px; box-shadow: 0 1px 2px rgb(0 0 0 / .06), 0 8px 18px rgb(0 0 0 / .08); overflow: hidden; }
.mt-bar { display: flex; align-items: center; gap: 6px; height: 36px; padding: 0 14px; background: var(--card); }
.mt-bar i { width: 11px; height: 11px; border-radius: 50%; background: var(--rule); }
.mt-bar i:nth-child(1) { background: #ff5f57; } .mt-bar i:nth-child(2) { background: #febc2e; } .mt-bar i:nth-child(3) { background: #28c840; }
.mt-bar span { margin-left: 10px; font-size: .8rem; color: var(--graphite); }
.mt-g { display: grid; grid-template-columns: minmax(0, 1fr); }
@media (min-width: 860px) { .mt-g { grid-template-columns: minmax(0, .9fr) minmax(0, 1.1fr); min-height: 340px; } }
.mt-list { display: flex; flex-direction: column; background: var(--card); }

.mt-list button { font: inherit; text-align: left; border: 0; background: transparent; color: var(--text); padding: .8rem 1rem; display: grid; grid-template-columns: 34px minmax(0, 1fr); gap: .7rem; cursor: pointer; border-bottom: 2px solid var(--rule); transition: background .2s; }
.mt-list button[aria-selected="true"] { background: var(--purple-strong); color: #fff; }
.mt-list button[aria-selected="true"] span span { color: #fff; }
.mt-av svg { width: 34px; height: 34px; padding: 8px; border-radius: 10px; background: var(--bg); fill: none; stroke: var(--purple-strong); stroke-width: 2; }
.mt-list b { display: block; font-size: .85rem; }
.mt-list span span { display: block; color: var(--graphite); font-size: .85rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.mt-read { padding: clamp(1.2rem, 4vw, 2.4rem); display: grid; align-content: center; }
.mt-from { color: var(--graphite); margin: 0 0 .6rem; }
.mt-q { margin: 0; font-size: clamp(1.4rem, 3.4vw, 2.1rem); font-weight: 700; line-height: 1.2; letter-spacing: -0.02em; }
.mt-q.swap { animation: mtin .45s var(--ease); }
@keyframes mtin { from { transform: translateY(10px); clip-path: inset(0 0 100% 0); } to { clip-path: inset(0); } }
.mt-note { color: var(--graphite); font-size: .85rem; margin: 1rem 0 0; }
/* dock */
.dock { list-style: none; margin: 1rem 0 0; padding: 10px 14px; display: flex; gap: 8px; align-items: flex-end; width: fit-content; max-width: 100%; overflow-x: auto; background: color-mix(in srgb, var(--text) 8%, var(--bg)); border-radius: 22px; }
.dock li { position: relative; flex: none; --s: 1; transition: transform .12s ease-out; transform: scale(var(--s)); transform-origin: bottom center; margin: 0 calc((var(--s) - 1) * 18px); }
.dock img { width: 48px; height: 48px; border-radius: 11px; display: block; }
.dock .tip { position: absolute; bottom: calc(100% + 8px); left: 50%; transform: translateX(-50%); background: var(--text); color: var(--bg); font-size: .72rem; padding: .25rem .5rem; border-radius: 6px; white-space: nowrap; opacity: 0; pointer-events: none; transition: opacity .15s; }
.dock li:hover .tip, .dock li:focus-within .tip { opacity: 1; }
.js .dock:not(.in) li { transform: translateY(40px); }
.dock li { transition: transform .12s ease-out, margin .12s ease-out; }
/* placement switcher */
.gx { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2rem; margin-top: 1.6rem; align-items: start; }
@media (min-width: 900px) { .gx { grid-template-columns: minmax(0, .8fr) minmax(0, 1.2fr); } }
.gx-tabs { display: grid; gap: .5rem; }
@media (max-width: 899px) { .gx-tabs { grid-template-columns: repeat(2, minmax(0, 1fr)); } .gx-tabs button { flex-direction: column; align-items: flex-start; justify-content: center; gap: .35rem; font-size: .9rem; padding: .7rem .8rem; } }
.gx-tabs button { font: inherit; display: flex; justify-content: space-between; align-items: center; gap: 1rem; text-align: left; border: 0; background: var(--card); color: var(--text); padding: .8rem 1rem; border-radius: 14px; min-height: 52px; cursor: pointer; font-weight: 700; transition: background .2s, transform .15s var(--ease); }
.gx-tabs button:active { transform: scale(.98); }
.gx-tabs button[aria-selected="true"] { background: var(--purple-strong); color: #fff; }
.ptag { position: relative; display: inline-grid; place-items: center; width: 74px; height: 34px; transform-origin: 6px 50%; flex: none; }
.ptag svg { position: absolute; inset: 0; width: 100%; height: 100%; }
.ptag path { fill: var(--bg); stroke: var(--purple-strong); stroke-width: 1.5; }
.ptag circle { fill: var(--purple-strong); }
.ptag b { position: relative; font-size: .82rem; color: var(--purple-strong); padding-left: 8px; }
@media (hover: hover) and (prefers-reduced-motion: no-preference) { .gx-tabs button:hover .ptag { animation: tagswing .9s ease-in-out; } }
@keyframes tagswing { 20% { transform: rotate(14deg); } 45% { transform: rotate(-9deg); } 70% { transform: rotate(5deg); } 100% { transform: rotate(0); } }
.gx-v { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.4rem; align-items: center; }
@media (min-width: 640px) { .gx-v { grid-template-columns: minmax(0, 440px) minmax(0, 1fr); } }
.gx-frames { width: 100%; display: flex; justify-content: center; }
.gx-ph { width: min(300px, 100%); }
.gx-ph[hidden], .gx-br[hidden] { display: none; }
.gx-br { max-width: 440px; }
.gx-bs { position: relative; overflow: hidden; border-radius: 0 0 16px 16px; }
.gx-bs img { display: block; width: 100%; height: auto; }
.gx-br.swap .gx-bs img, .gx-ph.swap .ph-s img { animation: gsw .5s var(--ease); }
.gx-bs .yspot { top: 1.5%; }
.gx-ph.swap .ph-s img { animation: gsw .5s var(--ease); }
@keyframes gsw { 0% { transform: translateY(0); } 30% { transform: translateY(-14%); filter: blur(3px); } 31% { transform: translateY(14%); } 100% { transform: none; filter: none; } }
.yspot { position: absolute; z-index: 1; top: 9%; left: 3%; right: 3%; height: 38%; border: 3px solid var(--purple-strong); border-radius: 12px; pointer-events: none; transition: height .5s var(--ease); }
.yspot b { position: absolute; top: -12px; left: 10px; background: var(--purple-strong); color: #fff; font-size: .7rem; padding: .15rem .5rem; border-radius: 6px; }
.gx-who { font-weight: 700; font-size: 1.2rem; margin: 0 0 .3rem; }
.gx-t p { margin: 0 0 .8rem; }
.gx-t blockquote { margin: 0 0 1rem; font-weight: 700; font-size: 1.1rem; border-left: 4px solid var(--purple-strong); padding-left: .8rem; }
/* flip cards */
.pfx { list-style: none; margin: 1.8rem 0 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 1rem; }
@media (min-width: 700px) { .pfx { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (min-width: 1100px) { .pfx { grid-template-columns: 1.15fr 1fr 1fr 1.15fr; } }
.pfc { font: inherit; color: var(--text); width: 100%; min-height: 150px; border: 0; background: none; padding: 0; cursor: pointer; display: grid; text-align: left; }
.fl-f, .fl-b { grid-area: 1 / 1; border-radius: 20px; padding: 1.3rem; background: var(--bg); transition: transform .22s ease-in .22s, visibility 0s linear .44s; display: grid; align-content: start; gap: .5rem; }
.fl-f { transform: scaleX(1); transition: transform .22s ease-out .22s; }
.fl-b { transform: scaleX(0); visibility: hidden; align-content: center; transition: transform .22s ease-in, visibility 0s linear .22s; }
.pfc[aria-pressed="true"] .fl-f { transform: scaleX(0); transition: transform .22s ease-in; }
.pfc[aria-pressed="true"] .fl-b { transform: scaleX(1); visibility: visible; transition: transform .22s ease-out .22s, visibility 0s linear .22s; }
@media (hover: hover) { .pfc:hover .fl-f { transform: scaleX(0); transition: transform .22s ease-in; } .pfc:hover .fl-b { transform: scaleX(1); visibility: visible; transition: transform .22s ease-out .22s, visibility 0s linear .22s; } }
.fl-f svg { width: 48px; height: 48px; padding: 11px; border-radius: 14px; background: var(--soft); fill: none; stroke: var(--purple-strong); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.fl-f { align-content: space-between; }
.fl-f b { font-size: clamp(1.35rem, 2.4vw, 1.6rem); line-height: 1.15; letter-spacing: -0.015em; }
.fl-f small::after { content: " ↻"; }
@media (max-width: 699px) { .fl-f { grid-template-columns: 48px minmax(0, 1fr); align-content: center; column-gap: 1rem; } .fl-f svg { grid-row: span 2; } }
@media (min-width: 700px) { .pfc { min-height: 230px; } }
.pfx.in li:first-child .fl-f { animation: peek 1.1s var(--ease) .5s; }
@keyframes peek { 30% { transform: scaleX(.82) rotate(-1deg); } 60% { transform: scaleX(1.03); } }
.fl-f small { color: var(--purple-strong); font-weight: 700; }
.fl-b img { width: 100%; height: auto; border-radius: 12px; display: block; }
.fl-b a { color: var(--text); font-weight: 700; }
.fl-b p { margin: 0; color: var(--graphite); }
.fl-b .fq { color: var(--text); font-weight: 700; font-size: 1.15rem; }
.cal-p { width: 86px; display: grid; border-radius: 14px; overflow: hidden; text-align: center; box-shadow: 0 2px 8px rgb(0 0 0 / .12); }
.cal-p i { background: #ff3b30; color: #fff; font-style: normal; font-weight: 700; font-size: .8rem; padding: .2rem; }
.cal-p b { font-size: 2.4rem; background: var(--bg); line-height: 1.3; }
.url { display: block; font-family: -apple-system, BlinkMacSystemFont, system-ui, sans-serif; background: var(--card); padding: .7rem .8rem; border-radius: 10px; font-size: .92rem; word-break: break-all; }
.url mark { background: var(--soft); color: var(--purple-strong); font-weight: 700; padding: 0 .2rem; border-radius: 4px; }
/* boarding pass */
.tkt { position: sticky; top: 90px; display: grid; filter: drop-shadow(0 6px 18px rgb(0 0 0 / .1)); }
.tkt-m, .tkt-s { background: var(--bg); padding: 1.3rem 1.4rem; }
.tkt-m { border-radius: 22px 22px 0 0; position: relative; padding-bottom: 1.6rem; }
.tkt-s { border-radius: 0 0 22px 22px; position: relative; border-top: 3px dashed var(--rule); transition: transform .7s cubic-bezier(.3,.6,.3,1); transform-origin: 0 0; }
.tkt-s::before, .tkt-s::after { content: ""; position: absolute; top: -14px; width: 26px; height: 26px; border-radius: 50%; background: var(--card); }
.tkt-s::before { left: -13px; } .tkt-s::after { right: -13px; }
.tkt.torn .tkt-s { transform: translate(6px, 18px) rotate(4deg); }
.tkt-h { display: flex; align-items: center; gap: .5rem; font-weight: 700; margin: 0 0 1rem; }
.tkt-h img { width: 22px; height: 22px; border-radius: 6px; }
.tkt-h span { margin-left: auto; color: var(--purple-strong); font-size: .8rem; }
.tkt dl { margin: 0; display: grid; grid-template-columns: auto minmax(0, 1fr); gap: .55rem 1rem; }
.tkt dt { color: var(--graphite); font-size: .85rem; align-self: center; }
.tkt dd { margin: 0; font-weight: 700; text-align: right; font-size: 1.05rem; }
.tkt dd.ph { color: var(--graphite); font-weight: 400; }
.stampd { position: absolute; right: 14px; bottom: -18px; z-index: 2; border: 3px solid var(--purple-strong); color: var(--purple-strong); font-weight: 700; font-size: .85rem; padding: .3rem .6rem; border-radius: 10px; transform: rotate(-8deg) scale(0); background: var(--bg); }
.stampd.on { animation: tkstamp .45s cubic-bezier(.3,1.6,.5,1) forwards; }
@keyframes tkstamp { from { transform: rotate(-8deg) scale(2.2); opacity: 0; } to { transform: rotate(-8deg) scale(1); opacity: 1; } }
.tkt .tot { font-size: 2.6rem; font-weight: 700; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; margin: 0 0 .2rem; display: inline-block; }
.tkt .tot.pop { animation: stpop .3s var(--ease); }
.tkt .btn { width: 100%; margin-top: .6rem; }
.tkt .note { color: var(--graphite); font-size: .88rem; margin: .7rem 0 0; }
.tkt .status { color: var(--purple-strong); font-weight: 700; min-height: 1.3em; margin: .5rem 0 0; }
.tkt .alt-l { display: block; text-align: center; margin-top: .7rem; color: var(--text); font-weight: 700; }
/* who reads it */
.devs { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 2rem 1.2rem; margin-top: 2rem; max-width: 1000px; align-items: start; }
@media (min-width: 860px) { .devs { grid-template-columns: 1.2fr .8fr 1.2fr; } }
.devs .env { grid-column: 1 / -1; }
@media (min-width: 860px) { .devs .env { grid-column: auto; } }
.dev { margin: 0; display: grid; gap: .9rem; }
.dv-box { height: 150px; display: flex; align-items: flex-end; justify-content: flex-start; }
@media (min-width: 860px) { .dv-box { height: 190px; } }
.lvl { position: absolute; left: 0; right: 0; bottom: 0; height: var(--v); background: var(--purple-strong); transition: height 1.4s var(--ease) .2s; }
.js .devs:not(.in) .lvl { height: 0; }
.dev .ph-s .lvl { z-index: 1; }
.mbp { width: min(100%, 220px); }
.mbp-lid { position: relative; margin: 0 7%; padding: 2.4% 2.4% 3.2%; background: #1d1d1f; border-radius: 6% 6% 2% 2% / 9% 9% 3% 3%; box-shadow: inset 0 0 0 1.5px #48484a; }
.mbp-scr { position: relative; aspect-ratio: 3024 / 1964; border-radius: 3.5% / 5.4%; overflow: hidden; background: var(--card); }
.mbp-cam { position: absolute; top: 2.4%; left: 50%; width: 11%; height: 6%; transform: translateX(-50%); background: #1d1d1f; border-radius: 0 0 5px 5px; }
.mbp-base { position: relative; height: 9px; background: color-mix(in srgb, var(--text) 22%, var(--bg)); border-radius: 2px 2px 10px 10px / 2px 2px 7px 7px; }
.mbp-base span { position: absolute; top: 0; left: 50%; width: 15%; height: 4px; transform: translateX(-50%); background: color-mix(in srgb, var(--text) 38%, var(--bg)); border-radius: 0 0 5px 5px; }
.envs { gap: 14px; align-items: flex-end; }
.envl { display: grid; gap: .45rem; justify-items: center; width: 46%; max-width: 150px; }
.env-c { position: relative; width: 100%; aspect-ratio: 1.42; border: 2.5px solid var(--text); border-radius: 12px; overflow: hidden; background: var(--card); box-sizing: border-box; }
.env-c svg { position: absolute; inset: 0; width: 100%; height: 100%; z-index: 2; }
.env-c path { fill: none; stroke: var(--text); stroke-width: 2.5; vector-effect: non-scaling-stroke; stroke-linejoin: round; }
.envl.o .lvl { background: color-mix(in srgb, var(--text) 28%, var(--bg)); }
.envl em { font-style: normal; font-weight: 700; font-size: .85rem; }
.dev figcaption { color: var(--graphite); }
.dev figcaption b { display: block; color: var(--text); font-size: clamp(2.2rem, 5vw, 3rem); letter-spacing: -0.03em; line-height: 1.05; margin-bottom: .2rem; }
/* FAQ thread */
.thread { list-style: none; margin: 1.4rem 0 1.6rem; padding: 0; display: grid; gap: .8rem; max-width: 720px; }
.q-b { font: inherit; text-align: left; border: 0; cursor: pointer; background: color-mix(in srgb, var(--text) 10%, var(--bg)); color: var(--text); padding: .8rem 1.1rem; border-radius: 20px 20px 20px 6px; max-width: 86%; font-weight: 700; transition: transform .15s var(--ease); }
.q-b:active { transform: scale(.97); }
.q-b[aria-expanded="true"] { background: color-mix(in srgb, var(--text) 16%, var(--bg)); }
.thread li { display: grid; }
.a-b { justify-self: end; margin: .5rem 0 0; background: var(--purple-strong); color: #fff; padding: .8rem 1.1rem; border-radius: 20px 20px 6px 20px; max-width: 86%; width: fit-content; }
.a-b.typing { width: 64px; height: 38px; position: relative; }
.a-b.typing::after { content: ""; position: absolute; left: 16px; top: 15px; width: 8px; height: 8px; border-radius: 50%; background: #fff; box-shadow: 13px 0 #fff, 26px 0 #fff; animation: dots 1s infinite; } /* slop-ok: an iMessage typing indicator, shown for 0.6 s */
@keyframes dots { 50% { opacity: .35; } }
.st ~ .site-footer, main + .sticky + script + script + .site-footer { margin-top: 0; }
.livestrip { background: var(--purple-strong); color: #fff; padding: .9rem 0; font-size: .92rem; }
.livestrip .wrap { display: flex; flex-wrap: wrap; gap: .4rem 1.6rem; }
.livestrip span:first-child { font-weight: 700; }

.site-header { background: var(--bg) !important; -webkit-backdrop-filter: none !important; backdrop-filter: none !important; } /* slop-ok: solid bar so headings don't show through */
@media (max-width: 899px) { .to-top { display: none !important; } } /* the booking bar already covers this on phones */
/* booking */
.bk { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2rem; margin-top: 1.8rem; align-items: start; }
@media (min-width: 960px) { .bk { grid-template-columns: minmax(0, 1.25fr) minmax(0, .75fr); } }
.opts { display: grid; grid-template-columns: minmax(0, 1fr); gap: .8rem; }
@media (min-width: 640px) { .opts { grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr) minmax(0, 1fr); } }
.opt { font: inherit; text-align: left; color: var(--text); background: var(--bg); border: 0; border-radius: 18px; padding: 1rem; cursor: pointer; display: grid; gap: .3rem; align-content: start; outline: 2px solid transparent; transition: outline-color .2s, transform .15s var(--ease); }
.opt:active { transform: scale(.98); }
.opt[aria-pressed="true"] { outline-color: var(--purple-strong); }
.opt .mini { height: 54px; display: grid; gap: 5px; align-content: center; margin-bottom: .3rem; }
.mini i { display: block; height: 10px; border-radius: 4px; background: var(--rule); }
.mini i.y { background: var(--purple-strong); }
.mini i.w { height: 28px; }
.opt b { font-size: 1.6rem; letter-spacing: -0.02em; }
.opt .on { font-weight: 700; }
.opt small { color: var(--graphite); font-size: .9rem; line-height: 1.35; }
.addon[hidden] { display: none; }
.addon { display: flex; align-items: center; gap: .7rem; margin-top: .9rem; font-weight: 400; }
.addon input { width: 22px; height: 22px; accent-color: var(--purple-strong); }
.fl { display: grid; gap: .9rem; margin-top: 1.4rem; }
.fl label { font-weight: 700; display: grid; gap: .35rem; }
.fl input { font: inherit; padding: .8rem .9rem; border-radius: 12px; border: 0; background: var(--bg); color: var(--text); min-height: 48px; outline: 2px solid var(--rule); }
.fl input:focus { outline-color: var(--purple-strong); }
.days-h { font-weight: 700; margin: 1.4rem 0 .5rem; }
.days { display: grid; grid-auto-flow: column; grid-auto-columns: 74px; gap: .5rem; overflow-x: auto; padding: .2rem .1rem .6rem; scroll-snap-type: x proximity; }
.days button { font: inherit; scroll-snap-align: start; border: 0; border-radius: 14px; background: var(--bg); color: var(--text); padding: .55rem .2rem; cursor: pointer; display: grid; gap: .1rem; justify-items: center; min-height: 72px; transition: transform .15s var(--ease); }
.days button small { color: var(--graphite); font-size: .78rem; }
.days button b { font-size: 1.35rem; font-variant-numeric: tabular-nums; }
.days button:active { transform: scale(.94); }
.days button[aria-pressed="true"] { background: var(--purple-strong); color: #fff; }
.days button[aria-pressed="true"] small { color: #fff; }
.days button:disabled { opacity: .35; cursor: not-allowed; text-decoration: line-through; }
.days.nudge { animation: nudge .4s; }
@keyframes nudge { 25% { transform: translateX(-6px); } 75% { transform: translateX(6px); } }
.sum { background: var(--bg); border-radius: 22px; padding: 1.4rem; position: sticky; top: 90px; }
.sum dl { margin: 0 0 1rem; display: grid; grid-template-columns: auto minmax(0, 1fr); gap: .5rem 1rem; }
.sum dt { color: var(--graphite); }
.sum dd { margin: 0; font-weight: 700; text-align: right; }
.sum dd.ph { color: var(--graphite); font-weight: 400; }
.sum .tot { font-size: 2.6rem; font-weight: 700; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; margin: 0 0 .2rem; display: inline-block; }
.sum .tot.pop { animation: stpop .3s var(--ease); }
.sum .btn { width: 100%; margin-top: .8rem; }
.sum .note { color: var(--graphite); font-size: .9rem; margin: .7rem 0 0; }
.sum .status { color: var(--purple-strong); font-weight: 700; min-height: 1.4em; margin: .5rem 0 0; }
.sum .alt-l { display: block; text-align: center; margin-top: .8rem; color: var(--text); font-weight: 700; }
/* brand partner retainer callout */
.ret-band { margin-top: 2rem; padding: 1.5rem 1.7rem; border-radius: 22px; background: var(--bg); border: 2px solid color-mix(in srgb, var(--purple-strong) 35%, var(--rule)); display: grid; gap: 1rem 1.8rem; align-items: center; }
@media (min-width: 860px) { .ret-band { grid-template-columns: minmax(0, 1fr) auto; } }
.ret-k { display: inline-block; font-size: .8rem; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; color: var(--purple-strong); margin-bottom: .35rem; }
.ret-band h3 { margin: 0 0 .4rem; font-size: clamp(1.3rem, 2.5vw, 1.65rem); letter-spacing: -0.02em; }
.ret-band p { margin: 0; color: var(--graphite); font-size: .96rem; line-height: 1.5; }
.ret-acts { display: grid; gap: .55rem; justify-items: stretch; }
.ret-sub { font-size: .88rem; color: var(--graphite); text-align: center; }
.ret-sub a { color: var(--text); font-weight: 700; }
.faq details { background: var(--card); border-radius: 16px; padding: .4rem 1.2rem; margin-bottom: .7rem; max-width: 760px; }
.faq summary { font-weight: 700; cursor: pointer; font-size: 1.08rem; min-height: 44px; display: flex; align-items: center; }
.faq details p { margin: 0 0 1rem; color: var(--graphite); }
.live { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.4rem; list-style: none; padding: 0; margin: 1.4rem 0 .8rem; }
@media (min-width: 760px) { .live { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
.live b { display: block; font-size: clamp(1.6rem, 4vw, 2.2rem); letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
.live span { color: var(--graphite); font-size: .95rem; }
.src { color: var(--graphite); font-size: .92rem; }
.sticky { position: fixed; left: 12px; right: 12px; bottom: 12px; z-index: 30; display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: .6rem .6rem .6rem 1.1rem; border-radius: 18px; background: var(--text); color: var(--bg); box-shadow: 0 2px 8px rgb(0 0 0 / .2); transform: translateY(140%); transition: transform .25s; }
.sticky.on { transform: none; }
.sticky span { font-weight: 700; font-size: .98rem; }
.sticky a { min-height: 44px; padding: .6rem 1rem; border-radius: 12px; background: var(--purple-strong); color: #fff; font-weight: 700; text-decoration: none; display: inline-flex; align-items: center; }
@media (min-width: 900px) { .sticky { display: none; } }
@media (max-width: 899px) { body { padding-bottom: 76px; } }
@media (prefers-reduced-motion: reduce) { .st *, .sticky { transition: none !important; animation: none !important; } .js .flow::before, .js .flow .rm-n > svg, .js .tally i { transform: none; } .js .au-bar i { width: var(--w); } }
"""

JS = r"""
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var io = 'IntersectionObserver' in window; // slop-ok: used to draw charts and counters once, nothing fades in
  var once = function (sel, fn) {
    var els = document.querySelectorAll(sel);
    if (!io || reduce) { els.forEach(function (e) { e.classList.add('in'); }); return; }
    var ob = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { ob.unobserve(e.target); e.target.classList.add('in'); if (fn) fn(e.target); } }); }, { threshold: .35 }); // slop-ok: draws charts and counters once, nothing fades in
    els.forEach(function (e) { ob.observe(e); });
  };
  /* Ink numbers: each big number is drawn as an outline, filled, then underlined with a marker swipe. */
  var NS = 'http://www.w3.org/2000/svg';
  function inkify(el) {
    var t = el.textContent.trim(), svg = document.createElementNS(NS, 'svg'), tx = document.createElementNS(NS, 'text');
    svg.setAttribute('class', 'ink-s'); svg.setAttribute('aria-hidden', 'true'); tx.textContent = t; svg.appendChild(tx);
    el.setAttribute('aria-label', t); el.textContent = ''; el.appendChild(svg);
    var bb = tx.getBBox(); if (!bb.width) { el.textContent = t; return; }
    svg.setAttribute('viewBox', (bb.x - 3) + ' ' + (bb.y - 3) + ' ' + (bb.width + 6) + ' ' + (bb.height + 6));
    svg.style.width = ((bb.width + 6) / 100) + 'em'; svg.style.height = ((bb.height + 6) / 100) + 'em';
    var sw = document.createElementNS(NS, 'path'); sw.setAttribute('class', 'swipe'); sw.setAttribute('pathLength', '1');
    var y = bb.y + bb.height * .9; sw.setAttribute('d', 'M' + (bb.x + 2) + ' ' + y + ' C' + (bb.x + bb.width * .3) + ' ' + (y - 6) + ' ' + (bb.x + bb.width * .7) + ' ' + (y + 5) + ' ' + (bb.x + bb.width - 2) + ' ' + (y - 3));
    svg.insertBefore(sw, tx);
  }
  if (!reduce) document.querySelectorAll('.ink').forEach(inkify);
  once('.ink'); once('.pfx'); once('.map'); once('.stn'); once('.mp'); once('.devs'); once('.dock');
  /* The "Your app" token follows the reader down the track */
  var trk = document.querySelector('.trk'), ticking = false;
  function prog() { ticking = false; if (!trk) return; var r = trk.getBoundingClientRect(), vh = window.innerHeight; var p = Math.max(0, Math.min(1, (vh * 0.55 - r.top) / r.height)); trk.style.setProperty('--p', p.toFixed(4)); }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(prog); } }, { passive: true }); prog();



  /* Mail thread of sponsor quotes */
  var mtl = document.querySelectorAll('.mt-list button'), mFrom = document.querySelector('.mt-from'), mQ = document.querySelector('.mt-q');
  function showMail(i) {
    mtl.forEach(function (b) { b.setAttribute('aria-selected', b.dataset.i == i ? 'true' : 'false'); });
    mFrom.textContent = MAIL[i].who + ', ' + MAIL[i].app; mQ.textContent = '“' + MAIL[i].q + '”';
    mQ.classList.remove('swap'); void mQ.offsetWidth; mQ.classList.add('swap');
  }
  mtl.forEach(function (b) { b.addEventListener('click', function () { showMail(+b.dataset.i); }); });
  if (mtl.length) showMail(0);

  /* macOS Dock magnification on the sponsor icons */
  var dk = document.querySelector('.dock');
  if (dk && window.matchMedia('(hover: hover)').matches && !reduce) {
    var items = dk.querySelectorAll('li');
    dk.addEventListener('mousemove', function (e) {
      items.forEach(function (li) { var r = li.getBoundingClientRect(), d = Math.abs(e.clientX - (r.left + r.width / 2)); li.style.setProperty('--s', Math.max(1, 1.7 - d / 130).toFixed(3)); });
    });
    dk.addEventListener('mouseleave', function () { items.forEach(function (li) { li.style.setProperty('--s', 1); }); });
  }

  /* Placement switcher */
  var gtb = document.querySelectorAll('.gx-tabs button'), gImg = document.getElementById('gx-img'), gPImg = document.getElementById('gx-pimg'), gPh = document.querySelector('.gx-ph'), gBr = document.querySelector('.gx-br'), gHost = document.getElementById('gx-host');
  function showGal(i) {
    var g = GAL[i];
    gtb.forEach(function (b) { b.setAttribute('aria-selected', b.dataset.i == i ? 'true' : 'false'); });
    var fr = g.ph ? gPh : gBr, im = g.ph ? gPImg : gImg;
    gPh.hidden = !g.ph; gBr.hidden = g.ph; gHost.textContent = g.host;
    fr.classList.remove('swap'); void fr.offsetWidth; fr.classList.add('swap');
    setTimeout(function () { im.src = g.img; im.alt = g.t + ': ' + g.who; }, reduce ? 0 : 160);
    var ys = fr.querySelector('.yspot'); if (ys && g.sp) { ys.style.top = g.sp[0] + '%'; ys.style.height = g.sp[1] + '%'; }
    document.getElementById('gx-who').textContent = g.who; document.getElementById('gx-what').textContent = g.what;
    var q = document.getElementById('gx-q'); q.hidden = !g.q; q.textContent = g.q ? '“' + g.q + '” The developer, after the post ran.' : '';
    var u = document.getElementById('gx-url'); u.href = g.url;
  }
  gtb.forEach(function (b) { b.addEventListener('click', function () { showGal(+b.dataset.i); }); });
  if (gPh) gPh.hidden = true;

  /* Proof flip cards */
  document.querySelectorAll('.pfc').forEach(function (f) { f.addEventListener('click', function (e) { if (e.target.closest('a')) return; f.setAttribute('aria-pressed', f.getAttribute('aria-pressed') === 'true' ? 'false' : 'true'); }); });

  /* FAQ thread: the answer types out after a short "typing" pause */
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
        (function tick() { i = Math.min(txt.length, i + 3); a.textContent = txt.slice(0, i); if (i < txt.length) setTimeout(tick, 12); })();
      }, 650);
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
  segs.forEach(function (b) { b.addEventListener('click', function () {
    segs.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    place = +b.dataset.p; draw(true); pick(b.dataset.k); }); });
  r.addEventListener('input', function () { price = +r.value - 0.01; draw(true); });
  web.addEventListener('change', function () { cut = web.checked ? 0.95 : 0.85; draw(true); });
  draw(false);

  /* Booking, right on this page. Same PayPal links and saved booking as /work-with-me/, so the PayPal return page fills it in. */
  var EMAIL = 'raja@theusefultech.com';
  var PRICE = { top: 400, spot: 200, review: 500 };
  var NICE = { top: '#1 spot in a roundup', spot: 'Featured spot in a roundup', review: 'Dedicated review' };
  var PAY = { top: 'https://www.paypal.com/ncp/payment/PLB-9VYCYVT3YHVS', spot: 'https://www.paypal.com/ncp/payment/PLB-N66ZPEUYJJH7', review: 'https://www.paypal.com/ncp/payment/PLB-Q72ESGPN5WMV' };
  var PAY_NL = 'https://www.paypal.com/ncp/payment/PLB-PLYHJBWS3F3D';
  var BUY = { top: 'med-top', spot: 'med-spot', review: 'med-review' };
  var chosen = 'top', nl = false, day = '', dayIso = '';
  var opts = document.querySelectorAll('.opt'), add = document.getElementById('b-nl'), addRow = document.getElementById('b-nlrow'),
      app = document.getElementById('b-app'), site = document.getElementById('b-site'), days = document.getElementById('b-days'),
      sPlace = document.getElementById('s-place'), sApp = document.getElementById('s-app'), sDay = document.getElementById('s-day'),
      tot = document.getElementById('s-tot'), pay = document.getElementById('b-pay'), payT = document.getElementById('b-payt'),
      mail = document.getElementById('b-mail'), status = document.getElementById('b-status');
  function priceOf() { return PRICE[chosen] + (chosen === 'spot' && nl ? 50 : 0); }
  function link() { return chosen === 'spot' && nl ? PAY_NL : PAY[chosen]; }
  function dd(el, v, ph) { el.textContent = v || ph; el.classList.toggle('ph', !v); }
  function what() { return chosen === 'spot' && nl ? 'the featured spot in a roundup with a newsletter feature ($250)' : 'the ' + NICE[chosen].toLowerCase() + ' ($' + priceOf() + ')'; }
  function body() { return 'Hi Raja,\n\nI\'d like to book ' + what() + ' for ' + (app.value.trim() || '[my app]') + ' (' + (site.value.trim() || '[my website]') + ').' + (day ? ' I\'d like it to go live on ' + day + '.' : '') + '\n\nPlease send the invoice so I can pay and book it.\n\nThanks,'; }
  var last = '';
  function sync() {
    dd(sPlace, NICE[chosen] + (chosen === 'spot' && nl ? ' + newsletter' : ''), '');
    dd(sApp, app.value.trim(), 'Add your app');
    dd(sDay, day, 'Pick a day');
    var stp = document.getElementById('s-stamp'); if (stp && stp.textContent !== day) { stp.textContent = day; stp.classList.remove('on'); if (day) { void stp.offsetWidth; stp.classList.add('on'); } }
    var t = '$' + priceOf(); if (t !== last) { tot.textContent = t; if (last) pop(tot); last = t; }
    addRow.hidden = chosen !== 'spot';
    payT.textContent = 'Pay ' + t + ' and book';
    pay.href = link(); pay.setAttribute('data-buy', BUY[chosen]);
    mail.href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent('Booking The Useful Tech: ' + (app.value.trim() || 'my app')) + '&body=' + encodeURIComponent(body());
  }
  function pick(k) {
    chosen = k;
    opts.forEach(function (o) { o.setAttribute('aria-pressed', o.dataset.k === k ? 'true' : 'false'); });
    segs.forEach(function (x) { x.setAttribute('aria-pressed', x.dataset.k === k ? 'true' : 'false'); });
    place = PRICE[k]; draw(false); sync();
  }
  opts.forEach(function (o) { o.addEventListener('click', function () { pick(o.dataset.k); status.textContent = ''; }); });
  add.addEventListener('change', function () { nl = add.checked; sync(); });
  app.addEventListener('input', sync); site.addEventListener('input', sync);
  /* Go-live days: from 6 days out (the draft takes up to 5), next 28 days, booked days crossed out. */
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
  paint([]);
  fetch('/work-with-me/slots.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (j) {
    var b = (j.booked || []).map(function (x) { return typeof x === 'string' ? x : x.day || x.date; }); if (b.length) { paint(b); if (dayIso) { var s = days.querySelector('[data-iso="' + dayIso + '"]'); if (s && !s.disabled) s.setAttribute('aria-pressed', 'true'); else { day = dayIso = ''; sync(); } } }
  }).catch(function () {});
  days.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b || b.disabled) return;
    days.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    day = b.dataset.txt; dayIso = b.dataset.iso; status.textContent = ''; sync();
  });
  pay.addEventListener('click', function (e) {
    var need = !app.value.trim() ? app : !day ? days : null;
    if (need) {
      e.preventDefault();
      status.textContent = need === app ? 'Add your app name first.' : 'Pick a go-live day first.';
      need.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
      if (need === app) app.focus(); else { days.classList.remove('nudge'); void days.offsetWidth; days.classList.add('nudge'); }
      return;
    }
    var tk = document.querySelector('.tkt'); if (tk && !reduce) { tk.classList.remove('torn'); void tk.offsetWidth; tk.classList.add('torn'); }
    try { localStorage.setItem('tut-booking', JSON.stringify({ what: NICE[chosen] + (chosen === 'spot' && nl ? ' with a newsletter feature' : ''), app: app.value.trim(), link: site.value.trim(), day: day, price: priceOf(), ref: 'stats', at: Date.now() })); } catch (er) {}
  });
  document.querySelectorAll('[data-pick]').forEach(function (a) { a.addEventListener('click', function () { pick(a.dataset.pick); }); });
  sync();

  /* Sticky booking bar on phones, hidden over the hero and the booking form */
  var st = document.querySelector('.sticky'), hero = document.querySelector('.hero'), end = document.getElementById('book');
  if (st && hero && end && io) {
    var seen = { h: true, e: false };
    var lastY = window.scrollY, up = true;
    function sticky() { st.classList.toggle('on', !seen.h && !seen.e && up); }
    window.addEventListener('scroll', function () { var y = window.scrollY; if (Math.abs(y - lastY) > 8) { up = y < lastY; lastY = y; sticky(); } }, { passive: true }); // hides while reading down, back on scroll up, like Safari's own bar
    var ob2 = new IntersectionObserver(function (es) { es.forEach(function (e) { seen[e.target === hero ? 'h' : 'e'] = e.isIntersecting; }); sticky(); }); // slop-ok: shows the booking bar, not a fade-in
    ob2.observe(hero); ob2.observe(end);
  }
})();
"""

# Hand-drawn "#1" sticker for the hero post.
STICKER = ('<svg class="sticker" viewBox="0 0 100 100" aria-hidden="true">'
           '<path d="M50 4 58 14 71 9 74 22 88 24 84 37 95 46 85 55 90 68 77 71 75 85 62 82 53 94 45 84 32 90 28 77 14 75 17 62 6 53 16 44 11 31 24 28 27 15 40 18z" fill="var(--purple-strong)"/>'
           '<text x="50" y="50" text-anchor="middle" font-size="25" font-weight="700" fill="#fff" font-family="-apple-system, BlinkMacSystemFont, system-ui, sans-serif">#1</text>'
           '<text x="50" y="68" text-anchor="middle" font-size="11" font-weight="700" fill="#fff" font-family="-apple-system, BlinkMacSystemFont, system-ui, sans-serif">spot</text></svg>')
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
EX = P['gallery'][1]

head_extra = '<meta name="robots" content="noindex">' if PREVIEW else ''
k0 = -(-400 // (29.99 * 0.85))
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
      <p class="lead">Every post on The Useful Tech is shown about {n(per_r)} times on Medium, lands in {n(subs)} inboxes and goes out in my newsletters. {F.get('sponsorsTotal', F['sponsors'])} apps have booked a spot. Pick yours below and pay in 1 step.</p>
      <div class="hero-cta"><a class="btn" href="{BOOK}">Book a spot, from $200 {ARROW}</a><a class="tlink" href="#gallery">See real sponsored posts</a></div>
    </div>
    <div class="stage" data-visual>
      {STICKER}
      <a class="post" href="{E(EX['url'])}" target="_blank" rel="noopener">
        <img class="post-cv" src="{E(cover(EX['img'], 860, 484))}" alt="Cover of a sponsored roundup on The Useful Tech" width="860" height="484">
        <span class="post-by"><img src="/logo.svg" alt="" width="28" height="28">The Useful Tech</span>
        <span class="post-t">{E(EX['title'])}</span>
        <span class="post-you"><span class="ph">#1</span><span><b>Your app goes here</b><span>Your own section, your screenshots and your link</span></span></span>
      </a>
      <span class="float f1">{ic('feed')}<span><b>{n(per_r)}</b>impressions a post</span></span>
      <span class="float f3">{ic('mail')}<span><b>{n(subs)}</b>inboxes</span></span>
      <span class="float f2">{ic('news')}<span><b>{F['openRate']}</b>newsletter opens</span></span>
    </div>
  </div>
</section>

<section class="sec alt numsec" aria-labelledby="n-h">
  <div class="wrap">
    <h2 id="n-h">{n(len(HITS))} posts past 10,000 views. Here they all are.</h2>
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
        <p class="duo-l">Medium followers. {F['usShare']} of my readers are in the US, then the UK, Australia, Germany and India.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec wrap trk-s" aria-labelledby="fl-h">
  <h2 id="fl-h">1 booking, 5 places your app shows up</h2>
  <p>Scroll down and follow your app.</p>
  <div class="trk">
    <span class="trk-line" aria-hidden="true"><i></i></span>
    <span class="token" aria-hidden="true">Your<br>app</span>
    <ol class="stns">{track}</ol>
  </div>
</section>

<section class="sec alt" id="results" aria-labelledby="r-h">
  <div class="wrap">
    <h2 id="r-h">Sponsors come back, and they write to say why</h2>
    <div class="mp">
      <div class="mp-head"><img src="{E(ST['icon'])}" alt="MacPaw" width="56" height="56"><p><b class="ink x3">3×</b> MacPaw, the makers of CleanMyMac and Setapp, booked 3 times in 4 weeks.</p></div>
      <ol class="mp-tl">{mp_cards}</ol>
    </div>
    <div class="mt" data-visual>
      <div class="mt-bar" aria-hidden="true"><i></i><i></i><i></i><span>Inbox · from sponsors</span></div>
      <div class="mt-g">
        <div class="mt-list" role="tablist" aria-label="Messages from sponsors">{mail_list}</div>
        <div class="mt-read" role="tabpanel" aria-live="polite"><p class="mt-from"></p><blockquote class="mt-q"></blockquote><p class="mt-note">Copied word for word. Names left off.</p></div>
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
        <div class="br-f gx-br"><div class="br-b" aria-hidden="true"><i></i><i></i><i></i><span id="gx-host">medium.com/the-useful-tech</span></div><div class="br-s gx-bs"><img id="gx-img" src="{GT[0][3]}" alt="" width="606" height="785"><span class="yspot" aria-hidden="true"><b>Your spot</b></span></div></div>
        {phone(f'<img id="gx-pimg" src="{GT[4][3]}" alt="" loading="lazy" width="600" height="1191"><span class="yspot" aria-hidden="true"><b>Your spot</b></span>', 'gx-ph')}
      </div>
      <div class="gx-t"><p class="gx-who" id="gx-who">{E(GT[0][4])}</p><p id="gx-what">{E(GT[0][5])}</p><blockquote id="gx-q" hidden></blockquote><a class="tlink" id="gx-url" href="{GT[0][6]}" target="_blank" rel="noopener">Read it live</a></div>
    </div>
  </div>
</section>

<section class="sec alt" aria-labelledby="v-h">
  <div class="wrap">
    <h2 id="v-h">Check every number yourself</h2>
    <ul class="pfx" data-visual>{flip_html}</ul>
  </div>
</section>

<section class="sec wrap" aria-labelledby="c-h">
  <h2 id="c-h">How many sales pay for your spot?</h2>
  <p>Move the slider to your app’s price. Subscriptions pay it back faster, because each one keeps paying.</p>
  <div class="calc" data-visual data-proof="tool">
    <div>
      <div class="seg" role="group" aria-label="Placement">
        <button type="button" data-p="200" data-k="spot" aria-pressed="false">Featured spot $200</button>
        <button type="button" data-p="400" data-k="top" aria-pressed="true">#1 spot $400</button>
        <button type="button" data-p="500" data-k="review" aria-pressed="false">Review $500</button>
      </div>
      <label for="c-price">Your app’s price: <span class="price" id="c-pv">$29.99</span></label>
      <input id="c-price" type="range" min="1" max="100" step="1" value="30">
      <label class="ck"><input id="c-web" type="checkbox"> I sell it on my own site, not the App Store</label>
    </div>
    <div class="out" aria-live="polite">
      <p class="out-n" id="c-n" data-per="{per_r}">{int(k0)}</p>
      <p class="out-l" id="c-line">sales at $29.99 pays for a $400 spot, after Apple's 15% Small Business Program cut.</p>
      <div class="rcpt" id="c-rc" aria-hidden="true"></div>
      <p class="odds" id="c-odds">That’s 1 buyer for every {round(per_r / int(k0)):,} people Medium shows the post to.</p>
      <a class="btn" href="{BOOK}">Book this spot {ARROW}</a>
    </div>
  </div>
</section>

<section class="sec alt" id="book" aria-labelledby="b-h"><div class="wrap">
  <h2 id="b-h">Book your spot now</h2>
  <p>Pick a placement and a go-live day, then pay with PayPal. Your draft arrives within 5 days and nothing goes live until you approve every line.</p>
  <div class="bk">
    <div>
      <div class="opts" role="group" aria-label="Placement">
        <button type="button" class="opt" data-k="spot" aria-pressed="false"><span class="mini" aria-hidden="true"><i></i><i class="y"></i><i></i></span><b>$200</b><span class="on">Featured spot in a roundup</span><small>Your own section with screenshots and your link, plus a permanent listing on The Useful Apps.</small></button>
        <button type="button" class="opt" data-k="top" aria-pressed="true"><span class="mini" aria-hidden="true"><i class="y"></i><i></i><i></i></span><b>$400</b><span class="on">#1 spot in a roundup</span><small>The first app readers meet, a newsletter feature and a permanent listing on The Useful Apps.</small></button>
        <button type="button" class="opt" data-k="review" aria-pressed="false"><span class="mini" aria-hidden="true"><i class="y w"></i><i class="y"></i></span><b>$500</b><span class="on">Dedicated review</span><small>A whole post about your app, a newsletter feature, X and LinkedIn posts, and a permanent listing on The Useful Apps.</small></button>
      </div>
      <label class="addon" id="b-nlrow" hidden><input id="b-nl" type="checkbox"> Add a newsletter feature for $50</label>
      <div class="fl">
        <label>App name<input id="b-app" type="text" autocomplete="off" placeholder="e.g. CleanMyMac"></label>
        <label>App Store or website link<input id="b-site" type="url" autocomplete="url" placeholder="https://"></label>
      </div>
      <p class="days-h" id="days-l">Go-live day</p>
      <div class="days" id="b-days" role="group" aria-labelledby="days-l"></div>
    </div>
    <aside class="tkt" aria-live="polite">
      <div class="tkt-m">
        <p class="tkt-h"><img src="/logo.svg" alt="" width="22" height="22">The Useful Tech <span>Sponsor pass</span></p>
        <dl>
          <dt>Placement</dt><dd id="s-place">#1 spot in a roundup</dd>
          <dt>App</dt><dd id="s-app" class="ph">Add your app</dd>
          <dt>Go-live</dt><dd id="s-day" class="ph">Pick a day</dd>
        </dl>
        <span class="stampd" id="s-stamp" aria-hidden="true"></span>
      </div>
      <div class="tkt-s">
        <p class="tot" id="s-tot">$400</p>
        <a class="btn" id="b-pay" href="https://www.paypal.com/ncp/payment/PLB-9VYCYVT3YHVS" target="_blank" rel="noopener" data-buy="med-top"><span id="b-payt">Pay $400 and book</span> {ARROW}</a>
        <p class="status" id="b-status" role="status"></p>
        <p class="note">The price you see is the price you pay. Card or PayPal balance.</p>
        <a class="alt-l" id="b-mail" href="mailto:raja@theusefultech.com">Rather get an invoice by email?</a>
      </div>
    </aside>
  </div>
  <div class="ret-band">
    <div>
      <span class="ret-k">For funded Apple software brands</span>
      <h3>All-In Brand Partner Retainer · $1,500/mo or $3,600/quarter (Save $900)</h3>
      <p>Own the Sitewide Sponsor Bar, Home Spotlight &amp; Competitor Alternatives Takeover across rival apps on The Useful Apps, plus 4 Friday newsletter features each month and 1 featured Medium roundup placement.</p>
    </div>
    <div class="ret-acts">
      <a class="btn" href="/work-with-me/?spot=retainer#build">Book Brand Partner Retainer {ARROW}</a>
      <span class="ret-sub">Indie maker? See <a href="/apps/developers/#featured">Useful Apps Launch Packs ($249 / $449)</a></span>
    </div>
  </div>
</div></section>

<section class="sec" aria-labelledby="a-h">
  <div class="wrap">
    <h2 id="a-h">Who reads it</h2>
    <p>People who buy Apple apps for themselves. {F['usShare']} are in the United States.</p>
    <div class="devs" data-visual>{devs}</div>
  </div>
</section>

<section class="sec alt faq" aria-labelledby="f-h"><div class="wrap">
  <h2 id="f-h">What sponsors ask before booking</h2>
  <p>Tap a question.</p>
  <ul class="thread">{faq_msgs}</ul>
  <p><a class="btn" href="{BOOK}">Book a spot {ARROW}</a></p>
</div></section>

<div class="livestrip"><div class="wrap"><span>Live numbers, read from Medium on {upd_txt}</span><span>{n(A['followers'])} followers</span><span>{n(subs)} email subscribers</span><span>{imp_m}M impressions</span><span>{F.get('sponsorsTotal', F['sponsors'])} sponsors</span></div></div>

</main>
<div class="sticky"><span>Spots from $200</span><a href="{BOOK}">Book a spot</a></div>
<script>var MAIL = {mail_json}, GAL = {gal_json};</script>
<script>{JS}</script>
"""

foot = open(os.path.join(ROOT, 'contact', 'index.html')).read()
foot = foot[foot.index('<footer'):]
out_dir = os.path.join(ROOT, 'stats', 'preview') if PREVIEW else os.path.join(ROOT, 'stats')
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, 'index.html'), 'w').write(page + foot)
print('wrote', os.path.relpath(out_dir, ROOT) + '/index.html')
