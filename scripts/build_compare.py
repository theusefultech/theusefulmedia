"""Builds /library/compare/ (book vs book pages) from the Library's own page chrome and book data.
Raja, 9 Dec 2026, Library queue item 2. Pairs come from Google autocomplete ("atomic habits vs tiny habits",
"atomic habits vs the power of habit", "deep work vs digital minimalism", "indistractable vs deep work").
Each page: a 1-line pick, a 3-question "which one is for you" picker, chapter verdicts side by side,
where they agree and differ, live Applied scores for both books, and FAQ schema.
Also adds a "Compare" block to each compared book page (idempotent, between <!--cmp--> markers).
Usage: python3 scripts/build_compare.py   (re-run after the Library chrome or book pages are rebuilt)"""
import re, hashlib, os, json, html, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from library_books import BOOKS
L = os.path.join(ROOT, "library")
BASE = "https://theusefulmedia.com"
src = open(os.path.join(L, "about", "index.html")).read()
E = html.escape

def ver(rel):
    return hashlib.md5(open(os.path.join(ROOT, rel.lstrip("/")), "rb").read()).hexdigest()[:8]
def cov(slug):
    return f"/library/img/covers/{slug}.webp?v={ver('library/img/covers/' + slug + '.webp')}"

# book data: library_books.py, plus Atomic Habits from build_library_site.py (its chapters live there)
B = {b["slug"]: b for b in BOOKS}
s = open(os.path.join(ROOT, "scripts", "build_library_site.py")).read()
blk = s[s.index("R_,S_,X_='READ'"):s.index("cells=")]
ns = {}; exec(blk, ns)
B["atomic-habits"] = {"slug": "atomic-habits", "t": "Atomic Habits", "by": "James Clear", "year": 2018, "area": "habits", "unit": "Chapter",
    "units": [(c[0], f"{i+1}. {c[1]}", c[2]) for i, c in enumerate(ns["ch"])],
    "ideas": [("Ch. 13", "The 2 minute rule", "Shrink a new habit until it takes 2 minutes."), ("Ch. 5", "Habit stacking", "After [a habit you already do], I will [the new habit]."),
              ("Ch. 2", "Identity-based habits", "Decide who you want to be, then prove it with small wins."), ("Ch. 16", "Never miss twice", "Missing once is an accident. Missing twice is the start of a new habit.")]}

PAIRS = [
 {"a": "atomic-habits", "b": "tiny-habits",
  "pick": "Pick Tiny Habits if you keep quitting new habits by week 2. Pick Atomic Habits if you want 1 full system for building good habits and breaking bad ones.",
  "agree": "Both tie a new habit to something you already do every day. Clear's habit stacking formula comes from Fogg's own recipe, After I..., I will..., and Clear says so in the book.",
  "differ": [("What makes a habit stick", "Repetition. Clear says habits form from how many times you do them, not how many days pass.", "Emotion. Fogg says a small celebration right after the behavior, a feeling he calls Shine, is what wires it in."),
             ("How small to start", "2 minutes. Shrink the habit until it takes 2 minutes, then grow it.", "Tinier still. Floss 1 tooth, do 2 push-ups. Easy enough for your worst day."),
             ("Bad habits", "Flip the 4 laws: make the habit invisible, unattractive, hard and unsatisfying.", "Untangle them 1 at a time, starting with the easiest, by changing the prompt, the ability or the motivation.")],
  "first": "tiny-habits", "firstwhy": "Its method takes 1 evening to set up, and the first win makes Atomic Habits easier to use.",
  "quiz": [("How have new habits gone for you this year?", ("I'm starting fresh", "a"), ("I start, then drop them by week 2", "b")),
           ("What do you want from the book?", ("A full system, bad habits included", "a"), ("1 method I can use tonight", "b")),
           ("Would you celebrate a tiny win out loud?", ("Not for me", "a"), ("If it works, sure", "b"))]},
 {"a": "atomic-habits", "b": "the-power-of-habit",
  "pick": "Atomic Habits is the how, The Power of Habit is the why. If you'll read only 1, read Atomic Habits. Read The Power of Habit for the stories, or if you run a team.",
  "agree": "Both build on the same loop: a cue sets off a routine that ends in a reward, and a craving for that reward keeps the loop running.",
  "differ": [("How it's written", "A manual. Short chapters, each ending in a summary you can act on.", "Journalism. Each chapter runs on a story: Alcoa, Starbucks, Febreze, Michael Phelps."),
             ("The loop", "4 steps: cue, craving, response, reward, with 1 law for each step.", "3 parts: cue, routine, reward. Change a habit by keeping the cue and reward and swapping the routine."),
             ("Whose habits", "Yours, almost all the way through.", "Yours for 5 chapters, then companies and social movements.")],
  "first": "atomic-habits", "firstwhy": "You get a plan by chapter 5. Read chapters 1 to 5 of The Power of Habit after it, if you want the science and stories behind the loop.",
  "quiz": [("Stories or steps?", ("Steps I can follow", "a"), ("Stories that explain why", "b")),
           ("Do you lead a team or a company?", ("No, this is about me", "a"), ("Yes, I want to change how we work", "b")),
           ("What's the goal this month?", ("Change 1 habit", "a"), ("Understand why I do what I do", "b"))]},
 {"a": "deep-work", "b": "digital-minimalism",
  "pick": "Same author, different problem. Deep Work fixes your workday. Digital Minimalism fixes your phone and your evenings.",
  "agree": "Both say willpower won't save you. You need rules you set ahead of time, and every app or tool has to earn its place by what it gives back.",
  "differ": [("Where it helps", "At work: hard, focused work in a day full of email and meetings.", "Outside work: how you use your phone, apps and free time."),
             ("Social media", "Rule 3: quit any social app that doesn't clearly serve your main goals.", "A 30-day declutter: drop optional tech, then add back only what earns its place."),
             ("Time alone", "Rule 2: embrace boredom, so your mind can focus when you ask it to.", "Solitude: time alone with your own thoughts, which phones have made rare.")],
  "first": None, "firstwhy": "Start with the one that matches where your time leaks. They don't depend on each other.",
  "quiz": [("Where does your focus leak most?", ("At work, between pings and meetings", "a"), ("On my phone in the evenings", "b")),
           ("Is most of your work done at a desk, thinking?", ("Yes", "a"), ("Not really", "b")),
           ("Which would you rather try?", ("Booked blocks of deep work", "a"), ("30 days without optional apps", "b"))]},
 {"a": "indistractable", "b": "deep-work",
  "pick": "They disagree on the cause. Eyal says most distraction starts inside you. Newport says your tools and your workplace are built against focus. Read the one that matches your problem.",
  "agree": "Both put the calendar at the center. Plan your time first, then defend it from everything that wasn't planned.",
  "differ": [("Why we get distracted", "Mostly internal triggers: boredom, stress or loneliness that you try to escape.", "A workplace that rewards looking busy, so focused work is rare and valuable."),
             ("Social media", "No need to quit. Change settings, turn off triggers, keep what you value.", "Quit any app that doesn't clearly serve your main goals."),
             ("Scope", "Work, family, kids and relationships.", "Your work output, almost entirely.")],
  "first": "indistractable", "firstwhy": "Its 10-minute rule and timeboxing work for anyone. Read Deep Work next if your job is mostly thinking work.",
  "quiz": [("Why do you reach for your phone?", ("I'm bored or anxious", "a"), ("My job pings me all day", "b")),
           ("How do you feel about social media?", ("I want to use it better", "a"), ("I'd quit if I could", "b")),
           ("What else should the book cover?", ("Family and kids too", "a"), ("Just my work", "b"))]},
]

def slugpair(p): return f'{p["a"]}-vs-{p["b"]}'
def head_for(title, desc, path, ld, og="/library/og.png"):
    h, _ = src.split("</head>", 1)
    h = re.sub(r"<title>.*?</title>", lambda m: f"<title>{E(title)}</title>", h, flags=re.S)
    for attr, key, val in [("name", "description", desc), ("property", "og:title", title), ("property", "og:description", desc), ("property", "og:url", BASE + path), ("property", "og:image", BASE + og)]:
        h = re.sub(rf'<meta {attr}="{re.escape(key)}" content="[^"]*">', lambda m, a=attr, k=key, v=val: f'<meta {a}="{k}" content="{E(v, quote=True)}">', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{BASE}{path}">', h)
    _ld = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: _ld, h, count=1, flags=re.S)
    return h + (f'<link rel="stylesheet" href="/library/compare/compare.css?v={ver("library/compare/compare.css")}">\n'
                f'<script src="/library/compare/compare.js?v={ver("library/compare/compare.js")}" defer></script>\n')
_, rest = src.split("</head>", 1)
body_top, after = rest.split("<main", 1)
_, foot = after.split("</main>", 1)
body_top = body_top.replace(' aria-current="page"', "")

def strip(b):
    u = b["units"]; nr = sum(x[0] == "READ" for x in u)
    cells = "".join(f'<i class="v-{x[0].lower()}" title="{E(x[1])}: {x[0].lower()}"></i>' for x in u)
    unit = b["unit"].lower() + ("s" if len(u) != 1 else "")
    return f'<div class="cv-strip" aria-label="{nr} of {len(u)} {unit} worth reading">{cells}</div><p class="cv-n"><b>Read {nr} of {len(u)} {unit}</b></p>'

def side(b, k):
    return f'''<div class="cv-side" data-side="{k}">
<a class="cv-book" href="/library/books/{b["slug"]}/"><img src="{cov(b["slug"])}" alt="{E(b["t"])} cover" width="120" height="181"><span><b>{E(b["t"])}</b><small>{E(b["by"])}, {b["year"]}</small></span></a>
{strip(b)}
<div class="cv-applied" data-proof="readers" data-applied="{b["slug"]}"><p class="mono">Applied score</p><p class="cv-score" data-score>Loading</p><p class="cv-sub" data-sub></p></div>
<ul class="cv-ideas">{"".join(f"<li><b>{E(i[1])}</b> {E(i[2])}</li>" for i in b["ideas"][:3])}</ul>
<a class="cv-more" href="/library/books/{b["slug"]}/">Which {b["unit"].lower()}s to read, and why</a>
</div>'''

def page(p):
    a, b = B[p["a"]], B[p["b"]]
    path = f"/library/compare/{slugpair(p)}/"
    title = f"{a['t']} vs {b['t']}: which one should you read?"
    desc = f"{a['t']} or {b['t']}? A 1-line pick, 3 questions that pick for you, which chapters of each are worth reading, where they agree and differ, and how many readers still apply each one 30 days later."
    first = B[p["first"]]["t"] if p["first"] else None
    faq = [(f"Which is better, {a['t']} or {b['t']}?", p["pick"]),
           (f"Should I read {a['t']} or {b['t']} first?", (f"{first} first. " if first else "") + p["firstwhy"]),
           (f"What do {a['t']} and {b['t']} agree on?", p["agree"]),
           (f"How much of each book should I read?", f"In {a['t']}, read {sum(x[0]=='READ' for x in a['units'])} of {len(a['units'])} {a['unit'].lower()}s. In {b['t']}, read {sum(x[0]=='READ' for x in b['units'])} of {len(b['units'])}. Each book page says which ones and why.")]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": BASE + path, "url": BASE + path, "name": title, "description": desc, "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"},
         "about": [{"@type": "Book", "name": x["t"], "author": {"@type": "Person", "name": x["by"]}, "image": BASE + cov(x["slug"])} for x in (a, b)],
         "author": {"@id": BASE + "/library/about/#raja"}, "publisher": {"@id": BASE + "/#org"}, "datePublished": "2026-12-10", "dateModified": "2026-12-10"},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": BASE + "/library/"}, {"@type": "ListItem", "position": 2, "name": "Compare", "item": BASE + "/library/compare/"}, {"@type": "ListItem", "position": 3, "name": f"{a['t']} vs {b['t']}"}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": t}} for q, t in faq]}]}
    quiz = json.dumps({"a": a["t"], "b": b["t"], "as": a["slug"], "bs": b["slug"], "q": p["quiz"]})
    rows = "".join(f'<div class="cv-row"><h3>{E(t)}</h3><div class="cv-two"><p><b>{E(a["t"])}</b>{E(x)}</p><p><b>{E(b["t"])}</b>{E(y)}</p></div></div>' for t, x, y in p["differ"])
    main = f'''<main id="main" class="wrap" data-cv>
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li><a href="/library/compare/">Compare</a></li><li aria-current="page">{E(a["t"])} vs {E(b["t"])}</li></ol></nav>
<section class="cv-hero" data-visual>
<div class="cv-covers rise" aria-hidden="true"><img src="{cov(a["slug"])}" alt="" width="150" height="227"><span>vs</span><img src="{cov(b["slug"])}" alt="" width="150" height="227"></div>
<div><h1 class="rise d1">{E(a["t"])} vs {E(b["t"])}</h1><p class="lede rise d2" style="margin-top:12px">{E(p["pick"])}</p></div>
</section>
<section class="card cv-quiz" data-cv-quiz data-proof="tool" aria-labelledby="cvq-h"><h2 id="cvq-h">3 questions, and we'll pick for you</h2>
<div data-cv-qs></div><div class="cv-result" data-cv-result hidden aria-live="polite"></div>
<script type="application/json" data-cv-data>{quiz}</script></section>
<section class="cv-grid" aria-label="Side by side">{side(a, "a")}{side(b, "b")}</section>
<p class="cv-legend"><span class="v-read"></span>Read<span class="v-skim"></span>Skim<span class="v-skip"></span>Skip · Each square is 1 {a["unit"].lower()}. The Applied score is the share of readers still using the book's idea 30 days later. It shows once 10 readers have answered.</p>
<section class="card" aria-labelledby="cvd-h"><h2 id="cvd-h">Where they differ</h2>{rows}
<div class="cv-agree"><h3>Where they agree</h3><p>{E(p["agree"])}</p></div></section>
<section class="cv-next" aria-label="Next steps">
<div class="dark"><p class="mono">Read it this year</p><h2 style="font-size:28px;color:var(--bg)">{E((first + " first") if first else "Either one first")}</h2><p style="color:#CFD8D2;font-size:16px">{E(p["firstwhy"])}</p><a class="btn btn-green" href="/library/reading-speed-test/?utm_source=compare">How long will it take you? Test your speed</a></div>
<div class="card"><p class="mono">12 books, 12 changes</p><h2 style="font-size:28px">The Useful Reading Challenge 2027</h2><p style="color:var(--soft);font-size:16px">1 nonfiction book a month, only the chapters that matter, and 1 idea tested for 30 days. $29 until 31 Dec.</p><a class="btn btn-line" href="/library/challenge/?utm_source=compare">See the challenge</a></div>
</section>
<section class="card" aria-labelledby="cvf-h"><h2 id="cvf-h" style="font-size:32px">Questions</h2>
{"".join(f'<details style="margin-top:14px"><summary style="font-weight:700;cursor:pointer;min-height:44px;display:flex;align-items:center">{E(q)}</summary><p style="margin-top:4px;color:var(--ink2)">{E(t)}</p></details>' for q, t in faq)}
</section>
<section aria-labelledby="cvo-h"><h2 id="cvo-h" style="font-size:28px">More comparisons</h2><div class="cv-list">{"".join(card(x) for x in PAIRS if x is not p)}</div></section>
'''
    out = head_for(title + " · The Useful Library", desc, path, ld) + "</head>" + body_top + main + "</main>" + foot
    os.makedirs(os.path.join(ROOT, path.strip("/")), exist_ok=True)
    open(os.path.join(ROOT, path.strip("/"), "index.html"), "w").write(out)
    return path

def card(p):
    a, b = B[p["a"]], B[p["b"]]
    return f'<a class="cv-card lift" href="/library/compare/{slugpair(p)}/"><span class="cv-mini"><img src="{cov(a["slug"])}" alt="" width="44" height="66"><img src="{cov(b["slug"])}" alt="" width="44" height="66"></span><span><b>{E(a["t"])} vs {E(b["t"])}</b><small>{E(p["pick"].split(". ")[0])}.</small></span></a>'

paths = [page(p) for p in PAIRS]
# index
path = "/library/compare/"
ld = {"@context": "https://schema.org", "@graph": [{"@type": "CollectionPage", "url": BASE + path, "name": "Book vs book: which nonfiction book should you read?", "isPartOf": {"@type": "WebSite", "name": "The Useful Library", "url": BASE + "/library/"}},
      {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + x, "name": f'{B[p["a"]]["t"]} vs {B[p["b"]]["t"]}'} for i, (p, x) in enumerate(zip(PAIRS, paths))]}]}
main = f'''<main id="main" class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li aria-current="page">Compare</li></ol></nav>
<section><h1 class="rise">Book vs book</h1><p class="lede rise d1" style="margin-top:12px">2 books on the same problem, and 1 evening to read. Each page picks for you in 3 questions, shows which chapters of each are worth reading, and how many readers still use each book 30 days later.</p></section>
<section class="cv-list cv-list-big" data-visual>{"".join(card(p) for p in PAIRS)}</section>
'''
out = head_for("Book vs book: which nonfiction book should you read? · The Useful Library", "Atomic Habits vs Tiny Habits, Deep Work vs Digital Minimalism and more: a pick in 3 questions, chapter verdicts side by side, and how many readers still apply each book.", path, ld) + "</head>" + body_top + main + "</main>" + foot
open(os.path.join(L, "compare", "index.html"), "w").write(out)

# Compare block on each compared book page
for slug in sorted({x for p in PAIRS for x in (p["a"], p["b"])}):
    f = os.path.join(L, "books", slug, "index.html")
    if not os.path.exists(f): continue
    s2 = open(f).read()
    s2 = re.sub(r"<!--cmp-->.*?<!--/cmp-->\n?", "", s2, flags=re.S)
    mine = [p for p in PAIRS if slug in (p["a"], p["b"])]
    blk = '<!--cmp--><section class="reveal" aria-labelledby="cmp-h" style="display:flex;flex-direction:column;gap:12px"><h2 id="cmp-h" style="font-size:32px">Compare it</h2><div style="display:flex;flex-direction:column;gap:8px">' + "".join(
        f'<a class="card lift" style="padding:16px 20px;text-decoration:none;color:var(--text);display:flex;gap:14px;align-items:center" href="/library/compare/{slugpair(p)}/"><img src="{cov(p["b"] if p["a"] == slug else p["a"])}" alt="" width="36" height="54" style="border-radius:3px"><span><b>{E(B[p["a"]]["t"])} vs {E(B[p["b"]]["t"])}</b><br><small style="color:var(--muted)">Which one is for you, in 3 questions</small></span></a>' for p in mine) + "</div></section><!--/cmp-->\n"
    marker = '<section class="reveal" style="display:flex;flex-direction:column;gap:16px"><h2 style="font-size:36px">Your next 3</h2>'
    if marker in s2:
        s2 = s2.replace(marker, blk + marker, 1)
        open(f, "w").write(s2)
    else:
        print("no marker on", slug)
print("compare ok:", paths)

import library_leads; library_leads.run()  # parity row 16: lessons signup on every page type
