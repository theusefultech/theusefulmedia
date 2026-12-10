"""Data for /library/books-like/ (Raja, Library queue item 3, 10 Dec 2026).
Targets picked from Google autocomplete on 10 Dec 2026: each has "books like <title>" and at least 1 of
"what to read after <title>" or "books similar to <title>" as a live suggestion.
picks: (slug, what you liked, what it adds, overlap unit indexes in the pick, overlap note)
  overlap = units of the pick that repeat the target book, so a reader who finished the target can skim them.
out: well-known books not broken down in the Library yet: (title, author, 1 line). Readers can ask for a breakdown.
No em dashes. Numerals."""

T = {
 "atomic-habits": {"q": ["books like atomic habits", "what to read after atomic habits", "books similar to atomic habits"],
  "picks": [
   ("tiny-habits", "The 2 minute rule", "Fogg starts even smaller than Clear, and adds the piece Clear leaves out: a quick celebration right after the habit, which he says is what makes it stick.", [3, 4], "Chapters 3 and 4 cover making a habit easy and tying it to a prompt. Clear's 3rd law and habit stacking already gave you both."),
   ("the-power-of-habit", "The habit loop", "The stories behind the loop Clear built on, plus 2 ideas he gives less room: keystone habits, and swapping the routine while keeping the cue and reward.", [1], "Chapter 1 explains the cue, routine, reward loop. Clear's chapter 3 gave you a fuller version."),
   ("the-willpower-instinct", "Never miss twice", "What to do on the bad days Atomic Habits doesn't plan for: stress, tiredness and the urge to give up after 1 slip.", [], ""),
   ("the-craving-mind", "Breaking bad habits", "A different way to break a bad habit. Instead of making it invisible or hard, you get curious about how it feels until it loses its pull.", [], "")],
  "out": [("Good Habits, Bad Habits", "Wendy Wood", "A research psychologist on how habits form and why willpower fades."),
          ("Better Than Before", "Gretchen Rubin", "Habits matched to your personality: what works for 1 kind of person backfires for another.")]},
 "deep-work": {"q": ["books like deep work", "what to read after deep work", "books similar to deep work"],
  "picks": [
   ("indistractable", "Rule 1: Work Deeply", "Newport fixes your calendar. Eyal fixes the moment you reach for your phone anyway: the feeling that sets off the distraction.", [2], "Part 3 handles email, chat and meetings. Rule 4 already covered most of that ground."),
   ("digital-minimalism", "Rule 3: Quit Social Media", "Rule 3 grown into a full book: a 30-day break from optional apps, then a test for which ones come back.", [1], "Chapter 2 restates the case for judging each tool by what it gives back, which Rule 3 already made."),
   ("the-one-thing", "Rule 4: Drain the Shallows", "Deep Work assumes you know what to go deep on. The One Thing helps you pick it with 1 question.", [14], "Chapter 15 is about blocking time for your most important work. Rules 1 and 4 covered that."),
   ("four-thousand-weeks", "The bigger picture", "The counterweight. Burkeman argues no system gets everything done, and that picking what to neglect is the real skill.", [], "")],
  "out": [("Slow Productivity", "Cal Newport", "Newport's 2024 follow-up: do fewer things, work at a natural pace, obsess over quality."),
          ("Stolen Focus", "Johann Hari", "A reporter's case that lost focus is a social problem, not only a personal one."),
          ("Hyperfocus", "Chris Bailey", "How to manage your attention, including when to let your mind wander on purpose.")]},
 "the-psychology-of-money": {"q": ["books like the psychology of money", "what to read after the psychology of money", "books similar to the psychology of money"],
  "picks": [
   ("i-will-teach-you-to-be-rich", "Save money", "Housel tells you why to save. Sethi gives you the accounts, the automatic transfers and the spending plan to do it.", [], ""),
   ("the-millionaire-next-door", "Wealth is what you don't see", "The survey data behind Housel's chapters 8 and 9: the typical millionaire the authors studied lived well below their means.", [3], "Chapter 4 makes the point that cars show spending, not wealth. Housel's Man in the Car Paradox already did."),
   ("the-little-book-of-common-sense-investing", "Confounding compounding", "What to buy once you've saved: low-cost index funds, and why they beat most picked funds over time.", [], ""),
   ("your-money-or-your-life", "Never enough", "Housel's idea of enough, turned into steps: count what each purchase costs in hours of your life.", [], "")],
  "out": [("Same as Ever", "Morgan Housel", "Housel's 2023 follow-up: what never changes about people, risk and money."),
          ("The Simple Path to Wealth", "JL Collins", "Letters to his daughter on spending less and putting the rest in a broad index fund."),
          ("Die with Zero", "Bill Perkins", "The opposite worry: saving so hard you never spend on what matters while you can still enjoy it.")]},
 "thinking-fast-and-slow": {"q": ["books like thinking fast and slow", "what to read after thinking fast and slow", "books similar to thinking fast and slow"],
  "picks": [
   ("the-psychology-of-money", "Choices", "The short, story-led way into money decisions. Kahneman runs the experiments. Housel shows what they look like in a bank account.", [], ""),
   ("the-willpower-instinct", "Heuristics and biases", "Why you take the treat now over the bigger reward later, and what to do about it, from Kelly McGonigal's Stanford course.", [], ""),
   ("the-craving-mind", "Two systems", "A psychiatrist on the fast, automatic mind: how reward-based learning drives cravings, and how paying attention slows it down.", [], "")],
  "out": [("Nudge", "Richard Thaler and Cass Sunstein", "How the way choices are laid out changes what people pick."),
          ("Misbehaving", "Richard Thaler", "How behavioral economics began, told by 1 of the people who started it."),
          ("The Undoing Project", "Michael Lewis", "The story of Kahneman and Amos Tversky and the work behind this book."),
          ("Noise", "Daniel Kahneman, Olivier Sibony and Cass Sunstein", "The other kind of error: when experts judging the same case disagree at random.")]},
 "meditations": {"q": ["books like meditations", "what to read after meditations", "books like meditations by marcus aurelius"],
  "picks": [
   ("the-obstacle-is-the-way", "Books 5 and 8", "Marcus's ideas as a plan for a hard week, with stories of people who used them.", [3], "Part 3 (Will) is about accepting what you can't change. Meditations says it in fewer words."),
   ("mans-search-for-meaning", "Accepting what you can't control", "The hardest test of the idea: Frankl kept the freedom to choose his attitude in a concentration camp.", [], ""),
   ("the-courage-to-be-disliked", "Ignoring the crowd", "Marcus asks you to stop living for other people's opinion. This dialogue shows how, with Adler's idea of separating your tasks from theirs.", [], ""),
   ("four-thousand-weeks", "Remembering you'll die", "A modern take on the same thought: you get about 4,000 weeks, so stop trying to fit everything in.", [13], "Chapter 13, cosmic insignificance therapy, is close to Marcus's view from above. Skim it.")],
  "out": [("Letters from a Stoic", "Seneca", "Short letters to a friend on time, anger and fear. The easiest Stoic to read."),
          ("How to Think Like a Roman Emperor", "Donald Robertson", "Marcus's life and ideas, read by a therapist."),
          ("Enchiridion", "Epictetus", "The short handbook of the teacher Marcus quotes in Meditations.")]},
 "mans-search-for-meaning": {"q": ["books like man's search for meaning", "what to read after man's search for meaning", "books similar to man's search for meaning"],
  "name": "Man's Search for Meaning",
  "picks": [
   ("meditations", "Choosing your attitude", "The same core idea 1,800 years earlier: you can't control events, only how you meet them.", [], ""),
   ("the-courage-to-be-disliked", "Meaning you choose", "Frankl was part of Alfred Adler's circle as a young man. This dialogue lays out Adler's view that you decide what your past means.", [], ""),
   ("the-subtle-art-of-not-giving-a-f-ck", "Meaning in suffering", "The blunt modern version: pick which pain is worth it, because anything you care about comes with some.", [3], "Chapter 4 makes Frankl's point that suffering can carry meaning. Skim it."),
   ("the-obstacle-is-the-way", "Facing a bad week", "The practical next step: how to act when things go wrong, not only how to see them.", [], "")],
  "out": [("When Breath Becomes Air", "Paul Kalanithi", "A neurosurgeon's memoir, written while dying, on what makes a life worth it."),
          ("The Choice", "Edith Eger", "An Auschwitz survivor who became a psychologist, on choosing freedom after trauma."),
          ("The Myth of Sisyphus", "Albert Camus", "An essay on finding a reason to go on in a world that gives none.")]},
 "the-courage-to-be-disliked": {"q": ["books like the courage to be disliked", "what to read after the courage to be disliked", "books similar to the courage to be disliked"],
  "picks": [
   ("the-subtle-art-of-not-giving-a-f-ck", "Discarding other people's tasks", "Same message, louder: choose what you care about, and stop spending yourself on the rest.", [4], "Chapter 5 says you are always choosing and always responsible. The First and Second Nights made that case."),
   ("meditations", "Living by your own judgment", "The Stoic version: what others think is outside your control, so give it no weight.", [], ""),
   ("mans-search-for-meaning", "Deny trauma", "Adler says your past doesn't decide your life. Frankl tested that in the worst place imaginable.", [], ""),
   ("essentialism", "Separation of tasks", "The practical side of being disliked: how to say no gracefully and protect your time.", [], "")],
  "out": [("The Courage to Be Happy", "Ichiro Kishimi and Fumitake Koga", "The sequel: the same 2 voices on love, work and putting Adler into practice."),
          ("The Untethered Soul", "Michael Singer", "On watching your thoughts instead of being run by them.")]},
 "i-will-teach-you-to-be-rich": {"q": ["books like i will teach you to be rich", "what to read after i will teach you to be rich", "books similar to i will teach you to be rich"],
  "picks": [
   ("the-psychology-of-money", "Conscious spending", "Sethi gives you the system. Housel explains why people with good systems still make bad money calls.", [], ""),
   ("the-little-book-of-common-sense-investing", "The myth of financial expertise", "The full case for index funds from the founder of Vanguard, with the numbers Sethi only sums up.", [6], "Chapter 7 shows funds trailing the market. Sethi's chapter 6 gave you the short version."),
   ("your-money-or-your-life", "A rich life", "Sethi says spend big on what you love. This book makes you work out what that is, in hours of your life.", [], ""),
   ("broke-millennial", "Beating the banks", "If you're starting from debt or no savings, this covers the basics Sethi moves past quickly.", [4], "Picking the Right Financial Products covers bank accounts. Sethi's chapter 2 already did.")],
  "out": [("The Simple Path to Wealth", "JL Collins", "Spend less and put the rest in 1 broad index fund, explained in letters to his daughter."),
          ("The Bogleheads' Guide to Investing", "Taylor Larimore, Mel Lindauer and Michael LeBoeuf", "The plain-English index fund guide from John Bogle's fans.")]},
 "four-thousand-weeks": {"q": ["books like four thousand weeks", "books similar to four thousand weeks", "books like 4 thousand weeks"],
  "picks": [
   ("essentialism", "The limit-embracing life", "The working method for Burkeman's idea: pick the few things that matter and cut the rest on purpose.", [3], "Chapter 4 is about trade-offs. Burkeman's chapter 1 made the same point."),
   ("rest", "Rediscovering rest", "The research on why many famous scientists and writers did only about 4 hours of focused work a day.", [], ""),
   ("meditations", "Cosmic insignificance therapy", "The oldest version of Burkeman's comfort: you are small and life is short, so act well today.", [], ""),
   ("digital-minimalism", "The intimate interrupter", "If chapter 6 hit home, this is the plan: 30 days without optional apps.", [], "")],
  "out": [("Meditations for Mortals", "Oliver Burkeman", "Burkeman's 2024 follow-up: 4 weeks of short daily chapters on living with limits."),
          ("How to Do Nothing", "Jenny Odell", "Taking your attention back from the attention economy."),
          ("Slow Productivity", "Cal Newport", "Do fewer things, work at a natural pace, obsess over quality.")]},
 "mindset": {"q": ["books like mindset", "books similar to mindset", "books like mindset by carol dweck"],
  "picks": [
   ("atomic-habits", "Ability grows with practice", "Dweck says ability grows. Clear shows how to grow it 1 small rep at a time, tied to who you believe you are.", [], ""),
   ("the-obstacle-is-the-way", "Changing mindsets", "A growth mindset for bad days: treat the setback itself as the material to work with.", [], ""),
   ("the-subtle-art-of-not-giving-a-f-ck", "Failure", "A blunter take: you only get better by doing badly first.", [6], "Chapter 7, Failure Is the Way Forward, makes Dweck's case again. Skim it."),
   ("the-courage-to-be-disliked", "You aren't stuck", "Adler's view that your past and your personality don't fix your future, as a 5-night conversation.", [], "")],
  "out": [("Grit", "Angela Duckworth", "Why sticking with 1 goal for years matters more than talent."),
          ("Peak", "Anders Ericsson and Robert Pool", "How experts get good: the research behind deliberate practice."),
          ("Think Again", "Adam Grant", "Changing your mind as a skill.")]},
 "essentialism": {"q": ["books like essentialism", "books similar to essentialism"],
  "picks": [
   ("the-one-thing", "Extreme criteria", "Essentialism trims the list. The One Thing asks which single item on it makes the rest easier or unneeded.", [3], "Chapter 4 says not everything matters equally. McKeown's trade-off chapter already made that point."),
   ("four-thousand-weeks", "Trade-offs", "Why you'll never clear the list, and why that's a relief.", [1], "Chapter 1 is about accepting limits and choosing. McKeown's trade-off chapter covered it."),
   ("make-time", "Protect the asset", "A daily method for the same idea: choose 1 Highlight each day and guard the time for it.", [], ""),
   ("deep-work", "Escape", "Once you've cut the extras, this shows how to do the remaining work with full focus.", [], "")],
  "out": [("The Power of Less", "Leo Babauta", "Set a small limit on everything, from tasks to inbox time, and keep only what fits."),
          ("Slow Productivity", "Cal Newport", "Do fewer things, work at a natural pace, obsess over quality.")]},
 "the-power-of-habit": {"q": ["books like the power of habit", "books similar to the power of habit"],
  "picks": [
   ("atomic-habits", "The habit loop", "Duhigg explains the loop. Clear turns it into 4 laws you can use on any habit tomorrow.", [2], "Chapter 3 lays out cue, craving, response, reward. Duhigg's chapter 1 gave you most of it."),
   ("tiny-habits", "Keystone habits", "The smallest possible start, and why a celebration right after makes a habit stick.", [], ""),
   ("the-craving-mind", "The craving brain", "Duhigg says cravings drive the loop. Brewer, a psychiatrist, shows how to weaken them by paying attention.", [], ""),
   ("the-willpower-instinct", "Willpower as a habit", "Duhigg's Starbucks chapter treats willpower as something you train. McGonigal's whole book is about training it.", [], "")],
  "out": [("Smarter Faster Better", "Charles Duhigg", "Duhigg's follow-up on motivation, focus, goals and decisions."),
          ("Good Habits, Bad Habits", "Wendy Wood", "A research psychologist on how habits form and why willpower fades.")]},
}
