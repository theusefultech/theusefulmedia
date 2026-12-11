// Reading Clock: a 60-second reading speed test with a comprehension check, then a personal 2027 reading plan.
// The Useful Library, 10 Dec 2026. Runs in the browser. Only the result (speed, score, minutes) is sent, with a hashed device id.
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var root = $("[data-rc]"); if (!root) return;
  var KEY = "lib:clock", API = "/library/api/clock/";
  var WPP = 275; // words on a typical nonfiction page
  var AVG = 238; // Brysbaert 2019: adult silent reading, English nonfiction

  // 3 passages, written for this test. Facts checked 10 Dec 2026.
  var P = {
    habits: {
      label: "Habits", cover: "tiny-habits",
      text: [
        "In 2009, a team at University College London asked 96 volunteers to pick 1 new daily habit, like eating a piece of fruit with lunch or running before dinner. Each day, the volunteers logged how automatic the habit felt. The researchers wanted to know how long it takes for a behavior to run without effort.",
        "The answer was not 21 days, the number you often hear. The middle result was 66 days. Some people got there in 18 days. Others needed 254. Simple habits, like drinking a glass of water, settled in faster than harder ones, like doing 50 sit-ups.",
        "The study had a second finding that matters more for most of us. Missing a single day did not reset the clock. People who skipped once and came back the next day ended up in the same place. What hurt was a long run of missed days.",
        "So the useful question is not how to be perfect. It is how to make coming back easy. One tool comes from the psychologist Peter Gollwitzer. He calls it an implementation intention, and it is a plan written as if, then. If it is 7 a.m. and I have poured my coffee, then I read 5 pages. The plan ties the new habit to a cue that already happens every day.",
        "Across many studies, people who wrote plans like this followed through more often than people who only set a goal. The cue does the remembering for you. Your job is only to show up when it arrives."
      ],
      q: [
        ["In the middle of the results, how long did a habit take to feel automatic?", ["21 days", "66 days", "254 days"], 1],
        ["What happened when people missed 1 day?", ["It made little difference", "Their count went back to zero", "Most of them quit"], 0],
        ["How is an implementation intention written?", ["As a goal with a deadline", "As a list of rewards", "As an if, then plan tied to a cue"], 2]
      ]
    },
    money: {
      label: "Money", cover: "the-psychology-of-money",
      text: [
        "Picture 2 savers. Both put away $200 a month in a simple index fund. Both earn the same return, 7% a year. The only difference is when they start.",
        "The early saver starts at 25 and stops adding money at 55. The late saver waits until 35, then saves the same $200 a month until 55. The early saver puts in $72,000 over 30 years. The late saver puts in $48,000 over 20 years.",
        "At 55, the early saver has about $244,000. The late saver has about $104,000. The early saver added only $24,000 more, but ends up with more than twice as much. The extra 10 years did most of the work, because growth in the last years is built on everything that came before.",
        "This is why investors talk about time more than talent. A higher return helps, but a longer runway helps more, and it is the 1 thing you cannot buy later. Every year you wait shortens the part of the curve that grows fastest.",
        "It also explains why the habit counts for more than the amount. The late saver did not pick the wrong fund. They waited for the right moment, a bigger salary or a calmer market. The right moment was the first month they could spare anything at all.",
        "If you can only save a small amount today, save it anyway, and raise it each time your income goes up. A small number that starts now will often beat a big number that starts later."
      ],
      q: [
        ["How much money does the early saver put in?", ["$48,000", "$72,000", "$244,000"], 1],
        ["Why does the early saver end up with more than twice as much?", ["10 extra years of growth", "A better fund", "A higher return"], 0],
        ["What should you do if you can only save a little today?", ["Wait for a raise first", "Pick a riskier fund", "Save it anyway and raise it later"], 2]
      ]
    },
    focus: {
      label: "Focus", cover: "deep-work",
      text: [
        "In 2009 the management researcher Sophie Leroy ran a simple experiment. She gave people a task, interrupted them, and moved them to a second task. People who had not finished the first task did worse on the second one. Part of their mind was still on the job they had left. Leroy called this attention residue.",
        "Most workdays are built to create it. You open an email between 2 pieces of work. You check a message during a call. Each switch feels like a few seconds. The residue lasts much longer than the switch.",
        "The psychologist Gloria Mark has measured how often we switch. Her team watched people at work, first with stopwatches and later with logging software. In 2004 the average time on 1 screen before switching was about 2 and a half minutes. In recent studies it has fallen to about 47 seconds.",
        "This is why an hour of work can feel shorter than it is. If you switch every 47 seconds, you may never reach the depth a hard task needs. You spend the hour warming up.",
        "The fix is smaller than it sounds. Before a focused block, write down where you stopped on anything unfinished, along with your next step. In later work, Leroy found that a short plan like this helped people let go of the first task. Then close the tabs you do not need, put the phone in another room, and give the block a clear end time. Focus is easier to protect when you know it will stop."
      ],
      q: [
        ["What is attention residue?", ["Tiredness after lunch", "Part of your mind staying on the last task", "Clutter on your desk"], 1],
        ["In recent studies, how long do people stay on 1 screen before switching?", ["About 47 seconds", "About 2 and a half minutes", "About 23 minutes"], 0],
        ["What helped people let go of an unfinished task?", ["Working faster", "A cup of coffee", "Writing where they stopped and the next step"], 2]
      ]
    }
  };
  // Library books with page counts of their common first hardcover or paperback edition.
  var SHELF = [
    ["mans-search-for-meaning", "Man's Search for Meaning", 165],
    ["the-psychology-of-money", "The Psychology of Money", 256],
    ["essentialism", "Essentialism", 272],
    ["mindset", "Mindset", 276],
    ["deep-work", "Deep Work", 296],
    ["atomic-habits", "Atomic Habits", 320],
    ["the-power-of-habit", "The Power of Habit", 371],
    ["thinking-fast-and-slow", "Thinking, Fast and Slow", 499]
  ];
  var COV = JSON.parse(($("#rc-covers") || {}).textContent || "{}");
  var words = function (k) { return P[k].text.join(" ").split(/\s+/).filter(Boolean).length; };

  var S = { pick: null, t0: 0, secs: 0, wpm: 0, ans: [], qi: 0, mins: 20, days: 7, page: 250 };
  try { var saved = JSON.parse(localStorage.getItem(KEY) || "null"); if (saved && saved.wpm) { S.mins = saved.mins || 20; S.days = saved.days || 7; S.page = saved.page || 250; S.last = saved; } } catch (e) {}

  var steps = { pick: $("[data-rc-step=pick]"), read: $("[data-rc-step=read]"), quiz: $("[data-rc-step=quiz]"), result: $("[data-rc-step=result]") };
  function show(k) {
    Object.keys(steps).forEach(function (x) { steps[x].hidden = x !== k; });
    var top = steps[k].getBoundingClientRect().top + window.scrollY - 90;
    if (Math.abs(window.scrollY - top) > 40) window.scrollTo({ top: Math.max(0, top), behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }
  function dev() {
    try {
      var d = localStorage.getItem("lib:dev");
      if (!d) { var a = new Uint8Array(16); crypto.getRandomValues(a); d = Array.prototype.map.call(a, function (x) { return ("0" + x.toString(16)).slice(-2); }).join(""); localStorage.setItem("lib:dev", d); }
      return d;
    } catch (e) { return ""; }
  }
  function post(p, body) {
    return fetch(API + p, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) }).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
  }

  // Friend challenge: a shared link carries the sharer's speed and score (?vs=312&c=3). No name, nothing stored.
  var VS = (function () {
    var q = new URLSearchParams(location.search), v = parseInt(q.get("vs"), 10), c = parseInt(q.get("c"), 10);
    if (!(v >= 80 && v <= 1200)) return null;
    return { wpm: v, comp: c >= 0 && c <= 3 ? c : null };
  })();
  var vsBox = $("[data-rc-vs]");
  if (VS && vsBox) {
    $("[data-rc-vs-wpm]", vsBox).textContent = VS.wpm;
    $("[data-rc-vs-comp]", vsBox).textContent = VS.comp == null ? "" : " and got " + VS.comp + " of 3 questions right";
    vsBox.hidden = false;
  }
  function challengeUrl() {
    return "https://theusefulmedia.com/library/reading-speed-test/?vs=" + S.wpm + "&c=" + comp() + "&utm_source=share&utm_medium=clock";
  }
  function versus() {
    var box = $("[data-rc-versus]"); if (!box) return;
    if (!VS || S.demo) { box.hidden = true; return; }
    var d = S.wpm - VS.wpm, max = Math.max(S.wpm, VS.wpm, 300);
    var who = Math.abs(d) < 5 ? "A tie. You both read about " + S.wpm + " words a minute."
      : d > 0 ? "You beat your friend by " + d + " words a minute." : "Your friend wins by " + (-d) + " words a minute.";
    if (VS.comp != null && comp() !== VS.comp) who += " They got " + VS.comp + " of 3 right, you got " + comp() + ".";
    $("[data-rc-versus-line]", box).textContent = who;
    $("[data-rc-bar-you]", box).style.setProperty("--w", (S.wpm / max * 100).toFixed(1) + "%");
    $("[data-rc-bar-them]", box).style.setProperty("--w", (VS.wpm / max * 100).toFixed(1) + "%");
    $("[data-rc-bar-you] b", box).textContent = S.wpm;
    $("[data-rc-bar-them] b", box).textContent = VS.wpm;
    box.hidden = false;
  }

  // step 1: pick
  $$("[data-rc-pick]").forEach(function (b) {
    var k = b.getAttribute("data-rc-pick");
    var w = $("[data-rc-words]", b); if (w) w.textContent = words(k) + " words";
    b.addEventListener("click", function () { start(k); });
  });

  // step 2: read
  var timerEl = $("[data-rc-timer]"), tick = null;
  function start(k) {
    S.pick = k; S.ans = []; S.qi = 0;
    var box = $("[data-rc-text]");
    box.innerHTML = P[k].text.map(function (p) { return "<p>" + p + "</p>"; }).join("");
    $("[data-rc-topic]").textContent = P[k].label;
    show("read");
    S.t0 = performance.now();
    clearInterval(tick);
    tick = setInterval(function () {
      var s = Math.floor((performance.now() - S.t0) / 1000);
      timerEl.textContent = Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2);
    }, 250);
  }
  $("[data-rc-done]").addEventListener("click", function () {
    clearInterval(tick);
    S.secs = Math.max(1, (performance.now() - S.t0) / 1000);
    S.wpm = Math.round(words(S.pick) / (S.secs / 60));
    if (S.wpm > 1200 || S.secs < 12) { note("That was faster than eyes can read every word, so it looks like a skim. Read it at your normal pace and tap Done at the last line."); start(S.pick); return; }
    quiz();
  });
  $("[data-rc-back]").addEventListener("click", function () { clearInterval(tick); show("pick"); });

  // step 3: quiz
  function quiz() {
    var q = P[S.pick].q[S.qi];
    $("[data-rc-qn]").textContent = "Question " + (S.qi + 1) + " of 3";
    $("[data-rc-q]").textContent = q[0];
    var opts = $("[data-rc-opts]");
    opts.innerHTML = "";
    q[1].forEach(function (o, i) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "rc-opt"; b.textContent = o;
      b.addEventListener("click", function () {
        S.ans.push(i === q[2]);
        $$(".rc-opt", opts).forEach(function (x) { x.disabled = true; });
        b.classList.add("picked");
        setTimeout(function () { S.qi++; if (S.qi < 3) quiz(); else result(true); }, 260);
      });
      opts.appendChild(b);
    });
    $$("[data-rc-dots] i").forEach(function (d, i) { d.className = i < S.qi ? "on" : (i === S.qi ? "now" : ""); });
    if (steps.quiz.hidden) show("quiz");
    var first = $(".rc-opt", opts); if (first) first.focus({ preventScroll: true });
  }

  // step 4: result and plan
  function comp() { return S.ans.filter(Boolean).length; }
  function eff() { return Math.round(S.wpm * comp() / 3); }
  function planWpm() { return Math.max(80, eff() || S.wpm); }
  function fmtH(m) { var h = Math.floor(m / 60), r = Math.round(m % 60); if (r === 60) { h++; r = 0; } return (h ? h + " h " : "") + (r || !h ? r + " min" : "").trim(); }
  // SB-05: numbers never count up. The final value shows at once and the figure rises into place.
  function countUp(el, to) {
    var same = el.textContent === String(to);
    el.textContent = to;
    if (same) return;
    el.classList.remove("rc-pop"); void el.offsetWidth; el.classList.add("rc-pop");
  }
  function result(fresh) {
    S.demo = false;
    var c = comp(), e = eff();
    countUp($("[data-rc-wpm]"), S.wpm);
    $("[data-rc-comp]").textContent = c + " of 3";
    $$("[data-rc-cdots] i").forEach(function (d, i) { d.className = i < c ? "on" : ""; });
    $("[data-rc-eff]").textContent = e;
    var vs = S.wpm - AVG, line;
    if (Math.abs(vs) < 12) line = "Right on the adult average for nonfiction, " + AVG + " words a minute.";
    else if (S.wpm > 600) line = "That's more than twice the adult average for nonfiction (" + AVG + "). Speeds this high usually mean skimming, so check your score below.";
    else if (vs > 0) line = Math.round(vs / AVG * 100) + "% faster than the adult average for nonfiction (" + AVG + ").";
    else line = Math.round(-vs / AVG * 100) + "% slower than the adult average for nonfiction (" + AVG + "). Slower readers often remember more.";
    if (c < 2) line += " With " + c + " of 3 right, your plan below uses your effective speed.";
    $("[data-rc-line]").textContent = line;
    // scale: 100 to 500 wpm
    var pos = function (v) { return Math.max(0, Math.min(100, (v - 100) / 4)); };
    var you = $("[data-rc-you]");
    you.style.left = "0%";
    you.classList.toggle("end", pos(S.wpm) > 88); you.classList.toggle("start", pos(S.wpm) < 8);
    requestAnimationFrame(function () { requestAnimationFrame(function () { you.style.left = pos(S.wpm) + "%"; }); });
    $("[data-rc-youlabel]").textContent = "You " + S.wpm;
    show("result");
    plan();
    versus();
    var data = { wpm: S.wpm, comp: c, pick: S.pick, mins: S.mins, days: S.days, page: S.page, at: Date.now() };
    try { localStorage.setItem(KEY, JSON.stringify(data)); } catch (err) {}
    var peers = $("[data-rc-peers]");
    var p = fresh ? post("save", { dev: dev(), wpm: S.wpm, comp: c, mins: S.mins }) : post("stats", { eff: e });
    p.then(function (r) {
      if (r && r.ok && r.pct != null) { peers.textContent = "Faster than " + r.pct + "% of the " + r.n.toLocaleString() + " Library readers who took this test. Their average: " + r.avg + " words a minute."; peers.hidden = false; }
      else if (r && r.ok && r.n) { peers.textContent = "You're 1 of the first " + r.n + " Library readers to take this test. Once 30 have, you'll see how you compare."; peers.hidden = false; }
    });
  }
  // The plan year: in December it is next year (52 weeks). From 1 Jan it is the weeks left in this year.
  var NOW = new Date(), PY = NOW.getMonth() === 11 ? NOW.getFullYear() + 1 : NOW.getFullYear();
  var WEEKS = PY > NOW.getFullYear() ? 52 : Math.max(1, (new Date(PY, 11, 31) - NOW) / 6048e5);
  var REST = WEEKS < 51.5;
  var yearLabel = (REST ? "in the rest of " : "in ") + PY;
  $$("[data-rc-year]").forEach(function (e) { e.textContent = PY; });
  function plan() {
    var w = planWpm();
    var perYear = w * S.mins * S.days * WEEKS;
    var pages = perYear / WPP;
    var books = Math.floor(pages / S.page);
    var pagesDay = (w * S.mins) / WPP;
    var bookMin = S.page * WPP / w;
    countUp($("[data-rc-books]"), books);
    $("[data-rc-books-sub]").textContent = "books of " + S.page + " pages " + yearLabel + ", reading " + S.mins + " minutes a day, " + (S.days === 7 ? "every day" : "on weekdays") + (S.demo ? ", at the average speed of " + AVG + ". Take the test for yours." : ".");
    $("[data-rc-pday]").textContent = Math.round(pagesDay);
    $("[data-rc-bookh]").textContent = fmtH(bookMin).replace(" min", "m").replace(" h ", "h ").replace(/ h$/, "h");
    $("[data-rc-bookd]").textContent = Math.ceil(bookMin / S.mins);
    var list = $("[data-rc-shelf]");
    list.innerHTML = SHELF.map(function (b) {
      var m = b[2] * WPP / w, d = Math.ceil(m / S.mins);
      return '<li><a href="/library/books/' + b[0] + '/"><img src="' + (COV[b[0]] || "") + '" alt="" width="48" height="72" loading="lazy"><span><b>' + b[1] + "</b><small>" + b[2] + " pages</small></span><em>" + fmtH(m) + "<small>" + d + (d === 1 ? " day" : " days") + "</small></em></a></li>";
    }).join("");
    $$("[data-rc-mins] button").forEach(function (b) { b.setAttribute("aria-pressed", String(+b.value === S.mins)); });
    $$("[data-rc-days] button").forEach(function (b) { b.setAttribute("aria-pressed", String(+b.value === S.days)); });
    $$("[data-rc-page] button").forEach(function (b) { b.setAttribute("aria-pressed", String(+b.value === S.page)); });
    try { var d = JSON.parse(localStorage.getItem(KEY) || "{}"); d.mins = S.mins; d.days = S.days; d.page = S.page; localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {}
  }
  function seg(sel, k) {
    $$(sel + " button").forEach(function (b) { b.addEventListener("click", function () { S[k] = +b.value; plan(); }); });
  }
  seg("[data-rc-mins]", "mins"); seg("[data-rc-days]", "days"); seg("[data-rc-page]", "page");
  $("[data-rc-again]").addEventListener("click", function () { show("pick"); });

  // calendar: a daily reading block as an .ics file
  $("[data-rc-cal]").addEventListener("click", function () {
    var t = ($("[data-rc-time]").value || "21:00").split(":");
    var pad = function (n) { return ("0" + n).slice(-2); };
    var now = new Date(), st = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1, +t[0], +t[1] || 0);
    var en = new Date(st.getTime() + S.mins * 60000);
    var f = function (d) { return d.getFullYear() + pad(d.getMonth() + 1) + pad(d.getDate()) + "T" + pad(d.getHours()) + pad(d.getMinutes()) + "00"; };
    var rule = S.days === 7 ? "FREQ=DAILY" : "FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR";
    var ics = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//The Useful Library//Reading Clock//EN", "BEGIN:VEVENT",
      "UID:clock-" + Date.now() + "@theusefulmedia.com", "DTSTAMP:" + f(now), "DTSTART:" + f(st), "DTEND:" + f(en), "RRULE:" + rule,
      "SUMMARY:Read for " + S.mins + " minutes", "DESCRIPTION:About " + Math.round(planWpm() * S.mins / WPP) + " pages. Your plan: https://theusefulmedia.com/library/reading-speed-test/",
      "BEGIN:VALARM", "TRIGGER:PT0M", "ACTION:DISPLAY", "DESCRIPTION:Time to read", "END:VALARM", "END:VEVENT", "END:VCALENDAR"].join("\r\n");
    var a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([ics], { type: "text/calendar" }));
    a.download = "reading-time.ics"; document.body.appendChild(a); a.click(); a.remove();
    note("Open the file to add your reading time to your calendar.");
  });

  // share card: 1080 x 1350 image
  function loadImg(src) { return new Promise(function (ok) { if (!src) return ok(null); var i = new Image(); i.onload = function () { ok(i); }; i.onerror = function () { ok(null); }; i.src = src; }); }
  function card() {
    var c = document.createElement("canvas"); c.width = 1080; c.height = 1350;
    var x = c.getContext("2d"), F = '-apple-system, BlinkMacSystemFont, "SF Pro Display", system-ui, sans-serif';
    x.fillStyle = "#1C2B24"; x.fillRect(0, 0, 1080, 1350);
    x.fillStyle = "#E3EEE7"; x.font = "600 40px " + F; x.fillText("My reading speed", 90, 150);
    x.fillStyle = "#FBFBF8"; x.font = "700 300px " + F; x.fillText(String(S.wpm), 80, 440);
    x.fillStyle = "#B8913A"; x.font = "700 52px " + F; x.fillText("words a minute · " + comp() + " of 3 understood", 90, 530);
    var w = planWpm(), books = Math.floor(w * S.mins * S.days * WEEKS / WPP / S.page);
    x.fillStyle = "#E3EEE7"; x.font = "400 40px " + F;
    x.fillText("At " + S.mins + " minutes a day, that's " + books + " books " + yearLabel + ".", 90, 640);
    var picks = SHELF.slice(1, 6);
    return Promise.all(picks.map(function (b) { return loadImg(COV[b[0]]); })).then(function (imgs) {
      imgs.forEach(function (im, i) {
        var bx = 90 + i * 186, by = 730;
        x.fillStyle = "#2F6B4F"; x.fillRect(bx, by, 160, 240);
        if (im) x.drawImage(im, bx, by, 160, 240);
        x.fillStyle = "#E3EEE7"; x.font = "600 30px " + F; x.fillText(fmtH(b0(picks[i])), bx, by + 290);
      });
      x.fillStyle = "#9FB0A6"; x.font = "400 34px " + F; x.fillText("How long each book takes me", 90, 1110);
      x.fillStyle = "#FBFBF8"; x.font = "700 38px " + F; x.fillText("Can you beat me? Take the 60-second test:", 90, 1210);
      x.fillStyle = "#B8913A"; x.font = "700 36px " + F; x.fillText("theusefulmedia.com/library/reading-speed-test", 90, 1270);
      return new Promise(function (ok) { c.toBlob(ok, "image/png"); });
    });
    function b0(b) { return b[2] * WPP / w; }
  }
  $("[data-rc-share]").addEventListener("click", function () {
    if (S.demo) { show("pick"); note("Take the test first, then share your own speed."); return; }
    var btn = this; btn.disabled = true;
    card().then(function (blob) {
      btn.disabled = false;
      var file = new File([blob], "my-reading-speed.png", { type: "image/png" });
      var text = "I read " + S.wpm + " words a minute and got " + comp() + " of 3 right. Can you beat me?";
      var url = challengeUrl();
      if (navigator.canShare && navigator.canShare({ files: [file] })) return navigator.share({ files: [file], text: text + " " + url }).catch(function () {});
      if (navigator.share) return navigator.share({ text: text, url: url }).catch(function () {});
      var a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = file.name; document.body.appendChild(a); a.click(); a.remove();
      copy(text + " " + url, "Image saved and challenge link copied. Paste it to a friend.");
    }).catch(function () { btn.disabled = false; });
  });

  function copy(t, done) {
    var ok = function () { note(done); }, no = function () { note("Copy this link: " + t.split(" ").pop()); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ok, no); else no();
  }
  var linkBtn = $("[data-rc-link]");
  if (linkBtn) linkBtn.addEventListener("click", function () {
    if (S.demo) { show("pick"); note("Take the test first, then challenge a friend."); return; }
    copy("I read " + S.wpm + " words a minute. Can you beat me? " + challengeUrl(), "Challenge link copied. Send it to a friend.");
  });

  // Reading Challenge 2027 banner (L-130). Copy lives in /library/data/challenge_banner.json so it can change without a rebuild.
  // Shows from "from" to "until" (IST dates). Fallback copy: $29 until 31 Dec, $39 from 1 Jan.
  (function banner() {
    var box = $("[data-rc-ch]"); if (!box) return;
    var jan = Date.now() >= Date.parse("2026-12-31T18:30:00Z");
    var fb = { title: "The Useful Reading Challenge 2027",
      text: "Your plan says how many books you can read. The challenge picks 12 that fix a real problem, tells you which chapters to read, skim or skip, and gives you a tracker and readers doing the same month. " + (jan ? "$39 for the year." : "$29 until 31 Dec, then $39."),
      cta: "See the challenge", url: "/library/challenge/?utm_source=reading-speed-test", strip: "", strip_cta: "" };
    function paint(c) {
      $("[data-rc-ch-title]", box).textContent = c.title || fb.title;
      $("[data-rc-ch-text]", box).textContent = c.text || fb.text;
      var a = $("[data-rc-ch-cta]", box); a.textContent = c.cta || fb.cta;
      if (c.url && /^\/library\/challenge\//.test(c.url)) a.href = c.url;
      var st = document.querySelector("[data-ch-strip]");
      if (st && c.strip) {
        st.innerHTML = ""; var b = document.createElement("b"); b.textContent = c.strip; st.appendChild(b);
        if (c.strip_cta) { var sp = document.createElement("span"); sp.textContent = c.strip_cta; st.appendChild(sp); }
        if (c.url && /^\/library\/challenge\//.test(c.url)) st.href = c.url.replace("reading-speed-test", "reading-speed-test-strip");
        st.hidden = false;
      }
    }
    paint(fb);
    fetch("/library/data/challenge_banner.json", { cache: "no-cache" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (c) {
      if (!c) return;
      var now = Date.now(), from = c.from ? Date.parse(c.from + "T00:00:00+05:30") : 0, until = c.until ? Date.parse(c.until + "T23:59:59+05:30") : Infinity;
      if (now >= from && now <= until) paint(c);
      else if (now > until) box.hidden = true;
    }).catch(function () {});
  })();

  var toast = $("[data-rc-note]"), tt;
  function note(m) { toast.textContent = m; toast.classList.add("show"); clearTimeout(tt); tt = setTimeout(function () { toast.classList.remove("show"); }, 4200); }

  // before the test, the plan shows the average reader
  S.demo = true; S.wpm = AVG; S.ans = [];
  plan();

  // returning reader: offer the last result
  if (S.last && S.last.wpm && P[S.last.pick]) {
    var lastEl = $("[data-rc-last]");
    lastEl.hidden = false;
    $("b", lastEl).textContent = S.last.wpm + " words a minute";
    $("button", lastEl).addEventListener("click", function () {
      S.pick = S.last.pick; S.wpm = S.last.wpm; S.ans = [0, 1, 2].map(function (i) { return i < S.last.comp; });
      result(false);
    });
  }
})();
