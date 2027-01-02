#!/usr/bin/env python3
"""Refreshes theusefulmedia.com/links (The Useful Tech link in bio). Runs every hour in build-library.yml.

Everything that changes on the page is built here, so it can't freeze again (it did from 2 Nov to 29 Dec 2026,
when Instagram blocked GitHub's servers and nobody noticed):
1. IG      new @theusefultech posts from the posting program's public feed (never from Instagram). Each tile opens what
           the post promised. links/ig-overrides.json can force one: {"CODE": {"url": "...", "label": "..."}}.
2. PROMO   dated cards from links/promos.json. They leave the page by themselves on their "until".
3. APPS    every app marked live in work-with-me/facts.json.
4. LATEST  the newest Medium story and newsletter issue.
5. GUIDES  the paid guides. The Useful Apple Kit replaces 2 of them the hour it goes on sale.
tools/qa/links_check.py checks the live page every night and alerts when a post is missing.
Run from the repo root:  python3 scripts/build_links.py
"""
import html, json, os, re, sys, urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEED = "https://medium.com/feed/the-useful-tech"
PAGE = os.path.join("links", "index.html")
LIB = os.path.join("tech", "library", "library.json")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
UTM = "utm_source=instagram&utm_medium=linkinbio&utm_campaign=tut"


def esc(s):
    return html.escape(s or "", quote=True)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def cdata(s):
    m = re.match(r"\s*<!\[CDATA\[(.*)\]\]>\s*$", s or "", re.S)
    return (m.group(1) if m else html.unescape(s or "")).strip()


def latest_story():
    xml = fetch(FEED)
    item = re.search(r"<item>(.*?)</item>", xml, re.S)
    if not item:
        return None
    it = item.group(1)
    get = lambda tag: cdata((re.search(rf"<{tag}>(.*?)</{tag}>", it, re.S) or [None, ""])[1])
    link = get("link").split("?")[0]
    body = get("content:encoded")
    # member-only stories have no content:encoded, only a short description with the cover
    img = re.search(r'<img[^>]+src="([^"]+)"', body or get("description"))
    when = parsedate_to_datetime(get("pubDate"))
    return {
        "title": get("title"),
        "url": link,
        "image": img.group(1) if img else "",
        "date": when.strftime("%b %-d"),
    }


def latest_issue():
    try:
        issues = json.load(open(LIB))
    except Exception:
        return None
    if not issues:
        return None
    i = issues[0]
    m = re.match(r"(the-useful-find|the-deep-dive|the-useful-five)-(\d+)", i["slug"])
    if m:
        label = m.group(1).replace("-", " ").title() + " #" + m.group(2)
    else:
        label = "Newsletter"
    return {
        "title": i.get("title", ""),
        "url": "https://theusefulmedia.com/tech/library/" + i["slug"] + "/",
        "image": i.get("image") or (f"/tech/library/{i['slug']}/og.jpg" if os.path.exists(f"tech/library/{i['slug']}/og.jpg") else ""),
        "label": label,
        "date": i.get("date_label", "").rsplit(",", 1)[0],
    }


def card(kind, item):
    sep = "&" if "?" in item["url"] else "?"
    url = item["url"] + sep + UTM
    thumb = f'<img src="{esc(item["image"])}" alt="" width="74" height="74" loading="lazy" decoding="async" onerror="this.remove()">' if item.get("image") else ""
    return (
        f'<a class="post" href="{esc(url)}" data-go>'
        f'<span class="post-thumb">{thumb}</span>'
        f'<span class="post-copy">'
        f'<span class="post-title">{esc(item["title"])}</span></span>'
        f'<svg class="arrow" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 12 12 4M6 4h6v6"/></svg></a>'
    )


FEED_POSTS = "https://theusefulmedia.com/pins/tech.xml"  # the posting program's own list: every post of the last 6 days, with its cover
IG_DIR = os.path.join("links", "ig")
SITE = "https://theusefulmedia.com"
GUM = "https://theusefultech.gumroad.com/l/"
NEWSLETTER = (SITE + "/tech/", "Free newsletter")
RULES = [  # first match wins; matched against the lower-cased post id, title and caption
    (("skypane",), ("https://skypane.app/", "Skypane")),
    (("tinystack",), (SITE + "/stack/", "Tinystack")),
    (("unreach",), (SITE + "/unreach/", "Unreach")),
    (("healthage", "health age"), (SITE + "/apps/health-age/", "My Health Age")),
    (("should-i-update",), (SITE + "/apps/should-i-update/", "Should I update?")),
    (("sherlocked",), (SITE + "/apps/sherlocked/", "Sherlocked apps")),
    (("giveaway",), (SITE + "/apps/giveaway/", "App giveaway")),
    (("wristkeeper", "link to join is in my bio", "picks one from my box"), (SITE + "/wristkeeper/from/instagram/", "Wristkeeper")),
    (("textlore",), ("https://textlore.app/", "Textlore")),
    (("useful studio",), (SITE + "/studio/", "Useful Studio")),
    (("the useful apps",), (SITE + "/apps/", "The Useful Apps")),
    (("100 siri ai prompts",), (GUM + "siri-prompts", "100 Siri Prompts")),
    (("iphone setup guide",), (GUM + "iPhone-setup-guide", "iPhone Setup Guide")),
    (("power user fix",), (GUM + "apple-kit", "Useful Apple Kit")),
    (("mac setup guide",), (GUM + "mac-setup-guide", "Mac Setup Guide")),
    (("claude app playbook",), (GUM + "claude-app-playbook", "Claude Playbook")),
    (("app library",), (SITE + "/free/the-useful-tech-app-library/", "Free app library")),
    (("daily ten", "siri ai prompts", "siri prompts", "10 siri"), (SITE + "/free/siri-ai-daily-ten-prompts/", "Free Siri prompts")),
    (("settings checklist",), (SITE + "/free/the-ios-27-settings-checklist/", "Free checklist")),
    (("macos 27 feature list", "macos 27 features list"), (SITE + "/free/everything-new-in-macos-27-the-complete-feature-list/", "Free macOS 27 list")),
    (("ios 27 feature list",), (SITE + "/free/everything-new-in-ios-27-the-complete-feature-list/", "Free iOS 27 list")),
    (("ipad cheat sheet",), (SITE + "/free/ipad-cheat-sheet/", "Free iPad sheet")),
    (("watch face",), (SITE + "/free/apple-watch-face-sheet/", "Free Watch sheet")),
    (("notes features",), (SITE + "/free/25-hidden-apple-notes-features/", "Free Notes guide")),
    (("subscription swap",), (SITE + "/free/the-subscription-swap-sheet/", "Free swap sheet")),
]
# Free pages a comment word sends: the tile opens the same page the reel promised.
FREE_LABELS = {
    "mac-2": "Free Mac checkup", "clean": "3 Mac checks", "lock": "Passcode settings", "night": "Night mode steps",
    "apps": "The 4 real apps", "windows": "Mac window keys", "settings": "4 real settings", "sound": "AirPods EQ steps",
    "real": "3 real apps", "switch": "New iPhone steps", "prices": "All 7 apps", "scams": "Stop scam calls",
    "update": "iOS 27.2 changes", "gift": "8 gift settings", "camera": "Camera settings", "airtag": "AirTag settings",
    "awake": "Mac sleep switch", "texts": "Keep your texts", "lifetime": "License checklist", "bigger": "Bigger text steps",
    "siri2": "Siri settings", "shot": "Clean screenshots", "limit": "Siri AI limits", "parents": "Parent's iPhone",
    "money": "5 money checks", "frame": "Shareshot", "siri": "Free Siri prompts", "pods": "AirPods settings",
    "watch": "Wristkeeper", "trip": "Flight checklist", "kit": "6 Mac apps", "tile": "Mac window keys",
    "mirror": "Mirroring keys", "mac": "New Mac settings",
}
KIT = (GUM + "apple-kit", "Useful Apple Kit")
KIT_REPLACES = ("iphone-power-user-fix",)  # 2 Jan 2027: only the Fix Book is off sale, the Mac guide stays at $39 with the kit inside


def fetch_bytes(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def kit_live():
    """True once The Useful Apple Kit is really on sale (its Gumroad page exists before that, marked unpublished)."""
    try:
        page = html.unescape(fetch(KIT[0]))
    except Exception:
        return False
    return "Apple Kit" in page and '"is_published":false' not in page


def destination(p, overrides, kit=False):
    code = p["code"]
    if code in overrides:
        return overrides[code]["url"], overrides[code].get("label", "Open")
    dm = p.get("dm") or ""
    m = re.search(r"theusefulmedia\.com/free/([a-z0-9-]+)/?$", dm)
    if m and m.group(1) == "key":
        return SITE + "/apps/giveaway/", "App giveaway"
    if m and m.group(1) != "notes":
        return dm, FREE_LABELS.get(m.group(1), "Free guide")
    text = " ".join([p.get("id", ""), p.get("title", ""), p.get("caption", "")]).lower()
    for keys, (url, label) in RULES:
        if any(k in text for k in keys):
            return KIT if kit and url.rsplit("/", 1)[-1] in KIT_REPLACES else (url, label)
    return NEWSLETTER


def new_posts(known):
    """Posts in the feed that the page does not have yet: [{code, id, title, caption, reel, taken}], cover saved."""
    from io import BytesIO
    from PIL import Image, ImageOps
    xml, out = fetch(FEED_POSTS), []
    for it in re.findall(r"<item>(.*?)</item>", xml, re.S):
        get = lambda tag: html.unescape((re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", it, re.S) or [None, ""])[1]).strip()
        pid = get("guid")
        if not re.fullmatch(r"[A-Za-z0-9_-]{6,80}", pid) or pid in known:
            continue
        try:
            im = Image.open(BytesIO(fetch_bytes(f"{SITE}/pins/img/{pid}.jpg"))).convert("RGB")
        except Exception as err:
            print("cover failed", pid, err, file=sys.stderr)
            continue  # tried again next hour
        reel = im.height / im.width > 1.5
        ImageOps.fit(im, (480, 640), Image.LANCZOS, centering=(0.5, 0.12)).save(
            os.path.join(IG_DIR, pid + ".jpg"), "JPEG", quality=80, optimize=True, progressive=True)
        out.append({"code": pid, "id": pid, "title": get("title"), "caption": get("description"), "reel": reel,
                    "taken": int(parsedate_to_datetime(get("pubDate")).timestamp())})
    return out


def ig_block(kit=False):
    """Adds new posts to links/ig-archive.json (so they stay on the page for good) and renders every tile."""
    try:
        overrides = json.load(open(os.path.join("links", "ig-overrides.json")))
    except Exception:
        overrides = {}
    archive_path = os.path.join("links", "ig-archive.json")
    posts = json.load(open(archive_path))
    try:
        posts += new_posts({p.get("id") for p in posts} | {p["code"] for p in posts})
    except Exception as e:
        print("Post feed failed, keeping the grid:", e, file=sys.stderr)
    posts.sort(key=lambda p: p["taken"], reverse=True)
    json.dump(posts, open(archive_path, "w"), indent=1)
    tiles = []
    for i, p in enumerate(posts):
        code = p["code"]
        url, label = destination(p, overrides, kit)
        src_attr = overrides.get(code, {}).get("image") or f"/links/ig/{code}.jpg"
        name = p.get("title") or re.split(r"(?<=[.!?])\s", p["caption"].strip().split("\n")[0], maxsplit=1)[0]
        cls = "tile" if i < 9 else "tile is-old"
        tiles.append(
            f'<a class="{cls}" href="{esc(track(url))}" data-go aria-label="{esc(name[:140])}. Opens {esc(label)}">'
            f'<img src="{esc(src_attr)}" alt="" width="480" height="640" loading="lazy" decoding="async">'
            + ('<svg class="tile-reel" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3.5v9l7.5-4.5z"/></svg>' if p["reel"] else "")
            + f'<span class="tile-label">{esc(label)}</span></a>'
        )
    return "\n".join(tiles)


def track(url, camp="tut"):
    return url + ("&" if "?" in url else "?") + UTM.replace("campaign=tut", "campaign=" + camp)


ARROW = '<svg class="arrow" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 12 12 4M6 4h6v6"/></svg>'


def promo_block():
    """Dated cards from links/promos.json. A card leaves the page by itself when its "until" passes."""
    now, out = datetime.now(timezone.utc), []
    for c in json.load(open(os.path.join("links", "promos.json"))):
        if datetime.fromisoformat(c["until"]) <= now or (c.get("from") and datetime.fromisoformat(c["from"]) > now):
            continue
        out.append(
            f'<a class="card promo" href="{esc(track(c["url"], c["id"]))}" data-until="{esc(c["until"])}" data-go>'
            f'<span class="promo-media"><img src="{esc(c["image"])}" alt="" width="112" height="112" loading="lazy" decoding="async"></span>'
            f'<span><span class="promo-title">{esc(c["title"])}</span><span class="promo-line">{esc(c["line"])}</span>'
            f'<span class="promo-cta">{esc(c["cta"])}{ARROW}</span></span></a>')
    return "\n".join(out)


def row(url, image, name, line, icon=False):
    return (f'<a class="prod" href="{esc(url)}" data-go><span class="prod-thumb{" is-icon" if icon else ""}">'
            f'<img src="{esc(image)}" alt="" width="74" height="74" loading="lazy" decoding="async"></span>'
            f'<span class="prod-copy"><span class="prod-name">{esc(name)}</span><span class="prod-line">{esc(line)}</span></span>{ARROW}</a>')


def apps_block():
    """Every app marked live in work-with-me/facts.json, newest first. No prices here, so nothing goes stale."""
    apps = [a for a in json.load(open(os.path.join("work-with-me", "facts.json")))["apps"] if a.get("status") == "live" and a.get("icon")]
    apps.sort(key=lambda a: a.get("since", ""), reverse=True)
    out = []
    for a in apps:
        url = SITE + "/wristkeeper/from/instagram/" if a["name"] == "Wristkeeper" else a["store"] if a["name"] == "Skypane" else a["page"]
        out.append(row(track(SITE + url if url.startswith("/") else url, "apps"), a["icon"], f'{a["name"]} for {a["platform"]}', a.get("short") or a["line"], True))
    out.append(row(track(SITE + "/studio/", "apps"), "/links/studio-loop.jpg", "Useful Studio for Claude Code", "Type 1 line, get a launch video in your brand.", True))
    return "\n".join(out)


GUIDES = [  # slug, picture, name, line
    ("iPhone-setup-guide", "iphone-setup-guide", "The Ultimate iPhone Setup Guide", "Settings, apps and hidden features, in 89 pages."),
    ("iphone-power-user-fix", "iphone-power-user-fix", "The iPhone Power User Fix Book", "45 fixes for the annoying things stock iOS apps do."),
    ("mac-setup-guide", "mac-setup-guide", "The Mac Setup Guide", "From unboxing to a Mac set up your way in a weekend."),
    ("siri-prompts", "siri-prompts", "100 Siri AI Prompts", "The Siri prompts you will use again and again."),
    ("claude-app-playbook", "claude-app-playbook", "The Claude App Playbook", "Build an iPhone app with Claude in a weekend, no code."),
    ("bdezhud", "everything-bundle", "The Everything Bundle", "Every guide, template and playbook I sell, in 1 purchase."),
]


def guides_block(kit=False):
    items = [g for g in GUIDES if not (kit and g[0] in KIT_REPLACES)]
    if kit and os.path.exists("assets/products/apple-kit.webp"):
        items.insert(0, ("apple-kit", "apple-kit", "The Useful Apple Kit 2027", "Set up your iPhone and Mac properly, with ready-made Shortcuts."))
    return "\n".join(row(track(GUM + s), f"/assets/products/{img}.webp", n, l) for s, img, n, l in items)


def replace_block(page, name, inner):
    start, end = f"<!--{name}:START-->", f"<!--{name}:END-->"
    if start not in page or end not in page:
        sys.exit(f"{name} markers missing in links/index.html")
    block = start + "\n" + inner + "\n" + end
    return re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: block, page, flags=re.S)


def main():
    page = open(PAGE).read()
    kit = kit_live()
    new = replace_block(page, "IG", ig_block(kit))
    new = replace_block(new, "PROMO", promo_block())
    new = replace_block(new, "APPS", apps_block())
    new = replace_block(new, "GUIDES", guides_block(kit))
    try:
        story = latest_story()
    except Exception as e:
        print("Medium feed failed:", e, file=sys.stderr)
        story = None
    issue = latest_issue()
    if story:  # without the feed, keep the block as it was
        new = replace_block(new, "LATEST", "\n".join([card("Latest on Medium", story)] + ([card(issue["label"], issue)] if issue else [])))
    if new != page:
        open(PAGE, "w").write(new)
        print("Updated links page")
    else:
        print("No change")


if __name__ == "__main__":
    main()
