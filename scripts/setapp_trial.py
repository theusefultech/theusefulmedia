#!/usr/bin/env python3
"""31 Dec 2026: Setapp ends every discount code and long trial on 1 Jan 2027 (MacPaw email, 1 Dec 2026).
Only the 7-day trial is left. Old issues still said "30 days free with usefultech30", so this rewrites
those lines on every built library page. build_library.py calls run() after each rebuild."""
import glob, re

DEAD = re.compile(r"(?<![A-Z])usefultech30|redeem%3Fcode%3Dusefultech")
FIX = [
    ("https://setapp.sjv.io/KjB53v?u=https%3A%2F%2Fmy.setapp.com%2Fredeem%3Fcode%3Dusefultech", "https://setapp.sjv.io/KjB53v"),
    (" Sign up with code <strong>usefultech30</strong> and you get 30 days free instead of 7.", " The first 7 days are free."),
    (" Sign up with code <strong>usefultech30</strong> for 30 days free.", " The first 7 days are free."),
    (" Enter code <strong>usefultech30</strong> when you sign up and the free trial runs 30 days instead of 7.", " The first 7 days are free."),
    (">1 month free on Setapp</a> (code <code>usefultech30</code>)", ">7 days free on Setapp</a>"),
    ("<strong>Setapp</strong> (1 month free):", "<strong>Setapp</strong> (7 days free):"),
    (">this link</a> (<code>usefultech30</code>).", ">this link</a>."),
    (", free for 1 month on <a", ", free for 7 days on <a"),
    (">Setapp</a> (<code>usefultech30</code>).", ">Setapp</a>."),
    # Deep Dive #011, the issue built around the 30-day trial
    ("how to try them free for 30 days", "how to try them free for 7 days"),
    ("and I got you 30 days free instead of the usual 7.", "and the first 7 days are free."),
    ("Setapp normally gives you 7 days free. The link below gets you 30, because I asked.", "Setapp gives you 7 days free."),
    ("and use them for a month. If none of them earn a place on your Mac, cancel before day 30 and you pay nothing.",
     "and use them for a week. If none of them earn a place on your Mac, cancel before day 7 and you pay nothing."),
    ("Start your free 30-day Setapp trial", "Start your free 7-day Setapp trial"),
    ("<p>The code is built into that link. If you'd rather type it in yourself, use <strong>usefultech30</strong> at signup.</p>", ""),
]


def fix(s):
    for a, b in FIX:
        s = s.replace(a, b)
    return re.sub(r'(<a [^>]*setapp\.sjv\.io[^>]*>Try [^<]{2,40} free for )30 days(</a>)', r"\g<1>7 days\2", s)


def run():
    n = 0
    for p in glob.glob("tech/library/*/index.html"):
        old = open(p, encoding="utf-8").read()
        new = fix(old)
        if new != old:
            open(p, "w", encoding="utf-8").write(new)
            n += 1
        if DEAD.search(new):
            print(f"::warning::{p} still names a dead Setapp code")
    print(f"Setapp trial lines: {n} pages changed")


if __name__ == "__main__":
    run()
