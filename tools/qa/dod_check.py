#!/usr/bin/env python3
"""Dock or Delete nightly check (11 Dec 2026, Raja "A", L-100 item 8). Free: rules only, no Claude usage, no Beehiiv key.

Runs inside the Nightly site check at 3:07 AM IST. Checks:
1. /dock-or-delete/, the ad price sheet and both share images load.
2. The price sheet's "checked" date (prices.json) is under 35 days old.
3. The sign-up box ("Get Dock or Delete") is on all 13 developer pages of The Useful Apps.
4. The sign-up service answers: 1 bad address must come back as a format error (it never creates a subscriber),
   and the dockside subscriber count answers with a number.
5. Each outlet's own sponsor page still shows the price we list. A missing price is a flag and a fact for the next issue.

Silent when all is fine. Problems are compared with dod-known.json; only new ones are sent, through the same
Watchdog alert as the nightly site check (/api/alert, which emails raja@theusefultech.com between 8 AM and 5 PM IST).
A page that does not load is reported as unreachable, never as a price change (AL-09: no false alarms).
"""
import datetime, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
KNOWN = os.path.join(HERE, "dod-known.json")
SITE = "https://theusefulmedia.com"
SIGNUP = "https://useful-signup.raja-822.workers.dev"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15"
PAGES = ["/dock-or-delete/", "/dock-or-delete/apple-ad-prices/", "/dock-or-delete/og.jpg", "/dock-or-delete/apple-ad-prices/og.jpg"]
DEV_PAGES = ["developers/", "submit/", "developers/rejections/", "developers/why-people-quit/", "developers/app-name-checker/",
             "developers/app-pricing/", "developers/book/", "developers/claim/", "developers/launch-planner/",
             "developers/lemon-squeezy-alternatives/", "developers/listing-check/", "developers/review-radar/",
             "developers/where-to-submit/"]
SYM = {"USD": "$", "EUR": "€"}


def get(url, data=None, timeout=30):
    # POSTs to our own sign-up service carry our site's Origin, as the real form does (the worker refuses other origins).
    hdr = {"User-Agent": UA, "content-type": "application/json", "Origin": SITE} if data else {"User-Agent": UA}
    req = urllib.request.Request(url, data=data, headers=hdr)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, str(e)[:80]


def run():
    probs = []
    for p in PAGES:
        st, _ = get(SITE + p)
        if st != 200:
            probs.append(f"page | {p} | http-{st}")
    prices = json.load(open(os.path.join(ROOT, "dock-or-delete", "apple-ad-prices", "prices.json")))
    age = (datetime.date.today() - datetime.date.fromisoformat(prices["checked"])).days
    if age > 35:
        probs.append(f"stale | price sheet last checked {prices['checked']} ({age} days)")
    for p in DEV_PAGES:
        st, h = get(f"{SITE}/apps/{p}?dod={int(time.time())}")
        if st == 200 and "Get Dock or Delete" not in h:
            probs.append(f"box | /apps/{p} | sign-up box missing")
        elif st != 200:
            probs.append(f"box | /apps/{p} | http-{st}")
    st, h = get(SIGNUP, data=json.dumps({"email": "not-an-email", "list": "dockside"}).encode())
    try:
        ok = st == 200 and json.loads(h).get("ok") is False
    except Exception:
        ok = False
    if not ok:
        probs.append(f"signup | sign-up service did not answer a bad address (http-{st})")
    st, h = get(SIGNUP + "/?count=dockside")
    if st != 200 or not re.search(r"\d", h):
        probs.append(f"signup | subscriber count did not answer (http-{st})")
    moved = []
    for o in prices["outlets"]:
        st, h = get(o["sponsor_url"])
        if st != 200 or len(h) < 500:
            probs.append(f"outlet | {o['name']} | sponsor page unreachable (http-{st})")
            continue
        n = f"{o['price']:,}"
        text = re.sub(r"<[^>]+>", " ", h).replace("&nbsp;", " ").replace("&#36;", "$").replace("&euro;", "€")
        if not re.search(r"(?<![\d,])" + re.escape(n) + r"(?![\d,])", text) and not re.search(r"(?<![\d,])" + str(o["price"]) + r"(?![\d,])", text):
            moved.append(o["name"])
            probs.append(f"price | {o['name']} | listed {SYM.get(o['currency'], '')}{n} not found on {o['sponsor_url']}")
    return probs, moved


def alert(new):
    key = os.environ.get("UPLOAD_KEY")
    text = f"Dock or Delete check: {len(new)} new problem{'s' if len(new) != 1 else ''} tonight:\n" + "\n".join(sorted(new))
    print(text)
    if not key:
        return print("no UPLOAD_KEY, alert not sent")
    fix = ("Price lines: open the sponsor page, update dock-or-delete/apple-ad-prices/prices.json, rebuild with "
           "scripts/build_dod.py, and use the change in the next issue. Other lines: fix the page or the useful-signup worker.")
    body = json.dumps({"key": "dod-check:" + time.strftime("%Y-%m-%d"), "task": "Dock or Delete check", "urgent": False,
                       "what": text, "fix": fix}).encode()
    req = urllib.request.Request("https://useful-carousels.raja-822.workers.dev/api/alert", data=body, method="POST",
                                 headers={"content-type": "application/json", "x-key": key, "User-Agent": "UsefulNightlyQA/1.0"})
    try:
        urllib.request.urlopen(req, timeout=20); print("alert filed")
    except Exception as e:
        print("alert failed:", e)


def main():
    probs, moved = run()
    now = set(probs)
    old = set(json.load(open(KNOWN))) if os.path.exists(KNOWN) else set()
    new = now - old
    print(f"{len(now)} problems, {len(new)} new, {len(old - now)} fixed since last run")
    for p in sorted(now):
        print("  " + p)
    if new and "--no-alert" not in sys.argv:
        alert(new)
    json.dump(sorted(now), open(KNOWN, "w"), indent=0)


if __name__ == "__main__":
    main()
