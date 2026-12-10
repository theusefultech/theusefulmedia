#!/usr/bin/env python3
"""This Week's most recommended books (plans/library-now.md item 2). Free, no Claude.

Merges the 2 sources into 1 count per book for a 7-day window:
  - library/data/recs.json   creators on YouTube and podcasts (transcript engine)
  - library/data/radar.json  podcast show notes (book tour radar), verified 2025-26 nonfiction only
A book counts once per creator or show per week. "New" = verified 2025 or 2026 release (radar). Classics go to the
"still being named" strip. Writes library/data/week.json (this week) and library/data/weeks/<monday>.json (archive).
Usage: python3 scripts/library_week.py [--end YYYY-MM-DD]
"""
import datetime, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "library", "data")
norm = lambda s: re.sub(r"[^a-z0-9 ]+", "", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()).strip()
key = lambda t: " ".join(norm(re.split(r"[:(]", t)[0]).split()[:6])


def load(name, empty):
    try: return json.load(open(os.path.join(D, name)))
    except Exception: return empty


def genre_filter(rows, limit):
    """Keep nonfiction only. Apple Books genres decide; unknown = left out. Cached in library/data/genres.json."""
    cache = load("genres.json", {})
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import library_radar as R
    except Exception:
        R = None
    out = []
    for r in rows:
        if len(out) >= limit: break
        k = key(r["title"])
        if k not in cache and R and not os.environ.get("NO_NET"):
            try:
                a = R.applebooks(r["title"], r["author"].split(",")[0] if r["author"] else "")
                cache[k] = "unknown" if not a else ("fiction" if R.APPLE_FICTION.search(" ".join(a.get("genres", []))) else "nonfiction")
            except Exception:
                pass  # not cached: try again next run
        if cache.get(k) == "nonfiction": out.append(r)
    json.dump(cache, open(os.path.join(D, "genres.json"), "w"), indent=1, sort_keys=True)
    return out


def main():
    end = datetime.date.today()
    if "--end" in sys.argv: end = datetime.date.fromisoformat(sys.argv[sys.argv.index("--end") + 1])
    start = end - datetime.timedelta(days=6)
    s, e = start.isoformat(), end.isoformat()
    recs, radar = load("recs.json", {"people": []}), load("radar.json", {"books": {}})
    rb = {key(b["title"]): (slug, b) for slug, b in radar.get("books", {}).items()}
    books = {}

    def add(title, author, who, src):
        k = key(title)
        if not k or len(k) < 3: return
        slug, rad = rb.get(k, (None, None))
        b = books.setdefault(k, {"title": rad["title"] if rad else title, "author": ", ".join(rad["authors"]) if rad else author,
                                 "new": bool(rad), "slug": slug, "published": rad.get("published", "") if rad else "", "who": {}})
        b["who"].setdefault(who, src)

    for p in recs.get("people", []):
        for x in p.get("books", []):
            if s <= x.get("date", "") <= e:
                url = f"https://www.youtube.com/watch?v={x['video']}&t={x.get('ts', 0)}s" if x.get("video") and not str(x["video"]).startswith("pod-") else (x.get("url") or "")
                add(x["title"], x.get("author", ""), p["name"], {"kind": "creator", "date": x["date"], "url": url, "note": x.get("note", "")})
    for slug, b in radar.get("books", {}).items():
        for m in b.get("mentions", []):
            if s <= m["date"] <= e:
                add(b["title"], ", ".join(b["authors"]), m["show"], {"kind": "podcast", "date": m["date"], "url": m.get("url", ""), "episode": m.get("episode", "")})
    rows = [{**b, "n": len(b["who"]), "who": [{"name": k, **v} for k, v in sorted(b["who"].items(), key=lambda kv: kv[1]["date"])]} for b in books.values()]
    rows.sort(key=lambda r: (-r["n"], r["title"]))
    new = [r for r in rows if r["new"]]
    classic = [r for r in rows if not r["new"]]
    classic = genre_filter(classic, 12)
    out = {"start": s, "end": e, "updated": datetime.date.today().isoformat(), "new": new[:15], "still": classic,
           "totals": {"books": len(rows), "new": len(new), "mentions": sum(r["n"] for r in rows)}}
    json.dump(out, open(os.path.join(D, "week.json"), "w"), indent=1, ensure_ascii=False)
    os.makedirs(os.path.join(D, "weeks"), exist_ok=True)
    monday = (end - datetime.timedelta(days=end.weekday())).isoformat()
    json.dump(out, open(os.path.join(D, "weeks", monday + ".json"), "w"), indent=1, ensure_ascii=False)
    print(f"week {s} to {e}: {len(rows)} books named, {len(new)} new (2025-26), top new: {[r['title'] for r in new[:5]]}, top still: {[r['title'] for r in classic[:5]]}")


if __name__ == "__main__":
    main()
