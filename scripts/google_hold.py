#!/usr/bin/env python3
"""Google hold (L-978, 1 Jan 2027). Free, rules only.

Pages listed in plans/google-hold.json had no Google click and no visit when the list was made. While "on" is true they carry
<meta name="googlebot" content="none"> so only Google leaves them out. Nothing a visitor sees changes, and they stay in the
sitemap so Google comes back and reads the tag. The Useful Apps has the same switch in useful-apps data/google-hold.json.

Page builders write pages from scratch, so deslop.py, library_quality.py, build_ideas.py and build_awards.py call apply() last.
  python3 scripts/google_hold.py           put the tag on listed pages, take it off all others
  python3 scripts/google_hold.py --check   change nothing, exit 1 if a page is wrong
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(ROOT, "plans", "google-hold.json")
TAG = '<meta name="googlebot" content="none">\n'
DIRS = ("library", "tech", "free")


def apply(write=True):
    try:
        d = json.load(open(LIST, encoding="utf-8"))
    except (OSError, ValueError):
        return []  # no list, or a broken one: leave every page as it is
    want = {os.path.join(ROOT, p.strip("/"), "index.html") for p in d.get("hide", [])} if d.get("on") is True else set()
    wrong = []
    for top in DIRS:
        for r, _, names in os.walk(os.path.join(ROOT, top)):
            if "index.html" not in names: continue
            f = os.path.join(r, "index.html")
            s = open(f, encoding="utf-8", newline="").read()
            has = TAG in s
            if has == (f in want): continue
            if not has and "<head>\n" not in s: print("google hold: no <head> line in", f, file=sys.stderr); continue
            wrong.append(os.path.relpath(f, ROOT))
            if write:
                s = s.replace(TAG, "") if has else s.replace("<head>\n", "<head>\n" + TAG, 1)
                open(f, "w", encoding="utf-8", newline="").write(s)
    return wrong


if __name__ == "__main__":
    check = "--check" in sys.argv
    w = apply(not check)
    print(f"google hold: {len(w)} page(s) {'wrong' if check else 'changed'}")
    sys.exit(1 if check and w else 0)
