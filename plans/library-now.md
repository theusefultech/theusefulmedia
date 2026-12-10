# The Useful Library: "What's being recommended now" build plan (10 Dec 2026)

Raja chose C on 10 Dec. Nothing in this plan is built yet. It waits for his OK.

## 1. What the data says today (checked 10 Dec, 13:30 IST)

- The transcript engine holds 899 book mentions from 108 creators, 146 episodes, 12 Nov to 10 Dec 2026.
- 687 different books. I looked up every one on Open Library: only 38 came out in 2025 or 2026. 23 are 2026 books.
- About half of those 23 are novels from BookTube channels. About 12 are 2026 nonfiction: The Law of the Sublime (Robert Greene), A World Appears (Michael Pollan), The Infinity Machine (Sebastian Mallaby), Steve Jobs in Exile (Geoffrey Cain), The AGI Chronicles (Kevin Roose), You Don't Need a Smartphone (August Lamm), The Science of Scaling, How to Hero, Major Taylor, Finding Albion, Field Notes from an Extinction, This Story Might Save Your Life.
- Each of those has 1 or 2 recommenders. The top of the raw list is still Atomic Habits (11 channels), Thinking, Fast and Slow (7), How to Win Friends (6).
- Awards 2026 has 0 votes so far, so rebuilding it loses nothing.
- Transcript extraction is stalled until the API credit returns on 22 Dec (102 episodes waiting).

So: creator transcripts alone give about 2 new nonfiction books a week. That is too thin for a weekly list, a monthly page and an awards ballot. The plan below adds a free second source.

## 2. The fix: a free "book tour radar"

New nonfiction books get recommended mostly by their authors' podcast tour. Show notes say it in plain words ("author of the new book X").

- Free script, no Claude: reads the RSS feeds of about 40 interview shows (Diary of a CEO, Modern Wisdom, Lex Fridman, Huberman, Founders, Ezra Klein and more. Apple Podcasts lookup gives each feed).
- Test run today: Diary of a CEO alone has 63 episodes in 2026 whose notes name a guest's book. 3 of 10 feeds refuse plain requests (Rich Roll, Big Think, Tim Ferriss). Those come from the transcript engine instead.
- Each book title found is checked on Open Library and Google Books. It counts only if both agree it came out in 2025 or 2026. Unsure = left out.
- Feeds hold years of history, so the radar can backfill 12 Nov 2025 to today for the Awards in 1 run.

## 3. What gets built (in this order)

| # | Page | What is on it | Demand found 10 Dec (Google autocomplete) |
|---|---|---|---|
| 1 | /library/new/<book>/ per new book | Who recommended it, show, date, a link to the exact minute, what they said (paraphrased from the transcript or show notes, with the source link), release date, publisher, pages, table of contents only from the publisher's own preview, buy and audiobook links | "the law of the sublime release date / review / summary", "a world appears michael pollan reddit / audiobook", "steve jobs in exile review", "the infinity machine book review" |
| 2 | /library/this-week/ + weekly archive | "Most recommended this week": new books first, then a short "still being named" strip for classics, with counts. Monday 06:00 IST, free script | "new nonfiction books this week", "new books this week non fiction", "what book is everyone reading right now" |
| 3 | /library/new/2026-12/ monthly | "New nonfiction books December 2026": every verified release of the month, the ones creators and podcasts covered on top | "new nonfiction books december 2026" (Nov, Oct, Sep, fall also show) |
| 4 | /library/awards/2026/ rebuilt | Nominees = 2026 nonfiction releases (12 Nov 2025 to 10 Nov 2026) that creators or the radar recommended. 4 areas x 5 nominees + Book of the Year. Readers vote (same API). If an area has fewer than 5 real nominees, areas merge. Nothing is padded | "best nonfiction 2026", "best nonfiction 2026 so far / reddit", "most recommended books 2026" |
| 5 | Raja's verdict block on new books he has read | 5 multiple-choice questions he answers in about 2 minutes, plus his Kindle highlights. Shown as "Raja read it" with his answers, never as a summary | "<book> review", "<book> worth reading" |
| 6 | /library/most-recommended-2026/ | Year list built from both sources, updated weekly until 31 Dec | "most recommended books 2026", "most recommended books by billionaires" |

The 28 classic pages and the existing shelves (episodes, people, best, ask, ideas) stay as they are, as background.

## 4. Raja's verdict method (from your A to E)

- A + E for books you have read, B for new books: Claude reads your Kindle highlights in the browser (read.amazon.in notebook, already signed in), then sends you 5 multiple-choice questions per book in chat (letters only, about 2 minutes). For new books, the author's own podcast interviews give the chapter list and claims, quoted with links.
- Never written: chapter content that no source shows. If a chapter has no source, the page says "not covered".
- What I need from you once: which 2025 or 2026 books you have read (I'll send a lettered list from the pool).

## 5. Design

- Same Library look (SF Pro, Library tokens, dark mode). Each new-book page: real cover, a "who's talking about it" row of creator chips with dates, a tour timeline (podcast appearances on a line), release date as a calendar tile.
- Weekly page: a ranked shelf where spines grow with mention count (drawn from real counts), not count-up numbers.
- Style frames at 393 px light and dark come to you before the build, as your rules ask.

## 6. Money

- Buy and audiobook links on every new-book page (existing /go/ redirects, Amazon tag).
- Life newsletter signup with a "new books every Monday" promise on every page (library_leads.py).
- Later, not built now: publisher "new release spotlight" slot. You skipped the author side on 9 Dec, so it waits for your call.

## 7. SEO and AI chatbots

- Titles from the autocomplete phrases above. Book and ItemList schema, plus Review schema only for your verdicts.
- llms.txt, sitemap, own OG image per page, links from the Library home, episodes and people pages.
- New-book pages exist before Google has many answers, which is the opening the classics never had.

## 8. Fail-safes

- A fact without a source link does not ship. Release date needs 2 sources.
- Empty week: the page keeps last week and says so. It never pads.
- Feed refused: retry once, then skip that show and log it. The run still finishes.
- Wrong cover check (the same contact sheet check I ran today on all 47 episode covers: all correct).
- The Monday run emails you only if the page did not update.

## 9. Checks before anything goes live

QA.md, layout_check.py, WebKit at 375, 393, 430 px plus desktop and dark, design_slop_check.py, slop_check.py, proof_gate.py, rule_gate site, live 200 check on every new URL.

## 10. Usage

- Radar and weekly page: about 3% of a weekly limit to build, then free every week (scripts only).
- Awards rebuild and monthly page: about 2%.
- Each verdict: about 0.3%.

## 11. Order

Radar first (feeds everything), then new-book pages, weekly page, December monthly page, Awards rebuild, verdicts as you answer.
