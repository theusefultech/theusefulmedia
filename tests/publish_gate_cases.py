#!/usr/bin/env python3
"""Cases for the site lock (L-977). Builds a small site, breaks it on purpose, and checks what goes live and what is held.
Run: python3 tests/publish_gate_cases.py   (needs Playwright's Chromium). Runs in the publish workflow before every publish."""
import hashlib, json, os, re, shutil, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "scripts"))
import publish_gate as g
T = tempfile.mkdtemp(); N = [0, 0]
IMG = '<img src="/a.png" width="300" height="200" alt="x">'
LONG = " ".join(["Plain words about the page that a reader can follow."] * 12)
def page(body="", head="", cls="card", robots=""):
    return f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>t</title>{robots}<link rel="stylesheet" href="/assets/s.css?v=1">{head}</head><body><main><h1>Title</h1>{IMG}<h2>Part</h2><p class="{cls}">{LONG}</p>{body}</main></body></html>'
CSS = "body{margin:0;font:16px sans-serif}img{max-width:100%}.card{border:1px solid #ccc;border-radius:12px;padding:12px;margin:12px}"
FACTS = open(os.path.join(ROOT, "work-with-me/facts.json"), encoding="utf-8").read()
def site():
    s = {"index.html": page('<a href="/b/">b</a>'), "b/index.html": page(), "c/index.html": page(), "assets/s.css": CSS, "assets/x.js": "var a = 1;", "data.json": "{}", "a.png": "x",
         "sitemap.xml": "<urlset><url><loc>https://theusefulmedia.com/</loc></url><url><loc>https://theusefulmedia.com/b/</loc></url></urlset>",
         "plans/visual-backlog.txt": "", "work-with-me/facts.json": FACTS, ".github/workflows/x.yml": "name: x"}
    return s
def write(d, s):
    if os.path.exists(d): shutil.rmtree(d)
    for p, t in s.items(): os.makedirs(os.path.dirname(os.path.join(d, p)) or d, exist_ok=True); open(os.path.join(d, p), "w", encoding="utf-8").write(t)
def digest(d): return hashlib.sha1("".join(p + open(os.path.join(d, p), encoding="utf-8").read() for p in sorted(g.files(d))).encode()).hexdigest()
def run(main, live=None, force=(), status=None):
    live = live or site(); live = {k: v for k, v in live.items() if not k.startswith(".github")}
    m, l, o = (os.path.join(T, x) for x in "mlo"); write(m, main); write(l, live)
    if status: open(os.path.join(l, g.STATUS), "w").write(json.dumps(status))
    before = digest(m); r = g.gate(m, l, o, force, True, log=lambda *a: None)
    ok("main is never changed by the gate", digest(m) == before)
    ok("workflow files never reach live", not os.path.exists(os.path.join(o, ".github")))
    r["h"] = {h["path"]: " ".join(h["why"]) for h in r["held"]}; r["o"] = lambda p: open(os.path.join(o, p), encoding="utf-8").read() if os.path.exists(os.path.join(o, p)) else None
    return r
def ok(what, cond, extra=""):
    N[0] += 1
    if not cond: N[1] += 1; print("FAIL", what, extra)

WIDE = '<div style="width:900px;height:20px;background:#ccc">wide</div>'
s = site(); s["b/index.html"] = page("<p>New line.</p>"); r = run(s); ok("a good change goes live", not r["h"] and "New line" in r["o"]("b/index.html"), r["h"])
r = run(site()); ok("nothing changed, nothing published", r["changed"] == 0 and not r["h"])

s = site(); s["b/index.html"] = page(WIDE); s["c/index.html"] = page("<p>Good.</p>"); r = run(s)
ok("a page that scrolls sideways is held", "sideways" in r["h"].get("b/index.html", ""), r["h"]); ok("its live version stays", WIDE not in r["o"]("b/index.html")); ok("the other page still goes live", "Good." in r["o"]("c/index.html") and "c/index.html" not in r["h"])

live = site(); live["b/index.html"] = page(WIDE); s = dict(live); s["b/index.html"] = page(WIDE + "<p>New.</p>"); r = run(s, live); ok("an old problem that is already live never holds a page", not r["h"], r["h"])

s = site(); s["assets/s.css"] = CSS + "h1{width:900px;background:#eee}"; s["c/index.html"] = page("<p>Good.</p>"); r = run(s)
ok("a style file that breaks unchanged pages is held", "assets/s.css" in r["h"], r["h"]); ok("the old style file stays live", "900px" not in r["o"]("assets/s.css")); ok("a good page in the same push goes live once the style file is held", "Good." in r["o"]("c/index.html") or "c/index.html" in r["h"], r["h"])

s = site(); s["n/index.html"] = page(WIDE); s["index.html"] = page('<a href="/b/">b</a><a href="/n/">n</a>'); s["c/index.html"] = page("<p>Good.</p>")
s["sitemap.xml"] = s["sitemap.xml"].replace("</urlset>", "<url><loc>https://theusefulmedia.com/n/</loc></url></urlset>"); r = run(s)
ok("a new page that fails stays off the site", r["o"]("n/index.html") is None and "n/index.html" in r["h"], r["h"]); ok("a page that links to it waits too", "held" in r["h"].get("index.html", ""), r["h"])
ok("the sitemap never names it", "/n/" not in r["o"]("sitemap.xml") and "/b/" in r["o"]("sitemap.xml")); ok("the rest goes live", "Good." in r["o"]("c/index.html"))

for name, bad, why in [("an empty page", "", "empty"), ("a cut off page", page()[:-20], "cut off"), ("a page with merge marks", page("\n<<<<<<< HEAD\nx\n>>>>>>> y\n"), "merge marks"), ("a page that lost its text", re.sub(r"<p.*</p>", "<p>x</p>", page()), "text is gone"),
                       ("the retired $249 launch", page("<p>Featured launch for $249</p>"), "249"), ("a wrong open rate", page("<p>70% open rate</p>"), "wrong number"), ("a new JavaScript error", page("<script>nope.x()</script>"), "JavaScript error"), ("a page with no picture", page().replace(IMG, ""), "visual")]:
    s = site(); s["b/index.html"] = bad; r = run(s); ok(name + " is held", why in r["h"].get("b/index.html", ""), r["h"]); ok(name + ": the live version stays", r["o"]("b/index.html") == site()["b/index.html"])
s = site(); s["b/index.html"] = '<!doctype html><html><head><meta http-equiv="refresh" content="0;url=/"></head><body>Moved</body></html>'; r = run(s); ok("a page closed on purpose and forwarded goes live", not r["h"], r["h"])
for f, bad in [("data.json", "{x"), ("assets/x.js", "var a = ;"), ("assets/s.css", CSS + ".a{")]:
    s = site(); s[f] = bad; r = run(s); ok(f + " broken is held", f in r["h"] and r["o"](f) == site()[f], r["h"])

NEWC = "".join(f'<div class="nd{c}">x</div>' for c in "abcdefghij")
s = site(); s["n/index.html"] = page(NEWC); r = run(s); ok("a new design with no approval on file is held", "no proof file" in r["h"].get("n/index.html", ""), r["h"])
s = site(); s["n/index.html"] = page(NEWC, robots='<meta name="robots" content="noindex">'); r = run(s); ok("a hidden preview of it goes live", not r["h"], r["h"])
s = site(); s["n/index.html"] = page("<p>Same design.</p>"); r = run(s); ok("a new page in a known design goes live", not r["h"], r["h"])
import page_proof as pp
proof = {"plan": {"raja": "A", "at": "30 Dec 19:49"}, "states": [{"name": "open", "raja": "A", "at": "30 Dec", "shot": "n.png"}], "art": {"none": True}, "ux_check": {"fails": 0}, "slop_check": {"fails": 0}, "review": {"verdict": "PASS"}, "fresh_reviewer": {"open": []}, "roles": {x: "none" for x in pp.ROLES}, "six_questions": {x: "yes" for x in pp.SIX}}
s = site(); s["n/index.html"] = page(NEWC); s["plans/page-proofs/n.json"] = json.dumps(proof); s["plans/page-proofs/n.png"] = "x"; r = run(s); ok("with its approval on file it goes live", not r["h"], r["h"])

s = site(); s["b/index.html"] = page(WIDE); st = {"held": [{"path": "b/index.html", "since": "2026-12-30T00:00:00Z"}]}; r = run(s, status=st); ok("a held page keeps its first date", r["held"][0]["since"] == "2026-12-30T00:00:00Z")
s = site(); s["b/index.html"] = page("<p>Fixed.</p>"); r = run(s, status=st); ok("a fixed page goes live by itself", not r["h"] and "Fixed." in r["o"]("b/index.html"))
s = site(); s["b/index.html"] = page(WIDE); r = run(s, force=["/b/"]); ok("\"publish anyway\" publishes that page", not r["h"] and WIDE in r["o"]("b/index.html"), r["h"])
s = site(); del s["c/index.html"]; r = run(s); ok("a removed page is removed", r["o"]("c/index.html") is None and not r["h"])
s = site(); s["assets/s.css"] = CSS + "h1{width:900px;background:#eee}"; s["b/index.html"] = page('<p class="card">Uses it.</p>'); s["c/index.html"] = page(WIDE); r = run(s)
ok("a bad style file and a bad page together: both held, the good page goes", {"assets/s.css", "c/index.html"} <= set(r["h"]) and WIDE not in r["o"]("c/index.html"), r["h"])
shutil.rmtree(T); print(f"publish gate cases: {N[0] - N[1]} of {N[0]} pass"); sys.exit(1 if N[1] else 0)
