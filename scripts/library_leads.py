"""Library lessons signup on every page type (Library parity row 16, Raja, 10 Dec 2026), like the newsletter funnels on
every page of The Useful Apps. Adds the verdicts PDF + lessons form (library_kit.lead) before </main> on every Library
page that has no signup form yet, between <!--lead--> markers, so builders can re-run it safely.
Called at the end of each Library builder. Usage: python3 scripts/library_leads.py"""
import os, re, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from library_kit import L, lead
TYPES = ["ask", "best", "books-like", "compare", "ideas", "today", "awards", "episodes", "people", "recommended", "reading-speed-test"]
def run():
    n = 0
    for t in TYPES:
        for f in glob.glob(os.path.join(L, t, "**", "index.html"), recursive=True):
            s = open(f).read()
            if 'http-equiv="refresh"' in s: continue
            s2 = re.sub(r"<!--lead-->.*?<!--/lead-->\n?", "", s, flags=re.S)
            if "data-life-signup" in s2: continue
            camp = "lib-" + os.path.relpath(os.path.dirname(f), L).replace(os.sep, "-")
            s2 = s2.replace("</main>", "<!--lead-->" + lead(camp) + "<!--/lead-->\n</main>", 1)
            if s2 != s: open(f, "w").write(s2); n += 1
    return n
if __name__ == "__main__": print("leads added:", run())
