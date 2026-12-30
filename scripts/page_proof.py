#!/usr/bin/env python3
"""Proof rules for a new design (rulebook SB-50), used by publish_gate.py. Copied from theusefultech/useful-apps
scripts/page_proof.py on 30 Dec 2026 (L-977): keep the 2 in step. Proof files: plans/page-proofs/<slug>.json. This repo is
public: in "raja" write only his decision and the time ("A, 30 Dec 19:49"), never his full words."""
import json, os, re
NEW = 8
ROLES = ["designer", "developer", "devops", "ceo", "marketer", "copywriter", "user", "skeptic", "researcher"]
SIX = ["icons explain themselves", "no text over 2 lines", "photos on a clear background", "no control repeats", "no dead space", "Apple would ship it"]
norm = lambda c: re.sub(r"\d+", "0", c)


def main_of(h):
    a = h.find("<main"); b = h.rfind("</main>"); return h[a:b] if a >= 0 and b > a else h
def classes(h): return {norm(c) for m in re.findall(r'\bclass="([^"$]*)"', main_of(re.sub(r"<script\b.*?</script>", "", h, flags=re.S))) for c in m.split()}
def indexable(h): return not re.search(r'<meta name="robots"[^>]*noindex', h[:12000])
def slug(u): return u.strip("/").replace("/", "-") or "home"
def page(d, u): return os.path.join(d, u.strip("/"), "index.html")
def rd(p): return open(p, encoding="utf-8", errors="ignore").read()


def top_visual(h):
    """A real picture before the first h2: an <img> wider than an app icon, or none -> the first screen is text."""
    m = main_of(h); top = m[:m.find("<h2")] if "<h2" in m else m
    for t in re.findall(r"<img\b[^>]*>", top):
        w = re.search(r'\bwidth="(\d+)"', t)
        if not w or int(w.group(1)) >= 160: return True
    return False


def problems(u, h, d, PROOFS):
    f = os.path.join(PROOFS, slug(u) + ".json"); out = []
    if not top_visual(h): out.append("no real picture above the first heading section (SB-22, VI-01)")
    if not os.path.exists(f): return out + [f"new design with no proof file plans/page-proofs/{slug(u)}.json (SB-50)"]
    try: p = json.load(open(f))
    except Exception as e: return out + [f"proof file can't be read: {e}"]
    if len((p.get("plan") or {}).get("raja", "")) < 1 or not (p.get("plan") or {}).get("at"): out.append("plan not approved by Raja: plan.raja (his words) and plan.at (PL-01)")
    st = p.get("states") or []
    if not st: out.append("no list of states (SB-39)")
    for s in st:
        if not s.get("raja") or not s.get("at"): out.append(f"state \"{s.get('name', '?')}\" not shown to Raja and approved (SB-06, SB-39)")
        if not s.get("shot") or not os.path.exists(os.path.join(PROOFS, s["shot"])): out.append(f"state \"{s.get('name', '?')}\" has no phone screenshot in plans/page-proofs/")
    art = p.get("art") or {}
    if not art.get("none"):
        for k in ("light", "dark"):
            a = art.get(k, "")
            if not a or a not in h or not os.path.exists(os.path.join(d, a.lstrip("/"))): out.append(f"hero art, {k} version, missing on the page (SB-06, VI-14)")
    if (p.get("ux_check") or {}).get("fails") != 0: out.append("ux_check.py not run, or not at 0 FAIL (SB-39)")
    if (p.get("slop_check") or {}).get("fails") != 0: out.append("design_slop_check.py not run, or not at 0 FAIL (SB-22)")
    if (p.get("review") or {}).get("verdict") != "PASS": out.append("no blind review PASS (AL-26)")
    if (p.get("fresh_reviewer") or {}).get("open") != []: out.append("no fresh reviewer, or its findings are still open (SB-48)")
    r = p.get("roles") or {}; miss = [x for x in ROLES if not r.get(x)]
    if miss: out.append("9 roles not done: " + ", ".join(miss) + " (AL-34)")
    q = p.get("six_questions") or {}; miss = [x for x in SIX if not q.get(x)]
    if miss: out.append("6 questions not answered: " + ", ".join(miss) + " (SB-39)")
    return out


