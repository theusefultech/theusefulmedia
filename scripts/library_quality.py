#!/usr/bin/env python3
"""Library quality bar (parity row 10, the Library's version of The Useful Apps index waves). Free, no Claude.

Every public Library page must pass before search engines see it. A page that fails gets
<meta name="robots" content="noindex,follow" data-qbar>, so build_sitemap.py drops it and Google skips it.
When it passes again, only that tag (data-qbar) is removed. Pages that are noindex on purpose are left alone.

Bar, per page (main content only, nav and footer stripped):
  1. 1 h1, a title and a meta description (over 70 / outside 70-170 characters is a warning to fix, not a noindex)
  2. at least 1 visual (img, svg, canvas or data-visual)
  3. enough words: 250 for a book, idea, best, compare, books-like, ask, new-book page; 120 for hubs and people
  4. (warning) at least 3 links to other Library pages
  5. no placeholder or broken text (undefined, NaN, null, TODO, lorem, {{, [object)
  6. not a near-copy of another Library page (over 85% of its 5-word shingles shared)
  7. new-book pages (/library/new/<book>/): every "who is talking" row links out to a source

Writes library/data/quality.json (pass/fail and reasons per page).
  python3 scripts/library_quality.py           apply tags + report
  python3 scripts/library_quality.py --check   report only, exit 1 if a page that is in the sitemap fails
"""
import json, os, re, sys, pathlib, html as H

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIB = ROOT / "library"
OUT = LIB / "data" / "quality.json"
TAG = '<meta name="robots" content="noindex,follow" data-qbar>'
DEEP = ("books", "ideas", "best", "compare", "books-like", "ask", "new", "problems")
SKIP = ("lost", "offline", "profile", "shelf", "badges", "data", "img", "fonts", "icons", "og", "game", "challenge/tracker")
BAD = re.compile(r"\bundefined\b|\bNaN\b|\[object |\{\{|\bTODO\b|lorem ipsum|>\s*null\s*<", re.I)


def main_text(src):
    s = re.sub(r"(?is)<(script|style|noscript|template)\b.*?</\1>", " ", src)
    s = re.sub(r"(?is)<header\b.*?</header>|<footer\b.*?</footer>|<nav\b.*?</nav>", " ", s)
    m = re.search(r"(?is)<main\b.*?</main>", s)
    s = m.group(0) if m else s
    return s


def words(fragment):
    t = H.unescape(re.sub(r"<[^>]+>", " ", fragment))
    return re.findall(r"[A-Za-z0-9’']+", t)


def shingles(ws, k=5):
    ws = [w.lower() for w in ws]
    return {" ".join(ws[i:i + k]) for i in range(max(0, len(ws) - k + 1))}


def check(rel, src):
    why, warn = [], []
    head = src[:6000]
    title = re.search(r"(?is)<title>(.*?)</title>", head)
    desc = re.search(r'(?is)<meta name="description" content="([^"]*)"', head)
    tl = len(H.unescape(title.group(1)).strip()) if title else 0
    dl = len(H.unescape(desc.group(1)).strip()) if desc else 0
    if not tl: why.append("no title")
    if not dl: why.append("no description")
    if tl > 70: warn.append(f"title {tl} chars")
    if dl and not 70 <= dl <= 170: warn.append(f"description {dl} chars")
    body = main_text(src)
    if len(re.findall(r"(?i)<h1\b", body)) != 1: why.append("needs exactly 1 h1")
    if not re.search(r"(?i)<img\b|<svg\b|<canvas\b|data-visual", body): why.append("no visual")
    ws = words(body)
    parts = rel.split("/")
    deep = len(parts) >= 4 and parts[1] in DEEP
    need = 250 if deep else 120
    if len(ws) < need: why.append(f"{len(ws)} words (needs {need})")
    links = set(re.findall(r'href="(/library/[^"#?]*)', body)) - {"/" + rel.rsplit("index.html", 1)[0]}
    if len(links) < 3: warn.append(f"{len(links)} Library links (wants 3)")
    if BAD.search(re.sub(r"(?is)<(script|style)\b.*?</\1>", "", body)): why.append("placeholder or broken text")
    if rel.startswith("library/new/") and len(parts) == 4 and re.search(r'class="tl"', body):
        rows = re.findall(r"(?is)<li\b.*?</li>", re.search(r'(?is)<ol class="tl".*?</ol>', body).group(0))
        if any('href="http' not in r for r in rows): why.append("a tour row has no source link")
    return why, warn, ws


def main():
    only_check = "--check" in sys.argv
    pages = {}
    for p in sorted(LIB.rglob("index.html")):
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        inner = rel[len("library/"):]
        if any(inner.startswith(s + "/") for s in SKIP): continue
        src = p.read_text(encoding="utf-8", errors="ignore")
        own_tag = "data-qbar" in src
        if not own_tag and re.search(r'(?i)name="robots"[^>]*noindex', src[:6000]): continue  # noindex on purpose
        if "location.replace(" in src[:3000] or 'http-equiv="refresh"' in src[:4000].lower(): continue
        why, warn, ws = check(rel, src)
        pages[rel] = {"path": p, "src": src, "why": why, "warn": warn, "sh": shingles(ws), "own": own_tag}
    # near-copies: the later page in path order fails
    items = [(k, v) for k, v in pages.items() if len(v["sh"]) > 40]
    for i, (a, va) in enumerate(items):
        for b, vb in items[i + 1:]:
            inter = len(va["sh"] & vb["sh"])
            if inter and inter / min(len(va["sh"]), len(vb["sh"])) > .85:
                vb["why"].append("near-copy of /" + a.rsplit("index.html", 1)[0])
    report, failed_live = {}, []
    for rel, v in pages.items():
        ok = not v["why"]
        report["/" + rel.rsplit("index.html", 1)[0]] = {"ok": ok, "why": v["why"], "warn": v["warn"]}
        if not ok and not v["own"]: failed_live.append(rel)
        if only_check: continue
        src = v["src"]
        if ok and v["own"]:
            src = src.replace(TAG + "\n", "").replace(TAG, "")
        elif not ok and not v["own"]:
            src = re.sub(r'(?i)<meta name="robots" content="[^"]*">\n?', "", src, count=1)
            src = src.replace("<head>\n", "<head>\n" + TAG + "\n", 1) if "<head>\n" in src else src.replace("<head>", "<head>" + TAG, 1)
        if src != v["src"]: v["path"].write_text(src, encoding="utf-8")
    n_ok = sum(1 for r in report.values() if r["ok"])
    if not only_check:
        OUT.write_text(json.dumps({"pages": len(report), "pass": n_ok, "fail": len(report) - n_ok,
                                   "failing": {k: r["why"] for k, r in sorted(report.items()) if not r["ok"]},
                                   "warnings": {k: r["warn"] for k, r in sorted(report.items()) if r["warn"]}}, indent=1))
    print(f"Library quality bar: {n_ok}/{len(report)} pages pass")
    for k, r in sorted(report.items()):
        if not r["ok"]: print("  FAIL", k, "; ".join(r["why"]))
    if only_check and failed_live: sys.exit(1)


if __name__ == "__main__":
    main()
    if "--check" not in sys.argv:
        import google_hold; google_hold.apply()  # L-978: rebuilt pages keep the Google hold tag
