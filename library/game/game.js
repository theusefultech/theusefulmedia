// Mystery Book: 1 nonfiction book a day, 6 clues.
(function () {
  "use strict";
  var START = new Date(2026, 10, 12); // puzzle No. 1 = 12 Nov 2026, local time
  var P = [
    { a: "The Psychology of Money", by: "Morgan Housel, 2020", cover: "the-psychology-of-money", idea: "Wealth is what you don't see. The money you didn't spend is the wealth.", clues: ["Published in 2020.", "Built from 19 short stories about how people think about money.", "The author was a partner at a venture capital firm.", "Big idea: doing well with money depends more on behavior than on intelligence.", "One chapter says the hardest financial skill is getting the goalpost to stop moving.", "Subtitle: timeless lessons on wealth, greed, and happiness."] },
    { a: "Atomic Habits", by: "James Clear, 2018", cover: "atomic-habits", idea: "The 2 minute rule: shrink a new habit until it takes 2 minutes.", url: "/library/ideas/the-2-minute-rule/", clues: ["Published in 2018.", "The author built a large email newsletter before writing it.", "Built around 4 laws of behavior change.", "Argues that getting 1% better each day compounds into big results.", "Says to focus on systems instead of goals.", "Subtitle: an easy and proven way to build good habits and break bad ones."] },
    { a: "Deep Work", by: "Cal Newport, 2016", cover: "deep-work", idea: "Book deep work blocks in your calendar like meetings, and protect them.", clues: ["Published in 2016.", "The author is a computer science professor at Georgetown University.", "Gives a name to low-value tasks done while distracted: shallow work.", "The second half is a set of 4 rules.", "One of those rules tells you to quit social media.", "Subtitle: rules for focused success in a distracted world."] },
    { a: "Man’s Search for Meaning", by: "Viktor Frankl, 1946", cover: "mans-search-for-meaning", idea: "You can't always choose what happens to you, but you can choose how you respond.", clues: ["First published in German in 1946.", "The author was a psychiatrist from Vienna.", "Part 1 describes his years in Nazi concentration camps.", "Part 2 explains the therapy he founded, logotherapy.", "Argues the main human drive is the search for purpose.", "The last word of the title is Meaning."] },
    { a: "Mindset", by: "Carol Dweck, 2006", cover: "mindset", idea: "Praise effort and strategy, not talent.", clues: ["Published in 2006.", "The author is a psychology professor at Stanford.", "Compares 2 beliefs about whether ability can change.", "Its research found that praising intelligence can make children avoid challenges.", "Applies the idea to parenting, business, school and relationships.", "Subtitle: the new psychology of success."] },
    { a: "The Power of Habit", by: "Charles Duhigg, 2012", cover: "the-power-of-habit", idea: "Keep the cue and the reward. Swap only the routine.", clues: ["Published in 2012.", "The author was a reporter at The New York Times.", "Describes a 3 part loop: cue, routine, reward.", "Introduces keystone habits that set off other changes.", "Tells how Alcoa's CEO focused the whole company on worker safety.", "Subtitle: why we do what we do in life and business."] },
    { a: "Essentialism", by: "Greg McKeown, 2014", cover: "essentialism", idea: "If it isn't a clear yes, it's a clear no.", clues: ["Published in 2014.", "Its motto is less, but better.", "Suggests scoring options and dropping anything below 90 out of 100.", "Warns that if you don't prioritize your life, someone else will.", "Treats saying no gracefully as a skill to practice.", "Subtitle: the disciplined pursuit of less."] },
    { a: "Meditations", by: "Marcus Aurelius, about 170 to 180 AD", cover: "meditations", idea: "Spend your energy only on what is in your control.", clues: ["Written about 1,850 years ago.", "The author never meant it to be published. It was a private notebook.", "Written in Greek by a Roman.", "The author ruled an empire while writing it.", "Split into 12 short books.", "A founding text for modern readers of Stoicism."] },
    { a: "I Will Teach You to Be Rich", by: "Ramit Sethi, 2009", cover: "i-will-teach-you-to-be-rich", idea: "Automate your saving so it happens on payday without willpower.", clues: ["First published in 2009.", "Laid out as a 6 week program.", "Big idea: automate your money so good choices happen by default.", "Says spend lavishly on what you love and cut hard on what you don't.", "Calls its budget a conscious spending plan.", "The title is a promise to make you rich."] },
    { a: "Thinking, Fast and Slow", by: "Daniel Kahneman, 2011", cover: "thinking-fast-and-slow", idea: "Before a big decision, check if you're anchored on the first number you heard.", clues: ["Published in 2011.", "The author was a psychologist who won the Nobel Prize in economics.", "Describes 2 systems of thought: 1 quick and intuitive, 1 slow and deliberate.", "Covers biases like anchoring and loss aversion.", "Separates the experiencing self from the remembering self.", "The title names 2 speeds."] },
    { a: "The 7 Habits of Highly Effective People", by: "Stephen R. Covey, 1989", cover: "the-7-habits-of-highly-effective-people", idea: "Begin with the end in mind: write what you want said about you, then work back.", clues: ["First published in 1989.", "Moves from private victory to public victory.", "One habit: begin with the end in mind.", "Another: seek first to understand, then to be understood.", "The last habit is called sharpen the saw.", "There is a number in the title."] },
    { a: "How to Win Friends and Influence People", by: "Dale Carnegie, 1936", cover: "how-to-win-friends-and-influence-people", idea: "Use people's names. It tells them they matter to you.", clues: ["First published in 1936.", "Grew out of the author's public speaking courses.", "Advises never to criticize, condemn or complain.", "Says a person's name is the sweetest sound to them.", "Tells you to take a real interest in other people.", "The title mentions friends."] },
    { a: "Indistractable", by: "Nir Eyal, 2019", cover: "indistractable", idea: "Timebox your day. Plan your time, not just your to-do list.", clues: ["Published in 2019.", "The author's earlier book taught companies to build habit-forming products.", "Argues distraction starts with internal triggers, not with your phone.", "Recommends timeboxing your calendar.", "Suggests pacts that make getting distracted harder.", "Subtitle: how to control your attention and choose your life."] },
    { a: "Rich Dad Poor Dad", by: "Robert T. Kiyosaki, 1997", cover: "", idea: "Buy things that put money in your pocket before things that take it out.", clues: ["First published in 1997.", "Co-written with an accountant, Sharon Lechter.", "Compares the money lessons of 2 father figures.", "Defines an asset as something that puts money in your pocket.", "Says the rich don't work for money.", "The title names 2 dads."] },
    { a: "The Millionaire Next Door", by: "Thomas J. Stanley and William D. Danko, 1996", cover: "the-millionaire-next-door", idea: "Wealth is mostly what you keep, not what you earn or show.", clues: ["Published in 1996.", "Written by 2 researchers who surveyed actual millionaires.", "Found many wealthy people live well below their means.", "Splits people into prodigious and under accumulators of wealth.", "Says high income and real wealth are often different people.", "Subtitle: the surprising secrets of America's wealthy."] },
    { a: "Grit", by: "Angela Duckworth, 2016", cover: "grit", idea: "Pick 1 top goal and let it organize the smaller ones.", clues: ["Published in 2016.", "The author is a psychology professor at the University of Pennsylvania.", "Studies which West Point cadets survive their first summer.", "Includes a short self-scoring scale you can take.", "Argues effort counts twice: once for skill, once for results.", "Subtitle: the power of passion and perseverance."] },
    { a: "Tiny Habits", by: "BJ Fogg, 2019", cover: "tiny-habits", idea: "After an existing habit, do a tiny new one, then celebrate right away.", clues: ["Published at the very end of 2019.", "The author founded a behavior design lab at Stanford.", "Sums up behavior as B = MAP.", "Famous example: floss just 1 tooth.", "Calls the good feeling after a small win Shine.", "Subtitle: the small changes that change everything."] },
    { a: "The Obstacle Is the Way", by: "Ryan Holiday, 2014", cover: "the-obstacle-is-the-way", idea: "Ask what this problem lets you practice, then act on that.", clues: ["Published in 2014.", "The author was once marketing director at American Apparel.", "Built on 3 disciplines: perception, action and will.", "Draws on the Stoics, especially Marcus Aurelius.", "Its title comes from a line in Meditations.", "Subtitle: the timeless art of turning trials into triumph."] },
    { a: "Four Thousand Weeks", by: "Oliver Burkeman, 2021", cover: "four-thousand-weeks", idea: "You will never get it all done, so choose what to neglect on purpose.", clues: ["Published in 2021.", "The author wrote a long-running Guardian column on psychology.", "Argues that productivity tricks make busyness worse.", "Its title is roughly the length of an average human life.", "Suggests deciding in advance what you will fail at.", "Subtitle: time management for mortals."] },
    { a: "The One Thing", by: "Gary Keller with Jay Papasan, 2013", cover: "the-one-thing", idea: "Ask: what's the 1 thing I can do such that everything else gets easier?", clues: ["Published in 2013.", "The lead author co-founded a large real estate company.", "Uses falling dominoes to explain how small wins grow.", "Built around a single focusing question.", "Tells you to time block your most important work.", "Its title is a number and a noun."] },
    { a: "The Simple Path to Wealth", by: "JL Collins, 2016", cover: "the-simple-path-to-wealth", idea: "Spend less than you earn and put the rest in low-cost index funds.", clues: ["Published in 2016.", "Began as letters the author wrote to his daughter.", "Recommends broad, low-cost stock index funds.", "Talks about building enough money to say no to a bad job.", "The foreword is by Mr. Money Mustache.", "Subtitle: your road map to financial independence and a rich, free life."] },
    { a: "Your Money or Your Life", by: "Vicki Robin and Joe Dominguez, 1992", cover: "your-money-or-your-life", idea: "Price things in hours of your life, using your real hourly wage.", clues: ["First published in 1992.", "Laid out as a 9 step program.", "Has you work out your real hourly wage after work costs.", "Calls money something you trade your life energy for.", "Helped start the financial independence movement.", "The title is a robber's demand."] },
    { a: "Make Time", by: "Jake Knapp and John Zeratsky, 2018", cover: "make-time", idea: "Pick 1 Highlight each day and protect time for it.", clues: ["Published in 2018.", "Both authors designed products at Google.", "They also wrote a book about running 5 day sprints.", "Each day starts by choosing a Highlight.", "The method has 4 parts: Highlight, Laser, Energize, Reflect.", "Subtitle: how to focus on what matters every day."] },
    { a: "Digital Minimalism", by: "Cal Newport, 2019", cover: "digital-minimalism", idea: "Take 30 days off optional tech, then add back only what earns its place.", clues: ["Published in 2019.", "The author also wrote a famous book about deep focus.", "Proposes a 30 day digital declutter.", "Warns about solitude deprivation.", "Argues for using fewer apps on purpose, not more.", "Subtitle: choosing a focused life in a noisy world."] },
    { a: "Influence", by: "Robert B. Cialdini, 1984", cover: "influence", idea: "Notice when reciprocity is being used on you: a small gift before a big ask.", clues: ["First published in 1984.", "The author is a psychology professor at Arizona State University.", "He went undercover in sales jobs to research it.", "Names principles like reciprocity, scarcity and social proof.", "A later edition added a seventh principle, unity.", "Subtitle: the psychology of persuasion."] },
    { a: "The Almanack of Naval Ravikant", by: "Eric Jorgenson, 2020", cover: "the-almanack-of-naval-ravikant", idea: "Build specific knowledge: skills that feel like play to you and work to others.", clues: ["Published in 2020.", "Compiled from tweets, podcasts and essays by someone else.", "Its subject co-founded AngelList.", "Has 2 halves: wealth and happiness.", "Was also given away as a free ebook.", "The title says it's an almanack."] },
    { a: "Quiet", by: "Susan Cain, 2012", cover: "quiet", idea: "Plan recovery time after social events, like you would after exercise.", clues: ["Published in 2012.", "The author was a corporate lawyer before writing it.", "Her TED talk on the topic is one of the most watched.", "Questions why schools and offices reward the loudest voice.", "Is about introverts.", "Subtitle: the power of introverts in a world that can't stop talking."] },
    { a: "Ikigai", by: "Hector Garcia and Francesc Miralles, 2016", cover: "ikigai", idea: "Stop eating when you're about 80% full.", clues: ["First published in 2016.", "The 2 authors visited a village known for long lives in Okinawa.", "Explains a Japanese idea for your reason to get up each morning.", "Mentions hara hachi bu: eat until 80% full.", "Draws on logotherapy and flow.", "Subtitle: the Japanese secret to a long and happy life."] },
    { a: "Getting Things Done", by: "David Allen, 2001", cover: "", idea: "If a task takes under 2 minutes, do it now.", url: "/library/ideas/the-2-minute-rule/", clues: ["First published in 2001.", "Built around 5 steps: capture, clarify, organize, reflect, engage.", "Has a famous rule about tasks that take under 2 minutes.", "Asks you to do a weekly review of everything on your plate.", "Aims for a calm state the author calls mind like water.", "Subtitle: the art of stress-free productivity."] },
    { a: "The Total Money Makeover", by: "Dave Ramsey, 2003", cover: "the-total-money-makeover", idea: "Save $1,000 first, then pay debts from the smallest balance up.", clues: ["First published in 2003.", "The author is a radio host who teaches people to get out of debt.", "Built around 7 baby steps.", "Step 1 is a small cash buffer of $1,000.", "Step 2 pays off debts from the smallest balance to the largest.", "The method has a snow-related name."] },
    { a: "The Subtle Art of Not Giving a F*ck", by: "Mark Manson, 2016", cover: "the-subtle-art-of-not-giving-a-f-ck", idea: "You have a limited amount to care about, so choose what is worth it.", clues: ["Published in 2016.", "The author started as a blogger.", "Argues that you only have so much to care about.", "1 chapter is titled You Are Not Special.", "The cover is plain and the title is censored.", "Subtitle: a counterintuitive approach to living a good life."] },
    { a: "The Willpower Instinct", by: "Kelly McGonigal, 2011", cover: "the-willpower-instinct", idea: "When the urge hits, wait 10 minutes before you give in.", clues: ["Published in 2011.", "The author is a health psychologist.", "It grew out of a Stanford course for the public.", "The book is laid out as a 10 week course.", "Offers a rule about waiting 10 minutes.", "Subtitle: how self-control works, why it matters, and what you can do to get more of it."] },
    { a: "The Courage to Be Disliked", by: "Ichiro Kishimi and Fumitake Koga, 2013", cover: "the-courage-to-be-disliked", idea: "Separate your tasks from other people's tasks, and stop living for their approval.", clues: ["First published in Japan in 2013.", "2 authors wrote it.", "It is written as a conversation between a philosopher and a young man.", "Draws on the psychology of Alfred Adler.", "Teaches the separation of tasks.", "Argues that freedom means accepting that some people will dislike you."] },
    { a: "Can't Hurt Me", by: "David Goggins, 2018", cover: "", idea: "When you think you're done, you're only about 40% done.", clues: ["Published in 2018.", "The author served in the US military.", "He went through Navy SEAL Hell Week 3 times.", "Introduces the 40% rule.", "Each chapter ends with a challenge for the reader.", "Subtitle: master your mind and defy the odds."] },
    { a: "The Power of Now", by: "Eckhart Tolle, 1997", cover: "", idea: "Watch your thoughts instead of becoming them.", clues: ["First published in Canada in 1997.", "The author was born in Germany.", "Much of it is written as questions and answers.", "Says you are not the voice in your head.", "A later book by the same author was an Oprah's Book Club pick.", "Subtitle: a guide to spiritual enlightenment."] },
    { a: "Sapiens", by: "Yuval Noah Harari, 2011", cover: "", idea: "Humans rule the planet because we cooperate around shared stories.", clues: ["First published in Hebrew in 2011.", "The author teaches history at the Hebrew University of Jerusalem.", "Calls the farming revolution history's biggest fraud.", "It is split into 4 parts, starting with the Cognitive Revolution.", "Argues that shared myths let strangers cooperate.", "Subtitle: a brief history of humankind."] },
    { a: "Range", by: "David Epstein, 2019", cover: "", idea: "Sample widely before you narrow down.", clues: ["Published in 2019.", "The author's earlier book was about sports science.", "Opens by comparing Tiger Woods and Roger Federer.", "Separates kind learning environments from wicked ones.", "Argues against specializing early.", "Subtitle: why generalists triumph in a specialized world."] },
    { a: "Show Your Work", by: "Austin Kleon, 2014", cover: "", idea: "Share something small every day.", clues: ["Published in 2014.", "The author calls himself a writer who draws.", "It follows his earlier book Steal Like an Artist.", "It has 10 short chapters.", "1 chapter says to share something small every day.", "Subtitle: 10 ways to share your creativity and get discovered."] },
    { a: "The War of Art", by: "Steven Pressfield, 2002", cover: "", idea: "Show up like a professional every day, whether you feel like it or not.", clues: ["Published in 2002.", "The author also wrote The Legend of Bagger Vance.", "It is split into 3 short books.", "Gives the enemy of creative work a name: Resistance.", "Says the cure is to turn pro.", "Subtitle: break through the blocks and win your inner creative battles."] },
    { a: "Feeling Good", by: "David D. Burns, 1980", cover: "", idea: "Catch the thinking error behind a bad mood, and answer it on paper.", clues: ["First published in 1980.", "The author is a psychiatrist.", "Lists 10 common thinking errors.", "Brought cognitive therapy to general readers.", "Teaches you to write a thought down and talk back to it.", "Subtitle: the new mood therapy."] },
    { a: "Mastery", by: "Robert Greene, 2012", cover: "mastery", idea: "Spend years as an apprentice before you try to be original.", clues: ["Published in 2012.", "The author's first book was about power.", "Tells the stories of figures like Leonardo da Vinci and Charles Darwin.", "Says the apprenticeship phase takes years.", "Argues that mastery comes from long practice, not raw talent.", "The title is 1 word."] },
    { a: "Never Split the Difference", by: "Chris Voss with Tahl Raz, 2016", cover: "", idea: "Repeat the last few words they said, and let them keep talking.", clues: ["Published in 2016.", "The author was an FBI hostage negotiator.", "Teaches mirroring: repeat the last few words someone said.", "Says to aim for \"that's right\", not \"you're right\".", "Recommends questions that start with how or what.", "Subtitle: negotiating as if your life depended on it."] },
    { a: "Start With Why", by: "Simon Sinek, 2009", cover: "", idea: "Tell people why you do it before what you do.", clues: ["Published in 2009.", "It grew into one of the most watched TED talks.", "Draws 3 circles: why, how and what.", "Uses Apple and the Wright brothers as examples.", "Argues that people buy why you do something.", "Subtitle: how great leaders inspire everyone to take action."] },
    { a: "Why We Sleep", by: "Matthew Walker, 2017", cover: "why-we-sleep", idea: "Go to bed and get up at the same time every day.", clues: ["Published in 2017.", "The author is British.", "He runs a sleep research center at UC Berkeley.", "Covers what dreams do for memory and mood.", "Ends with 12 tips for healthy sleep.", "Subtitle: unlocking the power of sleep and dreams."] },
    { a: "Dopamine Nation", by: "Anna Lembke, 2021", cover: "dopamine-nation", idea: "Take 30 days off the thing you overdo.", clues: ["Published in 2021.", "The author is an addiction psychiatrist at Stanford.", "She appeared in the documentary The Social Dilemma.", "Compares pleasure and pain to a seesaw.", "Suggests a 30 day break from your drug of choice.", "Subtitle: finding balance in the age of indulgence."] },
    { a: "Outlive", by: "Peter Attia with Bill Gifford, 2023", cover: "outlive", idea: "Train now for the body you want in your last decade.", clues: ["Published in 2023.", "The author is a doctor who trained as a surgeon.", "Calls 4 chronic diseases the Four Horsemen.", "Calls the last 10 years of life the Marginal Decade.", "Says exercise is the strongest longevity tool we have.", "Subtitle: the science and art of longevity."] },
    { a: "The 48 Laws of Power", by: "Robert Greene, 1998", cover: "the-48-laws-of-power", idea: "Never outshine the master.", clues: ["Published in 1998.", "It was produced with Joost Elffers.", "Each law comes with stories from history.", "Some US prisons have banned it.", "Law 1: never outshine the master.", "The number in the title is how many laws it has."] },
    { a: "Die With Zero", by: "Bill Perkins, 2020", cover: "", idea: "Spend on experiences while you can still enjoy them.", clues: ["Published in 2020.", "The author is a hedge fund manager and high-stakes poker player.", "Calls the lasting value of experiences memory dividends.", "Suggests planning experiences by decade, in time buckets.", "Argues against saving everything to the end of your life.", "Subtitle: getting all you can from your money and your life."] },
    { a: "Rest", by: "Alex Soojung-Kim Pang, 2016", cover: "rest", idea: "Stop focused work after about 4 hours and rest on purpose.", clues: ["Published in 2016.", "The author has a PhD in the history of science and consults in Silicon Valley.", "Finds that many famous scientists and writers did about 4 hours of hard work a day.", "Treats walks, naps, sleep and hobbies as skills you can practice.", "The author later wrote Shorter, a book about the 4 day week.", "Subtitle: why you get more done when you work less."] },
    { a: "The Intelligent Investor", by: "Benjamin Graham, 1949", cover: "", idea: "Buy only with a margin of safety: pay well below what it's worth.", clues: ["First published in 1949.", "The author taught at Columbia Business School.", "Warren Buffett was one of his students.", "Describes the market as a moody business partner called Mr. Market.", "Its last chapter is about the margin of safety.", "Later editions add commentary by the journalist Jason Zweig."] },
    { a: "Hooked", by: "Nir Eyal, 2014", cover: "", idea: "Notice the variable reward that keeps you coming back to an app.", clues: ["Published in 2014.", "It was written with Ryan Hoover, who went on to found Product Hunt.", "Built around a 4 step model: trigger, action, variable reward, investment.", "Explains why feeds that change every time you open them are hard to put down.", "The author later wrote a book on how to resist those same products.", "Subtitle: how to build habit-forming products."] },
    { a: "The Lean Startup", by: "Eric Ries, 2011", cover: "", idea: "Ship the smallest test version and learn from real users.", clues: ["Published in 2011.", "The author co-founded the 3D avatar company IMVU.", "Made the term minimum viable product famous.", "Built around a loop: build, measure, learn.", "Calls a change of strategy after a failed test a pivot.", "Subtitle: how today's entrepreneurs use continuous innovation to create radically successful businesses."] },
    { a: "Broke Millennial", by: "Erin Lowry, 2017", cover: "broke-millennial", idea: "Have the money talk with your partner before you combine finances.", clues: ["Published in 2017.", "The author ran a personal finance blog with the same name before the book.", "Written for people in their 20s and 30s.", "Covers credit scores, student loans and splitting bills with friends.", "It grew into a series, with later books on investing and on talking about money.", "Subtitle: stop scraping by and get your financial life together."] },
    { a: "Thinking in Bets", by: "Annie Duke, 2018", cover: "", idea: "Judge a decision by how you made it, not by how it turned out.", clues: ["Published in 2018.", "The author was a professional poker player and won a World Series of Poker bracelet.", "Before poker she studied cognitive psychology at the University of Pennsylvania.", "Opens with a famous Super Bowl play call that was blamed for a loss.", "Names the habit of judging a choice by its outcome: resulting.", "Subtitle: making smarter decisions when you don't have all the facts."] },
    { a: "Ego Is the Enemy", by: "Ryan Holiday, 2016", cover: "", idea: "Stay a student, especially right after you win.", clues: ["Published in 2016.", "The author left college at 19 to apprentice under the writer Robert Greene.", "Split into 3 parts: Aspire, Success and Failure.", "Says to stay a student at every stage of a career.", "Uses stories from figures such as Howard Hughes and General Sherman.", "The title is 4 words and ends with Enemy."] },
    { a: "The Little Book of Common Sense Investing", by: "John C. Bogle, 2007", cover: "the-little-book-of-common-sense-investing", idea: "Buy a low-cost index fund that owns the whole market and hold it for decades.", clues: ["First published in 2007.", "The author founded Vanguard in 1975.", "He launched the first index fund for ordinary investors.", "Argues that fees eat most of the gap between funds and the market.", "A 10th anniversary edition came out in 2017.", "Subtitle: the only way to guarantee your fair share of stock market returns."] },
    { a: "The 4-Hour Workweek", by: "Tim Ferriss, 2007", cover: "", idea: "Find the 20% of work that brings 80% of results, and drop the rest.", clues: ["Published in 2007.", "The author ran a sports supplement company before he wrote it.", "Built around 4 steps that spell DEAL: definition, elimination, automation, liberation.", "Made mini-retirements and virtual assistants popular ideas.", "The author later became known for a long-running interview podcast.", "Subtitle: escape 9-5, live anywhere, and join the new rich."] },
    { a: "Misbehaving", by: "Richard Thaler, 2015", cover: "", idea: "People value what they own more than the same thing they don't own.", clues: ["Published in 2015.", "The author won the Nobel Prize in economics 2 years later.", "He also co-wrote a book about choice architecture called Nudge.", "Splits people into Econs, who follow the textbook, and Humans, who don't.", "Tells the story of coffee mug experiments behind the endowment effect.", "Subtitle: the making of behavioral economics."] },
    { a: "The Craving Mind", by: "Judson Brewer, 2017", cover: "the-craving-mind", idea: "When a craving hits, get curious about how it really feels.", clues: ["Published in 2017.", "The author is a psychiatrist and neuroscientist who studies mindfulness.", "In his study, mindfulness training helped smokers quit about twice as well as a standard program.", "Says rewards drive habits, and paying close attention changes the reward.", "The author later wrote Unwinding Anxiety.", "Subtitle: from cigarettes to smartphones to love, why we get hooked and how we can break bad habits."] },
    { a: "Think and Grow Rich", by: "Napoleon Hill, 1937", cover: "", idea: "Write your goal and a date, then read it aloud every morning and night.", clues: ["Published in 1937, during the Great Depression.", "The author said Andrew Carnegie urged him to study successful people.", "Laid out as 13 steps to riches.", "The first step is desire.", "The last step is called the sixth sense.", "The title is 4 words and ends with Rich."] },
    { a: "The Personal MBA", by: "Josh Kaufman, 2010", cover: "", idea: "Learn business from a short list of great books, not a degree.", clues: ["Published in 2010.", "It started as a free reading list the author posted online.", "The author skipped business school and read hundreds of business books instead.", "Says every business has 5 parts: value creation, marketing, sales, value delivery and finance.", "The author later wrote The First 20 Hours, about learning skills fast.", "Subtitle: master the art of business."] },
    { a: "The Daily Stoic", by: "Ryan Holiday and Stephen Hanselman, 2016", cover: "", idea: "Read 1 short page each morning and use it that day.", clues: ["Published in 2016.", "Written by 2 authors.", "Has 1 page for every day of the year, including February 29.", "Each page opens with a line from Seneca, Epictetus or Marcus Aurelius.", "It is organized by month, with a theme for each month.", "Subtitle: 366 meditations on wisdom, perseverance, and the art of living."] },
    { a: "Confessions of an Advertising Man", by: "David Ogilvy, 1963", cover: "", idea: "Make the headline promise the reader a benefit.", clues: ["Published in 1963.", "The author once sold cooking stoves door to door and wrote a sales manual about it.", "He founded an ad agency in New York in 1948.", "Says 5 times as many people read the headline as read the rest of the ad.", "He wrote a famous car ad about the loudest noise being the electric clock.", "The author calls the book a confession."] },
    { a: "Antifragile", by: "Nassim Nicholas Taleb, 2012", cover: "", idea: "Keep most of your bets very safe and a small part very bold.", clues: ["Published in 2012.", "The author was an options trader before he wrote books.", "His earlier book is The Black Swan.", "Sorts things into 3 kinds: fragile, robust and the opposite of fragile.", "Recommends a barbell: very safe on one side, very bold on the other.", "Subtitle: things that gain from disorder."] },
  ];
  var EXTRA = ["The Body Keeps the Score", "The Black Swan", "Nudge", "Steal Like an Artist"];
  var ALL = P.map(function (p) { return p.a; }).concat(EXTRA).sort();

  var root = document.querySelector("[data-game]");
  if (!root) return;
  var today = new Date(); today.setHours(0, 0, 0, 0);
  var dayN = Math.max(0, Math.round((today - START) / 86400000));
  var no = dayN + 1, pz = P[dayN % P.length];
  var key = "lib:game:" + no;
  var s; try { s = JSON.parse(localStorage.getItem(key)) || null; } catch (e) { s = null; }
  s = s || { shown: 1, wrong: [], won: false, lost: false };

  var $ = function (q) { return root.querySelector(q); };
  function rnd(n) { var x = Math.sin(n * 7919 + no * 104729) * 10000; return x - Math.floor(x); }
  var others = ALL.filter(function (b) { return b !== pz.a; }).map(function (b, i) { return { b: b, r: rnd(i + 1) }; })
    .sort(function (x, y) { return x.r - y.r; }).slice(0, 7).map(function (x) { return x.b; });
  var starters = others.concat([pz.a]).map(function (b, i) { return { b: b, r: rnd(i + 50) }; })
    .sort(function (x, y) { return x.r - y.r; }).map(function (x) { return x.b; });
  $("[data-no]").textContent = "No. " + no;
  var cluesEl = $("[data-clues]"), counter = $("[data-counter]"), input = $("[data-guess]"), opts = $("[data-opts]");
  var playEl = $("[data-play]"), doneEl = $("[data-done]"), note = $("[data-note]");

  function save() { try { localStorage.setItem(key, JSON.stringify(s)); } catch (e) {} }
  function done() { return s.won || s.lost; }

  function renderClues(newIdx) {
    cluesEl.innerHTML = "";
    pz.clues.forEach(function (t, i) {
      var open = i < s.shown || done();
      var d = document.createElement("div");
      d.className = "clue" + (open ? "" : " locked") + (i === newIdx ? " rise" : "");
      var n = document.createElement("span"); n.className = "n"; n.textContent = String(i + 1).padStart(2, "0");
      var tx = document.createElement("span"); tx.textContent = open ? t : "Opens after a wrong guess";
      d.appendChild(n); d.appendChild(tx); cluesEl.appendChild(d);
    });
    counter.textContent = "Clue " + (done() ? 6 : s.shown) + "/6";
    var mc = document.querySelector("[data-mcover]");
    if (mc) {
      if (!pz.cover || done()) { mc.hidden = true; }
      else {
        var im = mc.querySelector("img"); if (!im.getAttribute("src")) im.src = "/library/img/covers/" + pz.cover + ".webp?v=2";
        var B = [24, 19, 15, 11, 8, 5][Math.min(5, s.shown - 1)], Z = [1.55, 1.45, 1.35, 1.25, 1.15, 1.05][Math.min(5, s.shown - 1)];
        mc.style.setProperty("--blur", B + "px"); mc.style.setProperty("--zoom", Z); mc.hidden = false;
      }
    }
  }
  function renderOpts() {
    var q = input.value.trim().toLowerCase();
    var list = q ? ALL.filter(function (b) { return b.toLowerCase().indexOf(q) !== -1; }).slice(0, 8) : starters;
    opts.innerHTML = "";
    list.forEach(function (b) {
      var btn = document.createElement("button");
      btn.type = "button"; btn.className = "opt"; btn.textContent = b;
      if (s.wrong.indexOf(b) !== -1) btn.disabled = true;
      btn.addEventListener("click", function () { guess(b); });
      opts.appendChild(btn);
    });
    if (!list.length) opts.innerHTML = '<p style="color:var(--muted);font-size:15px">No match. Try a shorter word.</p>';
  }
  function grid() {
    var used = s.won ? s.wrong.length + 1 : 6, out = [];
    for (var i = 0; i < 6; i++) out.push(s.won && i === s.wrong.length ? "win" : (i < used ? "miss" : "none"));
    return out;
  }
  function renderDone(animate) {
    playEl.hidden = true; doneEl.hidden = false;
    $("[data-r-label]").textContent = s.won ? "SOLVED IN " + (s.wrong.length + 1) + " OF 6 CLUES" : "NOT TODAY. HERE IT IS";
    $("[data-r-title]").textContent = pz.a;
    $("[data-r-by]").textContent = pz.by;
    var cv = $("[data-r-cover]");
    cv.innerHTML = pz.cover ? '<img src="/library/img/covers/' + pz.cover + '.webp?v=2" alt="' + pz.a.replace(/"/g, "") + ' cover" width="110" height="168">' : '<div class="nocover">' + pz.a + "</div>";
    var g = $("[data-r-grid]"); g.innerHTML = "";
    grid().forEach(function (k, i) {
      var d = document.createElement("div"); d.className = "sq" + (animate ? " pop" : "");
      d.style.background = k === "win" ? "#4E8A6C" : (k === "miss" ? "#B8913A" : "#33463C");
      d.style.animationDelay = (0.25 + i * 0.09).toFixed(2) + "s"; g.appendChild(d);
    });
    $("[data-r-idea]").textContent = pz.idea;
    var buy = document.querySelector("[data-r-buy]"); if (buy) { buy.setAttribute("data-buy", pz.a + " " + pz.by.split(",")[0]); if (window.LibBuy) window.LibBuy(buy); }
    var link = $("[data-r-link]");
    if (pz.url) { link.href = pz.url; link.hidden = false; } else link.hidden = true;
    if (animate) { var c = $("[data-r-card]"); c.classList.remove("flipin"); void c.offsetWidth; c.classList.add("flipin");
      setTimeout(function () { if (window.LibAsk) window.LibAsk(c.parentNode.children[1], "win"); }, 1400); }
    document.querySelectorAll("[data-r-dog]").forEach(function (d) { d.hidden = d.getAttribute("data-r-dog") !== (s.won ? "win" : "lose"); });
    var st = streak(); document.querySelector("[data-streak]").textContent = st + (st === 1 ? " day" : " days");
    var nx = P[(dayN + 1) % P.length], tz = document.querySelector("[data-teaser]");
    if (tz) {
      tz.hidden = false;
      document.querySelector("[data-teaser-cover]").innerHTML = nx.cover ? '<img src="/library/img/covers/' + nx.cover + '.webp?v=2" alt="" width="70" height="106">' : "?";
      document.querySelector("[data-teaser-t]").textContent = nx.cover ? "Can you guess it from the cover?" : "No cover clue for this one. Good luck.";
      var si = window.LibStamps && window.LibStamps.streakInfo ? window.LibStamps.streakInfo() : null, fl = document.querySelector("[data-freeze-line]");
      if (fl && si) fl.innerHTML = si.freezes ? '<span class="freeze-chip">' + si.freezes + (si.freezes === 1 ? " streak freeze" : " streak freezes") + '</span> Miss a day and your streak stays.' : "Solve 7 days in a row to earn a streak freeze.";
    }
    var gsAll = window.LibStamps ? window.LibStamps.games() : [];
    var pl = gsAll.filter(function (g) { return g.won || g.lost; }).length, wn = gsAll.filter(function (g) { return g.won; }).length;
    var sEl = $("[data-stats]");
    if (sEl) sEl.innerHTML = [["Played", pl], ["Win %", pl ? Math.round(wn / pl * 100) : 0], ["Streak", st], ["Best", window.LibStamps ? window.LibStamps.bestStreak(gsAll) : st]]
      .map(function (x) { return '<div class="stat"><b>' + x[1] + '</b><span>' + x[0] + '</span></div>'; }).join("");
    if (animate) {
      if (window.LibStamps) window.LibStamps.check();
      if (s.won && window.LibConfetti) setTimeout(function () { window.LibConfetti($("[data-r-card]")); }, 350);
    }
    tick();
  }
  function tick() {
    var el = $("[data-countdown]"); if (!el) return;
    var n = new Date(), m = new Date(n); m.setHours(24, 0, 0, 0);
    var sec = Math.max(0, Math.floor((m - n) / 1000));
    el.textContent = [Math.floor(sec / 3600), Math.floor(sec % 3600 / 60), sec % 60].map(function (x) { return String(x).padStart(2, "0"); }).join(":");
    if (!tick.t) tick.t = setInterval(tick, 1000);
    if (sec === 0 && !tick.ready) {
      tick.ready = true; clearInterval(tick.t);
      var rb = document.querySelector("[data-ready]"), nl = document.querySelector("[data-next-line]");
      if (rb) { rb.hidden = false; if (nl) nl.textContent = "A new book just arrived."; rb.addEventListener("click", function () { location.reload(); }); if (window.LibSound) window.LibSound.play("pop"); }
      else location.reload();
    }
  }
  function streak() {
    if (window.LibStamps && window.LibStamps.streakInfo) return window.LibStamps.streakInfo(null, no).cur;
    function won(d) { try { var v = JSON.parse(localStorage.getItem("lib:game:" + d)); return !!(v && v.won); } catch (e) { return false; } }
    var n = 0, d = won(no) ? no : no - 1;
    while (d >= 1 && won(d)) { n++; d--; }
    return n;
  }
  function guess(b) {
    if (done() || s.wrong.indexOf(b) !== -1) return;
    input.value = "";
    if (b === pz.a) { s.won = true; save(); renderClues(); renderDone(true); if (window.LibSound) window.LibSound.play("win"); return; }
    s.wrong.push(b);
    if (s.shown >= 6) { s.lost = true; save(); renderClues(); renderDone(true); return; }
    s.shown++; save(); if (window.LibSound) window.LibSound.play("miss");
    renderClues(s.shown - 1); renderOpts();
    note.hidden = false; note.textContent = "Not " + b + ". A new clue just opened.";
    note.classList.remove("pop"); void note.offsetWidth; note.classList.add("pop");
    root.classList.remove("shake"); void root.offsetWidth; root.classList.add("shake");
  }
  input.addEventListener("input", renderOpts);
  input.addEventListener("keydown", function (e) { if (e.key === "Enter") { var f = opts.querySelector(".opt:not([disabled])"); if (f) f.click(); } });
  /* 24 Nov 2026 (Raja, item 19 "A"): the result as a picture. Drawn here on a canvas (no server, no cost), never shows the
     book, so it can't spoil today's puzzle. Phone: the share sheet with the image. Computer: a panel with the card,
     Save image, X, Threads and Copy text (X and Threads can't take an image from a link, so those save it first). */
  var SITE_G = "theusefulmedia.com/library/game/";
  function shareText() {
    var sq = grid().map(function (k) { return k === "win" ? "🟩" : (k === "miss" ? "🟨" : "⬜"); }).join("");
    return "Mystery Book No. " + no + "  " + (s.won ? (s.wrong.length + 1) : "X") + "/6\n" + sq + "\n" + (s.won ? "Can you get it in fewer clues?" : "This one beat me. Can you get it?");
  }
  function cardStats() {
    var gs = window.LibStamps ? window.LibStamps.games() : [], pl = gs.filter(function (g) { return g.won || g.lost; }).length, wn = gs.filter(function (g) { return g.won; }).length;
    return { st: streak(), pl: pl, pct: pl ? Math.round(wn / pl * 100) : 0 };
  }
  function drawCard() {
    var W = 1080, H = 1350, cv = document.createElement("canvas"); cv.width = W; cv.height = H;
    var x = cv.getContext("2d"), F = ["400 40px 'DM Serif Display'", "500 30px 'IBM Plex Mono'", "700 34px Manrope", "600 30px Manrope"];
    var ready = document.fonts && document.fonts.load ? Promise.all(F.map(function (f) { return document.fonts.load(f).catch(function () {}); })) : Promise.resolve();
    return ready.then(function () {
      var c = cardStats(), pad = 90, used = s.won ? s.wrong.length + 1 : 0;
      x.fillStyle = "#1C2B24"; x.fillRect(0, 0, W, H);
      var g = x.createRadialGradient(W * .85, 0, 40, W * .85, 0, W * 1.1); g.addColorStop(0, "rgba(184,145,58,.38)"); g.addColorStop(1, "rgba(184,145,58,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
      x.strokeStyle = "rgba(238,240,236,.06)"; x.lineWidth = 2; for (var yy = 0; yy < H; yy += 48) { x.beginPath(); x.moveTo(0, yy); x.lineTo(W, yy); x.stroke(); }
      x.fillStyle = "#B8913A"; x.font = "500 32px 'IBM Plex Mono', monospace"; x.fillText("MYSTERY BOOK  No. " + no, pad, 150);
      // the hidden book: a closed cover with a question mark, never the real one
      var bx = W - pad - 230, by = 96, bw = 230, bh = 330;
      x.save(); x.translate(bx + bw / 2, by + bh / 2); x.rotate(0.06); x.translate(-bw / 2, -bh / 2);
      x.shadowColor = "rgba(0,0,0,.5)"; x.shadowBlur = 40; x.shadowOffsetY = 18; rr(x, 0, 0, bw, bh, 14); x.fillStyle = "#2E4A3D"; x.fill(); x.shadowColor = "transparent";
      x.fillStyle = "rgba(0,0,0,.25)"; x.fillRect(16, 0, 10, bh);
      x.strokeStyle = "#B8913A"; x.lineWidth = 3; rr(x, 40, 26, bw - 62, bh - 52, 8); x.stroke();
      x.fillStyle = "#EEF0EC"; x.font = "400 190px 'DM Serif Display', Georgia, serif"; x.textAlign = "center"; x.fillText("?", bw / 2 + 10, bh / 2 + 66); x.restore(); x.textAlign = "left";
      x.fillStyle = "#EEF0EC"; x.font = "400 132px 'DM Serif Display', Georgia, serif";
      x.fillText(s.won ? "Solved" : "Stumped", pad, 330);
      x.fillStyle = "#CFD8D2"; x.font = "600 44px Manrope, sans-serif";
      x.fillText(s.won ? "in " + used + (used === 1 ? " clue" : " clues") + " of 6" : "after all 6 clues", pad, 404);
      // the 6 clue tiles
      var tw = (W - pad * 2 - 5 * 22) / 6, ty = 520;
      grid().forEach(function (k, i) {
        var tx = pad + i * (tw + 22);
        rr(x, tx, ty, tw, tw, 22); x.fillStyle = k === "win" ? "#4E8A6C" : (k === "miss" ? "#B8913A" : "#2A3B33"); x.fill();
        x.fillStyle = k === "none" ? "#55685E" : "#FFFFFF"; x.font = "700 44px Manrope, sans-serif"; x.textAlign = "center"; x.fillText(String(i + 1), tx + tw / 2, ty + tw / 2 + 16); x.textAlign = "left";
      });
      x.fillStyle = "#9FB0A6"; x.font = "500 24px 'IBM Plex Mono', monospace"; x.fillText("EACH TILE IS 1 CLUE.  GREEN = SOLVED", pad, ty + tw + 56);
      // stats
      var sy = ty + tw + 150, cols = [["STREAK", c.st + (c.st === 1 ? " day" : " days")], ["PLAYED", String(c.pl)], ["WIN RATE", c.pct + "%"]], cw = (W - pad * 2) / 3;
      cols.forEach(function (k, i) {
        x.fillStyle = "#9FB0A6"; x.font = "500 26px 'IBM Plex Mono', monospace"; x.fillText(k[0], pad + i * cw, sy);
        x.fillStyle = "#EEF0EC"; x.font = "400 64px 'DM Serif Display', Georgia, serif"; x.fillText(k[1], pad + i * cw, sy + 76);
      });
      x.fillStyle = "#EEF0EC"; x.font = "400 54px 'DM Serif Display', Georgia, serif";
      x.fillText(s.won ? "Can you get it in fewer clues?" : "Think you can get it?", pad, H - 250);
      x.fillStyle = "#B8913A"; rr(x, pad, H - 170, W - pad * 2, 92, 46); x.fill();
      x.fillStyle = "#1C2B24"; x.font = "700 34px Manrope, sans-serif"; x.textAlign = "center"; x.fillText("Play free: " + SITE_G.replace(/\/$/, ""), W / 2, H - 112); x.textAlign = "left";
      return cv;
    });
    function rr(c, a, b, w, h, r) { c.beginPath(); c.moveTo(a + r, b); c.arcTo(a + w, b, a + w, b + h, r); c.arcTo(a + w, b + h, a, b + h, r); c.arcTo(a, b + h, a, b, r); c.arcTo(a, b, a + w, b, r); c.closePath(); }
  }
  function blobOf(cv) { return new Promise(function (res) { cv.toBlob(res, "image/png"); }); }
  function saveBlob(b) { var a = document.createElement("a"); a.download = "mystery-book-" + no + ".png"; a.href = URL.createObjectURL(b); document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000); }
  var URLG = "https://" + SITE_G + "?utm_source=share";
  $("[data-share]").addEventListener("click", function () {
    var btn = this, old = btn.textContent; btn.textContent = "Making your card…"; btn.disabled = true;
    drawCard().then(blobOf).then(function (blob) {
      btn.textContent = old; btn.disabled = false;
      var file = blob && window.File ? new File([blob], "mystery-book-" + no + ".png", { type: "image/png" }) : null;
      var data = { text: shareText() + "\n" + URLG };
      if (file && navigator.canShare && navigator.canShare({ files: [file] }) && /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent)) { navigator.share(Object.assign({ files: [file] }, data)).catch(function () {}); return; }
      // computer: show the card with its buttons under the result
      var box = root.querySelector("[data-share-box]");
      if (!box) { box = document.createElement("div"); box.setAttribute("data-share-box", ""); box.className = "card"; box.style.cssText = "padding:16px;display:grid;gap:12px;grid-template-columns:minmax(0,150px) minmax(0,1fr);align-items:center"; btn.parentNode.parentNode.insertBefore(box, btn.parentNode.nextSibling); }
      var u = URL.createObjectURL(blob);
      box.innerHTML = '<img src="' + u + '" alt="Your Mystery Book result card" width="150" height="188" style="width:100%;height:auto;border-radius:10px;box-shadow:0 8px 24px rgba(0,0,0,.25)">'
        + '<div style="display:grid;gap:8px"><p style="font-size:14px;color:var(--muted);margin:0">Your card is ready. X and Threads save it first, then open with your post written. Add the image there.</p>'
        + '<div style="display:flex;gap:8px;flex-wrap:wrap"><button type="button" class="btn btn-green" data-sx="save">Save image</button><button type="button" class="btn btn-line" data-sx="x">Post on X</button><button type="button" class="btn btn-line" data-sx="th">Post on Threads</button><button type="button" class="btn btn-line" data-sx="copy">Copy text</button></div></div>';
      box.querySelectorAll("[data-sx]").forEach(function (b) {
        b.addEventListener("click", function () {
          var k = b.getAttribute("data-sx"), t = shareText();
          if (k === "save") { saveBlob(blob); return; }
          if (k === "copy") { var ok = function () { b.textContent = "Copied"; }; if (navigator.clipboard) navigator.clipboard.writeText(t + "\n" + URLG).then(ok, ok); else ok(); return; }
          saveBlob(blob);
          var w = k === "x" ? "https://x.com/intent/post?text=" + encodeURIComponent(t) + "&url=" + encodeURIComponent(URLG) : "https://www.threads.net/intent/post?text=" + encodeURIComponent(t + "\n" + URLG);
          window.open(w, "_blank", "noopener");
        });
      });
    }).catch(function () { btn.textContent = old; btn.disabled = false; });
  });

  var sb = document.querySelector("[data-sound]");
  if (sb && window.LibSound) {
    var paintS = function () { var on = window.LibSound.on(); sb.setAttribute("aria-pressed", String(on)); sb.setAttribute("aria-label", on ? "Sound on. Turn sound off" : "Sound off. Turn sound on"); };
    paintS(); sb.addEventListener("click", function () { window.LibSound.set(!window.LibSound.on()); paintS(); });
  }
  renderClues(); renderOpts();
  if (done()) renderDone(false);
  else { var st0 = streak(); document.querySelector("[data-streak]").textContent = st0 + (st0 === 1 ? " day" : " days"); }
})();
