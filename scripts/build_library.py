#!/usr/bin/env python3
"""Builds theusefulmedia.com/tech/library from the published Beehiiv issues.

Reads the public Beehiiv sitemap, pulls each issue page, strips Beehiiv's
markup and ad-network blocks, and writes clean static pages in the site's own
design:
  tech/library/index.html          the library
  tech/library/<slug>/index.html   one page per issue
  tech/issues/...                  forwarding pages for the old URLs
Run from the repo root:  python3 scripts/build_library.py
"""
import html as html_lib
import hashlib, html, json, os, re, sys, time, urllib.request
from datetime import datetime, timezone
from bs4 import BeautifulSoup, NavigableString, Tag

BASE = "https://newsletter.theusefultech.com"
SITE = "https://theusefulmedia.com"
OUT = os.path.join("tech", "library")
OLD = os.path.join("tech", "issues")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"

FORMATS = {
    "The Useful Find": {"key": "find", "day": "Monday", "short": "Useful Find"},
    "The Deep Dive": {"key": "dive", "day": "Wednesday", "short": "Deep Dive"},
    "The Useful Five": {"key": "five", "day": "Friday", "short": "Useful Five"},
}
TITLE_RE = re.compile(r"^\W*\s*(The Useful Find|The Deep Dive|The Useful Five)\s*#\s*0*(\d+)\s*:\s*(.+)$")
EMOJI_RE = re.compile("[0-9#*]\uFE0F?\u20E3|[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u20E3]+")


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xml"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa
            if i == tries - 1:
                raise
            time.sleep(2 + i * 3)


def esc(s):
    return html.escape(s or "", quote=True)


def undash(s, heading=False):
    """Raja never uses em or en dashes. Headings get a colon, body text a comma, ranges become 'to'."""
    if not s:
        return s
    s = re.sub(r"(\d)\s*[\u2013\u2014]\s*(\d)", r"\1 to \2", s)
    s = re.sub(r"\s+[\u2014\u2013]\s+", ": " if heading else ", ", s, count=1) if heading else re.sub(r"\s*[\u2014\u2013]\s*", ", ", s)
    s = re.sub(r"\s*[\u2014\u2013]\s*", ", ", s)
    s = re.sub(r",\s*,", ",", s)
    return s.strip() if s.strip() in (",",) else s


def clean_text(s):
    return undash(re.sub(r"\s+", " ", EMOJI_RE.sub("", s or "")).strip(), heading=True)


def parse_meta(soup, url):
    def meta(prop):
        t = soup.find("meta", attrs={"property": prop}) or soup.find("meta", attrs={"name": prop})
        return t.get("content", "").strip() if t else ""
    raw_title = meta("og:title") or (soup.title.string if soup.title else "")
    raw_title = re.sub(r"[0-9#*]\uFE0F?\u20E3", "", raw_title)
    m = TITLE_RE.match(raw_title.strip())
    if m:
        fmt_name, num, title = m.group(1), int(m.group(2)), clean_text(m.group(3))
        fmt = FORMATS[fmt_name]
        fmt = {**fmt, "name": fmt_name}
    else:
        fmt, num, title = {"key": "extra", "day": "", "short": "Extra", "name": "Extra"}, None, clean_text(raw_title)
    image = meta("og:image")
    has_thumb = bool(image) and "/publication/logo/" not in image
    published = meta("article:published_time")
    try:
        dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
    except Exception:
        dt = datetime.now(timezone.utc)
    slug = url.rstrip("/").split("/p/")[-1]
    return {
        "slug": slug, "url": url, "title": title, "raw_title": raw_title,
        "subtitle": clean_text(meta("og:description")), "image": image if has_thumb else "",
        "format": fmt, "num": num, "date": dt.isoformat(), "date_label": dt.strftime("%b %-d, %Y"),
    }


# ---------- content cleaning ----------
AD_MARKERS = ("_bhiiv=opp", "bhcl_id=", "beehiiv.com/ads", "utm_campaign=ad_network")
KEEP_INLINE = {"a", "strong", "b", "em", "i", "code", "br", "s", "u", "sup", "sub"}


def has_ad(tag):
    for a in tag.find_all("a", href=True):
        if any(mk in a["href"] for mk in AD_MARKERS):
            return True
    return False


def block_kind(tag):
    cls = " ".join(tag.get("class") or [])
    if "imageBlock" in cls or tag.find("img"):
        return "image"
    if tag.find(["h1", "h2", "h3", "h4"]) and len(tag.find_all(True)) <= 6:
        return "heading"
    if not tag.get_text(strip=True) and not tag.find("img"):
        return "empty" if not tag.find("hr") else "break"
    return "other"


# 17 Nov 2026 (Raja, audit #20): a plain App Store or developer link to an app that has a listing on
# The Useful Apps points to that listing instead. Sponsors, Raja's own apps and tracked links (ct=, utm_, ref=)
# keep their own links; the list of eligible apps comes from the Useful Apps build (linkmap.json).
_LINKMAP = None
TRACKED = re.compile(r"[?&](ct|pt|utm_[a-z]+|ref|via|aff|aff_id|irclickid|partner)=", re.I)


def listing_for(href):
    global _LINKMAP
    if _LINKMAP is None:
        _LINKMAP = ({}, {})
        try:
            data = json.loads(fetch(SITE + "/apps/data/linkmap.json"))
            by_id = {i: s for s, v in data.items() for i in v.get("ids", [])}
            by_host = {h: s for s, v in data.items() for h in v.get("hosts", [])}
            _LINKMAP = (by_id, by_host)
        except Exception as e:
            print("linkmap unavailable, keeping original links:", e)
    by_id, by_host = _LINKMAP
    u = html_lib.unescape(href)
    if TRACKED.search(u):
        return None
    m = re.search(r"apps\.apple\.com/.*?id(\d+)", u)
    if m:
        slug = by_id.get(m.group(1))
    else:
        m = re.match(r"https?://(?:www\.)?([^/?#]+)/?(?:[?#].*)?$", u)  # only a bare homepage, not a deep page
        slug = by_host.get(m.group(1).lower()) if m else None
    return f"{SITE}/apps/app/{slug}/" if slug else None


# 4 Dec 2026 (site audit): Beehiiv's own relative links (/subscribe, /login) 404 here, /sponsor/ is an old redirect,
# and links to app pages that were later removed (410) are dead. Returns the fixed href, or "" to keep only the text.
_GONE = {}


def _app_gone(slug):
    if slug not in _GONE:
        try:
            urllib.request.urlopen(urllib.request.Request(f"{SITE}/apps/app/{slug}/", method="HEAD", headers={"User-Agent": UA}), timeout=20)
            _GONE[slug] = False
        except urllib.error.HTTPError as e:
            _GONE[slug] = e.code in (404, 410)
        except Exception:
            _GONE[slug] = False  # network trouble: keep the link
    return _GONE[slug]


def fix_href(href):
    u = html_lib.unescape(href)
    path = re.sub(r"^https?://(?:www\.)?theusefulmedia\.com", "", u)
    if re.match(r"^/(subscribe|login|signup)/?([?#].*)?$", path):
        return "/tech/#join"
    if re.match(r"^/(sponsor|advertise)/?([?#].*)?$", path):
        return SITE + "/work-with-me/"
    m = re.match(r"^/apps/app/([a-z0-9-]+)/?([?#].*)?$", path)
    if m:
        if _app_gone(m.group(1)):
            return ""
    return href


def inline(node):
    out = []
    for c in node.children:
        if isinstance(c, NavigableString):
            t = str(c)
            out.append(esc("-" if t.strip() in ("\u2014", "\u2013") else undash(t, heading=bool(c.find_parent(["h1", "h2", "h3", "h4"])))))
        elif isinstance(c, Tag):
            name = c.name
            inner = inline(c)
            if name == "a" and c.get("href"):
                href = c["href"]
                if "{{" in href:
                    out.append(inner)
                    continue
                href = listing_for(href) or fix_href(href)
                if not href:
                    out.append(inner)
                    continue
                ext = not href.startswith(SITE) and not href.startswith("/")
                out.append(f'<a href="{esc(href)}"' + (' target="_blank" rel="noopener"' if ext else "") + f">{inner}</a>")
            elif name in ("strong", "b"):
                out.append(f"<strong>{inner}</strong>")
            elif name in ("em", "i"):
                out.append(f"<em>{inner}</em>")
            elif name == "code":
                out.append(f"<code>{inner}</code>")
            elif name == "br":
                out.append("<br>")
            elif name in ("s", "u", "sup", "sub"):
                out.append(f"<{name}>{inner}</{name}>")
            else:
                out.append(inner)
    return "".join(out)


def render_block(tag):
    cls = " ".join(tag.get("class") or [])
    parts = []
    if "blockquote" in cls.lower() or tag.find("blockquote"):
        txt = inline(tag.find("blockquote") or tag)
        txt = re.sub(r"^\s*[❝“\"]\s*", "", txt)
        txt = re.sub(r"\s*[“”\"]\s*(&mdash;|—|-)?\s*$", "", txt)
        return f"<blockquote><p>{txt.strip()}</p></blockquote>"
    for el in tag.find_all(["h1", "h2", "h3", "h4", "p", "ul", "ol", "img", "hr", "table", "figcaption", "a"]):
        if el.name == "a":
            if el.find_parent(["p", "li", "h1", "h2", "h3", "h4", "td", "th", "figcaption"]) or not el.get("href") or "{{" in el["href"]:
                continue
            t = clean_text(el.get_text(" ", strip=True))
            if t and not el.find("img"):
                bh = listing_for(el["href"]) or (fix_href(el["href"]) if fix_href(el["href"]) != el["href"] else None)
                parts.append(f'<p class="btn-row"><a class="is-btn" href="{esc(bh or el["href"])}"' + ("" if bh else ' target="_blank" rel="noopener"') + f'>{esc(t)}</a></p>')
            continue
        # only top-most matching elements
        if el.find_parent(["ul", "ol", "table"]) and el.name not in ("ul", "ol", "table"):
            continue
        if el.name in ("ul", "ol") and el.find_parent(["ul", "ol"]):
            continue
        if el.name == "p" and el.find_parent(["li", "td", "th"]):
            continue
        if el.name in ("h1", "h2", "h3", "h4"):
            lvl = {"h1": "h2", "h2": "h2", "h3": "h3", "h4": "h4"}[el.name]
            t = inline(el).strip()
            if t:
                parts.append(f"<{lvl}>{t}</{lvl}>")
        elif el.name == "p":
            t = inline(el).strip()
            if t and t not in ("&nbsp;",):
                parts.append(f"<p>{t}</p>")
        elif el.name in ("ul", "ol"):
            items = []
            for li in el.find_all("li", recursive=False):
                items.append(f"<li>{inline(li).strip()}</li>")
            if items:
                parts.append(f"<{el.name}>{''.join(items)}</{el.name}>")
        elif el.name == "img" and el.get("src"):
            alt = esc(el.get("alt", ""))
            parts.append(f'<figure><img src="{esc(el["src"])}" alt="{alt}" loading="lazy"></figure>')
        elif el.name == "figcaption":
            t = inline(el).strip()
            if t:
                parts.append(f'<p class="caption">{t}</p>')
        elif el.name == "hr":
            parts.append("<hr>")
        elif el.name == "table":
            rows = []
            for tr in el.find_all("tr"):
                cells = "".join(f"<{c.name}>{inline(c).strip()}</{c.name}>" for c in tr.find_all(["td", "th"]))
                rows.append(f"<tr>{cells}</tr>")
            parts.append(f'<div class="table-wrap"><table>{"".join(rows)}</table></div>')
    return "".join(parts)


def extract_content(soup):
    root = soup.find(id="content-blocks")
    doc = root.find(class_="dream-post-content-doc") if root else None
    if not doc:
        return ""
    blocks = [b for b in doc.find_all(recursive=False) if isinstance(b, Tag)]
    drop = set()
    for i, b in enumerate(blocks[:3]):
        t = b.get_text(" ", strip=True)
        if t.lower().startswith("in partnership with"):
            drop.add(i)
        elif "THE USEFUL" in t and ("ISSUE" in t.upper()) and len(t) < 160:
            drop.add(i)  # the email masthead
    ad_idx = [i for i, b in enumerate(blocks) if i not in drop and has_ad(b)]
    if ad_idx:
        # group consecutive ad regions (gap of up to 4 blocks counts as the same ad)
        groups, start, prev = [], ad_idx[0], ad_idx[0]
        for i in ad_idx[1:]:
            if i - prev <= 4:
                prev = i
            else:
                groups.append((start, prev)); start = prev = i
        groups.append((start, prev))
        for s, e in groups:
            while s - 1 >= 0 and block_kind(blocks[s - 1]) in ("heading", "image", "empty") and (s - 1) not in drop:
                s -= 1
                if block_kind(blocks[s]) == "heading":
                    break
            while e + 1 < len(blocks) and block_kind(blocks[e + 1]) == "empty":
                e += 1
            drop.update(range(s, e + 1))
    out = []
    for i, b in enumerate(blocks):
        if i in drop:
            continue
        cls = " ".join(b.get("class") or [])
        kind = block_kind(b)
        if kind == "empty":
            if b.find("hr") or (not b.get_text(strip=True) and not b.find(["p", "img"])):
                out.append("<hr>")
            continue
        if "_1gqvddm0" in cls:
            inner = render_block(b)
            if inner:
                out.append(f'<aside class="callout">{inner}</aside>')
            continue
        r = render_block(b)
        if r:
            out.append(r)
    body = "".join(out)
    body = re.sub(r"(<hr>\s*){2,}", "<hr>", body)
    body = re.sub(r"^(<hr>)+|(<hr>)+$", "", body)
    body = re.sub(r"\{\{[^}]+\}\}", "", body)
    return body


# ---------- page templates ----------
HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>try{{var t=localStorage.getItem("tumc-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{original}">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="The Useful Tech">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FAFAF8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/tech/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/tech/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/space-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/styles.css">
<link rel="stylesheet" href="/tech/tech.css">
<link rel="stylesheet" href="/tech/library/library.css">
<script src="/assets/site.js" defer></script>
<script src="/tech/tech.js?v=20261210" defer></script>
{extra_head}
</head>
<body class="nl is-{bodyclass}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/tech/" aria-label="The Useful Tech newsletter"><img class="mark" src="/logo.svg" alt="" width="28" height="28" style="width:28px;height:28px;border-radius:7px"><span class="brand-name">The Useful Tech</span></a>
    <div class="header-end">
      <a class="is-head-link" href="/tech/library/">Past issues</a>
      <a class="is-head-cta" href="/tech/#join" data-subscribe data-source="issue">Subscribe<span class="cta-x"> free</span></a>
      <button class="theme-toggle" type="button" data-mode="system" aria-label="Colour theme: match your device" data-cursor="Theme">
        <svg class="t-system" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path class="half" d="M12 4a8 8 0 0 1 0 16z"/></svg>
        <svg class="t-light" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><g class="rays"><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></g></svg>
        <svg class="t-dark" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>
      </button>
    </div>
  </div>
</header>
<main id="main">
"""

FOOT = """</main>
<footer class="nl-footer">
  <div class="wrap">
    <span>&copy; {year} The Useful Media Co. Chennai, India.</span>
    <nav aria-label="Footer"><a href="/tech/">Subscribe</a><a href="/tech/library/">Past issues</a><a href="/">theusefulmedia.com</a></nav>
  </div>
</footer>
<div class="progress" aria-hidden="true"></div>
<div class="toast" role="status" aria-live="polite"></div>
</body>
</html>
"""


def signup_form(idx):
    return f"""<div class="signup">
      <form class="signup-form" data-signup novalidate>
        <label class="visually-hidden" for="email-{idx}">Email address</label>
        <input id="email-{idx}" type="email" name="email" inputmode="email" autocomplete="email" autocapitalize="off" spellcheck="false" placeholder="you@email.com" required>
        <input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
        <button type="submit"><span class="btn-label">Send me the next issue</span></button>
      </form>
      <div class="signup-msg" aria-live="polite"></div>
      <div class="ts-slot"></div>
    </div>"""


GLYPH = {
    "find": '<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="27" cy="27" r="15" fill="none" stroke="currentColor" stroke-width="6"/><path d="M38 38l13 13" stroke="currentColor" stroke-width="7" stroke-linecap="round"/></svg>',
    "dive": '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M10 18h44M14 30h36M18 42h28M24 54h16" stroke="currentColor" stroke-width="6" stroke-linecap="round"/></svg>',
    "five": '<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="16" cy="22" r="6" fill="currentColor"/><circle cx="32" cy="22" r="6" fill="currentColor"/><circle cx="48" cy="22" r="6" fill="currentColor"/><circle cx="24" cy="42" r="6" fill="currentColor"/><circle cx="40" cy="42" r="6" fill="currentColor"/></svg>',
    "extra": '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M32 8l6 18 18 6-18 6-6 18-6-18-18-6 18-6z" fill="currentColor"/></svg>',
}


def thumb(issue, size="card"):
    k = issue["format"]["key"]
    if issue["image"]:
        return f'<img src="{esc(issue["image"])}" alt="" loading="lazy" width="1200" height="630">'
    # 24 Nov 2026 (visual check): the made cover (scripts/make_issue_covers.py) before the plain glyph
    if os.path.exists(os.path.join(OUT, issue["slug"], "og.jpg")):
        return f'<img src="/tech/library/{esc(issue["slug"])}/og.jpg" alt="" loading="lazy" width="1200" height="630">'
    return f'<span class="thumb-fallback f-{k}" data-visual>{GLYPH[k]}</span>'


def label(issue):
    f = issue["format"]
    n = f" #{issue['num']:03d}" if issue["num"] else ""
    return f'<span class="fmt f-{f["key"]}">{esc(f["short"])}{n}</span>'


def card(issue, featured=False):
    k = issue["format"]["key"]
    cls = "issue-card is-featured" if featured else "issue-card"
    search = esc((issue["title"] + " " + issue["subtitle"]).lower())
    return f"""<a class="{cls}" href="/tech/library/{esc(issue['slug'])}/" data-format="{k}" data-search="{search}">
      <span class="ic-thumb">{thumb(issue)}</span>
      <span class="ic-body">
        <span class="ic-meta">{label(issue)}<span class="ic-date">{esc(issue['date_label'])}</span></span>
        <span class="ic-title">{esc(issue['title'])}</span>
        <span class="ic-sub">{esc(issue['subtitle'])}</span>
      </span>
    </a>"""


def build_archive(issues):
    count = len(issues)
    head = HEAD.format(title=f"{count} Apple and AI fixes you can use today | The Useful Tech past issues", desc=f"Every issue of The Useful Tech in one library: {count} hidden iPhone, Mac and AI features, with a new one every Monday, Wednesday and Friday.",
                       canonical=f"{SITE}/tech/library/", original=f"{SITE}/tech/library/", ogtype="website", image=f"{SITE}/tech/og.png", extra_head="", bodyclass="library")
    featured = card(issues[0], True) if issues else ""
    cards = "\n".join(card(i) for i in issues[1:])
    counts = {k: sum(1 for i in issues if i["format"]["key"] == k) for k in ("find", "dive", "five")}
    body = f"""
<section class="ar-hero wrap" aria-labelledby="ar-title">
  <div class="ar-hero-copy">
    <h1 id="ar-title">{count} Apple and AI fixes you can use today</h1>
    <p class="ar-lede">Every issue of The Useful Tech, free to read. A new one lands every Monday, Wednesday and Friday.</p>
  </div>
  <div class="ar-signup" id="join">
    <p class="ar-signup-k">Get the next one in your inbox</p>
    {signup_form('ar')}
  </div>
</section>

<section class="wrap ar-latest" aria-label="Latest issue">
  {featured}
</section>

<section class="wrap ar-list" aria-labelledby="ar-list-title">
  <div class="ar-bar">
    <h2 id="ar-list-title" class="visually-hidden">The library</h2>
    <div class="ar-tabs" role="tablist" aria-label="Filter by format">
      <button class="ar-tab is-on" type="button" data-filter="all" role="tab" aria-selected="true">All <span>{count}</span></button>
      <button class="ar-tab" type="button" data-filter="find" role="tab" aria-selected="false">Useful Find <span>{counts['find']}</span></button>
      <button class="ar-tab" type="button" data-filter="dive" role="tab" aria-selected="false">Deep Dive <span>{counts['dive']}</span></button>
      <button class="ar-tab" type="button" data-filter="five" role="tab" aria-selected="false">Useful Five <span>{counts['five']}</span></button>
    </div>
    <label class="ar-search"><span class="visually-hidden">Search past issues</span><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg><input type="search" placeholder="Search past issues" data-search-input></label>
  </div>
  <div class="ar-grid" data-grid>
{cards}
  </div>
  <p class="ar-more"><button class="ar-more-b" type="button" data-more hidden>Show all {count} issues</button></p>
  <p class="ar-empty" data-empty hidden>No past issue matches that search.</p>
</section>
<script src="/tech/library/library.js" defer></script>
"""
    return head + body + FOOT.format(year=datetime.now().year)


# ---------- SEO length caps (audit, 28 Oct 2026) ----------
def cap(s, n):
    s = (s or "").strip()
    if len(s) <= n:
        return s
    cut = s[:n - 3].rsplit(" ", 1)[0].rstrip(",;:.")
    return cut + "..."


def first_text(content, n=200):
    """First real paragraph of an issue, skipping the header callouts and greeting."""
    soup = BeautifulSoup(content, "lxml")
    for p in soup.find_all("p"):
        if p.find_parent("aside"):
            continue
        t = EMOJI_RE.sub("", p.get_text(" ", strip=True)).strip()
        if len(t) < 40 or t.isupper() or t.upper().startswith("HEY"):
            continue
        return t[:n]
    return ""


def page_title(title):
    # 4 Dec 2026 (site audit): never cut a title with "...", and always start with a capital letter
    title = title[:1].upper() + title[1:] if title and not re.match(r"[a-z]+[A-Z]", title) else title  # keeps iOS, iPhone, macOS
    full = f"{title} | The Useful Tech"
    return full if len(full) <= 60 else title


def page_desc(issue, content):
    d = issue["subtitle"] or issue["title"]
    if len(d) < 70:
        extra = first_text(content, 220)
        if extra and extra not in d:
            d = (d.rstrip(".") + ". " + extra) if d else extra
    return cap(d, 155)


def og_image(issue, content):
    """Beehiiv thumbnail, else a cover made by scripts/make_issue_covers.py, else the generic card."""
    if issue["image"]:
        return issue["image"]
    if os.path.exists(os.path.join(OUT, issue["slug"], "og.jpg")):
        return f"{SITE}/tech/library/{issue['slug']}/og.jpg"
    return f"{SITE}/tech/og.png"


# Small wording fixes for archived issues (anti-slop list)
REWRITES = {
    "Here&#x27;s how to build three that quietly save you time every day.": "Build these 3 and they save you time every day.",
}


def build_tech_page(issues):
    """Keep the /tech/ inbox and the 3 format cards on the latest issue of each series."""
    path = os.path.join("tech", "index.html")
    if not os.path.exists(path):
        return
    page = open(path, encoding="utf-8").read()
    latest = {}
    for it in issues:
        k = it["format"].get("key")
        if k in ("find", "dive", "five") and k not in latest:
            latest[k] = it
    def clean_hero(t):
        return re.sub(r"\s+this (?:Cyber Monday|Black Friday)\b", "", t or "", flags=re.I)

    for k, it in latest.items():
        num = f"#{it['num']:03d}" if it.get("num") else ""
        htitle = clean_hero(it["title"])
        page = re.sub(rf'(<span class="tag" data-latest="{k}">)[^<]*(</span>)', lambda m: m.group(1) + num + m.group(2), page)
        page = re.sub(rf'(<p class="recent" data-latest="{k}"><span>Recent one</span>)<a[^>]*>.*?</a>',
                      lambda m: m.group(1) + f'<a href="/tech/library/{esc(it["slug"])}/">{esc(htitle)}</a>', page, flags=re.S)
        page = re.sub(rf'(<span class="mail-subj" data-latest="{k}">)[^<]*(</span>)', lambda m: m.group(1) + esc(htitle) + m.group(2), page)
        page = re.sub(rf'(<span class="mail-prev" data-latest="{k}">)[^<]*(</span>)', lambda m: m.group(1) + esc(cap(it["subtitle"], 90)) + m.group(2), page)
    open(path, "w", encoding="utf-8").write(page)
    # Home hero inbox (18 Nov 2026): same latest issue per series, with its link and thumbnail
    if os.path.exists("index.html"):
        home = open("index.html", encoding="utf-8").read()
        for k, it in latest.items():
            htitle = clean_hero(it["title"])
            home = re.sub(rf'(<span class="mail-subj" data-latest="{k}">)[^<]*(</span>)', lambda m: m.group(1) + esc(htitle) + m.group(2), home)
            home = re.sub(rf'href="[^"]*"( data-latest-link="{k}")', lambda m: f'href="/tech/library/{esc(it["slug"])}/"' + m.group(1), home)
            if it.get("image"):
                thumb = re.sub(r"width=\d+", "width=200", it["image"])
                home = re.sub(rf'src="[^"]*"((?: [a-z-]+="[^"]*")*? data-latest-img="{k}")', lambda m: f'src="{esc(thumb)}"' + m.group(1), home)
        open("index.html", "w", encoding="utf-8").write(home)


# 10 Dec 2026 (Raja "A", L-105): hand-set title, description and an answer block for issues Google sends search traffic to
OVR_PATH = os.path.join(OUT, "overrides.json")
OVR = json.load(open(OVR_PATH, encoding="utf-8")) if os.path.exists(OVR_PATH) else {}


def override_block(o):
    """The answer block at the top of an issue page: lead line, numbered feature list, the free download."""
    if not o.get("list"):
        return ""
    items = "".join(f'<li><b>{esc(n)}</b><span>{esc(t)}</span>{f"<small>{esc(w)}</small>" if w else ""}</li>' for n, t, w in o["list"])
    more = ""
    if o.get("more"):
        more = ' <a class="ov-more" href="%s">%s</a>' % (esc(o["more"][1]), esc(o["more"][0]))
    cta = '<p class="ov-cta"><a class="btn" href="%s">%s</a>%s</p>' % (esc(o["cta"][1]), esc(o["cta"][0]), more) if o.get("cta") else ""
    src = '<p class="ov-src">%s</p>' % esc(o["src"]) if o.get("src") else ""
    return f"""<section class="ov-ans" aria-labelledby="ov-h" data-visual>
    <p class="ov-lead">{esc(o.get("lead", ""))}</p>
    <h2 id="ov-h">{esc(o.get("listH", ""))}</h2>
    <ol class="ov-list">{items}</ol>
    {cta}
    {src}
  </section>"""


def related_block(o):
    """10 Dec 2026 (L-105): "Read next" links from an issue to related issues (internal links for pages Google crawled but skipped)."""
    if not o.get("related"):
        return ""
    items = "".join('<li><a href="%s">%s</a></li>' % (esc(u), esc(t)) for t, u in o["related"])
    return '<aside class="ov-rel" aria-label="Read next"><h2>Read next</h2><ul>%s</ul></aside>' % items


def build_issue(issue, content, prev_i, next_i):
    ovr = OVR.get(issue["slug"], {})
    desc = ovr.get("desc") or page_desc(issue, content)
    img = og_image(issue, content)
    ld = {
        "@context": "https://schema.org", "@type": "Article", "headline": issue["title"], "description": desc,
        "datePublished": issue["date"], "image": img,
        "author": {"@type": "Person", "name": "Raja"}, "publisher": {"@type": "Organization", "name": "The Useful Media Co"},
        "mainEntityOfPage": f"{SITE}/tech/library/{issue['slug']}/",
    }
    extra = f'<script type="application/ld+json">{json.dumps(ld)}</script>'
    if ovr.get("h1"):
        ld["headline"] = ovr["h1"]
        extra = f'<script type="application/ld+json">{json.dumps(ld)}</script>'
    head = HEAD.format(title=esc(ovr.get("title") or page_title(issue['title'])), desc=esc(desc), canonical=f"{SITE}/tech/library/{issue['slug']}/",
                       original=esc(issue["url"]),  # 1 Jan 2027 (L-978, Raja "A" 15:34 IST): tell Google the newsletter page is the original
                       ogtype="article", image=esc(img), extra_head=extra, bodyclass="issue")
    # 19 Nov 2026 (visual rule): issues without a Beehiiv thumbnail show their made cover (scripts/make_issue_covers.py)
    hero_img = f'<figure class="is-hero-img">{thumb(issue)}</figure>' if issue["image"] else (f'<figure class="is-hero-img"><img src="/tech/library/{esc(issue["slug"])}/og.jpg" alt="{esc(issue["title"])}" width="1200" height="630" fetchpriority="high"></figure>' if os.path.exists(os.path.join(OUT, issue["slug"], "og.jpg")) else "")
    nav = []
    if next_i:
        nav.append(f'<a class="is-nav-card" href="/tech/library/{esc(next_i["slug"])}/"><span class="is-nav-k">Newer</span><span class="is-nav-t">{esc(next_i["title"])}</span></a>')
    if prev_i:
        nav.append(f'<a class="is-nav-card is-older" href="/tech/library/{esc(prev_i["slug"])}/"><span class="is-nav-k">Older</span><span class="is-nav-t">{esc(prev_i["title"])}</span></a>')
    day = issue["format"].get("day")
    body = f"""
<article class="is-article wrap">
  <header class="is-head">
    <p class="is-meta">{label(issue)}<span class="ic-date">{esc(issue['date_label'])}</span></p>
    <h1>{esc(ovr.get("h1") or issue['title'])}</h1>
    {f'<p class="is-sub">{esc(ovr.get("sub") or issue["subtitle"])}</p>' if (ovr.get("sub") or issue['subtitle']) else ''}
  </header>
  {override_block(ovr)}
  {hero_img}
  <div class="is-body">
{content}
  </div>
  {related_block(ovr)}
</article>

<section class="wrap is-cta" aria-labelledby="is-cta-title">
  <div class="nl-cta">
    <h2 id="is-cta-title">Get the next issue in your inbox</h2>
    {signup_form('is')}
    <p class="nl-cta-note">Free. Monday, Wednesday and Friday. Unsubscribe in one click.</p>
  </div>
</section>

<nav class="wrap is-nav" aria-label="More past issues">
  {''.join(nav)}
  <a class="is-all" href="/tech/library/">All past issues</a>
</nav>
"""
    return head + body + FOOT.format(year=datetime.now().year)


FORWARD = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved to past issues</title>
<link rel="canonical" href="{url}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={url}">
<script>location.replace("{url}")</script></head><body><p><a href="{url}">Continue to past issues</a></p></body></html>"""


def write_forwards(issues):
    """The library first launched at /tech/issues. Keep those URLs forwarding."""
    os.makedirs(OLD, exist_ok=True)
    with open(os.path.join(OLD, "index.html"), "w") as f:
        f.write(FORWARD.format(url="/tech/library/"))
    for it in issues:
        d = os.path.join(OLD, it["slug"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w") as f:
            f.write(FORWARD.format(url=f"/tech/library/{it['slug']}/"))
    for fn in ("issues.css", "issues.js", "issues.json"):
        p = os.path.join(OLD, fn)
        if os.path.exists(p):
            os.remove(p)


# 27 Dec 2026 (L-966): Cowork Mastery is off sale. Old issues that plugged it show the Claude Automations Starter Pack instead,
# so no page links to a product nobody can buy (gumroad_check.py alerts on those). Text after the button stays.
AUTOMATIONS_PLUG = ('<p><strong>10 jobs to hand to Claude</strong></p><p>The <strong>Claude Automations Starter Pack</strong> has 10 everyday jobs to paste in, '
                    'from the inbox brief to receipts. It is $29.</p><p class="btn-row"><a class="is-btn" href="https://theusefultech.gumroad.com/l/claude-automations" '
                    'target="_blank" rel="noopener">Get the Starter Pack</a></p>')


def swap_retired(content):
    def one(m):
        head, inner = m.group(1), m.group(2)
        if "gumroad.com/l/cowork-mastery-guide" not in inner:
            return m.group(0)
        tail = re.split(r'<p class="btn-row"><a[^>]*cowork-mastery-guide.*?</p>', inner, maxsplit=1, flags=re.S)
        return head + AUTOMATIONS_PLUG + (tail[1] if len(tail) > 1 else "") + "</aside>"
    return re.sub(r'(<aside class="callout[^"]*">)(.*?)</aside>', one, content, flags=re.S)


def main():
    try:
        sm = fetch(f"{BASE}/sitemap.xml")
    except Exception as e:
        # Beehiiv occasionally 404s or times out on the sitemap. Keep the
        # current library as-is and let the next scheduled run rebuild it.
        print(f"::warning::Sitemap unavailable ({e}); keeping existing library", file=sys.stderr)
        sys.exit(0)
    urls = re.findall(r"<loc>(https?://[^<]+/p/[^<]+)</loc>", sm)
    urls = list(dict.fromkeys(urls))
    print(f"{len(urls)} issues in sitemap")
    issues, contents = [], {}
    for u in urls:
        try:
            soup = BeautifulSoup(fetch(u), "lxml")
        except Exception as e:
            print("skip", u, e, file=sys.stderr)
            continue
        meta = parse_meta(soup, u)
        content = extract_content(soup)
        if not content:
            print("no content", u, file=sys.stderr)
            continue
        for a, b in REWRITES.items():
            content = content.replace(a, b)
        content = swap_retired(content)
        issues.append(meta)
        contents[meta["slug"]] = content
        time.sleep(0.4)
    if len(issues) < max(3, len(urls) // 2):
        sys.exit(f"Only {len(issues)} of {len(urls)} issues fetched; not overwriting the archive.")
    issues.sort(key=lambda i: i["date"], reverse=True)
    os.makedirs(OUT, exist_ok=True)
    keep = set()
    for idx, it in enumerate(issues):
        newer = issues[idx - 1] if idx > 0 else None
        older = issues[idx + 1] if idx + 1 < len(issues) else None
        d = os.path.join(OUT, it["slug"])
        os.makedirs(d, exist_ok=True)
        keep.add(it["slug"])
        with open(os.path.join(d, "index.html"), "w") as f:
            f.write(build_issue(it, contents[it["slug"]], older, newer))
    with open(os.path.join(OUT, "index.html"), "w") as f:
        f.write(build_archive(issues))
    with open(os.path.join(OUT, "library.json"), "w") as f:
        json.dump([{k: v for k, v in i.items() if k != "raw_title"} for i in issues], f, indent=1)
    # remove pages for issues that no longer exist on Beehiiv
    for name in os.listdir(OUT):
        p = os.path.join(OUT, name)
        if os.path.isdir(p) and name not in keep:
            for fn in os.listdir(p):
                os.remove(os.path.join(p, fn))
            os.rmdir(p)
    write_forwards(issues)
    build_tech_page(issues)
    print(f"Built {len(issues)} library pages")
    # 24 Nov 2026 (visual check): app cards, number and topic tiles, shorter paragraphs on every issue page
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import issue_visuals; issue_visuals.run()
    import setapp_trial; setapp_trial.run()  # 31 Dec 2026: Setapp only has the 7-day trial from 1 Jan 2027


if __name__ == "__main__":
    main()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import site_chrome; site_chrome.run()
