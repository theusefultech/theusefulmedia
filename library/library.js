// The Useful Library: small interactions. No dependencies.
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem("lib:" + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem("lib:" + k, JSON.stringify(v)); } catch (e) {} }
  };
  var phone = window.matchMedia("(max-width: 760px)");
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Reveal on scroll and bar charts
  // No count-up (Raja, 4 Dec 2026): the real number shows at once, then ink numbers draw it
  function inkNow(els, now) { var go = function () { els.forEach(function (el) { window.UMInk(el, now); }); }; if (window.UMInk) return go(); var s = document.createElement("script"); s.src = "/assets/ink.js?v=1"; s.onload = go; document.head.appendChild(s); }
  function countUp(el) { el.textContent = (+el.getAttribute("data-count")).toLocaleString(); }
  var io = "IntersectionObserver" in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add("in");
      $$("[data-count]", e.target).forEach(countUp);
      if (e.target.hasAttribute("data-count")) countUp(e.target);
      io.unobserve(e.target);
    });
  }, { threshold: 0.2 }) : null;
  $$(".reveal,[data-observe]").forEach(function (el) { if (io) io.observe(el); else el.classList.add("in"); });

  // Home search: plain-language matching across problems and ideas, pills, area filters, never a dead end
  var search = $("[data-search]");
  if (search) {
    var input = $("input", search), box = $(".suggest", search), pillsEl = $("[data-pills]", search), filt = $("[data-filters]", search);
    var examples = (input.getAttribute("data-examples") || "").split("|");
    var exI = 0;
    if (examples.length > 1 && !reduce) setInterval(function () {
      if (document.activeElement === input || input.value) return;
      exI = (exI + 1) % examples.length; input.placeholder = examples[exI];
    }, 2400);
    var problems = JSON.parse($("#problems").textContent);
    var ideasAll = JSON.parse(($("#ideas") || { textContent: "[]" }).textContent);
    // What people say -> which area it belongs to
    var AREA_WORDS = {
      focus: "focus distract distraction phone scroll scrolling social media instagram youtube notification attention concentrate concentration deep work busy productive productivity procrastinate procrastination deadline overwhelm overwhelmed prioritize priority time waste wasting decide decision",
      habits: "habit habits routine discipline consistent consistency motivation lazy gym workout exercise morning wake early read reading streak quit start stick goal goals tiny",
      money: "money spend spending save saving savings debt loan broke salary budget invest investing investment stock stocks rich wealth retire retirement buy shopping expensive afford",
      mindset: "stress stressed anxious anxiety worry worried overthink overthinking calm angry anger sad upset fear confidence meaning purpose boss setback failure lonely peace mind emotion emotions"
    };
    var STOP = " i im i'm my me a an the to and or of in on at for with is are be it this that so but just keep always never really very can cant can't dont don't how what why want need feel get do too ";
    function words(t) {
      return t.toLowerCase().replace(/[^a-z0-9' ]+/g, " ").split(/\s+/).filter(function (w) { return w && STOP.indexOf(" " + w + " ") === -1; })
        .map(function (w) { return w.replace(/'s$/, "").replace(/(ing|ed|es|s)$/, function (m, x, i, str) { return str.length > 4 ? "" : m; }); });
    }
    function hit(w, hay) { return hay.indexOf(" " + w) !== -1 || (w.length > 4 && hay.indexOf(" " + w.slice(0, 5)) !== -1); }
    var items = problems.map(function (p) { return { kind: "Problem", title: p.text, area: p.area.toLowerCase(), url: p.url || "", ai: p.text + ". " + p.keys, hay: " " + (p.text + " " + p.keys).toLowerCase() + " " }; })
      .concat(JSON.parse(($("#bookpages") || { textContent: "[]" }).textContent).map(function (b) { return { kind: "Book", title: b.t, sub: b.by, area: b.area, url: b.url, ai: b.t + " by " + b.by + ". " + b.keys, hay: " " + (b.t + " " + b.by + " " + b.keys).toLowerCase() + " " }; }))
      .concat(ideasAll.map(function (it) { return { kind: "Idea", title: it.t, sub: it.src, area: it.area.toLowerCase(), url: it.url, ai: it.t + ". " + it.d + " " + (it.s || []).join(" "), hay: " " + (it.t + " " + it.keys + " " + it.d + " " + it.src).toLowerCase() + " " }; }));
    var area = "all", lastQ = "";
    function guessArea(ws) {
      var best = null, n = 0;
      Object.keys(AREA_WORDS).forEach(function (k) { var h = " " + AREA_WORDS[k] + " ", c = ws.filter(function (w) { return hit(w, h); }).length; if (c > n) { n = c; best = k; } });
      return best;
    }
    function row(it, why) {
      var a = document.createElement("a");
      a.href = it.url || "#signup";
      a.innerHTML = '<span class="r-main"><span class="r-t"></span><span class="r-s"></span></span><span class="tag"></span>';
      $(".r-t", a).textContent = it.title;
      $(".r-s", a).textContent = why || it.sub || (it.url ? "" : "Not covered yet. Get it by email when it is.");
      $(".tag", a).textContent = it.url ? (it.kind + " · " + it.area.toUpperCase()) : "SOON";
      if (!it.url) $(".tag", a).className = "tag soon";
      a.addEventListener("click", function () { document.body.classList.remove("searching"); });
      return a;
    }
    function render() {
      var q = input.value.trim();
      lastQ = q;
      if (!q) { box.hidden = true; filt.hidden = true; return; }
      var ws = words(q);
      var scored = items.map(function (it) {
        var sc = ws.reduce(function (n, w) { return n + (hit(w, it.hay) ? (it.title.toLowerCase().indexOf(w) !== -1 ? 3 : 1) : 0); }, 0);
        return { it: it, sc: sc ? sc + (it.url ? 1 : 0) : 0 };
      }).filter(function (x) { return x.sc > 0 && (area === "all" || x.it.area === area); })
        .sort(function (x, y) { return y.sc - x.sc || (y.it.url ? 1 : 0) - (x.it.url ? 1 : 0); });
      box.innerHTML = "";
      filt.hidden = false;
      if (scored.length) {
        scored.slice(0, 6).forEach(function (x) { box.appendChild(row(x.it)); });
      } else {
        var g = area !== "all" ? area : guessArea(ws);
        var near = items.filter(function (it) { return it.url && (!g || it.area === g); }).slice(0, 3);
        var head = document.createElement("p"); head.className = "r-head";
        head.textContent = g ? "Nothing exact yet. Closest ideas for " + g + ":" : "Nothing exact yet. Start with these:";
        box.appendChild(head);
        near.forEach(function (it) { box.appendChild(row(it)); });
        var ask = document.createElement("a"); ask.href = "#signup"; ask.className = "r-ask";
        ask.innerHTML = '<span class="r-main"><span class="r-t">Ask the Library to cover this</span><span class="r-s">Join the free lessons. New problems get covered every week.</span></span><span class="tag">ASK</span>';
        ask.addEventListener("click", function () { document.body.classList.remove("searching"); try { sessionStorage.setItem("lib:req", q); } catch (e) {} });
        box.appendChild(ask);
      }
      box.hidden = false;
      box.classList.remove("pop"); void box.offsetWidth; box.classList.add("pop");
    }
    // AI ranking: sends the question plus the Library's ideas to the search Worker, which ranks them by meaning.
    // Word matching above shows instantly; the AI order replaces it when it arrives. Any failure keeps word matching.
    var AI_URL = "https://library-search.raja-822.workers.dev/", aiTimer = null, aiSeq = 0, aiCache = {};
    function aiRank() {
      var q = input.value.trim(); if (q.length < 4) return;
      var seq = ++aiSeq;
      function apply(res) {
        if (seq !== aiSeq || input.value.trim() !== q || !res || !res.ok) return;
        var top = res.results[0] ? res.results[0].s : 0; if (top < 0.62) return;
        var ok = res.results.filter(function (x) { var it = items[+x.id]; return it && (area === "all" || it.area === area); });
        var picked = ok.filter(function (x) { return x.s >= top - 0.06; }).slice(0, 4);
        // Always leave something to open: add the closest pages when the best matches are not covered yet
        var withUrl = picked.filter(function (x) { return items[+x.id].url; }).length;
        ok.forEach(function (x) { if (withUrl < 2 && picked.indexOf(x) === -1 && items[+x.id].url && x.s >= top - 0.12) { picked.push(x); withUrl++; } });
        var topArea = picked[0] && items[+picked[0].id].area;
        if (!withUrl) ok.some(function (x) { var it = items[+x.id]; if (it.url && it.area === topArea) { picked.push(x); return true; } });
        if (!picked.length) return;
        box.innerHTML = "";
        var head = document.createElement("p"); head.className = "r-head ai"; head.textContent = "Best matches for what you wrote";
        box.appendChild(head);
        picked.forEach(function (x) { box.appendChild(row(items[+x.id])); });
        if (picked.some(function (x) { return !items[+x.id].url; })) {
          var ask = document.createElement("a"); ask.href = "#signup"; ask.className = "r-ask";
          ask.innerHTML = '<span class="r-main"><span class="r-t">Ask the Library to cover this</span><span class="r-s">Join the free lessons. New problems get covered every week.</span></span><span class="tag">ASK</span>';
          ask.addEventListener("click", function () { document.body.classList.remove("searching"); try { sessionStorage.setItem("lib:req", q); } catch (e) {} });
          box.appendChild(ask);
        }
        box.hidden = false; filt.hidden = false;
      }
      if (aiCache[q]) { apply(aiCache[q]); return; }
      var ctl = window.AbortController ? new AbortController() : null;
      var to = setTimeout(function () { if (ctl) ctl.abort(); }, 2500);
      fetch(AI_URL, { method: "POST", headers: { "Content-Type": "application/json" }, signal: ctl ? ctl.signal : undefined,
        body: JSON.stringify({ q: q, items: items.map(function (it, i) { return { id: String(i), t: it.ai.slice(0, 300) }; }) }) })
        .then(function (r) { return r.json(); }).then(function (res) { clearTimeout(to); aiCache[q] = res; apply(res); }).catch(function () { clearTimeout(to); });
    }
    input.addEventListener("input", function () { render(); clearTimeout(aiTimer); aiTimer = setTimeout(aiRank, 450); });
    search.addEventListener("submit", function (e) { e.preventDefault(); var first = $("a", box); if (!input.value.trim()) { input.focus(); return; } render(); first = $("a", box); if (first) location.href = first.getAttribute("href"); });
    // Pills: 6 a day, picked from a larger set
    var PILLS = ["Procrastination", "Phone addiction", "Saving money", "Overthinking", "Morning routine", "Too busy", "No motivation", "Stress at work", "Reading more", "Investing basics", "Breaking a bad habit", "Focus at work", "Hard decisions", "Self-discipline", "Staying calm", "Overspending"];
    var dI = (function () { var d = new Date(); d.setHours(0, 0, 0, 0); return Math.round((d - new Date(2026, 10, 12)) / 86400000); })();
    var todays = PILLS.map(function (p, i) { return { p: p, r: Math.sin((dI + 1) * 97 + i * 13) }; }).sort(function (a, b) { return a.r - b.r; }).slice(0, 6);
    todays.forEach(function (x, i) {
      var b = document.createElement("button"); b.type = "button"; b.className = "pill-btn"; b.textContent = x.p; b.style.animationDelay = (0.3 + i * 0.05) + "s";
      b.addEventListener("click", function () { input.value = x.p; input.dispatchEvent(new Event("input")); if (phone.matches) document.body.classList.add("searching"); });
      pillsEl.appendChild(b);
    });
    $$("button", filt).forEach(function (b) {
      b.addEventListener("click", function () { area = b.getAttribute("data-f"); $$("button", filt).forEach(function (o) { o.setAttribute("aria-pressed", String(o === b)); }); render(); input.focus(); });
    });
  }

  // Flip card
  $$("[data-flip]").forEach(function (wrap) {
    var faces = $$(".face", wrap);
    $$("[data-flip-btn]", wrap).forEach(function (b) {
      b.addEventListener("click", function () {
        faces.forEach(function (f) {
          f.hidden = !f.hidden;
          if (!f.hidden) { f.classList.remove("flipin"); void f.offsetWidth; f.classList.add("flipin"); var fb = $("[data-flip-btn]", f); if (fb) fb.focus(); }
        });
      });
    });
  });

  // Chapter strip
  var chapData = $("#chapters");
  if (chapData) {
    var chs = JSON.parse(chapData.textContent);
    var panel = $("[data-chap-panel]");
    var colors = { READ: ["var(--green)", "#fff"], SKIM: ["var(--brass)", "var(--ink)"], SKIP: ["var(--line2)", "var(--muted)"] };
    function show(n) {
      var c = chs[n - 1];
      $$(".cell").forEach(function (b) { b.setAttribute("aria-pressed", String(+b.getAttribute("data-n") === n)); });
      var v = $("[data-v]", panel);
      v.textContent = c[0]; v.style.background = colors[c[0]][0]; v.style.color = colors[c[0]][1];
      $("[data-t]", panel).textContent = chapData.getAttribute("data-raw") ? c[1] : "Chapter " + n + ": " + c[1];
      $("[data-w]", panel).textContent = c[2];
      panel.classList.remove("swap"); void panel.offsetWidth; panel.classList.add("swap");
    }
    $$(".cell").forEach(function (b) { b.addEventListener("click", function () { show(+b.getAttribute("data-n")); }); });
  }

  // Segmented tabs
  $$("[data-seg]").forEach(function (seg) {
    var tabs = $$("button", seg);
    tabs.forEach(function (t, idx) {
      t.addEventListener("click", function () {
        seg.setAttribute("data-side", String(idx));
        tabs.forEach(function (o, j) {
          o.setAttribute("aria-selected", String(j === idx));
          var p = document.getElementById(o.getAttribute("aria-controls"));
          p.hidden = j !== idx;
          if (j === idx) { p.classList.remove("swap"); void p.offsetWidth; p.classList.add("swap"); }
        });
      });
    });
  });

  // Checklists (remembered per device)
  $$("[data-checklist]").forEach(function (list) {
    var key = "check:" + list.getAttribute("data-checklist");
    var state = store.get(key, []);
    var done = $("[data-alldone]", list.parentNode);
    var btns = $$(".check", list);
    function sync() {
      var all = btns.every(function (b) { return b.getAttribute("aria-pressed") === "true"; });
      if (done) { if (all && done.hidden) { done.hidden = false; done.classList.remove("pop"); void done.offsetWidth; done.classList.add("pop"); } if (!all) done.hidden = true; }
    }
    btns.forEach(function (b, i) {
      if (state[i]) b.setAttribute("aria-pressed", "true");
      b.addEventListener("click", function () {
        var on = b.getAttribute("aria-pressed") !== "true";
        b.setAttribute("aria-pressed", String(on));
        state[i] = on; store.set(key, state); sync();
      });
    });
    sync();
  });

  // 30 day test
  $$("[data-test]").forEach(function (box) {
    var key = "test:" + box.getAttribute("data-test");
    var s = store.get(key, { start: null, days: {}, vote: null });
    var days = $$(".day", box), startBtn = $("[data-start]", box), startedStamp = $("[data-started]", box);
    var voteBtns = $("[data-vote-btns]", box), voted = $("[data-voted]", box);
    function fmt(ts) { return new Date(ts).toLocaleDateString(undefined, { day: "numeric", month: "short" }).toUpperCase(); }
    function paint(animate) {
      days.forEach(function (d) { d.setAttribute("aria-pressed", String(!!s.days[d.getAttribute("data-day")])); });
      if (s.start) {
        startBtn.hidden = true; startedStamp.hidden = false;
        startedStamp.textContent = "DAY 1 · STARTED " + fmt(s.start);
        if (animate) { startedStamp.classList.remove("stamp"); void startedStamp.offsetWidth; startedStamp.classList.add("stamp"); }
      }
      if (s.vote) {
        voteBtns.hidden = true; voted.hidden = false;
        $("[data-msg]", voted).textContent = s.vote === "kept" ? "Stamped. Thanks for testing it." : "Thanks. Dropped ideas teach us too.";
      }
    }
    function begin() { if (!s.start) { s.start = Date.now(); s.days["1"] = true; } store.set(key, s); paint(true); }
    startBtn.addEventListener("click", begin);
    days.forEach(function (d) {
      d.addEventListener("click", function () {
        var k = d.getAttribute("data-day"); s.days[k] = !s.days[k];
        if (!s.start) s.start = Date.now();
        store.set(key, s); paint(!startedStamp.hidden ? false : true);
      });
    });
    $$("[data-vote]", box).forEach(function (b) {
      b.addEventListener("click", function () { s.vote = b.getAttribute("data-vote"); store.set(key, s); paint(); var st = $(".stamp", voted); if (st) { st.classList.remove("stamp"); void st.offsetWidth; st.classList.add("stamp"); } });
    });
    paint(false);
  });

  // Add to shelf
  $$("[data-shelf]").forEach(function (b) {
    var key = "shelf:" + b.getAttribute("data-shelf");
    function paint() { var on = store.get(key, false); b.setAttribute("aria-pressed", String(on)); b.textContent = on ? "On your shelf" : "Add to my shelf"; b.className = on ? "btn btn-ink" : "btn btn-line"; }
    b.addEventListener("click", function () { store.set(key, !store.get(key, false)); paint(); });
    b.addEventListener("repaint", paint);
    paint();
  });

  // I've read this (13 Nov 2026, Raja): marks a book as read on this device; reading a book also puts it on the shelf
  $$("[data-read]").forEach(function (b) {
    var slug = b.getAttribute("data-read"), key = "read:" + slug;
    function paint() { var on = store.get(key, false); b.setAttribute("aria-pressed", String(on)); b.textContent = on ? "Read it" : "I've read this"; b.className = on ? "btn btn-ink" : "btn btn-line"; }
    b.addEventListener("click", function () { var on = !store.get(key, false); store.set(key, on); if (on) store.set("shelf:" + slug, true); paint(); $$('[data-shelf="' + slug + '"]').forEach(function (x) { x.dispatchEvent(new Event("repaint")); }); });
    paint();
  });

  // Menu sheet
  var sheet = $("[data-sheet]"), lastFocus = null;
  function openSheet() { if (!sheet) return; lastFocus = document.activeElement; sheet.hidden = false; document.body.classList.add("lock"); var f = $(".sheet-panel a", sheet); if (f) f.focus(); }
  function closeSheet() { if (!sheet || sheet.hidden) return; sheet.hidden = true; document.body.classList.remove("lock"); if (lastFocus) lastFocus.focus(); }
  $$("[data-menu-open]").forEach(function (b) { b.addEventListener("click", openSheet); });
  $$("[data-menu-close]").forEach(function (b) { b.addEventListener("click", closeSheet); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") { closeSheet(); document.body.classList.remove("searching"); } });

  // Phone search: full screen while typing
  if (search) {
    var sInput = $("input", search);
    sInput.addEventListener("focus", function () { if (phone.matches) document.body.classList.add("searching"); });
    var sc = $("[data-search-close]", search);
    if (sc) sc.addEventListener("click", function () { document.body.classList.remove("searching"); sInput.value = ""; sInput.dispatchEvent(new Event("input")); sInput.blur(); });
  }
  $$("[data-search-open]").forEach(function (a) {
    a.addEventListener("click", function (e) { var i = $("[data-search] input"); if (i) { e.preventDefault(); i.focus(); } });
  });
  if (location.hash === "#q") { var qi = $("[data-search] input"); if (qi) setTimeout(function () { qi.focus(); }, 300); }

  // Day number shared by rotations (local midnight)
  function dayIndex() { var d = new Date(); d.setHours(0, 0, 0, 0); return Math.round((d - new Date(2026, 10, 12)) / 86400000); }
  function seeded(n) { var x = Math.sin(n * 9301 + 49297) * 233280; return x - Math.floor(x); }

  // Rotating covers: new set each day, unseen books first, and they follow the problem you type
  var fan = $("[data-covers]"), catEl = $("#catalog");
  if (fan && catEl) {
    var cat = JSON.parse(catEl.textContent), imgs = $$("img", fan);
    var seen = store.get("seen", []);
    function pickDaily() {
      var day = dayIndex();
      var order = cat.map(function (b, i) { return { b: b, r: seeded(day * 31 + i) + (seen.indexOf(b.slug) !== -1 ? 1 : 0) }; })
        .sort(function (a, b) { return a.r - b.r; }).map(function (x) { return x.b; });
      return order.slice(0, 3);
    }
    var current = [];
    function show(list) {
      var key = list.map(function (b) { return b.slug; }).join();
      if (key === current.map(function (b) { return b.slug; }).join()) return;
      current = list;
      imgs.forEach(function (im, i) {
        var b = list[i]; if (!b) return;
        if (reduce) { im.src = "/library/img/covers/" + b.slug + ".webp?v=2"; im.alt = b.t + " cover"; return; }
        im.classList.add("out");
        setTimeout(function () {
          im.src = "/library/img/covers/" + b.slug + ".webp?v=2"; im.alt = b.t + " cover";
          im.onload = function () { im.classList.remove("out"); };
          setTimeout(function () { im.classList.remove("out"); }, 400);
        }, 180 + i * 70);
      });
      list.forEach(function (b) { if (seen.indexOf(b.slug) === -1) seen.push(b.slug); });
      if (seen.length > cat.length - 3) seen = seen.slice(-3);
      store.set("seen", seen);
    }
    var daily = pickDaily();
    show(daily);
    if (search) {
      var t = null;
      $("input", search).addEventListener("input", function () {
        clearTimeout(t);
        var q = this.value.trim().toLowerCase();
        t = setTimeout(function () {
          var probs = JSON.parse($("#problems").textContent);
          var hit = probs.filter(function (p) { return q && ((p.text + " " + p.keys).toLowerCase().indexOf(q) !== -1 || q.split(/\s+/).some(function (w) { return w.length > 2 && p.keys.indexOf(w.slice(0, 5)) !== -1; })); })[0];
          if (!hit) { show(daily); return; }
          var area = hit.area.toLowerCase();
          var pool = cat.filter(function (b) { return b.a === area; });
          cat.forEach(function (b) { if (pool.length < 3 && pool.indexOf(b) === -1) pool.push(b); });
          show(pool.slice(0, 3));
        }, 220);
      });
    }
  }

  // Today's idea: a new one each day
  var today = $("[data-today]"), ideasEl = $("#ideas");
  if (today && ideasEl) {
    var ideas = JSON.parse(ideasEl.textContent), want = (location.search.match(/[?&]idea=([a-z0-9-]+)/) || [])[1], it = ideas.filter(function (x) { return x.slug === want; })[0] || ideas[((dayIndex() % ideas.length) + ideas.length) % ideas.length];
    $("[data-i-area]", today).textContent = it.area;
    $("[data-i-src]", today).textContent = it.src;
    $("[data-i-t]", today).textContent = it.t;
    $("[data-i-d]", today).textContent = it.d;
    var lk = $("[data-i-url]", today); lk.href = it.url;
    lk.textContent = it.url.indexOf("/ideas/") !== -1 ? "Open the idea" : (it.url.indexOf("/books/") !== -1 ? "Open the book" : "Play today's game");
    var st = $("[data-i-steps]", today); st.innerHTML = "";
    it.s.forEach(function (x, i) { var p = document.createElement("p"); p.innerHTML = "<b>" + (i + 1) + ".</b> "; p.appendChild(document.createTextNode(x)); st.appendChild(p); });
  }

  // Newsletter signup: adds the reader to The Useful Life through the signup Worker.
  // Falls back to The Useful Life's Beehiiv page if the Worker can't be reached.
  var ENDPOINT = "https://useful-signup.raja-822.workers.dev/";
  var WORKER_READY = true; // true once the Worker accepts list: "life"
  var SITEKEY = "0x4AAAAAAFPMggcqkSSP8L92";
  var LIFE = "https://the-useful-life.beehiiv.com/subscribe";
  var RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  var MSG = {
    format: "That email looks off. Check it and try again.",
    disposable: "Throwaway inboxes can't get the lessons. Use your real email.",
    no_mail: "That email's domain can't receive mail. Check the spelling.",
    bot: "We couldn't confirm you're a person. Refresh and try once more.",
    server: "Something went wrong on our side. Try again in a minute."
  };
  var forms = $$("form[data-life-signup]");
  var widgets = new Map();
  function tsTheme() {
    var dt = (document.documentElement.getAttribute("data-theme") || "").toLowerCase();
    if (dt === "dark" || dt === "light") return dt;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  function loadTS() {
    if (window.turnstile || document.querySelector('script[src*="turnstile/v0/api.js"]')) return;
    var sc = document.createElement("script");
    sc.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
    sc.async = true; document.head.appendChild(sc);
  }
  function renderFor(f) {
    if (!window.turnstile) return null;
    if (widgets.has(f)) return widgets.get(f);
    var slot = document.createElement("div"); f.parentNode.appendChild(slot);
    var st = { token: "", id: null, slot: slot, onToken: null };
    try {
      st.id = window.turnstile.render(slot, { sitekey: SITEKEY, appearance: "interaction-only", theme: tsTheme(),
        callback: function (t) { st.token = t || ""; if (st.token && typeof st.onToken === "function") { var fn = st.onToken; st.onToken = null; fn(st.token); } },
        "expired-callback": function () { st.token = ""; }, "error-callback": function () { st.token = ""; } });
      widgets.set(f, st);
    } catch (e) {}
    return st;
  }
  function clearTS(f) {
    var w = widgets.get(f); if (!w) return;
    w.onToken = null; w.token = "";
    try { if (window.turnstile && w.id !== null) window.turnstile.remove(w.id); } catch (e) {}
    if (w.slot && w.slot.parentNode) w.slot.parentNode.removeChild(w.slot);
    widgets.delete(f);
  }
  window.libTurnstileReady = function () {};
  function token(f, ms) {
    return new Promise(function (res) {
      var t0 = Date.now();
      (function poll() { var w = widgets.get(f) || renderFor(f); if (w && w.token) return res(w.token); if (Date.now() - t0 > ms) return res(""); setTimeout(poll, 150); })();
    });
  }
  function bindSignup(f) {
    var input = $("input[type=email]", f), btn = $("button[type=submit]", f) || $("button", f), msg = f.parentNode.querySelector(".signup-msg"), label = btn.textContent;
    f.addEventListener("focusin", loadTS);
    function say(t) { msg.textContent = t; f.classList.remove("shake"); void f.offsetWidth; f.classList.add("shake"); }
    function fallback(email) { location.href = LIFE + "?email=" + encodeURIComponent(email) + "&utm_source=theusefulmedia.com&utm_medium=library"; }
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      if (btn.disabled) return;
      var email = input.value.trim().toLowerCase();
      if (!RE.test(email)) { say(MSG.format); input.focus(); return; }
      if (!WORKER_READY) { msg.innerHTML = '<span class="stamp-box stamp">CARD ISSUED</span> Taking you to confirm on The Useful Life.'; setTimeout(function () { fallback(email); }, 900); return; }
      btn.disabled = true; btn.textContent = "Checking your email"; msg.textContent = "";
      loadTS();
      token(f, 4500).then(function (tk) {
        var w = widgets.get(f);
        if (!tk && w && window.turnstile && w.slot && w.slot.childNodes.length) {
          btn.disabled = false; btn.textContent = label;
          msg.textContent = "One quick tick below to confirm you're human.";
          w.onToken = function () { if (f.requestSubmit) f.requestSubmit(); else f.dispatchEvent(new Event("submit", { cancelable: true })); };
          return null;
        }
        return fetch(ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email: email, token: tk, list: "life", utm_source: "theusefulmedia.com", utm_medium: "library", utm_campaign: f.getAttribute("data-campaign") || "library" }) })
          .then(function (r) { return r.json(); });
      }).then(function (res) {
        if (!res) return;
        clearTS(f);
        btn.disabled = false; btn.textContent = label;
        if (res && res.ok) {
          store.set("subscribed", true);
          f.hidden = true;
          var rw = f.getAttribute("data-reward");
          if (rw) { setTimeout(function () { var dl = document.createElement("a"); dl.className = "btn btn-brass"; dl.href = rw; dl.setAttribute("download", ""); dl.textContent = "Download the PDF"; msg.appendChild(document.createElement("br")); msg.appendChild(dl); }, 50); }
          msg.innerHTML = '<span class="stamp-box stamp">CARD ISSUED</span> ' + (res.existing ? "You were already on the list. Next lesson soon." : "You&#39;re in. Your first lesson lands with the next issue.");
          // 10 Dec 2026 (Raja "A"): newsletter picks for new readers (assets/upscribe.js); never blocks the signup
          if (!res.existing) { try { var us = document.createElement("script"); us.src = "/assets/upscribe.js?v=1"; us.onload = function () { if (window.TUMUpscribe) window.TUMUpscribe.run("life", email, false); }; document.head.appendChild(us); } catch (er) {} }
          return;
        }
        if (res && res.code === "typo" && res.suggestion) { input.value = res.suggestion; say("Did you mean " + res.suggestion + "? We fixed it. Press the button again."); return; }
        say(MSG[res && res.code] || MSG.server);
      }).catch(function (er) { try { console.warn("Library signup fell back", er); } catch (x) {} fallback(email); });
    });
  }
  forms.forEach(bindSignup);
  window.LibBindSignup = function (f) { forms.push(f); bindSignup(f); };
  // ---------- Celebrations ----------
  window.LibConfetti = function (el) {
    if (reduce || !el || !el.getBoundingClientRect) return;
    var r = el.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + Math.min(r.height / 2, 120);
    var colors = ["#2F6B4F", "#B8913A", "#4E8A6C", "#E3EEE7", "#7A4A78", "#3A5BA0"];
    for (var i = 0; i < 34; i++) {
      var p = document.createElement("i");
      var sz = 6 + Math.random() * 6;
      var page = i % 3 === 0;
      p.style.cssText = "position:fixed;z-index:120;pointer-events:none;left:" + cx + "px;top:" + cy + "px;" + (page
        ? "width:" + (12 + Math.random() * 6) + "px;height:" + (16 + Math.random() * 6) + "px;border-radius:1px 4px 4px 1px;background:#FBFBF8 repeating-linear-gradient(180deg,transparent 0 3px,rgba(28,43,36,.28) 3px 4px);background-clip:content-box;padding:3px;box-shadow:0 0 0 1px rgba(28,43,36,.35)"
        : "width:" + sz + "px;height:" + (sz * (Math.random() > .5 ? 1 : 2.2)) + "px;border-radius:" + (Math.random() > .6 ? "50%" : "2px") + ";background:" + colors[i % colors.length]);
      document.body.appendChild(p);
      var a = Math.random() * Math.PI * 2, v = 120 + Math.random() * 220, dx = Math.cos(a) * v, dy = Math.sin(a) * v - 160;
      var an = p.animate([{ transform: "translate(0,0) rotate(0)", opacity: 1 }, { transform: "translate(" + dx + "px," + (dy + 380) + "px) rotate(" + (Math.random() * 720 - 360) + "deg)" + (page ? " rotateX(" + (360 + Math.random() * 540) + "deg)" : ""), opacity: 0 }], { duration: 1100 + Math.random() * 700, easing: "cubic-bezier(.2,.7,.4,1)" });
      an.onfinish = (function (n) { return function () { n.remove(); }; })(p);
    }
  };

  // ---------- Stamps you collect ----------
  function games() {
    var out = [];
    try { for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i), m = k && k.match(/^lib:game:(\d+)$/); if (m) { var v = JSON.parse(localStorage.getItem(k)); if (v) { v.no = +m[1]; out.push(v); } } } } catch (e) {}
    return out.sort(function (a, b) { return a.no - b.no; });
  }
  // Streaks with freezes: every 7 days in a row earns 1 freeze (hold up to 2). A freeze covers 1 missed or lost day.
  function todayNo() { var d = new Date(); d.setHours(0, 0, 0, 0); return Math.round((d - new Date(2026, 10, 12)) / 86400000) + 1; }
  function streakInfo(gs, upto) {
    var map = {}; (gs || games()).forEach(function (g) { map[g.no] = g; });
    upto = upto || todayNo();
    var cur = 0, best = 0, fz = 0, run = 0, used = [];
    for (var d = 1; d <= upto; d++) {
      var g = map[d];
      if (g && g.won) { cur++; run++; if (run % 7 === 0 && fz < 2) fz++; best = Math.max(best, cur); }
      else if (d === upto && !(g && g.lost)) { /* today not played yet */ }
      else if (cur > 0 && fz > 0) { fz--; used.push(d); run = 0; }
      else { cur = 0; run = 0; }
    }
    return { cur: cur, best: best, freezes: fz, used: used };
  }
  function bestStreak(gs) { return streakInfo(gs).best; }
  function anyKey(prefix, test) { try { for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (k && k.indexOf("lib:" + prefix) === 0) { var v = JSON.parse(localStorage.getItem(k)); if (test(v)) return true; } } } catch (e) {} return false; }
  var STAMPS = [
    { id: "first-solve", name: "First solve", how: "Solve your first Mystery Book", art: "habits", ok: function () { return games().some(function (g) { return g.won; }); } },
    { id: "ace", name: "1 clue wonder", how: "Solve a Mystery Book on the first clue", art: "focus", ok: function () { return games().some(function (g) { return g.won && g.wrong.length === 0; }); } },
    { id: "streak-3", name: "3 day streak", how: "Solve 3 days in a row", art: "mindset", ok: function () { return bestStreak(games()) >= 3; } },
    { id: "streak-7", name: "7 day streak", how: "Solve 7 days in a row", art: "money", ok: function () { return bestStreak(games()) >= 7; } },
    { id: "checklist", name: "Did the thing", how: "Finish a try-it-today checklist", art: "habits", ok: function () { return anyKey("check:", function (v) { return v && v.length >= 3 && v.every(Boolean); }); } },
    { id: "tester", name: "Tester", how: "Start a 30-day test", art: "focus", ok: function () { return anyKey("test:", function (v) { return v && v.start; }); } },
    { id: "kept", name: "Kept it", how: "Keep an idea for 30 days", art: "mindset", ok: function () { return anyKey("test:", function (v) { return v && v.vote === "kept"; }); } },
    { id: "regular", name: "Regular", how: "Add the Library to your home screen or calendar", art: "money", ok: function () { return store.get("did:install", false) || store.get("did:cal", false); } },
    { id: "reader", name: "On the list", how: "Get the lessons by email", art: "habits", ok: function () { return store.get("subscribed", false); } }
  ];
  var plates = {};
  try { plates = JSON.parse($("#plates").textContent); } catch (e) {}
  function toast(st) {
    var t = document.createElement("div"); t.className = "stamp-toast"; t.setAttribute("role", "status");
    t.innerHTML = '<svg class="stamp" width="64" height="64" viewBox="0 0 160 160" aria-hidden="true">' + (plates[st.id] || "") + '</svg><span><small>New stamp</small><b></b></span>';
    $("b", t).textContent = st.name;
    document.body.appendChild(t); window.LibConfetti(t);
    if (window.LibSound) window.LibSound.play("stamp");
    var mn = $("main"); if (mn && !reduce) { mn.classList.remove("thump"); void mn.offsetWidth; mn.classList.add("thump"); }
    t.addEventListener("click", function () { location.href = "/library/shelf/"; });
    setTimeout(function () { t.classList.add("out"); setTimeout(function () { t.remove(); }, 400); }, 3600);
  }
  var checking = null;
  window.LibStamps = {
    list: STAMPS, games: games, bestStreak: bestStreak, streakInfo: streakInfo, todayNo: todayNo,
    check: function (quiet) {
      var have = store.get("stamps", []), fresh = [];
      STAMPS.forEach(function (s) { if (have.indexOf(s.id) === -1 && s.ok()) { have.push(s.id); fresh.push(s); } });
      if (!fresh.length) return;
      store.set("stamps", have, true);
      // 18 Nov 2026: the badges on Your Shelf replace stamp toasts; stamps are still recorded for old progress
      if (quiet === "toast") fresh.forEach(function (s, i) { setTimeout(function () { toast(s); }, 700 + i * 1800); });
    }
  };
  var setRaw = store.set;
  store.set = function (k, v, skip) { setRaw(k, v); if (skip) return; clearTimeout(checking); checking = setTimeout(function () { window.LibStamps.check(); }, 500); };
  window.LibStamps.check(store.get("stamps", null) === null);

  // ---------- My shelf page ----------
  var shelfPage = $("[data-shelf-page]");
  if (shelfPage) {
    var gs = window.LibStamps.games(), wins = gs.filter(function (g) { return g.won; });
    var played = gs.filter(function (g) { return g.won || g.lost; }).length;
    var si = window.LibStamps.streakInfo(gs), cur = si.cur;
    var stats = [["Played", played], ["Win %", played ? Math.round(wins.length / played * 100) : 0], ["Solved", wins.length], ["1 clue", wins.filter(function (g) { return !g.wrong.length; }).length]];
    $("[data-sh-stats]").innerHTML = stats.map(function (s) { return '<div class="stat"><b data-count="' + s[1] + '">0</b><span>' + s[0] + '</span></div>'; }).join("");
    $$("[data-sh-stats] [data-count]").forEach(function (el) { el.textContent = el.getAttribute("data-count"); });
    inkNow($$("[data-sh-stats] [data-count]"));  // ink numbers (Raja, "A", 4 Dec 2026)
    var dist = [0, 0, 0, 0, 0, 0]; wins.forEach(function (g) { dist[Math.min(5, g.wrong.length)]++; });
    var mx = Math.max.apply(null, dist.concat([1]));
    $("[data-sh-dist]").innerHTML = dist.map(function (n, i) { return '<div><span>' + (i + 1) + '</span><i style="width:' + (8 + n / mx * 82) + '%">' + n + '</i></div>'; }).join("");
    // 18 Nov 2026: stamps moved into the badges on Your Shelf (library/badges/)
    var meta = JSON.parse($("#sh-meta").textContent);
    var tests = Object.keys(meta.tests).map(function (k) { var v = store.get("test:" + k, null); return v && v.start ? { k: k, v: v } : null; }).filter(Boolean);
    $("[data-sh-tests]").innerHTML = tests.length ? tests.map(function (t) { var n = Object.keys(t.v.days || {}).filter(function (d) { return t.v.days[d]; }).length; var m = meta.tests[t.k]; return '<a class="sh-row" href="' + m.url + '"><b>' + m.t + '</b><span class="bar"><i style="width:' + Math.round(n / 30 * 100) + '%"></i></span><span class="mono">' + n + '/30</span></a>'; }).join("")
      : '<p class="empty">No tests yet. <a href="/library/ideas/the-2-minute-rule/">Start with the 2 minute rule</a>.</p>';
    var books = Object.keys(meta.books).filter(function (k) { return store.get("shelf:" + k, false); });
    $("[data-sh-books]").innerHTML = books.length ? books.map(function (k) { var b = meta.books[k]; return '<a class="sh-row" href="' + b.url + '"><img src="' + b.cover + '" alt="" width="40" height="60" style="width:40px;height:60px;object-fit:cover;border-radius:3px 6px 6px 3px"><b style="flex:1">' + b.t + '</b><span class="mono">Open</span></a>'; }).join("")
      : '<p class="empty">Nothing saved yet. Tap "Add to my shelf" on any book.</p>';
  }

  // ---------- Come back tomorrow: home screen, calendar, email ----------
  if ("serviceWorker" in navigator && location.protocol === "https:") {
    window.addEventListener("load", function () { navigator.serviceWorker.register("/library/sw.js", { scope: "/library/" }).catch(function () {}); });
  }
  var ua = navigator.userAgent;
  var isIOS = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var isAndroid = /Android/.test(ua);
  var standalone = (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) || navigator.standalone === true;
  if (standalone) store.set("did:install", true);
  var deferredInstall = null;
  window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); deferredInstall = e; });
  window.addEventListener("appinstalled", function () { store.set("did:install", true); paintStay(); });
  var guide = $("[data-ios-guide]");
  function openGuide() { if (!guide) return; guide.hidden = false; document.body.classList.add("lock"); var b = $("[data-guide-close].btn", guide); if (b) b.focus(); }
  $$("[data-guide-close]").forEach(function (b) { b.addEventListener("click", function () { guide.hidden = true; document.body.classList.remove("lock"); }); });
  function install() {
    if (standalone) return;
    if (deferredInstall) { deferredInstall.prompt(); deferredInstall.userChoice.then(function (c) { if (c.outcome === "accepted") { store.set("did:install", true); paintStay(); } deferredInstall = null; }); return; }
    if (isIOS) { closeSheet(); openGuide(); return; }
    openDeskTip();
  }
  function openDeskTip() {
    var t = document.createElement("div"); t.className = "ask pop"; t.setAttribute("role", "status");
    t.style.cssText = "position:fixed;left:16px;right:16px;bottom:24px;z-index:95;max-width:520px;margin:0 auto";
    t.innerHTML = '<div class="ask-t"><b>Bookmark the Library</b><span>Press ' + (/Mac/.test(ua) ? "Cmd" : "Ctrl") + ' + D now, or use your browser menu to install it as an app.</span></div><div class="ask-go"><button type="button" class="btn btn-green">Got it</button></div>';
    document.body.appendChild(t); $("button", t).addEventListener("click", function () { t.remove(); });
    store.set("did:install", true); setTimeout(function () { if (t.parentNode) t.remove(); }, 9000); paintStay();
  }
  function calendar(e) {
    store.set("did:cal", true); paintStay();
    if (isAndroid) {
      e.preventDefault();
      var d = new Date(); d.setDate(d.getDate() + 1);
      var ymd = d.getFullYear() + String(d.getMonth() + 1).padStart(2, "0") + String(d.getDate()).padStart(2, "0");
      location.href = "https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + encodeURIComponent("Mystery Book: guess today's book") +
        "&dates=" + ymd + "T083000/" + ymd + "T083500&recur=" + encodeURIComponent("RRULE:FREQ=DAILY") +
        "&details=" + encodeURIComponent("2 minutes. 6 clues. 1 nonfiction book. https://theusefulmedia.com/library/game/");
    }
  }
  function paintStay() {
    $$("[data-install]").forEach(function (b) { b.classList.toggle("done", !!store.get("did:install", false)); });
    $$("[data-cal]").forEach(function (b) { b.classList.toggle("done", !!store.get("did:cal", false)); });
  }
  $$("[data-install]").forEach(function (b) { b.addEventListener("click", install); });
  $$("[data-cal]").forEach(function (b) { b.addEventListener("click", calendar); });
  paintStay();

  // The ask: 1 per visit, only after a moment of value, never repeated within 14 days of a "Not now"
  var ICONS = {
    install: '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="2.5" width="12" height="19" rx="3"/><path d="M12 8v6M9 11l3 3 3-3"/></svg>',
    cal: '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M8 3v4M16 3v4M3.5 10h17"/></svg>',
    email: '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M4 7l8 6 8-6"/></svg>'
  };
  function snoozed(k) { var t = store.get("snooze:" + k, 0); return t && Date.now() - t < 14 * 86400000; }
  function asked() { try { return sessionStorage.getItem("lib:asked") === "1"; } catch (e) { return false; } }
  window.LibAsk = function (anchor, moment) {
    if (!anchor || asked()) return;
    var copy = {
      win: { install: ["Make tomorrow's book 1 tap away", "Add the Library to your home screen. It opens like an app."], cal: ["Keep your streak alive", "Add a 2-minute daily reminder for Mystery Book."], email: ["Get 2 book lists a week", "The Useful Life newsletter. Free."] },
      test: { cal: ["Day 7 is where most tests die", "Add a daily 2-minute reminder so you don't miss twice."], install: ["Track your test from your home screen", "Add the Library. Tick each day in 1 tap."], email: ["Get 2 book lists a week", "The Useful Life newsletter. Free."] },
      done: { email: ["Liked that? Get 2 book lists a week", "Every Monday and Thursday, by email. Free."], install: ["Come back to it anytime", "Add the Library to your home screen."], cal: ["Make it a habit", "Add a daily 2-minute reminder."] }
    }[moment] || {};
    var order = moment === "test" ? ["cal", "install", "email"] : (moment === "done" ? ["email", "install", "cal"] : (isIOS || isAndroid ? ["install", "email", "cal"] : ["email", "cal", "install"]));
    var pick = null;
    for (var i = 0; i < order.length; i++) {
      var k = order[i];
      if (snoozed(k)) continue;
      if (k === "install" && (standalone || store.get("did:install", false))) continue;
      if (k === "cal" && store.get("did:cal", false)) continue;
      if (k === "email" && store.get("subscribed", false)) continue;
      pick = k; break;
    }
    if (!pick || !copy[pick]) return;
    try { sessionStorage.setItem("lib:asked", "1"); } catch (e) {}
    var c = document.createElement("div"); c.className = "ask rise"; c.setAttribute("role", "region"); c.setAttribute("aria-label", "Stay in the loop");
    var go = pick === "install" ? '<button type="button" class="btn btn-green" data-a="install">' + (isIOS ? "Show me how" : "Add it") + '</button>'
      : pick === "cal" ? '<a class="btn btn-green" data-a="cal" href="/library/mystery-book.ics">Add reminder</a>' : '';
    c.innerHTML = '<div class="ask-ic">' + ICONS[pick] + '</div><div class="ask-t"><b></b><span></span></div><div class="ask-go">' + go + '<button type="button" class="later">Not now</button></div>' +
      (pick === "email" ? '<form data-life-signup data-campaign="ask-' + moment + '" novalidate><label class="vh" for="ask-em">Email address</label><input id="ask-em" type="email" autocomplete="email" placeholder="you@email.com" required><button class="btn btn-green" type="submit">Send me the lists</button></form><div class="signup-msg" aria-live="polite"></div>' : '');
    $(".ask-t b", c).textContent = copy[pick][0]; $(".ask-t span", c).textContent = copy[pick][1];
    anchor.parentNode.insertBefore(c, anchor.nextSibling);
    var b = $("[data-a=install]", c); if (b) b.addEventListener("click", function () { install(); c.remove(); });
    var cl = $("[data-a=cal]", c); if (cl) cl.addEventListener("click", function (e) { calendar(e); setTimeout(function () { c.remove(); }, 300); });
    $(".later", c).addEventListener("click", function () { store.set("snooze:" + pick, Date.now()); c.remove(); });
    var f = $("form", c); if (f && window.LibBindSignup) window.LibBindSignup(f);
  };
  // Checklist finished and 30-day test started trigger the ask
  document.addEventListener("click", function (e) {
    var t = e.target.closest && e.target.closest("[data-start]");
    if (t) setTimeout(function () { window.LibAsk(t.closest("[data-test]"), "test"); }, 600);
  });
  var allDone = $("[data-alldone]");
  if (allDone) new MutationObserver(function () { if (!allDone.hidden) setTimeout(function () { window.LibAsk(allDone, "done"); }, 500); }).observe(allDone, { attributes: true, attributeFilter: ["hidden"] });
  // ----- Book links: Amazon.in with Raja's Associates tag for readers in India, Amazon.com for everyone else -----
  var inIndia = (function () { try { var tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; return /^Asia\/(Kolkata|Calcutta)$/.test(tz) || /-IN$/i.test(navigator.language || ""); } catch (e) { return false; } })();
  window.LibBuy = function (a) {
    var q = encodeURIComponent((a.getAttribute("data-buy") || "").trim()).replace(/%20/g, "+");
    if (!q) return;
    // 14 Nov 2026: readers outside India get Raja's Amazon.com Associates tag too (theusefultech-20); before, US links carried no tag.
    var us = a.getAttribute("href") && a.getAttribute("href") !== "#" ? a.getAttribute("href") : "https://www.amazon.com/s?k=" + q + "&i=stripbooks";
    if (/^https:\/\/(www\.)?amazon\.com\//.test(us) && !/[?&]tag=/.test(us)) us += (us.indexOf("?") < 0 ? "?" : "&") + "tag=theusefultech-20";
    // 24 Nov 2026: audiobook tile. US readers go to the Audible free trial page ($5 Associates bounty per trial), India to Audible titles on Amazon.in.
    if (a.getAttribute("data-fmt") === "audio") { a.href = inIndia ? "https://www.amazon.in/s?k=" + q + "&i=audible&tag=theusefultech-21" : "https://www.amazon.com/hz/audible/mlp?tag=theusefultech-20"; a.setAttribute("rel", "sponsored noopener"); a.setAttribute("target", "_blank"); return; }
    a.href = inIndia ? "https://www.amazon.in/s?k=" + q + "&i=stripbooks&tag=theusefultech-21" : us;
    a.setAttribute("rel", "sponsored noopener"); a.setAttribute("target", "_blank");
  };
  $$("[data-buy]").forEach(function (a) { if (a.getAttribute("data-buy")) window.LibBuy(a); });

  // ----- Problem pages: tap the version of the problem you have, jump to its fix -----
  $$("[data-picker]").forEach(function (pk) {
    var key = "pick:" + pk.getAttribute("data-picker"), btns = $$("[data-pick]", pk), fixes = $$("[data-fix]");
    function choose(i, jump) {
      btns.forEach(function (b) { b.setAttribute("aria-pressed", String(+b.getAttribute("data-pick") === i)); });
      fixes.forEach(function (f) { f.classList.toggle("picked", +f.getAttribute("data-fix") === i); });
      if (jump && fixes[i]) fixes[i].scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
    }
    btns.forEach(function (b) { b.setAttribute("aria-pressed", "false"); b.addEventListener("click", function () { var i = +b.getAttribute("data-pick"); store.set(key, i); window.LibSound.play("pop"); choose(i, true); }); });
    var prev = store.get(key, null); if (prev !== null) choose(prev, false);
  });

  // ----- Share the verdict card (image) -----
  $$("[data-share-card]").forEach(function (b) {
    b.addEventListener("click", function () {
      var url = b.getAttribute("data-share-card"), title = b.getAttribute("data-share-title") || document.title, page = location.href.split("#")[0];
      // Lending Library badge (18 Nov 2026): the link carries this reader's device tag; a friend opening it counts once
      if (window.LibShareTag) { try { var pu = new URL(page); pu.searchParams.set("r", window.LibShareTag()); page = pu.toString(); } catch (e) {} }
      function fallback() { if (navigator.share) { navigator.share({ title: title, text: title, url: page }).catch(function () {}); return; } window.open(url, "_blank"); }
      if (!window.fetch || !navigator.canShare) return fallback();
      fetch(url).then(function (r) { return r.blob(); }).then(function (bl) {
        var file = new File([bl], "verdict.png", { type: "image/png" });
        if (navigator.canShare({ files: [file] })) return navigator.share({ files: [file], title: title, text: title + " " + page }).catch(function () {});
        fallback();
      }).catch(fallback);
    });
  });
  // ----- Phone: a "Get it" bar once the book header scrolls away -----
  var bb = $("[data-buybar]"), ha = $("[data-hero-actions]");
  if (bb && ha && "IntersectionObserver" in window) {
    $$("[data-buy]", bb).forEach(function (a) { if (window.LibBuy) window.LibBuy(a); });
    new IntersectionObserver(function (es) { var show = !es[0].isIntersecting && es[0].boundingClientRect.top < 0; bb.classList.toggle("on", show); bb.setAttribute("aria-hidden", String(!show)); $("a", bb).tabIndex = show ? 0 : -1; }).observe(ha);
  }

  // ===================== Phase 1: life and motion =====================
  var fine = window.matchMedia("(hover:hover) and (pointer:fine)").matches;

  // ----- Sound: tiny sounds made in the browser, off until the reader turns them on -----
  window.LibSound = (function () {
    var ctx = null;
    function on() { return store.get("sound", false); }
    function ac() { if (!ctx) { var C = window.AudioContext || window.webkitAudioContext; if (!C) return null; ctx = new C(); } if (ctx.state === "suspended") ctx.resume(); return ctx; }
    function tone(f, t0, dur, type, vol, f2) {
      var c = ac(); if (!c) return; var o = c.createOscillator(), g = c.createGain(), t = c.currentTime + t0;
      o.type = type || "sine"; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + dur);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol || 0.18, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g); g.connect(c.destination); o.start(t); o.stop(t + dur + 0.02);
    }
    function noise(t0, dur, from, to, vol) {
      var c = ac(); if (!c) return; var n = Math.floor(c.sampleRate * dur), b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0);
      for (var i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n);
      var src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime + t0;
      src.buffer = b; f.type = "bandpass"; f.Q.value = 1.2; f.frequency.setValueAtTime(from, t); f.frequency.exponentialRampToValueAtTime(to, t + dur);
      g.gain.value = vol || 0.35; src.connect(f); f.connect(g); g.connect(c.destination); src.start(t);
    }
    var S = {
      turn: function () { noise(0, 0.22, 900, 3800, 0.3); },
      pop: function () { tone(660, 0, 0.08, "sine", 0.12, 990); },
      miss: function () { tone(220, 0, 0.16, "triangle", 0.16, 150); tone(165, 0.1, 0.2, "triangle", 0.12, 120); },
      win: function () { [523, 659, 784, 1047].forEach(function (f, i) { tone(f, i * 0.09, 0.22, "sine", 0.14); }); },
      stamp: function () { tone(95, 0, 0.18, "sine", 0.4, 55); noise(0, 0.08, 400, 200, 0.25); }
    };
    return { on: on, play: function (k) { if (on() && S[k]) try { S[k](); } catch (e) {} }, set: function (v) { store.set("sound", !!v); if (v) S.pop(); } };
  })();

  // ----- Lamp: light and dark mode -----
  var root = document.documentElement, mq = window.matchMedia("(prefers-color-scheme: dark)");
  function themePref() { return store.get("theme", "auto"); }
  function applyTheme(animate) {
    var t = themePref(), dk = t === "dark" || (t !== "light" && mq.matches);
    if (animate && !reduce) { root.classList.add("theme-anim"); setTimeout(function () { root.classList.remove("theme-anim"); }, 600); }
    root.classList.toggle("dk", dk);
    var m = $('meta[name="theme-color"]'); if (m) m.setAttribute("content", dk ? "#111814" : "#EEF0EC");
    $$("[data-lamp]").forEach(function (b) { b.setAttribute("aria-label", dk ? "Switch to light mode" : "Switch to dark mode"); });
  }
  applyTheme(false);
  if (mq.addEventListener) mq.addEventListener("change", function () { applyTheme(true); });
  $$("[data-lamp]").forEach(function (b) {
    b.addEventListener("click", function () {
      b.classList.remove("pull"); void b.offsetWidth; b.classList.add("pull"); setTimeout(function () { b.classList.remove("pull"); }, 380);
      store.set("theme", root.classList.contains("dk") ? "light" : "dark");
      window.LibSound.play("pop");
      setTimeout(function () { applyTheme(true); }, 120);
    });
  });

  // ----- Bookmark ribbon on long reads -----
  if (document.body.hasAttribute("data-area")) {
    var rib = document.createElement("div"); rib.className = "ribbon"; rib.setAttribute("aria-hidden", "true"); document.body.appendChild(rib);
    var ribT = null;
    var setRib = function () { ribT = null; var h = document.documentElement.scrollHeight - window.innerHeight; rib.style.setProperty("--p", h > 0 ? Math.min(1, window.scrollY / h).toFixed(3) : 0); };
    window.addEventListener("scroll", function () { if (!ribT) ribT = requestAnimationFrame(setRib); }, { passive: true }); setRib();
  }

  // ----- Highlighter -----
  var hls = $$(".hl");
  if (hls.length) {
    if ("IntersectionObserver" in window && !reduce) { var hio = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("on"); hio.unobserve(e.target); } }); }, { threshold: 1, rootMargin: "0px 0px -15% 0px" }); hls.forEach(function (h) { hio.observe(h); }); }
    else hls.forEach(function (h) { h.classList.add("on"); });
  }

  // ----- Tilt cards and wobble covers -----
  if (fine && !reduce) {
    $$(".tile,.n3,.gametile,.plug").forEach(function (el) {
      el.addEventListener("pointermove", function (e) { var r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5; el.classList.add("tilt"); el.style.setProperty("--ry", (x * 8).toFixed(2) + "deg"); el.style.setProperty("--rx", (-y * 8).toFixed(2) + "deg"); el.style.setProperty("--ty", "-4px"); });
      el.addEventListener("pointerleave", function () { el.classList.remove("tilt"); el.style.removeProperty("--rx"); el.style.removeProperty("--ry"); el.style.removeProperty("--ty"); });
    });
  }
  document.addEventListener("click", function (e) {
    var img = e.target.closest && e.target.closest('img[src*="/covers/"]');
    if (!img || reduce || img.closest("a")) return;
    img.classList.remove("wobble"); void img.offsetWidth; img.classList.add("wobble"); window.LibSound.play("turn");
  });

  // ----- Living hero: Dog-Ear changes with the time of day -----
  var todWrap = $("[data-tod-wrap]");
  if (todWrap) {
    var hr = new Date().getHours();
    var tod = hr >= 5 && hr < 11 ? "morning" : hr >= 11 && hr < 17 ? "day" : hr >= 17 && hr < 22 ? "evening" : "night";
    $$("[data-tod]", todWrap).forEach(function (el) { el.hidden = el.getAttribute("data-tod") !== tod; });
    var gameDone = (function () { try { var v = JSON.parse(localStorage.getItem("lib:game:" + todayNo())); return v && (v.won || v.lost); } catch (e) { return false; } })();
    var SAY = { morning: ["Morning. Coffee and 1 idea?", "Morning. Today's book is up."], day: ["Hi. 1 idea today?", "Psst. Guess today's book?"], evening: ["Evening. 2 minutes, 1 idea.", "Wind down with 1 idea?"], night: ["Still up? Same. 1 idea?", "Late read? Keep it short."] };
    var say = $("[data-tod-say]", todWrap); if (say) say.textContent = SAY[tod][gameDone ? 0 : (new Date().getDate() % 2)];
  }

  // ----- You left off here -----
  var lastKey = "last";
  if (document.body.hasAttribute("data-area")) {
    var h1 = $("h1"), saveLast = function () {
      var h = document.documentElement.scrollHeight - window.innerHeight, p = h > 0 ? Math.min(1, window.scrollY / h) : 1;
      var prev = store.get(lastKey, null), keep = prev && prev.u === location.pathname ? Math.max(prev.p || 0, p) : p;
      if (keep < 0.08) return;
      try { localStorage.setItem("lib:" + lastKey, JSON.stringify({ u: location.pathname, t: h1 ? h1.textContent : document.title, p: +keep.toFixed(2), at: Date.now() })); } catch (e) {}
    };
    document.addEventListener("visibilitychange", function () { if (document.visibilityState === "hidden") saveLast(); });
    window.addEventListener("pagehide", saveLast);
    if (location.hash === "#resume") { var lp = store.get(lastKey, null); if (lp && lp.u === location.pathname) setTimeout(function () { window.scrollTo({ top: (document.documentElement.scrollHeight - window.innerHeight) * lp.p - 80, behavior: reduce ? "auto" : "smooth" }); }, 350); }
  }
  var homeHero = $(".hero");
  if (homeHero && todWrap) {
    var lp2 = store.get(lastKey, null);
    if (lp2 && lp2.p < 0.9 && Date.now() - lp2.at > 20 * 60000 && Date.now() - lp2.at < 14 * 86400000) {
      var a = document.createElement("a"); a.className = "resume rise"; a.href = lp2.u + "#resume";
      a.innerHTML = '<span style="display:flex;flex-direction:column;gap:2px;flex:1 1 auto"><span class="mono">Pick up where you left off</span><b class="serif" style="font-size:22px;font-weight:400"></b></span><span class="bar"><i></i></span><span class="mono"></span>';
      $("b", a).textContent = lp2.t; $(".bar i", a).style.width = Math.round(lp2.p * 100) + "%"; $(".mono:last-child", a).textContent = Math.round(lp2.p * 100) + "%";
      homeHero.parentNode.insertBefore(a, homeHero.nextSibling);
    }
  }

  // ----- First visit: a 3-step "how it works" strip, hidden once the reader has done anything -----
  var fvs = $("[data-firstvisit]");
  if (fvs) {
    var used = false; try { for (var fi = 0; fi < localStorage.length; fi++) { var fk = localStorage.key(fi); if (fk && /^lib:(game:|check:|test:|shelf:|sync$|subscribed$|seen-intro$|last$|pick:)/.test(fk)) { used = true; break; } } } catch (e) {}
    if (!used) { fvs.hidden = false; $("[data-firstvisit-x]", fvs).addEventListener("click", function () { store.set("seen-intro", true, true); fvs.hidden = true; }); }
  }

  // ----- Dog-Ear peeks in after a quiet moment -----
  var peek = $("[data-peek]");
  if (peek && !reduce) {
    var shown = false; try { shown = !!sessionStorage.getItem("lib:peeked"); } catch (e) {}
    var idleT = null, IDLE = 22000;
    var arm = function () { clearTimeout(idleT); if (!shown) idleT = setTimeout(show, IDLE); };
    var hide = function () { peek.classList.remove("on"); setTimeout(function () { peek.hidden = true; }, 600); };
    var show = function () {
      if (shown || document.visibilityState !== "visible" || document.body.classList.contains("lock")) return arm();
      shown = true; try { sessionStorage.setItem("lib:peeked", "1"); } catch (e) {}
      var onGame = !!$("[data-game]"), played = (function () { try { var v = JSON.parse(localStorage.getItem("lib:game:" + todayNo())); return v && (v.won || v.lost); } catch (e) { return false; } })();
      var msg = onGame ? (played ? ["Come back at midnight. A new book is waiting.", "See your stamps", "/library/shelf/"] : ["Stuck? Every wrong guess opens a new clue.", "", ""])
        : played ? (location.pathname.indexOf("/library/ideas/") === 0 ? ["Nice solve today. Your stamps are waiting on your shelf.", "Open my shelf", "/library/shelf/"] : ["Nice, you played today. Try 1 idea for 2 minutes?", "Open the 2 minute rule", "/library/ideas/the-2-minute-rule/"])
        : ["Psst. Today's Mystery Book is waiting.", "Play it", "/library/game/"];
      $("[data-peek-t]", peek).textContent = msg[0];
      var pa = $("[data-peek-a]", peek); pa.hidden = !msg[1]; pa.textContent = msg[1]; if (msg[2]) pa.href = msg[2];
      peek.hidden = false; void peek.offsetWidth; peek.classList.add("on"); window.LibSound.play("pop");
      setTimeout(hide, 9000);
    };
    ["scroll", "pointerdown", "keydown", "touchstart"].forEach(function (ev) { window.addEventListener(ev, arm, { passive: true }); });
    $("[data-peek-x]", peek).addEventListener("click", hide);
    $(".peek-dog", peek).addEventListener("click", hide);
    arm();
  }

  // ---------- Save my progress: email + 4-digit PIN, synced through the library-sync Worker ----------
  (function () {
    var URL_ = "https://library-sync.raja-822.workers.dev/";
    var SKIP = /^lib:(snooze:|asked$|req$|_|sync$|did:|theme$|sound$)/;
    var LISTS = { stamps: 1, seen: 1 };
    function raw(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
    function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
    function meta() { try { return JSON.parse(raw("lib:_mt") || "{}"); } catch (e) { return {}; } }
    function seenMap() { try { return JSON.parse(raw("lib:_seen") || "{}"); } catch (e) { return {}; } }
    var me = store.get("sync", null);
    // Note what changed on this device since the last look, with the time it changed
    function collect() {
      var mt = meta(), sn = seenMap(), d = {}, now = Date.now();
      try {
        for (var i = 0; i < localStorage.length; i++) {
          var k = localStorage.key(i);
          if (!k || k.indexOf("lib:") !== 0 || SKIP.test(k)) continue;
          var v = localStorage.getItem(k), s = k.slice(4);
          if (sn[s] !== v) { mt[s] = now; sn[s] = v; }
          d[s] = { v: v, t: mt[s] || 0 };
        }
      } catch (e) {}
      put("lib:_mt", JSON.stringify(mt)); put("lib:_seen", JSON.stringify(sn));
      return d;
    }
    // Take what is newer on the account; lists come back already joined
    function apply(d) {
      var mt = meta(), sn = seenMap(), changed = [];
      Object.keys(d || {}).forEach(function (s) {
        var r = d[s], cur = raw("lib:" + s);
        if (!r || typeof r.v !== "string" || r.v === cur) return;
        if (LISTS[s] || !(s in mt) || r.t > mt[s]) { put("lib:" + s, r.v); mt[s] = r.t; sn[s] = r.v; changed.push(s); }
      });
      put("lib:_mt", JSON.stringify(mt)); put("lib:_seen", JSON.stringify(sn));
      return changed;
    }
    function call(body, keep) {
      return fetch(URL_, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), keepalive: !!keep })
        .then(function (r) { return r.json(); });
    }
    var lastSent = "";
    function push(keep) {
      if (!me) return Promise.resolve(null);
      var d = collect(), sig = JSON.stringify(d);
      if (keep && sig === lastSent) return Promise.resolve(null);
      lastSent = sig;
      return call({ act: "push", token: me.tk, d: d }, keep).then(function (res) {
        if (res && res.code === "signed_out") { me = null; store.set("sync", null, true); paint(); return null; }
        if (!res || !res.ok) return null;
        var ch = apply(res.d); lastSent = JSON.stringify(collect());
        if (ch.length) try { document.dispatchEvent(new CustomEvent("lib:synced")); } catch (e) {}
        me.at = Date.now(); store.set("sync", me, true); paint();
        return ch;
      }).catch(function () { return null; });
    }
    var refreshPage = document.querySelector("[data-shelf-page],[data-game]");
    function maybeReload(ch) {
      if (!ch || !ch.length || !refreshPage) return;
      try { if (sessionStorage.getItem("lib:synced")) return; sessionStorage.setItem("lib:synced", "1"); } catch (e) {}
      location.reload();
    }
    // Sync on open, when leaving the page, and a little after any change
    if (me) push().then(maybeReload);
    document.addEventListener("visibilitychange", function () { if (document.visibilityState === "hidden") push(true); });
    var soon = null, baseSet = store.set;
    store.set = function (k, v, skip) { baseSet(k, v, skip); if (me && k !== "sync") { clearTimeout(soon); soon = setTimeout(push, 4000); } };

    // ----- UI -----
    var sheet = $("[data-sync-sheet]"), form = $("[data-sync-form]");
    function ago(t) { var m = Math.round((Date.now() - t) / 60000); return m < 1 ? "just now" : m < 60 ? m + " min ago" : m < 1440 ? Math.round(m / 60) + " h ago" : Math.round(m / 1440) + " days ago"; }
    function paint() {
      $$("[data-sync-open]").forEach(function (b) {
        b.classList.toggle("done", !!me);
        var l = $("[data-sync-label]", b), s = $("[data-sync-sub]", b);
        if (l) l.textContent = me ? "Progress saved" : "Save my progress";
        if (s) s.textContent = me ? me.e : "Keep your streak on every device";
      });
      var line = $("[data-sync-line]");
      if (line) line.textContent = me ? "Saved to " + me.e + ". Same shelf on every device." : "Saved on this device. Save it to your email to keep it everywhere.";
      if (!sheet) return;
      $("[data-sync-out]", sheet).hidden = !!me; $("[data-sync-in]", sheet).hidden = !me;
      if (me) { $("[data-sync-email]", sheet).textContent = me.e; $("[data-sync-when]", sheet).textContent = me.at ? ago(me.at) : "just now"; }
    }
    paint();
    function open() {
      if (!sheet) return;
      var menu = $("[data-sheet]"); if (menu) menu.hidden = true;
      sheet.hidden = false; document.body.classList.add("lock"); paint();
      var f = me ? $("[data-sync-signout]", sheet) : $("input", sheet); if (f) setTimeout(function () { f.focus(); }, 60);
      if (!me && form && typeof forms !== "undefined" && forms.indexOf(form) === -1) { forms.push(form); loadTS(); setTimeout(initTS, 50); }
    }
    function close() { if (!sheet) return; sheet.hidden = true; document.body.classList.remove("lock"); }
    $$("[data-sync-open]").forEach(function (b) { b.addEventListener("click", function (e) { e.preventDefault(); open(); }); });
    $$("[data-sync-close]").forEach(function (b) { b.addEventListener("click", close); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && sheet && !sheet.hidden) close(); });
    if (location.hash === "#save") setTimeout(open, 300);
    var del = sheet && $("[data-sync-delete]", sheet);
    if (del) del.addEventListener("click", function () {
      if (!me) return;
      if (del.getAttribute("data-armed") !== "1") { del.setAttribute("data-armed", "1"); del.textContent = "Tap again to delete it for good"; return; }
      call({ act: "delete", token: me.tk }).then(function (res) {
        me = null; store.set("sync", null, true); paint(); del.removeAttribute("data-armed"); del.textContent = "Delete my saved progress";
        $(".sync-msg", sheet).textContent = res && res.ok ? "Deleted from your account. Your progress stays on this device." : "Couldn't reach the Library. Try again in a minute.";
      }).catch(function () { $(".sync-msg", sheet).textContent = "Couldn't reach the Library. Try again in a minute."; });
    });
    var out = sheet && $("[data-sync-signout]", sheet);
    if (out) out.addEventListener("click", function () { me = null; store.set("sync", null, true); paint(); $(".sync-msg", sheet).textContent = "Signed out on this device. Your progress stays here and on your account."; });
    if (!form) return;
    var em = $("input[type=email]", form), pin = $("input[inputmode=numeric]", form), btn = $("button[type=submit]", form), msg = $(".sync-msg", sheet);
    pin.addEventListener("input", function () { pin.value = pin.value.replace(/\D/g, "").slice(0, 4); });
    function say(t) { msg.textContent = t; form.classList.remove("shake"); void form.offsetWidth; form.classList.add("shake"); }
    var ERR = { format: "That email looks off. Check it and try again.", pin: "Your PIN needs exactly 4 digits.", wait: "Too many tries. Wait 15 minutes, then try again." };
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (btn.disabled) return;
      var email = em.value.trim().toLowerCase(), p = pin.value;
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { say(ERR.format); em.focus(); return; }
      if (!/^\d{4}$/.test(p)) { say(ERR.pin); pin.focus(); return; }
      btn.disabled = true; btn.textContent = "Saving"; msg.textContent = "";
      call({ act: "login", email: email, pin: p, d: collect() }).then(function (res) {
        btn.disabled = false; btn.textContent = "Save my progress";
        if (!res || !res.ok) {
          if (res && res.code === "wrong") return say("That PIN doesn't match " + email + ". " + res.left + (res.left === 1 ? " try" : " tries") + " left.");
          return say(ERR[res && res.code] || "Something went wrong on our side. Try again in a minute.");
        }
        me = { e: email, tk: res.token, at: Date.now() }; store.set("sync", me, true);
        var ch = apply(res.d); lastSent = JSON.stringify(collect());
        if (ch.length) try { document.dispatchEvent(new CustomEvent("lib:synced")); } catch (e) {}
        pin.value = ""; paint();
        msg.innerHTML = '<span class="stamp-box stamp">SAVED</span> ' + (res.created ? "Your progress is saved. Use this email and PIN on any device." : "Welcome back. " + (ch.length ? "Your progress from your other device is here." : "Everything is in sync."));
        if (window.LibConfetti) window.LibConfetti($(".sheet-panel", sheet));
        if (res.created && !store.get("subscribed", false)) {
          token(form, 6000).then(function (tk) {
            return fetch(ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: email, token: tk, list: "life", utm_source: "theusefulmedia.com", utm_medium: "library", utm_campaign: "save-progress" }) }).then(function (r) { return r.json(); });
          }).then(function (r) { if (r && r.ok) store.set("subscribed", true); }).catch(function () {});
        }
        if (ch.length && refreshPage) setTimeout(function () { location.reload(); }, 1400);
      }).catch(function () { btn.disabled = false; btn.textContent = "Save my progress"; say("Couldn't reach the Library. Check your connection and try again."); });
    });
  })();
})();
// Reading Challenge 2027: site-wide strip and launch state. Waitlist until 1 Dec IST, open until 31 Dec, then the strip goes away.
(function () {
  var now = Date.now(), OPEN = Date.parse("2026-11-30T18:30:00Z"), END = Date.parse("2026-12-31T18:30:00Z");
  var open = now >= OPEN || /[?&]open=1/.test(location.search);
  document.querySelectorAll("[data-pre]").forEach(function (e) { e.hidden = open; });
  document.querySelectorAll("[data-open]").forEach(function (e) { e.hidden = !open; });
  var s = document.querySelector("[data-ch-strip]");
  if (s && now < END && !document.body.hasAttribute("data-challenge-sales") && !document.body.hasAttribute("data-challenge-tracker")) s.hidden = false;
})();
// 24 Nov 2026 (Raja, item 20 "A"): 1 Featured slot on every book and problem page, above Quick answers.
// House ad for the Reading Challenge for now. To sell it to a reading app later, set SLOT.sponsor to
// { name, line, url, img, cta } and it shows the same card labelled "Sponsored" (rel=sponsored), nothing else changes.
(function () {
  var p = location.pathname;
  if (!/^\/library\/(books|problems)\/[a-z0-9-]+\/?$/.test(p)) return;
  var SLOT = { sponsor: null };
  var faq = document.querySelector("#faq"); if (!faq || document.querySelector("[data-slot]")) return;
  var now = Date.now(), OPEN = Date.parse("2026-11-30T18:30:00Z"), END = Date.parse("2026-12-31T18:30:00Z"), open = now >= OPEN || /[?&]open=1/.test(location.search);
  var e = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var here = (p.match(/\/books\/([a-z0-9-]+)/) || [])[1] || "";
  var all = ["atomic-habits", "deep-work", "the-psychology-of-money", "tiny-habits", "four-thousand-weeks", "meditations", "the-power-of-habit", "indistractable"];
  var covers = all.filter(function (c) { return c !== here; }).slice(0, 3);
  var c, label;
  if (SLOT.sponsor) { c = SLOT.sponsor; label = "Sponsored"; }
  else {
    label = "From The Useful Library";
    c = { name: "The Useful Reading Challenge 2027", url: "/library/challenge/?utm_source=slot&utm_content=" + encodeURIComponent(p.split("/")[2]),
      line: open ? (now < END ? "12 books in 2027, 1 idea tested each month, with a tracker that keeps you going. $29 until 31 Dec, then $39." : "12 books in 2027, 1 idea tested each month, with a tracker that keeps you going.")
        : "12 books in 2027, 1 idea tested each month, with a tracker that keeps you going. Opens 1 Dec at the early-bird price.",
      cta: open ? (now < END ? "Join for $29" : "Join the challenge") : "Get on the early-bird list" };
  }
  var art = SLOT.sponsor ? '<img src="' + e(c.img) + '" alt="" width="96" height="96" style="width:96px;height:96px;border-radius:22px">'
    : '<span class="slot-st" aria-hidden="true">' + covers.map(function (k, i) { return '<img src="/library/img/covers/' + k + '.webp?v=2" alt="" width="70" height="106" loading="lazy" style="--i:' + i + '">'; }).join("") + "</span>";
  var box = document.createElement("section");
  box.className = "card slot"; box.setAttribute("data-slot", SLOT.sponsor ? "sponsor" : "house"); box.setAttribute("data-visual", "");
  box.innerHTML = art + '<div class="slot-t"><p class="mono slot-k">' + label + '</p><h2>' + e(c.name) + '</h2><p>' + e(c.line) + '</p><a class="btn btn-brass" href="' + e(c.url) + '"' + (SLOT.sponsor ? ' rel="sponsored noopener" target="_blank"' : "") + ' data-campaign="slot">' + e(c.cta) + "</a></div>";
  faq.parentNode.insertBefore(box, faq);
  if (!document.querySelector("style[data-slot-css]")) {
    var st = document.createElement("style"); st.setAttribute("data-slot-css", "");
    st.textContent = ".slot{display:grid;grid-template-columns:auto minmax(0,1fr);gap:28px;align-items:center;border-radius:28px;background:linear-gradient(135deg,color-mix(in srgb,var(--brass,#B8913A) 14%,var(--card)),var(--card) 60%)}"
      + ".slot h2{font-size:28px;margin:4px 0 8px}.slot p{margin:0 0 14px}.slot-k{color:var(--brass,#B8913A);font-size:13px;letter-spacing:.08em;text-transform:uppercase;margin:0}"
      + ".slot-st{position:relative;display:block;width:150px;height:120px}.slot-st img{position:absolute;top:0;left:calc(var(--i)*38px);width:70px;height:106px;border-radius:6px;object-fit:cover;box-shadow:0 10px 22px rgba(0,0,0,.28);transform:rotate(calc((var(--i) - 1)*7deg))}"
      + "@media (max-width:620px){.slot{grid-template-columns:1fr;gap:16px;padding:22px}.slot h2{font-size:24px}}";
    document.head.appendChild(st);
  }
})();
// Applied card (10 Dec 2026, Raja "A"): 1-tap reactions on every book page, a day-30 "Still using it?" email,
// and the Applied score once a book has 10 day-30 answers. API: /library/api/applied/* (kept Worker).
(function () {
  var m = location.pathname.match(/^\/library\/books\/([a-z0-9-]+)\/?$/);
  var hero = document.querySelector(".book-hero");
  if (!m || !hero) return;
  var book = m[1], h1 = hero.querySelector("h1"), title = h1 ? h1.textContent.trim() : "this book";
  var API = "/library/api/applied/";
  var LIFE_EP = "https://useful-signup.raja-822.workers.dev/", SITEKEY = "0x4AAAAAAFPMggcqkSSP8L92";
  function ls(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  var dev = ls("lib:dev");
  if (!dev || !/^[a-f0-9]{32}$/.test(dev)) { var a = new Uint8Array(16); (window.crypto || {}).getRandomValues ? crypto.getRandomValues(a) : a.forEach(function (_, i) { a[i] = Math.random() * 256; }); dev = Array.prototype.map.call(a, function (x) { return ("0" + x.toString(16)).slice(-2); }).join(""); ls("lib:dev", dev); }
  var mine = {}; try { mine = JSON.parse(ls("lib:applied:" + book) || "{}") || {}; } catch (e) {}
  var KINDS = [
    ["applying", "✓", "Still applying it", "1 email on day 30"],
    ["changed", "↺", "Changed a habit", "It stuck for me"],
    ["summary", "½", "Summary was enough", "Skip the full read"],
    ["reread", "★", "Re-read worthy", "Keep it on the shelf"]
  ];
  var names = null; try { names = new Intl.DisplayNames(["en"], { type: "region" }); } catch (e) {}
  function where(c) { if (!c) return "a reader"; var S = { US: "the US", GB: "the UK", AE: "the UAE", NL: "the Netherlands", PH: "the Philippines" }; if (S[c]) return "in " + S[c]; try { return "in " + (names ? names.of(c) : c); } catch (e) { return "a reader"; } }
  function post(path, body) { return fetch(API + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).then(function (r) { return r.json(); }); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  var sec = document.createElement("section");
  sec.className = "applied reveal in"; sec.id = "applied"; sec.setAttribute("data-visual", "");
  sec.innerHTML = '<h2 class="ap-h">Is ' + esc(title) + ' still working 30 days later?</h2>' +
    '<p class="ap-sub">Readers stamp this card on day 30. No stars, no opinions. Just whether it stuck.</p>' +
    '<div class="ap-ask" hidden></div>' +
    '<div class="ap-card" aria-live="polite"><div class="ap-top"><b>' + esc(title) + '</b><span>Applied card</span></div><div class="ap-body"><div class="ap-pending">Loading the card</div></div></div>' +
    '<div class="ap-react" role="group" aria-label="Your reaction"></div>' +
    '<form class="ap-form" hidden novalidate><label for="ap-email">Get 1 email on day 30 asking if it stuck. Your answer adds a stamp.</label>' +
    '<div class="ap-row"><input id="ap-email" type="email" autocomplete="email" placeholder="you@example.com" required><button type="submit" class="btn btn-ink">Remind me on day 30</button></div>' +
    '<label class="ap-news"><input type="checkbox" checked> Also send me The Useful Life lessons, 3 a week</label><p class="ap-msg" role="status"></p><div class="ap-ts"></div></form>';
  hero.parentNode.insertBefore(sec, hero.nextSibling);
  var body = sec.querySelector(".ap-body"), react = sec.querySelector(".ap-react"), form = sec.querySelector(".ap-form"), ask = sec.querySelector(".ap-ask");

  function paint(s) {
    if (!s || !s.ok) { body.innerHTML = '<div class="ap-pending">The card is resting. Reactions still count.</div>'; return; }
    if (s.pct != null) {
      var rows = (s.recent || []).map(function (r) { return '<div class="ap-line"><span>Day 30 · ' + esc(where(r.where)) + '</span><span class="ap-stamp ' + (r.yes ? "keep" : "drop") + '">' + (r.yes ? "STILL APPLYING" : "DROPPED IT") + "</span></div>"; }).join("");
      body.innerHTML = '<div class="ap-lines">' + rows + '</div><div class="ap-score"><span class="ap-big">' + s.pct + '%</span><p><b>still applying at day 30</b><br>' + s.answers + " readers · " + s.yes + " still applying, " + s.no + " dropped</p></div>";
    } else {
      var n = s.answers || 0, dots = "";
      for (var i = 0; i < s.min; i++) dots += '<u class="' + (i < n ? "f" : "") + '"></u>';
      body.innerHTML = '<div class="ap-pending"><b>' + n + " of " + s.min + " day-30 stamps in.</b> The score opens at " + s.min + '.<div class="ap-dots" aria-hidden="true">' + dots + "</div></div>";
    }
    react.querySelectorAll("button").forEach(function (b) { var c = s.counts && s.counts[b.dataset.k]; var n = b.querySelector(".ap-n"); n.textContent = c >= 10 ? c + " readers" : ""; });
  }
  KINDS.forEach(function (k) {
    var b = document.createElement("button"); b.type = "button"; b.className = "ap-r" + (mine[k[0]] ? " on" : ""); b.dataset.k = k[0];
    b.setAttribute("aria-pressed", mine[k[0]] ? "true" : "false");
    b.innerHTML = '<i aria-hidden="true">' + k[1] + "</i><span>" + k[2] + "</span><small>" + k[3] + '</small><em class="ap-n"></em>';
    b.addEventListener("click", function () {
      if (k[0] === "applying") { form.hidden = false; form.querySelector("input[type=email]").focus(); loadTS(); }
      if (mine[k[0]]) return;
      mine[k[0]] = 1; ls("lib:applied:" + book, JSON.stringify(mine));
      b.classList.add("on", "press"); b.setAttribute("aria-pressed", "true");
      setTimeout(function () { b.classList.remove("press"); }, 450);
      post("react", { book: book, kind: k[0], dev: dev }).then(paint).catch(function () {});
    });
    react.appendChild(b);
  });

  var ts = { id: null, token: "" };
  function loadTS() {
    if (window.turnstile) return renderTS();
    if (document.querySelector('script[src*="turnstile/v0/api.js"]')) { var t = setInterval(function () { if (window.turnstile) { clearInterval(t); renderTS(); } }, 200); return; }
    var sc = document.createElement("script"); sc.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit"; sc.async = true;
    sc.onload = function () { var t = setInterval(function () { if (window.turnstile) { clearInterval(t); renderTS(); } }, 100); };
    document.head.appendChild(sc);
  }
  function renderTS() { if (ts.id !== null || !window.turnstile) return; try { ts.id = window.turnstile.render(sec.querySelector(".ap-ts"), { sitekey: SITEKEY, appearance: "interaction-only", callback: function (t) { ts.token = t; } }); } catch (e) {} }
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var email = form.querySelector("input[type=email]").value.trim().toLowerCase(), msg = form.querySelector(".ap-msg"), btn = form.querySelector("button");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { msg.textContent = "That email looks off. Check it and try again."; return; }
    btn.disabled = true; msg.textContent = "";
    post("react", { book: book, kind: "applying", dev: dev, email: email, title: title }).then(function (s) {
      btn.disabled = false;
      if (!s || !s.ok) { msg.textContent = (s && s.error) || "Something went wrong. Try again in a minute."; return; }
      paint(s);
      msg.innerHTML = '<span class="ap-stamp keep">BOOKED</span> Day-30 check-in set. Look out for an email from Raja.';
      form.querySelector(".ap-row").hidden = true; form.querySelector(".ap-news").hidden = true;
      if (form.querySelector(".ap-news input").checked) {
        var t0 = Date.now();
        (function wait() {
          if (!ts.token && Date.now() - t0 < 6000) return setTimeout(wait, 200);
          fetch(LIFE_EP, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: email, token: ts.token, list: "life", utm_source: "theusefulmedia.com", utm_medium: "library", utm_campaign: "applied-" + book }) }).catch(function () {});
        })();
      }
    }).catch(function () { btn.disabled = false; msg.textContent = "Couldn't reach the Library. Check your connection."; });
  });

  var q = new URLSearchParams(location.search), tok = q.get("applied");
  if (tok && /^[a-f0-9]{32}$/.test(tok)) {
    ask.hidden = false;
    ask.innerHTML = "<p><b>Day 30.</b> Are you still applying " + esc(title) + "?</p><div class=\"ap-row\"><button type=\"button\" class=\"btn btn-ink\" data-y=\"1\">Still applying it</button><button type=\"button\" class=\"btn btn-line\" data-y=\"0\">Dropped it</button></div>";
    ask.querySelectorAll("button").forEach(function (b) {
      if (q.get("a") === b.dataset.y) b.classList.add("hint");
      b.addEventListener("click", function () {
        ask.querySelectorAll("button").forEach(function (x) { x.disabled = true; });
        post("answer", { t: tok, yes: b.dataset.y === "1" }).then(function (s) {
          if (!s || !s.ok) { ask.innerHTML = "<p>" + esc((s && s.error) || "This link has expired.") + "</p>"; return; }
          ask.innerHTML = '<p><span class="ap-stamp ' + (b.dataset.y === "1" ? "keep" : "drop") + ' drop-in">' + (b.dataset.y === "1" ? "STILL APPLYING" : "DROPPED IT") + "</span> " + (s.already ? "Your stamp was already on the card." : "Stamped. Thanks for telling the next reader.") + "</p>";
          paint(s);
        }).catch(function () { ask.querySelectorAll("button").forEach(function (x) { x.disabled = false; }); });
      });
    });
    setTimeout(function () { sec.scrollIntoView({ behavior: "smooth", block: "start" }); }, 300);
  }
  post("stats", { book: book }).then(paint).catch(function () { paint(null); });
})();
// Reading Challenge 2027 dated banners (L-132, 11 Dec 2026): copy and dates live in /library/data/challenge_banner.json
// (from useful-brain notes/reading-challenge-banners.md). A matching phase replaces the strip text and link on every
// Library page, and adds the gift card on /library/gift/. No phase: the strip above keeps its built-in text.
(function () {
  var s = document.querySelector("[data-ch-strip]"), b = document.body;
  if (!s || b.hasAttribute("data-challenge-sales") || b.hasAttribute("data-challenge-tracker")) return;
  var ist = new Date(Date.now() + 5.5 * 36e5).toISOString().slice(0, 10);
  if (/[?&]chday=\d{4}-\d{2}-\d{2}/.test(location.search)) ist = location.search.match(/chday=(\d{4}-\d{2}-\d{2})/)[1];
  var ok = function (u) { return /^\/library\/challenge\//.test(u || ""); };
  fetch("/library/data/challenge_banner.json", { cache: "no-cache" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
    var p = d && (d.phases || []).filter(function (x) { return ist >= x.from && ist <= x.until; })[0];
    if (!p || !ok(p.url)) return;
    var href = p.url + (p.url.indexOf("?") < 0 ? "?" : "&") + "ref=" + encodeURIComponent(p.ref || "lib");
    s.innerHTML = "";
    var l = document.createElement("b"); l.className = "chs-long"; l.textContent = p.strip; s.appendChild(l);
    var sh = document.createElement("b"); sh.className = "chs-short"; sh.textContent = p.strip_short || p.strip; s.appendChild(sh);
    if (p.cta) { var c = document.createElement("span"); c.textContent = p.cta; s.appendChild(c); }
    s.href = href; s.hidden = false; s.setAttribute("data-ch-phase", p.ref || "");
    var g = p.gift_card, pick = document.querySelector("#gb-pick");
    if (g && ok(g.url) && pick && !document.querySelector("[data-gift-ch]")) {
      var sec = pick.closest("section"), card = document.createElement("section");
      card.className = "card dark gift-ch"; card.setAttribute("data-gift-ch", ""); card.style.marginTop = "22px";
      var h = document.createElement("h2"); h.textContent = g.title; h.style.cssText = "font-size:26px;color:var(--bg)";
      var t = document.createElement("p"); t.textContent = g.text; t.style.cssText = "color:#CFD8D2;font-size:16px;margin-top:6px";
      var a = document.createElement("a"); a.className = "btn btn-green"; a.textContent = g.cta; a.style.marginTop = "12px";
      a.href = g.url + (g.url.indexOf("?") < 0 ? "?" : "&") + "ref=" + encodeURIComponent(g.ref || "lib-gift-page");
      card.appendChild(h); card.appendChild(t); card.appendChild(a);
      if (sec && sec.parentNode) sec.parentNode.insertBefore(card, sec.nextSibling);
    }
  }).catch(function () {});
})();

// ----- Reading lists (L-218, 16 Dec 2026): play the creator's moment in place, sideways rows by mouse drag and arrow keys -----
(function () {
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest && ev.target.closest("[data-yt]");
    if (!b) return;
    var box = b.parentNode.querySelector(".ls-player");
    if (!box) return;
    if (!box.hidden) { box.hidden = true; box.innerHTML = ""; b.setAttribute("aria-expanded", "false"); return; }
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(b.getAttribute("data-yt")) + "?start=" + (parseInt(b.getAttribute("data-t"), 10) || 0) + "&autoplay=1&rel=0&playsinline=1";
    f.title = b.getAttribute("aria-label") || "Video";
    f.allow = "autoplay; encrypted-media; picture-in-picture";
    f.setAttribute("allowfullscreen", "");
    box.appendChild(f); box.hidden = false; b.setAttribute("aria-expanded", "true");
  });
  Array.prototype.forEach.call(document.querySelectorAll(".ls-row"), function (row) {
    var down = false, x0 = 0, s0 = 0, moved = false;
    row.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowRight" || ev.key === "ArrowLeft") { ev.preventDefault(); row.scrollBy({ left: (ev.key === "ArrowRight" ? 1 : -1) * 246, behavior: "smooth" }); }
    });
    row.addEventListener("pointerdown", function (ev) { if (ev.pointerType !== "mouse") return; down = true; moved = false; x0 = ev.clientX; s0 = row.scrollLeft; });
    window.addEventListener("pointermove", function (ev) { if (!down) return; var dx = ev.clientX - x0; if (Math.abs(dx) > 4) { moved = true; row.classList.add("drag"); } row.scrollLeft = s0 - dx; });
    window.addEventListener("pointerup", function () { if (!down) return; down = false; setTimeout(function () { row.classList.remove("drag"); }, 0); });
    row.addEventListener("click", function (ev) { if (moved) { ev.preventDefault(); ev.stopPropagation(); moved = false; } }, true);
  });
})();
