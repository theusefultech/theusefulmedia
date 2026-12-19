# The Useful Library: match The Useful Apps (Raja, 10 Dec 2026)

Raja: "replicate everything we did for The Useful Apps but for The Useful Library brand, including pages, features,
getting visitors, organization, structure, content, design, automations, and you don't stop until we get there."
Bar (L-088): 100 visitors a day from search and chatbots, no promotion.
Work top to bottom. Tick a line with the commit when it is live. Skip nothing silently: a skipped line says why.
Skipped by Raja (9 Dec): deals page, subscription tool, author side (Apps: Submit, Claim, Developers, Paid, devnews).

| # | The Useful Apps has | Library version | Status |
|---|---|---|---|
| 1 | /apps/alternatives (pAlt) | /library/books-like/ (12 books) | done 0b0daca |
| 2 | /apps/compare (pVs) | /library/compare/ (4 pairs) | done 5969e2a |
| 3 | Tools (subscription calculator) | /library/reading-speed-test/ | done d7ed91e |
| 4 | Best-of and topic pages (pBestOf, pTopic) | /library/best/ 12 ranked lists, linked from 17 problem pages | done (this commit) |
| 5 | Is there an app for that? (pAsk, pAskHub) | /library/ask/: 8 real Reddit questions + ask-your-own box (D1 lib_asks) | done (this commit) |
| 6 | App of the Day (pToday, aotd.yml, aotd_social.py) | /library/today/ turns over daily (library-today.yml) + 12 idea pages from autocomplete. Social card: after 22 Dec API credit | done (this commit) |
| 7 | The Usefuls awards, vote (pUsefuls, pVote, pAwards) | /library/awards/2026/: 4 areas + Book of the Year, vote API want/vote + want/tally (D1 lib_votes), counts after you vote, winners baked in 1 Jan by library-awards.yml, vote block on 28 book pages | done c28ecff |
| 8 | Podcast and YouTube stacks (pPerson, yt-extract) | /library/episodes/<show>/ "Books mentioned on <show>" (build_episodes.py in library-recs.yml nightly). Mac engine: Joe Rogan, Shawn Ryan Show, The Rest Is History, Huberman pinned in pods.py LIBRARY_SHOWS (long episodes kept). useful-apps feed gives vtitle (5fab4df). Transcripts wait for extraction, which needs the API credit (22 Dec) | done f9c7b8c, live 11 Dec (Huberman, Tim Ferriss, Diary Of A CEO, My First Million) |
| 9 | Listings grow daily (page-writer.yml) | Book pages 28 to 100 by 31 Dec, 4 a day (Raja picked A, 11 Dec), picked from autocomplete + Break this one down votes | in progress: 63 of 100 (11 Dec: Slow Productivity, Stolen Focus, Can't Hurt Me, then Good Habits Bad Habits, Hyperfocus, The Simple Path to Wealth, Think Again. 12 Dec: Better Than Before, Die with Zero, The Untethered Soul, Same as Ever. 13 Dec: How to Win Friends and Influence People, Dopamine Nation, Grit, Why We Sleep. 15 Dec: Quiet, Outlive, Influence, The Almanack of Naval Ravikant. 16 Dec: Mastery, The 48 Laws of Power, Ikigai, How to Think Like a Roman Emperor. 17 Dec: Getting Things Done, Zero to One, Good to Great, The Laws of Human Nature. 18 Dec: Nudge, The Bogleheads' Guide to Investing, How to Do Nothing, Range. 19 Dec: Start with Why, Sapiens, Hooked, The Power of Now). Out rows now link built books to their breakdown |
| 10 | Weekly index wave (index-waves.yml, waves.py) | Quality bar + noindex until a page passes: scripts/library_quality.py in seo.yml on every push (h1, visual, words, placeholders, near-copies, sourced tour rows). 227/227 pass today. Warnings to fix next: long titles and pages with under 3 Library links (library/data/quality.json) | done (this commit) |
| 11 | Weekly traffic summary (traffic.yml) + growth moves | Library section in the Monday week-in-review email: visitors, search and chatbot visitors against the 100 a day bar, page types, top page (useful-apps worker/src/phasec.js) | done useful-apps 1d772a5 |
| 12 | Site check, self-heal, accuracy lint (site-check.yml, accuracy.py, lint.py) | scripts/library_qa/accuracy.py in library-checks.yml daily and on every Library push: 1 truth per book (author, year) across game, book pages and cards; verdicts match parts lists; game clues match the answer year; new-book dates match the radar. Tested by planting 4 errors: all 4 caught. A failure fails the run (GitHub emails, qa-status for the next Claude run to fix) | done (this commit) |
| 13 | Rabbit holes (pRabbitHoles) | /library/rabbit-holes/ + 8 chains (habit loop, 10-minute rule, time blocking, pay yourself first, dichotomy of control, living below your means, saying no, growth mindset), each on a phrase from Google autocomplete ("<idea> book"), every claim from the book pages. scripts/build_rabbit_holes.py | done (this commit) |
| 14 | Changes page (pChanges) | /library/changes/ (every page, newest first, by week, chart of pages per week) + library/feed.xml now 60 newest pages with real dates (was 47 fixed entries dated 12 Nov). scripts/library_changes.py in seo.yml on every push; footer link on every Library page | done (this commit) |
| 15 | Badges, Wrapped, Gifts, Planner | Checked at 375 and 430 px in WebKit, light and dark: no overflow, no JS errors, tap targets ok. Fixed: eyebrow labels removed (gift, wrapped, 2027), accent words removed from 4 headings, Library name no longer wraps to 2 lines on phones (every page). Builders fixed too | done (this commit) |
| 16 | Newsletter funnels on every page | scripts/library_leads.py: verdicts PDF + lessons form on every ask, best, books-like, compare, ideas, today, awards, episodes, people, recommended page (142 pages); every builder calls it | done c28ecff |

Queue item 4 (more idea pages): 12 added 10 Dec (f9c7b8c), 24 in Idea of the Day rotation.
