#!/usr/bin/env python3
"""Nightly: does the live link in bio page have every Instagram post? (29 Dec 2026, L-974)

The page froze from 2 Nov to 29 Dec 2026 and nothing noticed. This compares the posting program's public feed with the
live page's own list. A post that has been out for 26 hours and is still missing files 1 alert (GitHub runs the hourly job only
every 4 to 8 hours, so anything shorter would be a false alarm). No alert on days with
no posts, so a planned pause never raises one. Free: no Claude usage. --no-alert prints only.
"""
import json, os, re, sys, time, urllib.request
from email.utils import parsedate_to_datetime

SITE = "https://theusefulmedia.com"


def get(url):
    req = urllib.request.Request(url + "?x=" + str(int(time.time())), headers={"User-Agent": "UsefulNightlyQA/1.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")


def missing(feed, have, now):
    out = []
    for it in re.findall(r"<item>(.*?)</item>", feed, re.S):
        pid = re.search(r"<guid[^>]*>(.*?)</guid>", it).group(1)
        at = parsedate_to_datetime(re.search(r"<pubDate>(.*?)</pubDate>", it).group(1)).timestamp()
        if pid not in have and now - at > 26 * 3600:
            out.append(pid)
    return out


def main():
    have = {k for p in json.loads(get(SITE + "/links/ig-archive.json")) for k in (p["code"], p.get("id"))}
    gone = missing(get(SITE + "/pins/tech.xml"), have, time.time())
    print("missing:", gone or "none")
    key = os.environ.get("UPLOAD_KEY")
    if not gone or not key or "--no-alert" in sys.argv:
        return
    body = json.dumps({"key": "links-page:stale", "task": "Link in bio page", "urgent": False,
                       "what": f"{len(gone)} Instagram posts are missing from {SITE}/links/: " + ", ".join(gone[:8]),
                       "fix": "Open the last run of Build newsletter library in theusefultech/theusefulmedia Actions and fix scripts/build_links.py."}).encode()
    req = urllib.request.Request("https://useful-carousels.raja-822.workers.dev/api/alert", data=body, method="POST",
                                 headers={"content-type": "application/json", "x-key": key, "User-Agent": "UsefulNightlyQA/1.0"})
    urllib.request.urlopen(req, timeout=20)
    print("alert filed")


if __name__ == "__main__":
    main()
