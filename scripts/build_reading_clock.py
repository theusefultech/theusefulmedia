"""Builds /library/reading-speed-test/ (Reading Clock) from the Library's own page chrome.
Raja, 9 Dec 2026, Library queue item 1: a 60-second reading speed test with a comprehension check,
a personal 2027 reading plan, a share card, and links to the Reading Challenge and Kept.
Usage: python3 scripts/build_reading_clock.py   (re-run after the Library chrome changes)"""
import re, hashlib, os, json, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = os.path.join(ROOT, "library")
src = open(os.path.join(L, "about", "index.html")).read()
PATH = "/library/reading-speed-test/"
URL = "https://theusefulmedia.com" + PATH
TITLE = "Reading speed test: how fast do you read? Free, 60 seconds · The Useful Library"
DESC = "Read a short nonfiction passage, answer 3 questions, and get your real reading speed in words a minute. Then see how many books you can read in 2027 and how long each one takes you."
def ver(rel):
    return hashlib.md5(open(os.path.join(ROOT, rel.lstrip("/")), "rb").read()).hexdigest()[:8]
def cov(slug):
    return f"/library/img/covers/{slug}.webp?v={ver('library/img/covers/' + slug + '.webp')}"

head, rest = src.split("</head>", 1)
head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(TITLE)}</title>", head, flags=re.S)
def meta(attr, key, val):
    global head
    head = re.sub(rf'<meta {attr}="{re.escape(key)}" content="[^"]*">', f'<meta {attr}="{key}" content="{html.escape(val, quote=True)}">', head)
meta("name", "description", DESC); meta("property", "og:title", "How fast do you read? Take the 60-second test"); meta("property", "og:description", DESC)
meta("property", "og:url", URL); meta("property", "og:image", "https://theusefulmedia.com/library/og/reading-speed-test.png")
head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{URL}">', head)

FAQ = [
    ("What is the average reading speed?", "For adults reading nonfiction in English silently, about 238 words a minute. That comes from a 2019 review of 190 studies with more than 18,000 readers by the psychologist Marc Brysbaert. Fiction is a little faster, about 260. Most adults read nonfiction at 175 to 300 words a minute."),
    ("How does this test work out my speed?", "It counts the words in the passage you pick and divides them by the time between Start and Done. Then 3 questions check how much you took in. Your effective speed is your speed times the share of questions you got right."),
    ("Why does the plan use my effective speed?", "Reading fast and missing the point is not reading. If you get 2 of 3 right, your plan assumes you took in 2 thirds of what you read, so the book counts stay honest."),
    ("Can I learn to read much faster?", "Not without losing understanding, according to a 2016 review of speed reading research led by Keith Rayner. Reading more often, and knowing more about a topic, does make you faster over time."),
    ("How many words are on a page?", "A typical nonfiction page holds 250 to 300 words. The plan uses 275. Page counts for the Library books come from common hardcover or paperback editions, so your edition may differ a little."),
    ("What happens to my result?", "It stays in this browser. To show how you compare with other readers, the page also sends your speed, your score and your daily minutes with a random device code. No name, email or IP address is kept."),
]
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebApplication", "name": "Reading Clock: reading speed test", "url": URL, "applicationCategory": "EducationalApplication", "operatingSystem": "Any",
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "description": DESC, "publisher": {"@id": "https://theusefulmedia.com/#org"}},
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Library", "item": "https://theusefulmedia.com/library/"}, {"@type": "ListItem", "position": 2, "name": "Reading speed test"}]},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]}
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(ld) + "</script>", head, count=1, flags=re.S)
head += (f'<link rel="stylesheet" href="/library/reading-speed-test/clock.css?v={ver("library/reading-speed-test/clock.css")}">\n'
         f'<script src="/library/reading-speed-test/clock.js?v={ver("library/reading-speed-test/clock.js")}" defer></script>\n')

body_top, after = rest.split("<main", 1)
main_old, foot = after.split("</main>", 1)
body_top = body_top.replace(' aria-current="page"', "")

COVERS = ["tiny-habits", "the-psychology-of-money", "deep-work", "mans-search-for-meaning", "essentialism", "mindset", "atomic-habits", "the-power-of-habit", "thinking-fast-and-slow", "indistractable"]
covers_json = json.dumps({s: cov(s) for s in COVERS})
def pick(k, label, sub, slug):
    return f'<button type="button" class="rc-pick" data-rc-pick="{k}"><img src="{cov(slug)}" alt="" width="64" height="97"><span><b>{label}</b><br><small>{sub} · <span data-rc-words></span></small></span></button>'
ticks = "".join(f'<span class="rc-tick" style="left:{(v-100)/4:g}%">{v}</span>' for v in (100, 200, 300, 400, 500))
segs = lambda attr, vals, lab: f'<div class="rc-seg" data-rc-{attr} role="group" aria-label="{lab}">' + "".join(f'<button type="button" value="{v}" aria-pressed="false">{t}</button>' for v, t in vals) + "</div>"

main = f'''<main id="main" class="wrap" data-rc>
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/library/">Library</a></li><li aria-current="page">Reading speed test</li></ol></nav>
<section class="rc-hero">
<div><h1 class="rise">How fast do you read?</h1>
<p class="lede rise d1" style="margin-top:14px">Read 1 short passage, answer 3 questions, and get your real reading speed. Then see how many books fit in your 2027 and how long each one takes you.</p>
<p class="rc-facts rise d2"><span><b>60 seconds</b> to read</span><span><b>3 questions</b> to check</span><span><b>Free</b>, no sign-up</span></p></div>
<div class="rc-stage rise d2" data-visual data-proof="tool">
<div class="rc-step" data-rc-step="pick">
<div class="rc-vs" data-rc-vs hidden><svg width="40" height="40" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="17" fill="none" stroke="currentColor" stroke-width="2.5"/><path d="M20 10v10l7 5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/></svg><p>A friend read <b data-rc-vs-wpm></b> words a minute<span data-rc-vs-comp></span>. Your turn. Pick a passage to see who reads faster.</p></div>
<h2>Pick a passage</h2>
<p style="font-size:15px;color:var(--muted);margin-top:6px">Read it the way you read a book. The clock starts when you tap.</p>
<div class="rc-picks">{pick("habits", "Habits", "How long habits take", "tiny-habits")}{pick("money", "Money", "Why starting early wins", "the-psychology-of-money")}{pick("focus", "Focus", "What switching costs you", "deep-work")}</div>
<p class="rc-last" data-rc-last hidden><span>Last time: <b></b></span><button type="button">See my plan again</button></p>
</div>
<div class="rc-step" data-rc-step="read" hidden>
<div class="rc-readbar"><p class="mono" data-rc-topic></p><span class="rc-timer" data-rc-timer aria-hidden="true">0:00</span></div>
<div class="rc-text" data-rc-text></div>
<div class="rc-readfoot"><button type="button" class="btn btn-green" data-rc-done>Done reading</button><button type="button" class="rc-link" data-rc-back>Pick another passage</button></div>
</div>
<div class="rc-step" data-rc-step="quiz" hidden aria-live="polite">
<div class="rc-dots" data-rc-dots aria-hidden="true"><i></i><i></i><i></i></div>
<p class="mono" data-rc-qn></p><h2 data-rc-q style="margin-top:4px"></h2>
<div class="rc-opts" data-rc-opts></div>
</div>
<div class="rc-step" data-rc-step="result" hidden aria-live="polite">
<div class="rc-score"><div><div class="rc-big" data-rc-wpm>0</div><p class="rc-unit">words a minute</p></div>
<div class="rc-mini"><div><b><span data-rc-comp>0 of 3</span><span class="rc-cdots" data-rc-cdots aria-hidden="true"><i></i><i></i><i></i></span></b><small>questions right</small></div><div><b data-rc-eff>0</b><small>effective speed</small></div></div></div>
<p class="rc-line" data-rc-line></p><p class="rc-peers" data-rc-peers data-proof="readers" hidden></p>
<div class="rc-scale" role="img" aria-label="Your speed on a scale from 100 to 500 words a minute"><div class="rc-track"></div><div class="rc-band"></div><div class="rc-avg"></div>{ticks}<div class="rc-you" data-rc-you><span data-rc-youlabel>You</span></div></div>
<p class="rc-legend"><span>Most adults, 175 to 300</span><span>Average, 238</span></p>
<div class="rc-versus" data-rc-versus hidden><p data-rc-versus-line></p><div class="rc-bar" data-rc-bar-you><span>You</span><i></i><b></b></div><div class="rc-bar them" data-rc-bar-them><span>Friend</span><i></i><b></b></div></div>
<p style="margin-top:10px"><button type="button" class="rc-link" style="padding:0" data-rc-again>Take it again with another passage</button></p>
</div>
</div>
</section>

<section class="card" aria-labelledby="rc-plan-h" data-rc-plan>
<h2 id="rc-plan-h">Your <span data-rc-year>2027</span> reading plan</h2>
<p style="color:var(--muted);font-size:15px;margin-top:6px">Take the test above and this plan fills in with your own speed. Change the minutes and it updates.</p>
<div class="rc-plan">
<div class="rc-ctrl">
<div><p>Minutes a day</p>{segs("mins", [(10, "10"), (20, "20"), (30, "30"), (45, "45"), (60, "60")], "Minutes a day")}</div>
<div><p>Days a week</p>{segs("days", [(5, "Weekdays"), (7, "Every day")], "Days a week")}</div>
<div><p>Book length in pages</p>{segs("page", [(200, "200"), (250, "250"), (350, "350")], "Book length in pages")}</div>
<div class="rc-out"><div class="rc-big" data-rc-books>0</div><p data-rc-books-sub>books in 2027</p>
<div class="rc-nums"><div><b data-rc-pday>0</b><small>pages a day</small></div><div><b data-rc-bookh>0</b><small>to read 1 book</small></div><div><b data-rc-bookd>0</b><small>days a book</small></div></div></div>
</div>
<div><p style="font-weight:700">How long each Library book takes you</p><ul class="rc-shelf" data-rc-shelf></ul></div>
</div>
<div class="rc-acts"><button type="button" class="btn btn-green" data-rc-share>Share my result</button><button type="button" class="btn btn-line" data-rc-link>Copy a challenge link</button><button type="button" class="btn btn-line" data-rc-cal>Add reading time to my calendar</button><label class="rc-time">at <input type="time" value="21:00" data-rc-time></label></div>
</section>

<section class="rc-next" aria-label="Next steps">
<div class="dark" data-rc-ch><p class="mono">Make the books count</p><h2 style="font-size:30px;color:var(--bg)" data-rc-ch-title>The Useful Reading Challenge 2027</h2><p style="color:#CFD8D2;font-size:16px" data-rc-ch-text>Your plan says how many books you can read. The challenge picks 12 that fix a real problem, tells you which chapters to read, skim or skip, and gives you a tracker and readers doing the same month. $29 until 31 Dec, then $39.</p><a class="btn btn-green" href="/library/challenge/?utm_source=reading-speed-test" data-rc-ch-cta>See the challenge</a></div>
<div class="card"><p class="mono">Find the minutes</p><h2 style="font-size:30px">Kept: take back your phone time</h2><p style="color:var(--soft);font-size:16px">A free 30-day test of 1 idea from Indistractable, set up on your own phone and calendar and measured by your screen time on day 1 and day 30. Starts Mon 4 Jan 2027.</p><a class="btn btn-line" href="/kept/?utm_source=reading-speed-test">Join Kept free</a></div>
</section>

<section class="card" aria-labelledby="rc-faq"><h2 id="rc-faq" style="font-size:32px">Questions</h2>
{"".join(f'<details style="margin-top:14px"><summary style="font-weight:700;cursor:pointer;min-height:44px;display:flex;align-items:center">{html.escape(q)}</summary><p style="margin-top:4px;color:var(--ink2)">{html.escape(a)}</p></details>' for q, a in FAQ)}
<p style="margin-top:18px;font-size:14px;color:var(--muted)">Sources: Brysbaert, M. (2019), How many words do we read per minute?, Journal of Memory and Language 109. Rayner, K. and others (2016), So much to read, so little time, Psychological Science in the Public Interest 17(1). The passages were written for this test.</p>
</section>
<script type="application/json" id="rc-covers">{covers_json}</script>
<div class="rc-note" data-rc-note role="status" aria-live="polite"></div>
'''
out = head + "</head>" + body_top + main + "</main>" + foot
os.makedirs(os.path.join(L, "reading-speed-test"), exist_ok=True)
open(os.path.join(L, "reading-speed-test", "index.html"), "w").write(out)
print("reading-speed-test ok", len(out))
