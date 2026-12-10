#!/usr/bin/env python3
"""Book tour radar (plans/library-now.md, Raja "A", 10 Dec 2026). Free: no Claude, no API credit.

Reads the RSS feeds of about 40 interview podcasts, finds the books guests are touring ("author of the new book X"),
and keeps a book only when Open Library AND Apple Books both say it came out in 2025 or 2026 (and Google Books, when it
answers, agrees) and none of them calls it fiction. Unsure = left out. Writes library/data/radar.json for the new-book pages, This Week, the monthly page and
the Awards.

Runs in GitHub Actions (library-radar.yml). Open Library and Google Books are not reachable from Claude's sandbox.
  python3 scripts/library_radar.py              incremental (last 21 days of episodes)
  python3 scripts/library_radar.py --since 2025-11-12   backfill
  python3 scripts/library_radar.py --dry        extract only, print candidates, no lookups
"""
import json, os, re, sys, time, html, datetime, unicodedata, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "library", "data", "radar.json")
SHOWS_CACHE = os.path.join(ROOT, "library", "data", "radar_shows.json")
UA = {"user-agent": "Mozilla/5.0 (useful-library radar; theusefulmedia.com/library/)"}

# Interview shows where nonfiction authors tour new books. Name = Apple Podcasts search term.
SHOWS = [
    "The Diary Of A CEO with Steven Bartlett", "Modern Wisdom", "Lex Fridman Podcast", "Huberman Lab",
    "Founders David Senra", "The Ezra Klein Show", "The Tim Ferriss Show", "The Rich Roll Podcast", "Big Think",
    "Hidden Brain", "Freakonomics Radio", "The Knowledge Project", "Armchair Expert", "On Purpose with Jay Shetty",
    "The Mel Robbins Podcast", "Feel Better, Live More", "ZOE Science & Nutrition", "The School of Greatness",
    "Impact Theory Tom Bilyeu", "The Daily Stoic", "Making Sense with Sam Harris", "Conversations with Tyler",
    "EconTalk", "Invest Like the Best", "We Study Billionaires", "The Peter Attia Drive", "Ten Percent Happier",
    "The Happiness Lab", "Hard Fork", "Decoder with Nilay Patel", "Masters of Scale", "How I Built This",
    "ReThinking with Adam Grant", "Unlocking Us with Brene Brown", "The Jordan Harbinger Show",
    "The Next Big Idea", "Fresh Air", "Deep Questions with Cal Newport", "The Prof G Pod", "Dwarkesh Podcast",
    "The Psychology Podcast", "Your Undivided Attention", "Intelligence Squared",
]

slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()).strip("-")[:70]
norm = lambda s: re.sub(r"[^a-z0-9 ]+", "", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().replace("&", "and")).strip()


def get(url, timeout=40, tries=3):
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep((30 if ("429" in str(e) or "403" in str(e)) else 3) * (i + 1))
    raise last


def feeds():
    cache = {}
    try: cache = json.load(open(SHOWS_CACHE))
    except Exception: pass
    changed = False
    for name in SHOWS:
        if name in cache: continue
        try:
            q = urllib.parse.urlencode({"term": name, "entity": "podcast", "limit": 8})
            r = json.loads(get("https://itunes.apple.com/search?" + q))["results"]
            want = [w for w in norm(name).split() if w not in {"the", "with", "podcast", "show", "and"}]
            for x in r:
                got = norm(x.get("collectionName", "")).split()
                if x.get("feedUrl") and sum(w in got for w in want) >= max(1, len(want) - 1) and "summar" not in norm(x["collectionName"]):
                    cache[name] = {"title": x["collectionName"], "feed": x["feedUrl"], "apple": x.get("collectionViewUrl", "")}
                    changed = True
                    break
            else:
                print("no matching show for", name)
            time.sleep(4)
        except Exception as e:
            print("lookup failed:", name, e)
    if changed:
        json.dump(cache, open(SHOWS_CACHE, "w"), indent=1, sort_keys=True)
    return cache


def text(el):
    return "" if el is None else (el.text or "")


def clean(s):
    s = re.sub(r"<(br|p|/p|li|/li)[^>]*>", "\n", s or "", flags=re.I)
    s = re.sub(r"<(em|i|cite)>", "«", s, flags=re.I)
    s = re.sub(r"</(em|i|cite)>", "»", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    return html.unescape(s).replace(" ", " ")


# Book phrases in show notes. Title captured in quotes, italics (« »), or as Title Case up to punctuation.
Q = r"[\"“”'‘’«»]"
TITLE_Q = Q + r"(?P<t>[A-Z0-9][^\"“”«»\n]{2,110}?)" + Q
TITLE_CAPS = r"(?P<t>(?:[A-Z0-9][\w’'\-]*|of|the|and|a|an|to|in|on|for|with|from|is|at|by|how|why|what|your|our|we|you|vs\.?)(?:[ :,]+(?:[A-Z0-9][\w’'\-]*|of|the|and|a|an|to|in|on|for|with|from|is|at|by|how|why|what|your|our|we|you|vs\.?)){0,14})"
LEADS = [
    r"(?:new|latest|forthcoming|upcoming|debut|bestselling|best-selling|recent|groundbreaking|new york times bestselling)\s+book,?\s+(?:is\s+|called\s+|titled\s+)?",
    r"(?:author|co-author|coauthor|writer)\s+of\s+(?:the\s+)?(?:new\s+|latest\s+|bestselling\s+|recent\s+)?(?:book\s+)?",
    r"(?:his|her|their)\s+(?:new\s+|latest\s+|forthcoming\s+)?book,?\s+",
    r"(?:pre-?order|order|buy|get)\s+(?:the\s+|his\s+|her\s+)?(?:new\s+)?(?:book\s+)?",
    r"book:\s*",
]
SKIP = {"the", "a", "new", "book", "his", "her", "this", "it", "podcast", "episode", "show", "amazon", "here", "now"}


def candidates(notes):
    out = []
    for lead in LEADS:
        for pat in (lead + TITLE_Q, lead + TITLE_CAPS):
            for m in re.finditer(pat, notes, flags=0 if "TITLE_CAPS" else 0):
                t = m.group("t").strip(" .,:;-–—").strip()
                t = re.split(r"\s+(?:is out|out now|available|which|that|who|where|and (?:host|founder|professor|co-?host)|\(|–|—)\b", t)[0].strip(" .,:;")
                if len(t) < 3 or norm(t) in SKIP or len(t.split()) > 16: continue
                if not re.search(r"[A-Z]", t[0]) or (t.isupper() and len(t) < 8) or (len(t.split()) == 1 and len(t) < 5): continue
                sent = notes[max(0, m.start() - 160): m.end() + 120].replace("\n", " ")
                out.append((t, sent))
    # de-dup, keep longest-ish variant per normalized start
    seen, res = set(), []
    for t, s in out:
        k = norm(t)[:40]
        if k in seen: continue
        seen.add(k); res.append((t, s))
    return res


def guest_from(title):
    g = _guest_from(title)
    return re.sub(r"^(?:dr\.?|prof\.?|professor|sir|dame)\s+", "", g, flags=re.I)


def _guest_from(title):
    # "Name: topic", "Topic | Name", "#123 - Name: ...", "Name — topic"
    t = re.sub(r"^\s*(?:#?\d+[\s.:\-–—|]+|ep(?:isode)?\.?\s*\d+[\s.:\-–—|]+)", "", title, flags=re.I)
    for part in re.split(r"\s*[|:–—]\s*|\s+-\s+", t):
        w = part.strip().split()
        if 2 <= len(w) <= 4 and all(x[:1].isupper() for x in w) and not any(x.lower() in {"the", "how", "why", "what"} for x in w):
            return part.strip()
    return ""


def episodes(show, since):
    try:
        root = ET.fromstring(get(show["feed"], timeout=60))
    except Exception as e:
        return None, str(e)
    eps = []
    for it in root.iter("item"):
        try: d = parsedate_to_datetime(text(it.find("pubDate"))).date()
        except Exception: continue
        if d < since: continue
        desc = text(it.find("{http://purl.org/rss/1.0/modules/content/}encoded")) or text(it.find("description")) or text(it.find("{http://www.itunes.com/dtds/podcast-1.0.dtd}summary"))
        enc = it.find("enclosure")
        eps.append({"title": html.unescape(text(it.find("title"))).strip(), "date": d.isoformat(),
                    "link": text(it.find("link")).strip(), "audio": enc.get("url") if enc is not None else "",
                    "notes": clean(desc)})
    return eps, None


YEARS = ("2025", "2026")
FICTION = re.compile(r"(?<!non)(?<!non-)\bfiction\b|\bnovel\b|juvenile|young adult|poetry|comics|graphic novel", re.I)


def same_title(a, b):
    a, b = norm(a), norm(b)
    return bool(a and b) and (a == b or b.startswith(a + " ") or a.startswith(b + " ") or a.split(" ")[:5] == b.split(" ")[:5] and len(a.split()) >= 3)


def author_ok(guest, authors):
    if not guest: return True  # title match alone; year agreement from 2 sources still required
    g = norm(guest).split()
    return any(g and g[-1] in norm(a).split() for a in authors)


def openlibrary(title, guest):
    q = {"title": title, "limit": 5, "fields": "title,subtitle,author_name,first_publish_year,publish_date,subject,key,cover_i,isbn,number_of_pages_median,publisher,language"}
    if guest: q["author"] = guest.split()[-1]
    d = json.loads(get("https://openlibrary.org/search.json?" + urllib.parse.urlencode(q), timeout=40))
    for doc in d.get("docs", []):
        if same_title(title, doc.get("title", "")) and author_ok(guest, doc.get("author_name", [])) and (not doc.get("language") or "eng" in doc["language"]):
            return doc
    return None


GKEY = os.environ.get("GOOGLE_BOOKS_KEY", "")
START = time.time()
BUDGET = float(os.environ.get("RADAR_MINUTES", "200")) * 60   # stop new lookups after this, save, finish next run
STATE = {"gb_refused": 0, "lookups": 0, "stopped": ""}


def out_of_time():
    if STATE["stopped"]: return True
    if time.time() - START > BUDGET: STATE["stopped"] = "time budget"
    return bool(STATE["stopped"])


def googlebooks(title, guest):
    q = 'intitle:"%s"' % title + (" inauthor:%s" % guest.split()[-1] if guest else "")
    url = "https://www.googleapis.com/books/v1/volumes?" + urllib.parse.urlencode({"q": q, "maxResults": 5, "printType": "books", **({"key": GKEY} if GKEY else {})})
    try:
        d = json.loads(get(url, timeout=40, tries=2))
        STATE["gb_refused"] = 0
    except Exception as e:
        if "429" in str(e) or "403" in str(e): STATE["gb_refused"] += 1
        raise
    for v in d.get("items", []):
        vi = v.get("volumeInfo", {})
        if same_title(title, vi.get("title", "")) and author_ok(guest, vi.get("authors", [])):
            return vi
    return None


def guest_book(guest, cache):
    """Guest is introduced as an author but the notes don't name the book: take their 2025-26 book if both sources agree."""
    k = "guest|" + norm(guest)
    if k in cache: return cache[k]
    if out_of_time(): return None
    try:
        q = {"q": 'author:"%s" first_publish_year:[2025 TO 2026]' % guest, "limit": 5, "fields": "title,author_name,first_publish_year,language"}
        d = json.loads(get("https://openlibrary.org/search.json?" + urllib.parse.urlencode(q), timeout=40)); time.sleep(1)
    except Exception as e:
        print("guest lookup error:", guest, e); return None
    docs = [x for x in d.get("docs", []) if author_ok(guest, x.get("author_name", [])) and str(x.get("first_publish_year")) in YEARS and (not x.get("language") or "eng" in x["language"]) and x.get("title", "").isascii()]
    res = verify(docs[0]["title"], guest, cache) if len(docs) == 1 else False  # 2+ new books = unsure, left out
    cache[k] = res or False
    return cache[k]


APPLE_FICTION = re.compile(r"(?<!non)(?<!non-)fiction|mysteries|thrillers|romance|sci-fi|fantasy|comics|graphic novels|kids|young adult|poetry", re.I)


def applebooks(title, guest):
    q = urllib.parse.urlencode({"term": title + (" " + guest.split()[-1] if guest else ""), "entity": "ebook", "limit": 8})
    d = json.loads(get("https://itunes.apple.com/search?" + q, timeout=40, tries=2)); time.sleep(3)  # Apple allows about 20 calls a minute
    for r in d.get("results", []):
        if same_title(title, r.get("trackName", "")) and author_ok(guest, [r.get("artistName", "")]) and not re.search(r"summary|study guide|workbook|analysis of", r.get("trackName", ""), re.I):
            return r
    return None


def verify(title, guest, cache):
    k = norm(title) + "|" + norm(guest)
    if k in cache: return cache[k]
    if out_of_time(): return None
    STATE["lookups"] += 1
    res = None
    try:
        ol = openlibrary(title, guest); time.sleep(1)
        ab = applebooks(title, guest) if ol else None
    except Exception as e:
        print("lookup error, not cached:", title, e)
        return None
    gb = None
    if ol and ab and STATE["gb_refused"] < 3:
        try: gb = googlebooks(title, guest); time.sleep(1)
        except Exception: gb = None  # Google is a 3rd opinion only; Open Library + Apple Books decide
    if ol and ab:
        oly = str(ol.get("first_publish_year") or "")
        aby = (ab.get("releaseDate") or "")[:4]
        gby = ((gb or {}).get("publishedDate") or "")[:4]
        subj = " ".join(ol.get("subject", [])[:40]) + " " + " ".join((gb or {}).get("categories", []))
        if oly in YEARS and aby in YEARS and (not gby or gby in YEARS) and not FICTION.search(subj) and not APPLE_FICTION.search(" ".join(ab.get("genres", []))):
            g = gb or {}
            isbn = next((i["identifier"] for i in g.get("industryIdentifiers", []) if i.get("type") == "ISBN_13"), "") or (ol.get("isbn") or [""])[0]
            res = {"title": ab.get("trackName") or ol["title"], "subtitle": g.get("subtitle") or ol.get("subtitle", ""),
                   "authors": [ab.get("artistName")] if ab.get("artistName") else ol.get("author_name", []),
                   "published": (ab.get("releaseDate") or "")[:10], "year_ol": oly, "year_apple": aby, "year_gb": gby,
                   "publisher": g.get("publisher") or (ol.get("publisher") or [""])[0],
                   "pages": g.get("pageCount") or ol.get("number_of_pages_median") or 0, "isbn13": isbn,
                   "categories": [x for x in ab.get("genres", []) if x != "Books"], "ol_key": ol.get("key", ""), "ol_cover": ol.get("cover_i") or 0,
                   "apple_url": ab.get("trackViewUrl", "").split("?")[0], "apple_art": (ab.get("artworkUrl100") or "").replace("100x100", "600x600"),
                   "gb_link": g.get("canonicalVolumeLink") or g.get("infoLink", "")}
    cache[k] = res or False
    return cache[k]


def main():
    dry = "--dry" in sys.argv
    since = datetime.date.today() - datetime.timedelta(days=21)
    if "--since" in sys.argv: since = datetime.date.fromisoformat(sys.argv[sys.argv.index("--since") + 1])
    try: prev = json.load(open(OUT))
    except Exception: prev = {"books": {}, "lookups": {}, "skipped_shows": []}
    books, cache = prev.get("books", {}), prev.get("lookups", {})
    if prev.get("cache_v", 1) < 2:  # 10 Dec: "Nonfiction" was read as fiction; retry every rejected lookup once
        cache = {k: v for k, v in cache.items() if v}
    backfill = (not prev.get("backfill_done") or prev.get("cache_v", 1) < 2) and "--since" not in sys.argv
    if backfill: since = datetime.date(2025, 11, 12)  # until 1 full pass finishes: backfill the Awards year
    shows, skipped, n_eps, n_cand = feeds(), [], 0, 0
    for name, show in sorted(shows.items()):
        eps, err = episodes(show, since)
        if eps is None:
            skipped.append({"show": show["title"], "why": err[:120]}); print("feed skipped:", show["title"], err); continue
        for ep in eps:
            n_eps += 1
            guest = guest_from(ep["title"])
            found = candidates(ep["title"] + "\n" + ep["notes"])
            via = "notes"
            if not found and guest and re.search(r"\bauthor\b|\bbook\b", ep["notes"], re.I) and not dry:
                v = guest_book(guest, cache)
                if v: found, via = [(v["title"], "")], "guest"
            for t, sent in found:
                n_cand += 1
                if dry:
                    print(f"{show['title'][:28]:28} | {ep['date']} | {guest[:22]:22} | {t}"); continue
                v = verify(t, guest, cache)
                if STATE["lookups"] and STATE["lookups"] % 40 == 0 and not dry: save(books, cache, since, n_eps, n_cand, skipped, shows)
                if not v: continue
                bslug = slug(v["title"])
                b = books.setdefault(bslug, {**v, "slug": bslug, "mentions": []})
                key = show["title"] + "|" + ep["date"] + "|" + ep["title"]
                if any(m["key"] == key for m in b["mentions"]): continue
                b["mentions"].append({"key": key, "show": show["title"], "show_apple": show.get("apple", ""), "episode": ep["title"],
                                      "date": ep["date"], "url": ep["link"] or show.get("apple", ""), "guest": guest,
                                      "is_author": bool(guest and author_ok(guest, v["authors"])), "via": via, "context": sent[:400]})
    if dry:
        print(f"\n{n_eps} episodes, {n_cand} candidates"); return
    # 2nd feed: books creators named in the transcript engine (library/data/recs.json). Same 2-source check.
    try: recs = json.load(open(os.path.join(ROOT, "library", "data", "recs.json")))
    except Exception: recs = {"people": []}
    for p in recs.get("people", []):
        for x in p.get("books", []):
            if out_of_time(): continue  # all dates: the lookup cache keeps repeat runs cheap
            t = re.split(r"\s+(?:series|trilogy)$", x["title"].strip())[0]
            if len(t) < 6 and " " not in t: continue  # 1 short word is too vague to verify by title alone
            m = re.search(r"([A-Z][a-z]+(?: [A-Z][a-z.]+){1,2})['’]s (?:new |latest |upcoming |forthcoming )?book", x.get("note", ""))
            guest = m.group(1) if m else ""
            n_cand += 1
            v = verify(t, guest, cache)
            if not v: continue
            bslug = slug(v["title"])
            b = books.setdefault(bslug, {**v, "slug": bslug, "mentions": []})
            vid = str(x.get("video") or "")
            url = f"https://www.youtube.com/watch?v={vid}&t={int(x.get('ts') or 0)}s" if vid and not vid.startswith("pod-") else (x.get("url") or "")
            key = p["name"] + "|" + x["date"] + "|" + vid
            if any(mm["key"] == key for mm in b["mentions"]): continue
            b["mentions"].append({"key": key, "show": (p.get("channels") or [p["name"]])[0], "creator": p["name"], "episode": "", "date": x["date"],
                                  "url": url, "ts": int(x.get("ts") or 0), "guest": guest, "is_author": False, "via": "transcript", "context": x.get("note", "")[:400]})
    save(books, cache, since, n_eps, n_cand, skipped, shows, done=backfill and not STATE["stopped"] or prev.get("backfill_done", False))


def save(books, cache, since, n_eps, n_cand, skipped, shows, done=None):
    if done is None:
        try: done = json.load(open(OUT)).get("backfill_done", False)
        except Exception: done = False
    try: blocked = json.load(open(os.path.join(ROOT, "library", "data", "radar_blocked.json"))).get("blocked", {})
    except Exception: blocked = {}
    for k in [k for k, b in books.items() if k in blocked or not b["title"].replace("’", "'").replace("é", "e").isascii()]: books.pop(k)
    for b in books.values():
        b["mentions"].sort(key=lambda m: m["date"])
        b["first_seen"] = b["mentions"][0]["date"] if b["mentions"] else ""
    data = {"cache_v": 2, "updated": datetime.date.today().isoformat(), "since": since.isoformat(), "episodes_read": n_eps,
            "candidates": n_cand, "books": books, "lookups": cache, "skipped_shows": skipped,
            "shows": sorted(s["title"] for s in shows.values()), "stopped_early": STATE["stopped"], "backfill_done": bool(done), "lookups_this_run": STATE["lookups"]}
    json.dump(data, open(OUT, "w"), indent=1, ensure_ascii=False, sort_keys=True)
    print(f"{n_eps} episodes, {n_cand} candidates, {len(books)} verified 2025-26 nonfiction books, {len(skipped)} feeds skipped" + (f", stopped early: {STATE['stopped']} (resumes next run)" if STATE["stopped"] else ""))


if __name__ == "__main__":
    main()
