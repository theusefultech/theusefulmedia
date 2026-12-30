#!/usr/bin/env python3
"""Site lock (L-977 part 2b, Raja "A" 30 Dec 2026 19:49 IST: no proof, no delivery). Free, rules only, no Claude usage.

Chats and jobs push to main as before. GitHub Pages serves the branch `live`. Only this gate writes to `live`:
  1. Compare main with live. Nothing changed: stop.
  2. Check every changed page, and every page that uses a changed style or script file, on a copy of main.
  3. A page that fails keeps its live version ("held"). Everything else goes live in the same push.
  4. If a style or script file breaks pages, that file is held too, and all its pages are checked again.
  5. If it still doesn't come out clean after 4 rounds, nothing is published and the site stays as it was.
A problem the live version of a page already has never holds it: a change only has to be no worse than what is live.
Held pages are listed with the reason in https://theusefulmedia.com/publish-status.json and are checked again on every run,
so a fix on main goes live by itself. "Publish anyway" (Raja's words only): run the workflow with force = the page path.

  python3 scripts/publish_gate.py --main DIR --live DIR --out DIR [--force /a/,/b/] [--no-browser]
Checks: basic (empty, cut off, merge marks, most of the text gone), visual_check, price_check, numbers_check, layout_check,
page errors in the browser, links to a page that is held, broken .js .css .json files, and page_proof for a new design.
"""
import argparse, asyncio, calendar, filecmp, json, os, re, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
STATUS = "publish-status.json"
SKIP_TOP = {".git", ".github"}                       # never served; robots may not push workflow files to a branch
NOT_PAGES = ("scripts/", "workers/", "plans/", "draft-import/")
SHARED = (".css", ".js")
ROUNDS = 4


def files(d):
    out = set()
    for r, ds, fs in os.walk(d):
        rel = os.path.relpath(r, d)
        if rel == ".": ds[:] = [x for x in ds if x not in SKIP_TOP]
        for f in fs: out.add(os.path.normpath(os.path.join(rel, f)).replace(os.sep, "/"))
    out.discard(STATUS)
    return out
def rd(d, p):
    try: return open(os.path.join(d, p), encoding="utf-8", errors="ignore").read()
    except OSError: return ""
def is_page(p): return p.endswith(".html") and not p.startswith(NOT_PAGES)
def url(p): return "/" + (p[:-len("index.html")] if p == "index.html" or p.endswith("/index.html") else p)
def path(u): return (u.strip("/") + "/index.html").lstrip("/") if u.endswith("/") else u.lstrip("/")
def redirect(h): return bool(re.search(r'http-equiv=["\']?refresh', h[:4000], re.I))
def noindex(h): return bool(re.search(r'<meta name="robots"[^>]*noindex', h[:12000]))
def words(h): return len(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", h, flags=re.S | re.I)).split())
def diff(a, b):
    """Paths that differ between 2 folders (added, changed or removed)."""
    fa, fb = files(a), files(b)
    return {p for p in fa | fb if p not in fa or p not in fb or not filecmp.cmp(os.path.join(a, p), os.path.join(b, p), shallow=False)}
def put(src, dst, p):
    """Make dst/p the same as src/p, also when src doesn't have it."""
    s, t = os.path.join(src, p), os.path.join(dst, p)
    if os.path.exists(t): os.remove(t)               # first: the copy may share its file with main
    if os.path.exists(s): os.makedirs(os.path.dirname(t) or ".", exist_ok=True); shutil.copy2(s, t)


# ---- checks. Each returns {path: {reason, ...}}. A reason has no pixel counts, so it can be compared with the live version ----
def add(R, p, why): R.setdefault(p, set()).add(why)

def basic(cand, live, paths):
    R = {}
    for p in paths:
        h = rd(cand, p)
        if re.search(r"^(<{7} |>{7} )", h, re.M): add(R, p, "merge marks left in the file")
        if p.endswith(".html"):
            if not h.strip(): add(R, p, "the page is empty"); continue
            if "<html" in h[:3000].lower() and "</html>" not in h[-3000:].lower(): add(R, p, "the page is cut off: no </html>")
            old = rd(live, p)
            if old and not redirect(h) and words(old) > 80 and words(h) < words(old) * 0.25: add(R, p, f"most of the text is gone")
        elif p.endswith(".json"):
            try: json.loads(h)
            except Exception: add(R, p, "the .json file is broken")
        elif p.endswith(".css") and h.count("{") != h.count("}"): add(R, p, "the .css file is broken: { and } don't match")
        elif p.endswith(".js"):
            for ext in (".js", ".mjs"):
                with tempfile.NamedTemporaryFile("w", suffix=ext, delete=False, encoding="utf-8") as f: f.write(h)
                r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True); os.unlink(f.name)
                if r.returncode == 0: break
            else: add(R, p, "the .js file is broken")
    return R

def tool(args, rx, d):
    """Run one of the repo's own check scripts and read its FAIL lines."""
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, cwd=d)
    if r.returncode not in (0, 1): raise RuntimeError(f"{args[0]} crashed: {r.stderr[-300:]}")
    return re.findall(rx, r.stdout, re.M)

def static(d, main):
    """The 3 whole-site text checks. Rules and facts always come from main."""
    R, s = {}, lambda f: os.path.join(HERE, f)
    for u, w in tool([s("visual_check.py"), d, "/", os.path.join(main, "plans/visual-backlog.txt")], r"^FAIL\s+(\S+)\s+\((.*)\)$", d): add(R, path(u), w)
    for p, c in tool([s("price_check.py"), d], r"^  (\S+?): \.\.\.(.*)\.\.\.$", d): add(R, p, "sells the retired $249 launch")
    for u, f, w in tool([s("numbers_check.py"), "--dir", d, "--facts", os.path.join(main, "work-with-me/facts.json")], r'^FAIL (\S+?): "(.*)" \((.*)\)$', d): add(R, path(u), f'wrong number: "{f}" ({w})')
    return R

def proof(cand, live, main, paths):
    """A new design needs its proof file, the same rule as The Useful Apps (SB-50). New = 8+ class names no live page has."""
    import page_proof as pp
    pages = [p for p in paths if is_page(p) and not redirect(rd(cand, p)) and not noindex(rd(cand, p))]
    if not pages: return {}
    known = set()
    for p in files(live):
        if is_page(p): known |= pp.classes(rd(live, p))
    R = {}
    for p in pages:
        h = rd(cand, p)
        if len(pp.classes(h) - known) >= pp.NEW:
            for w in pp.problems(url(p), h, cand, os.path.join(main, "plans/page-proofs")): add(R, p, "new design: " + w)
    return R

def browser(d, paths):
    """layout_check on these pages, plus JavaScript errors while a page opens."""
    import layout_check as lc
    R, urls = {}, [url(p) for p in paths if not redirect(rd(d, p))]
    if not urls: return R
    base = lc.serve(d)
    for f in asyncio.run(lc.run(base, urls)): add(R, path(f["page"]), f'layout, {f["width"]} px: {f["kind"]}, {f["el"]}')
    async def errors():
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            br = await p.chromium.launch(); ctx = await br.new_context(viewport={"width": 390, "height": 844})
            await ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
            sem = asyncio.Semaphore(4)
            async def one(u):
                async with sem:
                    pg = await ctx.new_page(); pg.on("pageerror", lambda e: add(R, path(u), "JavaScript error: " + str(e).splitlines()[0][:110].replace(base, "")))
                    try: await pg.goto(base + u, wait_until="load", timeout=45000); await pg.wait_for_timeout(500)
                    except Exception as e: add(R, path(u), "the page would not open")
                    await pg.close()
            await asyncio.gather(*[one(u) for u in urls]); await br.close()
    asyncio.run(errors())
    menus = [u for u in ("/", "/tech/", "/work-with-me/") if u in urls]   # menu_check, the pages it was written for
    if menus:
        import menu_check
        for line in asyncio.run(menu_check.run(base, menus)): u, why = line.split(": ", 1); add(R, path(u), "menu: " + why)
    return R

def dead_links(cand, live, paths, gone):
    """Links to a new page that is being held back (it isn't on the site yet)."""
    R, g = {}, {url(p) for p in gone}
    if not g: return R
    for p in paths:
        h = rd(cand, p)
        for u in g:
            if re.search(r'href=["\'](?:https://theusefulmedia\.com)?' + re.escape(u) + r'(?:[?#][^"\']*)?["\']', h) and u != url(p): add(R, p, f"links to {u}, which is held")
    return R
# ----


def users(d, shared, pages):
    """Pages that use one of these style or script files."""
    names = [re.escape(s) for s in shared]
    if not names: return set()
    rx = re.compile(r'(?:src|href)=["\'][^"\']*(?:' + "|".join(re.escape(s.split("/")[-1]) for s in shared) + r')(?:\?[^"\']*)?["\']')
    return {p for p in pages if rx.search(rd(d, p))}


def gate(main, live, out, force=(), use_browser=True, log=print):
    changed = diff(main, live)
    status = {}
    try: status = json.loads(rd(live, STATUS) or "{}")
    except Exception: pass
    if os.path.exists(out): shutil.rmtree(out)
    def link(a, b):                                  # no second copy of 400 MB on disk
        try: os.link(a, b)
        except OSError: shutil.copy2(a, b)
    shutil.copytree(main, out, copy_function=link, ignore=lambda d, n: [x for x in n if x in SKIP_TOP] if os.path.samefile(d, main) else [])
    held, forced = {}, {path(u) for u in force}
    todo = {p for p in changed if os.path.exists(os.path.join(out, p))}
    static_live = None
    for rnd in range(1, ROUNDS + 1):
        pages_all = [p for p in files(out) if is_page(p)]
        shared = {p for p in todo if p.endswith(SHARED) and not p.startswith(NOT_PAGES)}
        look = sorted({p for p in todo if is_page(p)} | users(out, shared, pages_all))
        look = [p for p in look if os.path.exists(os.path.join(out, p))]
        log(f"round {rnd}: {len(todo)} changed files, {len(look)} pages to check, {len(held)} held")
        B = basic(out, live, sorted(p for p in todo if not p.startswith(NOT_PAGES)))
        S = static(out, main)
        R = {p: set(w) for p, w in B.items()}
        for p, w in S.items():
            if p in look or p in todo: R.setdefault(p, set()).update(w)
        for p, w in proof(out, live, main, [p for p in todo if p in look]).items(): R.setdefault(p, set()).update(w)
        gone = [p for p in held if is_page(p) and not os.path.exists(os.path.join(live, p))]
        for p, w in dead_links(out, live, [p for p in changed if is_page(p) and p not in held], gone).items(): R.setdefault(p, set()).update(w)
        if use_browser:
            fresh = [p for p in look if p not in B]
            V = browser(out, fresh)
            again = [p for p in V if os.path.exists(os.path.join(live, p))]
            L = browser(live, again) if again else {}
            for p, w in V.items():
                w = w - L.get(p, set())
                if w: R.setdefault(p, set()).update(w)
        # no worse than live: a text problem the live version already has never holds a page
        if R and static_live is None: static_live = static(live, main)
        for p in list(R):
            R[p] -= (static_live or {}).get(p, set())
            if not R[p] or p in forced: del R[p]
        if not R:
            break
        moved = set()
        for p, w in sorted(R.items()):
            if p in changed and p not in held:
                held[p] = sorted(w); put(live, out, p); moved.add(p); log(f"  HELD {p}: {'; '.join(sorted(w))[:300]}")
        rest = {p: w for p, w in R.items() if p not in changed or (p in held and p not in moved)}
        for p, w in rest.items():  # an unchanged or already held page fails: a shared file did it
            for s in sorted(x for x in changed if x.endswith(SHARED) and x not in held and not x.startswith(NOT_PAGES)):
                if users(out, {s}, [p]):
                    held[s] = [f"breaks {url(p)}: {sorted(w)[0]}"]; put(live, out, s); moved.add(s); log(f"  HELD {s}: {held[s][0][:300]}")
        if not moved:
            raise SystemExit("STOP: pages fail and no changed file explains it. Nothing published. " + json.dumps({k: sorted(v)[:2] for k, v in list(rest.items())[:5]}))
        # pages held in this round go out with the new shared files, and pages of a held file with the old one: check them again
        todo = moved | {p for p in changed if p.endswith(SHARED) and p not in held and not p.startswith(NOT_PAGES) and moved & users(out, {p}, moved)}
        todo |= {p for p in changed if is_page(p) and p not in held and any(s.endswith(SHARED) for s in moved)}
        if gone_now := [p for p in moved if is_page(p) and not os.path.exists(os.path.join(live, p))]:
            todo |= set(dead_links(out, live, [p for p in changed if is_page(p) and p not in held], gone_now))
        todo = {p for p in todo if os.path.exists(os.path.join(out, p))}
    else:
        raise SystemExit(f"STOP: not clean after {ROUNDS} rounds. Nothing published.")
    # the sitemap never names a page that isn't there
    gone = [p for p in held if is_page(p) and not os.path.exists(os.path.join(out, p))]
    sm = os.path.join(out, "sitemap.xml")
    if gone and os.path.exists(sm):
        t = rd(out, "sitemap.xml")
        for p in gone: t = re.sub(r"\s*<url>(?:(?!</url>)[\s\S])*?<loc>https://theusefulmedia\.com" + re.escape(url(p)) + r"</loc>[\s\S]*?</url>", "", t)
        os.remove(sm); open(sm, "w", encoding="utf-8").write(t)
    old = {h["path"]: h for h in status.get("held", [])}
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    H = [{"path": p, "page": url(p) if is_page(p) else None, "since": (old.get(p) or {}).get("since", now), "why": w[:6], "told": (old.get(p) or {}).get("told", False)} for p, w in sorted(held.items())]
    went = sorted(p for p in changed if p not in held)
    return {"held": H, "published": went, "changed": len(changed), "forced": sorted(forced)}


def alert(key, what, fix):
    """1 email to Raja through the Worker, at most 1 a day per key."""
    import urllib.request
    k = os.environ.get("UPLOAD_KEY")
    if not k: print("no UPLOAD_KEY, alert not sent:", what); return False
    b = json.dumps({"key": re.sub(r"[^A-Za-z0-9:._-]", "-", key)[:120], "task": "Site lock", "what": what, "fix": fix, "urgent": False}).encode()
    q = urllib.request.Request("https://useful-carousels.raja-822.workers.dev/api/alert", data=b, method="POST", headers={"content-type": "application/json", "x-key": k, "User-Agent": "UsefulSiteLock/1.0"})
    try: urllib.request.urlopen(q, timeout=20); return True
    except Exception as e: print("alert failed:", e); return False

def tell(held):
    """A page still held after 3 hours: 1 alert, once. Before that the chat that pushed it fixes it."""
    late = [h for h in held if not h["told"] and time.time() - calendar.timegm(time.strptime(h["since"], "%Y-%m-%dT%H:%M:%SZ")) > 3 * 3600]
    if late and alert("site-lock:" + time.strftime("%Y-%m-%d"), f"{len(late)} page change(s) on theusefulmedia.com are waiting because a check failed. The live pages are fine and unchanged: " + "; ".join(f"{h['page'] or h['path']} ({h['why'][0]})" for h in late[:4]),
                      'Paste this to any Claude chat: "Fix the held pages on theusefulmedia.com, see /publish-status.json".'):
        for h in late: h["told"] = True

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--main", required=True); ap.add_argument("--live", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--force", default=""); ap.add_argument("--no-browser", action="store_true"); ap.add_argument("--sha", default=""); a = ap.parse_args()
    r = gate(os.path.abspath(a.main), os.path.abspath(a.live), os.path.abspath(a.out), [x.strip() for x in a.force.split(",") if x.strip()], not a.no_browser)
    tell(r["held"])
    st = {"about": "Pages waiting for a fix before they go live. Written by scripts/publish_gate.py.", "main": a.sha, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "held": r["held"]}
    if os.path.exists(os.path.join(a.out, STATUS)): os.remove(os.path.join(a.out, STATUS))
    json.dump(st, open(os.path.join(a.out, STATUS), "w"), indent=1)
    print(f"publish gate: {len(r['published'])} files go live, {len(r['held'])} held")
    json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(a.out)), "gate-result.json"), "w"), indent=1)


if __name__ == "__main__": main()
