#!/usr/bin/env python3
"""Library accuracy lint (parity row 12). Free, rules-based, runs in library-checks.yml. Exit 1 on any break.

1. One truth per book: author and year agree across game.js, library_books.py and every rendered "Title Author, Year" card.
2. Book page verdicts match their own parts list: "Read 6 of the 20 chapters" needs 6 READ units and 20 numbered units;
   "Read chapters 1, 2 and 4" needs those chapters marked READ; numbered units never repeat.
3. New-book pages (/library/new/<book>/) show the release date the radar verified (library/data/radar.json).
4. Mystery Book clues never contradict the answer's own year ("Published in 2016." must match "by: ..., 2016").
Usage: python3 scripts/library_qa/accuracy.py
"""
import glob, html, importlib.util, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bad = []
key = lambda t: re.sub(r"[^a-z0-9]+", " ", t.lower().replace("’", "'").replace("'", "")).strip()
W = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}


def num(x):
    return int(x) if x.isdigit() else W.get(x.lower())


# --- sources of truth
canon = {}  # key(title) -> (title, author, year, source)
game = open(os.path.join(ROOT, "library/game/game.js"), encoding="utf-8").read()
for t, by, clues in re.findall(r'a: "([^"]+)", by: "([^"]+)".*?clues: \[(.*?)\] \}', game):
    m = re.match(r"(.*), (\d{4})$", by)
    if not m: continue
    canon[key(t)] = (t, m.group(1), m.group(2), "game.js")
    first = re.match(r'"(?:First )?[Pp]ublished(?: in [A-Za-z]+)? in (\d{4})', clues)
    if first and first.group(1) != m.group(2):
        bad.append(f"game.js {t}: clue says {first.group(1)}, answer says {m.group(2)}")

import types  # read the source itself, never a cached .pyc
lb = types.ModuleType("lb"); exec(compile(open(os.path.join(ROOT, "scripts/library_books.py"), encoding="utf-8").read(), "library_books.py", "exec"), lb.__dict__)
for b in lb.BOOKS:
    k = key(b["t"])
    if k in canon:
        t, a, y, src = canon[k]
        if str(b["year"]) != y: bad.append(f"library_books.py {b['t']}: year {b['year']}, {src} says {y}")
        if key(b["by"]).split()[-1] not in key(a).split(): bad.append(f"library_books.py {b['t']}: author {b['by']}, {src} says {a}")
    else:
        canon[k] = (b["t"], b["by"], str(b["year"]), "library_books.py")

# --- 2. verdict vs units
for b in lb.BOOKS:
    v, units = b.get("verdict", ""), b.get("units", [])
    numbered = {}
    for mark, title, _ in units:
        m = re.match(r"(?:Ch\.?|Chapter|Part|Step|Rule|Habit|Law|Book)?\s*(\d+)[.:]?\s", title + " ")
        if m:
            n = int(m.group(1))
            if n in numbered and not title.lower().startswith(("part", "rule", "habit", "book", "step", "law")): bad.append(f"{b['slug']}: unit {n} appears twice")
            numbered.setdefault(n, mark)
    reads = sum(1 for u in units if u[0] == lb.R)
    m = re.search(r"\bRead (\w+) of (?:the |its |all )?(\w+)\b", v)
    if m and num(m.group(1)) is not None:
        if num(m.group(1)) != reads: bad.append(f"{b['slug']}: verdict says read {m.group(1)}, parts list marks {reads} READ")
        if num(m.group(2)) is not None and num(m.group(2)) not in (len(units), len(numbered)):
            bad.append(f"{b['slug']}: verdict says {m.group(2)} in total, parts list has {len(units)} ({len(numbered)} numbered)")
    for m in re.finditer(r"\b[Rr]ead (?:the [a-z ]+, )?(?:chapters?|parts?) ([\d ,and to]+)", v):
        nums = set()
        for a, z in re.findall(r"(\d+) to (\d+)", m.group(1)): nums |= set(range(int(a), int(z) + 1))
        nums |= {int(x) for x in re.findall(r"\d+", re.sub(r"\d+ to \d+", "", m.group(1)))}
        for n in sorted(nums):
            if numbered and n in numbered and numbered[n] != lb.R: bad.append(f"{b['slug']}: verdict says read {n}, parts list marks it {numbered[n]}")
            elif numbered and n not in numbered: bad.append(f"{b['slug']}: verdict names {n}, parts list has no {n}")

# --- 1b. rendered cards "Title Author, Year"
for f in glob.glob(os.path.join(ROOT, "library/**/index.html"), recursive=True):
    s = open(f, encoding="utf-8").read()
    if 'http-equiv="refresh"' in s[:3000]: continue
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", s, flags=re.S)))
    rel = os.path.relpath(f, ROOT)
    for k, (t, a, y, src) in canon.items():
        for m in re.finditer(re.escape(t) + r" ([A-Z][A-Za-z.\-' ]{2,60}?), ((?:1[5-9]|20)\d\d)\b", text.replace("’", "'") if "'" in t else text):
            au, yr = m.group(1), m.group(2)
            if key(a).split()[-1] in key(au).split() and yr != y:
                bad.append(f"{rel}: {t} shown as {yr}, {src} says {y}")

# --- 3. new-book pages vs radar
try: radar = json.load(open(os.path.join(ROOT, "library/data/radar.json"))).get("books", {})
except Exception: radar = {}
for f in glob.glob(os.path.join(ROOT, "library/new/*/index.html")):
    slug = os.path.basename(os.path.dirname(f))
    if not re.match(r"\d{4}-\d{2}$", slug) and slug in radar:
        d = radar[slug].get("published", "")
        s = open(f, encoding="utf-8").read()
        if d and f'data-released="{d}"' not in s: bad.append(f"library/new/{slug}: release date is not the verified {d}")

print("\n".join(bad) if bad else f"accuracy: all checks ok ({len(canon)} books, {len(lb.BOOKS)} book pages)")
sys.exit(1 if bad else 0)
