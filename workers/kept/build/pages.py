"""Builds the private Kept pages (sign-in, today, settings) and the device guides into /kept/. Run: python3 workers/kept/build/pages.py"""
import pathlib, html
ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / "kept"
V = "1"
SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="ribbon" viewBox="0 0 14 20"><path d="M1 0h12v20l-6-5-6 5z" fill="#7C5CFC"/></symbol><symbol id="check" viewBox="0 0 16 16"><path d="M3 8.5l3.2 3L13 4.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></symbol></svg>'''

def head(title, desc, path, index=False):
    robots = "" if index else '<meta name="robots" content="noindex">\n'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{robots}<link rel="canonical" href="https://theusefulmedia.com{path}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#FAFAF8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<script>try{{var t=localStorage.getItem("tumc-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<link rel="stylesheet" href="/kept/kept.css?v={V}">
'''

def brand(right):
    return f'''<header class="brand"><a class="mark" href="/kept/"><svg aria-hidden="true"><use href="#ribbon"/></svg>Kept</a>{right}</header>'''

SIGNIN = '''<form class="signin" novalidate><input class="field" type="email" name="email" autocomplete="email" inputmode="email" placeholder="Your email" aria-label="Your email"><button class="btn" type="submit" style="margin-top:10px">Email me a sign-in link</button><p class="err" role="status"></p></form>'''

def write(rel, body):
    p = OUT / rel / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body, encoding="utf-8")

# sign-in
write("in", head("Signing you in | Kept", "Signing you in to Kept.", "/kept/in/") + f'''</head><body>{SPRITE}
<div class="wrap" data-page="in">{brand('')}
<main><h1 class="g-title">Signing you in</h1><p class="muted" id="inMsg" style="margin-top:10px">One moment.</p>
<div id="again" hidden class="sec"><h2>Get a new link</h2>{SIGNIN}</div></main></div>
<script src="/kept/kept.js?v={V}" defer></script></body></html>''')

# today
write("today", head("Today | Kept", "Your Kept day: today's action, check-in and your 30 days.", "/kept/today/") + f'''</head><body>{SPRITE}
<div class="wrap" data-page="today">{brand('<a class="who" href="/kept/settings/">Settings</a>')}
<main>
<div id="signedOut" hidden><h1 class="g-title">Sign in to Kept</h1><p class="muted" style="margin:10px 0 14px">We'll email you a link. It keeps you signed in on this device for 90 days.</p>{SIGNIN}
<p class="small muted" style="margin-top:14px">No spot yet? <a href="/kept/#join">Save one here</a>.</p></div>
<div id="today" hidden>
  <p class="small muted" id="bookName" style="margin-bottom:6px"></p>
  <div id="preStart" class="pre" hidden data-visual="countdown">
    <p class="big" id="preDays"></p>
    <p class="muted" style="margin-top:6px">Day 1 is <b id="preDate"></b>. Do these 2 things now and day 1 takes 10 seconds.</p>
    <p style="margin-top:14px"><a href="#" id="preGuide"><b>1. Find last week's daily phone time</b></a></p>
  </div>
  <div class="day" id="dayBox"><b id="dayNum"></b><span>of 30</span></div>
  <div class="act" id="actBox"><p id="actA"></p><small id="actW"></small><a class="g" id="actG" hidden href="#"></a></div>
  <div id="btns">
    <div class="two"><button class="btn" id="didIt" type="button">I did it</button><button class="btn ghost" id="notToday" type="button">Not today</button></div>
    <input class="field note" id="note" maxlength="140" placeholder="1-line note for your crew (optional)" aria-label="Optional note">
    <p class="toast" id="toast" aria-live="polite"></p>
    <p id="yday" hidden class="small"><button type="button" id="ydayKept" style="color:var(--purple-strong);font-weight:700;padding:6px 0">Log yesterday as kept</button></p>
  </div>
  <div class="ba" id="baBox" hidden data-visual="ink numbers">
    <span class="lbl">Daily phone time, week before day 1</span>
    <svg class="inknum n1" id="n1" viewBox="0 0 320 68"><text x="0" y="56"></text><line x1="4" y1="64" x2="190" y2="64"/></svg>
    <span class="lbl">Week before day 30</span>
    <svg class="inknum n2" id="n2" viewBox="0 0 320 68" style="color:var(--purple)"><text x="0" y="56"></text><line x1="4" y1="64" x2="190" y2="64"/></svg>
    <p id="baLine" style="font-weight:700;margin-top:6px"></p>
  </div>
  <div class="numbox" id="numBox" data-which="before">
    <p id="numQ"></p>
    <form id="numForm" novalidate>
      <div class="hm"><label>Hours<input name="h" inputmode="numeric" pattern="[0-9]*" maxlength="2" aria-label="Hours"></label><label>Minutes<input name="m" inputmode="numeric" pattern="[0-9]*" maxlength="2" aria-label="Minutes"></label></div>
      <button class="btn" type="submit">Save my number</button>
      <p class="err" id="numErr" role="alert"></p>
      <p class="small"><a id="numHow" href="#">Where do I find it?</a></p>
    </form>
    <p id="numDone" class="muted" hidden></p>
  </div>
  <div class="duecard" id="gridBox" data-visual="30-day card"><h3>Your 30 days <span id="keptCount"></span></h3><div class="grid30" id="grid30"></div></div>
  <div class="calbox card">
    <p><b>Your 30 days in your calendar</b></p>
    <p class="small muted" style="margin-top:4px">Every day's action at your time, plus the short blocks each week asks for. It updates by itself.</p>
    <div class="btns">
      <a class="btn" id="calLink" href="#">Add to Apple Calendar or Outlook</a>
      <a class="btn ghost" id="calGoogle" href="#" rel="noopener">Add to Google Calendar</a>
      <a class="small" id="calFile" href="#" style="text-align:center;padding:8px">Or download the calendar file</a>
    </div>
  </div>
  <div class="crew"><h3>Your crew</h3><p class="small muted" id="crewDate"></p></div>
</div>
</main>
<footer class="foot"><span>Kept is from <a href="/library/">The Useful Life</a></span><a href="/kept/settings/">Settings</a></footer>
</div>
<script src="/kept/kept.js?v={V}" defer></script></body></html>''')

# settings
write("settings", head("Settings | Kept", "Change your Kept email time, device and name, or delete everything.", "/kept/settings/") + f'''</head><body>{SPRITE}
<div class="wrap" data-page="settings">{brand('<a class="who" href="/kept/today/">Today</a>')}
<main>
<div id="unsubBox" class="card" hidden style="margin-bottom:18px"><p><b>Stop the daily Kept email?</b></p><p class="small muted" style="margin:4px 0 12px">Your check-ins and calendar stay. You can turn emails back on here.</p><button class="btn" id="unsubBtn" type="button">Stop the emails</button></div>
<div id="signedOut" hidden><h1 class="g-title">Sign in to change settings</h1><p class="muted" style="margin:10px 0 14px">We'll email you a link.</p>{SIGNIN}</div>
<div id="set" hidden>
<h1 class="g-title">Settings</h1>
<p class="small muted" style="margin-top:6px">Signed in as <span id="setEmail"></span></p>
<form id="setForm" class="sec card" novalidate>
  <label class="small muted" for="sTime">Daily email time</label><input class="field" id="sTime" name="time" type="time" step="900" style="margin:6px 0 12px">
  <label class="small muted" for="sDev">Device</label>
  <select class="field" id="sDev" name="device" style="margin:6px 0 12px"><option value="android">Android</option><option value="iphone">iPhone</option><option value="windows">Windows</option><option value="mac">Mac</option><option value="none">Paper</option></select>
  <label class="small muted" for="sName">First name (your crew sees it)</label><input class="field" id="sName" name="name" maxlength="30" style="margin:6px 0 12px">
  <p class="small muted">Time zone: <span id="setTz"></span> <button type="button" id="useTz" hidden style="color:var(--purple-strong);font-weight:700">Use this device's</button></p>
  <button class="btn" type="submit" style="margin-top:12px">Save</button><p class="err" id="setMsg" role="status" style="color:var(--muted)"></p>
</form>
<div class="sec card" id="delete">
  <p><b>Delete everything</b></p><p class="small muted" style="margin:4px 0 10px">Your email, name, check-ins and numbers are removed for good. Type delete to confirm.</p>
  <form id="delForm" novalidate><input class="field" name="confirm" autocomplete="off" aria-label="Type delete to confirm"><button class="btn ghost" type="submit" style="margin-top:10px">Delete everything</button><p class="err" id="delMsg" role="alert"></p></form>
</div>
<p class="sec"><button type="button" id="out" class="small" style="color:var(--muted);text-decoration:underline">Sign out on this device</button></p>
</div>
</main></div>
<script src="/kept/kept.js?v={V}" defer></script></body></html>''')

# guides: (device, slug, title, desc, steps[(title, sub, shot)], extra)
G = {
 ("iphone", ""): ("Find last week's daily phone time on iPhone", "4 taps in Screen Time on iPhone (iOS 26 and 27) show last week's daily average. Your Kept day 1 and day 30 number.", [
   ("Open Settings, then tap Screen Time", "No chart on the next screen? Tap Passcode & Management, then Turn On App & Website Activity. Use this week's number on day 7 instead.", "iphone-avg-1"),
   ("Tap the Daily Average chart", "On iOS 26 it's See All App & Website Activity, under the chart.", "iphone-avg-2"),
   ("Tap Week at the top", "The chart shows days, not hours. If Week is already picked, go on.", "iphone-avg-3"),
   ("Swipe the chart right to last week, then read Daily Average", "Show This Week at the top right means you're on a past week. That number is your day 1 number. Type it on the Today page.", "iphone-avg-4")], ""),
 ("iphone", "focus"): ("Set up 1 Focus mode for your work block on iPhone", "Kept day 15: a Focus mode on iPhone that silences everything except the people and apps you choose, on a schedule that matches your work block.", [
   ("Open Settings, then tap Focus", "", "iphone-focus-1"),
   ("Tap Work, or + to make your own", "Any name works. Kept calls it your work block.", "iphone-focus-2"),
   ("Choose who and which apps can still reach you", "Keep the list short: the people who need you in an emergency.", "iphone-focus-3"),
   ("Tap Add Schedule, then set your work block's time", "It now turns on by itself every day.", "iphone-focus-4")], ""),
 ("iphone", "limit"): ("Set 1 app limit on iPhone", "Kept day 22: 1 daily time limit in Screen Time on iPhone, on the app that takes the most of your day.", [
   ("Open Settings, tap Screen Time, then Time Allowances", "On iOS 26 it's App Limits, then Add Limit.", "iphone-limit-1"),
   ("Tap Manage Categories, then + and Custom", "Give it any name, tap Continue and tick your top app: the one you use most.", "iphone-limit-2"),
   ("Tap Continue, pick All Day, then set the time with - and +", "Start at about 30 minutes under your current daily use.", "iphone-limit-3"),
   ("Tap Done", "Your limit now shows under Time Allowances. When it runs out, close the app.", "iphone-limit-4")], ""),
 ("android", ""): ("Find last week's daily phone time on Android", "Digital Wellbeing on Android shows your phone time for each day. Add up last week's days here and get your Kept day 1 number.", [
   ("Open Settings, then tap Digital Wellbeing & parental controls", "On Samsung it's Digital Wellbeing and parental controls.", "android-avg-1"),
   ("Tap the chart or Dashboard", "You now see your screen time for each day.", "android-avg-2"),
   ("Tap each of last week's 7 days and type its time below", "On Samsung, tap Week. If it shows a daily average, type that in instead.", "android-avg-3")],
   '''<form id="avgForm" class="card" style="margin-top:18px" onsubmit="return false"><p><b>Last week, day by day</b></p><p class="small muted" style="margin-top:2px">Type each day like 3h 20m, 3:20 or 200.</p><div class="avg">''' + "".join(f'<div><label for="a{i}">{d}</label><input id="a{i}" inputmode="text" autocomplete="off"></div>' for i, d in enumerate(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"])) + '''</div><p id="avgOut" style="font-weight:700;margin-top:10px" aria-live="polite"></p></form>'''),
 ("android", "focus"): ("Set up Focus mode for your work block on Android", "Kept day 15: Focus mode in Digital Wellbeing on Android pauses the apps you pick, on a schedule that matches your work block.", [
   ("Open Settings, then Digital Wellbeing & parental controls", "", "android-focus-1"),
   ("Tap Focus mode", "", "android-focus-2"),
   ("Pick the apps that pull you in most", "They pause while Focus mode is on.", "android-focus-3"),
   ("Tap Set a schedule and match your work block", "It now turns on by itself on the days you pick.", "android-focus-4")], ""),
 ("android", "limit"): ("Set 1 app timer on Android", "Kept day 22: 1 app timer in Digital Wellbeing on Android, on the app that takes the most of your day.", [
   ("Open Settings, then Digital Wellbeing & parental controls", "", "android-limit-1"),
   ("Tap Dashboard and find your top app", "It's at the top of the list.", "android-limit-2"),
   ("Tap the hourglass next to it and set the time", "Start at about 30 minutes under your current daily use.", "android-limit-3"),
   ("Tap OK", "When the timer runs out, the app greys out until midnight.", "android-limit-4")], ""),
}
DEV = {"iphone": "iPhone", "android": "Android"}
for (dev, slug), (title, desc, steps, extra) in G.items():
    path = f"/kept/guide/{dev}/" + (f"{slug}/" if slug else "")
    st = []
    for i, (t, sub, shot) in enumerate(steps):
        img = OUT / "img" / "guide" / f"{shot}.webp"
        shot_html = f'<div class="shot"><img src="/kept/img/guide/{shot}.webp" alt="{html.escape(t)}" loading="lazy" width="390" height="848"></div>' if img.exists() else ""
        sub_html = f"<span>{html.escape(sub)}</span>" if sub else ""
        st.append(f'''<div class="step"><div class="hd"><span class="tick"><span>{i+1}</span><svg><use href="#check"/></svg></span><p><b>{html.escape(t)}</b>{sub_html}</p></div>{shot_html}<button class="done-btn" type="button">Done</button></div>''')
    ld = '{"@context":"https://schema.org","@type":"HowTo","name":' + __import__("json").dumps(title) + ',"step":[' + ",".join('{"@type":"HowToStep","position":%d,"text":%s}' % (i+1, __import__("json").dumps(t + (". " + s if s else ""))) for i, (t, s, _) in enumerate(steps)) + "]}"
    other = "android" if dev == "iphone" else "iphone"
    write(f"guide/{dev}/{slug}".rstrip("/"), head(f"{title} | Kept", desc, path, index=True) + f'''<script type="application/ld+json">{ld}</script>
</head><body>{SPRITE}
<div class="wrap" data-page="guide">{brand('<a class="who" href="/kept/today/">Today</a>')}
<main>
<h1 class="g-title">{html.escape(title)}</h1>
<div class="prog" id="prog" data-visual="progress">{"<i></i>" * len(steps)}</div>
<p class="small muted">{DEV[dev]}, 2 minutes. Tap Done as you finish each step. <a href="/kept/guide/{other}/{slug + '/' if slug else ''}">On {DEV[other]}?</a></p>
{"".join(st)}
{extra}
<div class="card sec"><p><b>Part of Kept</b></p><p class="small muted" style="margin:4px 0 12px">A free 30-day test that cuts your phone time with 1 idea from Indistractable by Nir Eyal. You never have to read the book.</p><a class="btn" href="/kept/?s=guide-{dev}{('-' + slug) if slug else ''}">See how Kept works</a></div>
</main>
<footer class="foot"><span>Kept is from <a href="/library/">The Useful Life</a></span><a href="/kept/today/">Today</a></footer>
</div>
<script src="/kept/kept.js?v={V}" defer></script></body></html>''')
print("ok")
