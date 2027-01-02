#!/usr/bin/env python3
"""Writes today's dates into work-with-me/index.html (Raja "ok", 2 Jan 2027, issue 19).

The page's own script shows a person the right dates, but Google and AI readers see the text in the file,
which still said "Dec 21". Same sums as renderLiveDates() on the page: next open slot = first free day from
7 days ahead (slots.json), hold = +2 days, draft = +5 days. India time. Run daily by refresh-facts.yml.
"""
import datetime as dt, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE, SLOTS = ROOT / "work-with-me" / "index.html", ROOT / "work-with-me" / "slots.json"


def short(d): return f"{d.strftime('%b')} {d.day}"


def dates(today, booked):
    d = today + dt.timedelta(days=7)
    for i in range(45):
        x = d + dt.timedelta(days=i)
        if x.isoformat() not in booked: d = x; break
    return {"data-next-slot": short(d), "data-hold-until": short(today + dt.timedelta(days=2)),
            "data-draft-by": short(today + dt.timedelta(days=5)), "data-go-live-lbl": "Next open: " + short(d)}


def main():
    today = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=30)).date()
    s0 = s = PAGE.read_text()
    for attr, text in dates(today, set(json.loads(SLOTS.read_text()).get("booked", []))).items():
        s, k = re.subn(r"(<(?:b|span) " + attr + r">)[^<]*(</)", lambda m: m.group(1) + text + m.group(2), s)
        if not k: print("NOT FOUND:", attr, file=sys.stderr)
        print(attr, text, k)
    if s != s0: PAGE.write_text(s)


if __name__ == "__main__":
    main()
