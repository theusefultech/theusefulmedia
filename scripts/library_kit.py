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
