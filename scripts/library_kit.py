"""Shared page kit for Library builders (books-like, best, ...): the Library chrome, covers and book data from
build_compare.py, without rebuilding the compare pages. Import: from library_kit import C, B, E, BASE, L, cov, ver, slugify, go"""
import os, re, html, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = types.SimpleNamespace()
_src = open(os.path.join(ROOT, "scripts", "build_compare.py")).read()
_ns = {"__file__": os.path.join(ROOT, "scripts", "build_compare.py"), "__name__": "build_compare_lib"}
exec(_src[:_src.index("paths = [page(p) for p in PAIRS]")], _ns)
C.__dict__.update(_ns)
B, E, BASE, L, cov, ver = C.B, html.escape, C.BASE, C.L, C.cov, C.ver
def slugify(s): return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("'", "")).strip("-")
def go(title, by): return "/go/" + slugify(title + " " + by.split(",")[0].split(" and ")[0])
def plural(b, n): u = b["unit"].lower(); return u + ("s" if n != 1 else "")
def reads(b): return sum(x[0] == "READ" for x in b["units"])

def lead(campaign, h="Every chapter verdict, in 1 PDF"):
    """Library lessons signup for every page type (parity row 16, 10 Dec 2026). Same form and Worker as the book pages:
    library.js handles [data-life-signup], sends the verdicts PDF and adds the reader to The Useful Life lessons."""
    c = slugify(campaign)
    return (f'<section class="lead card reveal" aria-labelledby="ld-{c}"><div class="lead-art" aria-hidden="true"><span class="lead-pdf"><b>READ ONLY THESE CHAPTERS</b><i></i><i></i><i></i><i></i><i></i><small>Every verdict, 1 page per book</small></span></div>'
            f'<div class="lead-main"><h2 id="ld-{c}" style="font-size:32px">{E(h)}</h2><p style="color:var(--soft)">Which chapters to read, skim or skip for every book in the Library, updated as new books arrive. Plus The Useful Life lessons, 3 a week. Unsubscribe anytime.</p>'
            f'<form class="signup" data-life-signup data-campaign="{c}" data-reward="/library/verdicts.pdf" novalidate><label class="vh" for="em-{c}">Email address</label><input id="em-{c}" type="email" autocomplete="email" placeholder="you@email.com" required><button class="btn btn-green" type="submit">Send me the PDF</button></form>'
            '<div class="signup-msg" aria-live="polite"></div></div></section>')
