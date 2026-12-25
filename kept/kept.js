/* Kept pages: start, sign-in, today, settings and device guides. 9 Dec 2026 (Raja, build plan "A").
   Talks to /kept/api/* (workers/kept). Signed in with an HttpOnly cookie set by the API; nothing personal in localStorage. */
(function () {
  "use strict";
  var page = (document.querySelector("[data-page]") || {}).getAttribute ? document.querySelector("[data-page]").getAttribute("data-page") : "";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var tz = (function () { try { return Intl.DateTimeFormat().resolvedOptions().timeZone || "Asia/Kolkata"; } catch (e) { return "Asia/Kolkata"; } })();
  function api(path, body) {
    return fetch("/kept/api/" + path, { method: "POST", credentials: "same-origin", headers: { "content-type": "application/json" }, body: JSON.stringify(body || {}) })
      .then(function (r) { return r.json().catch(function () { return { ok: false, error: "Something broke on our side. Try again in a minute." }; }).then(function (j) { j._status = r.status; return j; }); })
      .catch(function () { return { ok: false, error: "No connection. Check your internet and try again.", _status: 0 }; });
  }
  function hm(n) { return n == null ? "" : Math.floor(n / 60) + "h " + String(n % 60).padStart(2, "0") + "m"; }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  var CHECK = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3.2 3L13 4.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';

  // ---------- start page ----------
  if (page === "start" && $("#joinForm")) {
    var ICON = { cal: "#cal", mail: "#mail", gear: "#gear", print: "#print" };
    var L = {
      android: [["cal", "30 days in Google Calendar", "Today's action at your time, plus the short blocks each week asks for"], ["mail", "1 email a day at 8 AM, or the time you pick", "Today's action and a link to check in"], ["gear", "Digital Wellbeing in weeks 3 and 4", "Focus mode and 1 app timer, step by step with screenshots"]],
      iphone: [["cal", "30 days in Apple Calendar", "Or Google Calendar or Outlook, whichever you use"], ["mail", "1 email a day at 8 AM, or the time you pick", "Today's action and a link to check in"], ["gear", "Screen Time and Focus in weeks 3 and 4", "1 Focus mode and 1 app limit, step by step with screenshots"]],
      windows: [["cal", "30 days in Outlook", "Or Google Calendar"], ["mail", "1 email a day, or a browser notification", "Today's action and a link to check in"], ["gear", "Focus sessions in week 3", "Built into the Windows 11 Clock app"]],
      mac: [["cal", "30 days in Apple Calendar", "Or Google Calendar or Outlook"], ["mail", "1 email a day, or a browser notification", "Today's action and a link to check in"], ["gear", "Focus and Screen Time on Mac", "Same steps as iPhone, on your Mac"]],
      none: [["print", "A 1-page tracker to print", "30 squares, 4 weekly actions, your 2 numbers"], ["mail", "1 email a day at 8 AM", "Today's action and a link to check in"], ["cal", "A calendar file if you want it", "Works with any calendar app"]]
    };
    var guess = /Android/i.test(navigator.userAgent) ? "android" : /iPhone|iPad/i.test(navigator.userAgent) ? "iphone" : /Windows/i.test(navigator.userAgent) ? "windows" : /Mac/i.test(navigator.userAgent) ? "mac" : "iphone";
    var device = guess, lands = $("#lands");
    var show = function (d) {
      device = d;
      $$(".devs button").forEach(function (x) { x.setAttribute("aria-pressed", String(x.dataset.d === d)); });
      lands.innerHTML = L[d].map(function (r) { return '<div class="row"><span class="ic"><svg aria-hidden="true"><use href="' + ICON[r[0]] + '"/></svg></span><p><b>' + r[1] + "</b>" + r[2] + "</p></div>"; }).join("");
    };
    $$(".devs button").forEach(function (b) { b.addEventListener("click", function () { show(b.dataset.d); }); });
    show(guess);
    var sp = $("#startPage");
    if (sp && !matchMedia("(prefers-reduced-motion: reduce)").matches) { sp.style.setProperty("--h", "6%"); setTimeout(function () { sp.style.setProperty("--h", "24%"); }, 400); }
    var src = (new URLSearchParams(location.search).get("s") || document.referrer.replace(/^https?:\/\/(www\.)?/, "").split("/")[0] || "").slice(0, 60);
    $("#joinForm").addEventListener("submit", function (e) {
      e.preventDefault();
      var f = e.target, btn = $("button[type=submit]", f), err = $("#joinErr");
      var email = f.email.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { err.textContent = "That email doesn't look right. Check it and try again."; f.email.focus(); return; }
      err.textContent = ""; btn.disabled = true; btn.textContent = "Saving your spot";
      api("join", { email: email, name: f.name.value.trim(), device: device, tz: tz, src: src, website: f.website.value }).then(function (j) {
        btn.disabled = false; btn.textContent = "Save my spot";
        if (!j.ok) { err.textContent = j.error || "That didn't work. Try again."; return; }
        f.hidden = true; $("#joinDone").hidden = false; $("#joinDone").scrollIntoView({ block: "center", behavior: "smooth" });
      });
    });
  }

  // ---------- sign-in link (/kept/in/#c=...) ----------
  if (page === "in") {
    var c = (location.hash.match(/c=([a-f0-9]{36})/) || [])[1];
    history.replaceState(null, "", location.pathname);
    var msg = $("#inMsg");
    if (!c) { msg.textContent = "That link is missing a piece. Ask for a new one below."; $("#again").hidden = false; }
    else api("in", { c: c }).then(function (j) {
      if (j.ok) { location.replace("/kept/today/"); return; }
      msg.textContent = j.error || "That link didn't work."; $("#again").hidden = false;
    });
  }

  // shared: ask for a sign-in link
  $$("form.signin").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var btn = $("button", f), out = $(".err", f);
      var email = f.email.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { out.textContent = "That email doesn't look right."; return; }
      btn.disabled = true;
      api("signin", { email: email }).then(function (j) {
        btn.disabled = false;
        out.textContent = j.ok ? "If that email has a Kept spot, the link is on its way. Check Promotions or Spam too." : (j.error || "That didn't work.");
      });
    });
  });

  // ---------- today ----------
  if (page === "today") {
    var S = null, root = $("#today"), out = $("#signedOut");
    var k = new URLSearchParams(location.search).get("k");
    var first = k && /^[a-f0-9]{36}$/.test(k) ? api("in", { c: k }) : api("me");
    if (k) history.replaceState(null, "", location.pathname);
    first.then(function (j) {
      if (!j.ok && k) return api("me"); // expired email link: fall back to an existing session
      return j;
    }).then(function (j) {
      if (!j.ok) { out.hidden = false; return; }
      render(j);
    });

    function render(j) {
      S = j; root.hidden = false;
      $("#bookName").textContent = j.test.book;
      var d = j.day;
      if (!j.inTest && !j.ended) return before(j);
      if (j.ended) { $("#dayBox").hidden = true; $("#actBox").hidden = true; $("#btns").hidden = true; }
      else {
        $("#dayNum").textContent = "Day " + d;
        $("#actA").textContent = j.action.a;
        $("#actW").textContent = j.action.w + (j.week ? " " + j.week.part + "." : "");
        var g = $("#actG");
        if (j.action.guide) { g.hidden = false; g.href = guideUrl(j.me.device, j.action.guide); g.textContent = "Open the " + devName(j.me.device) + " guide"; } else g.hidden = true;
        var todayRow = j.checkins.filter(function (r) { return r.day === d; })[0];
        $("#toast").textContent = todayRow ? (todayRow.status === "kept" ? "Kept. See you tomorrow." : "Logged. Tomorrow is a new square.") : "Log it any time before midnight your time.";
        var yRow = j.checkins.filter(function (r) { return r.day === d - 1; })[0];
        $("#yday").hidden = !(d > 1 && !yRow);
      }
      grid(j);
      numbers(j);
      $("#calLink").href = j.cal.replace(/^https:/, "webcal:");
      $("#calGoogle").href = "https://calendar.google.com/calendar/r?cid=" + encodeURIComponent(j.cal.replace(/^https:/, "webcal:"));
      $("#calFile").href = j.cal + "?download";
      $("#crewDate").textContent = j.start >= j.crewFrom ? "Your crew appears here on day 1." : "Crews start with the public test on Mon 4 Jan. You're member number 1, so it's just you until then.";
    }
    function before(j) {
      $("#dayBox").hidden = true; $("#actBox").hidden = true; $("#btns").hidden = true; $("#gridBox").hidden = true;
      var p = $("#preStart"); p.hidden = false;
      var days = Math.round((Date.parse(j.start) - Date.parse(j.today)) / 864e5);
      $("#preDays").textContent = days === 1 ? "Kept starts tomorrow." : "Kept starts in " + days + " days.";
      $("#preDate").textContent = new Date(j.start + "T12:00:00Z").toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long", timeZone: "UTC" });
      $("#preGuide").href = guideUrl(j.me.device, "average");
      numbers(j);
      $("#calLink").href = j.cal.replace(/^https:/, "webcal:");
      $("#calGoogle").href = "https://calendar.google.com/calendar/r?cid=" + encodeURIComponent(j.cal.replace(/^https:/, "webcal:"));
      $("#calFile").href = j.cal + "?download";
      $("#crewDate").textContent = "Crews of 8 to 12 start on Mon 4 Jan.";
    }
    function grid(j) {
      var g = $("#grid30"); g.innerHTML = "";
      var by = {}; j.checkins.forEach(function (r) { by[r.day] = r.status; });
      var kept = 0;
      for (var i = 1; i <= 30; i++) {
        var s = document.createElement("div"), st = by[i];
        s.className = "sq" + (st === "kept" ? " kept" : st === "miss" ? " miss" : i === j.day ? " today" : "");
        if (st === "kept") { kept++; s.innerHTML = '<span class="ink">' + CHECK + "</span>"; s.setAttribute("aria-label", "Day " + i + ", kept"); }
        else { s.textContent = i; s.setAttribute("aria-label", "Day " + i + (st === "miss" ? ", missed" : "")); }
        g.appendChild(s);
      }
      var upto = Math.min(30, Math.max(1, j.day));
      $("#keptCount").textContent = kept + " of " + upto + " kept";
    }
    function numbers(j) {
      var box = $("#numBox"), d = j.day;
      var needBefore = j.before == null, needAfter = j.after == null && d >= 30;
      if (j.ended || d >= 30) { $("#numQ").textContent = j.after == null ? "Your day 30 number: last week's daily phone time" : "Your numbers"; }
      else $("#numQ").textContent = "Your day 1 number: last week's daily phone time";
      $("#numHow").href = guideUrl(j.me.device, "average");
      var show = needBefore || needAfter;
      $("#numForm").hidden = !show;
      $("#numDone").hidden = show;
      $("#numDone").textContent = j.after != null ? "Before " + hm(j.before) + ", after " + hm(j.after) + "." : j.before != null ? "Saved: " + hm(j.before) + " a day. You'll check again on day 30." : "";
      box.dataset.which = needBefore ? "before" : "after";
      if (j.before != null && j.after != null) ink(j);
    }
    function ink(j) {
      var b = $("#baBox"); b.hidden = false;
      $("#n1 text").textContent = hm(j.before); $("#n2 text").textContent = hm(j.after);
      var diff = j.before - j.after;
      $("#baLine").textContent = diff > 0 ? diff + " minutes a day back." : diff === 0 ? "No change yet. The habits from weeks 3 and 4 take longer to show." : "Up " + (-diff) + " minutes a day. Weeks with travel or illness do this.";
      requestAnimationFrame(function () { b.classList.add("drawn"); });
    }
    function check(status) {
      var d = S.day, btn = status === "kept" ? $("#didIt") : $("#notToday");
      btn.disabled = true;
      api("checkin", { day: d, status: status, note: $("#note").value.trim() }).then(function (j) {
        btn.disabled = false;
        if (!j.ok) { $("#toast").textContent = j.error === "signin" ? "You've been signed out. Use the form below." : j.error; return; }
        render(j);
        if (status === "kept") {
          var sq = $("#grid30").children[d - 1];
          sq.className = "sq kept"; sq.innerHTML = '<span class="stampmark go"><span>KEPT</span></span>';
          $("#toast").textContent = "Stamped. See you tomorrow.";
          if (navigator.vibrate) try { navigator.vibrate(12); } catch (e) {}
        }
      });
    }
    $("#didIt").addEventListener("click", function () { check("kept"); });
    $("#notToday").addEventListener("click", function () { check("miss"); });
    $("#ydayKept").addEventListener("click", function () {
      api("checkin", { day: S.day - 1, status: "kept" }).then(function (j) { if (j.ok) { render(j); $("#toast").textContent = "Yesterday logged as kept."; } });
    });
    $("#numForm").addEventListener("submit", function (e) {
      e.preventDefault();
      var f = e.target, h = parseInt(f.h.value || "0", 10), m = parseInt(f.m.value || "0", 10);
      if (!(h >= 0 && h <= 20 && m >= 0 && m < 60) || h * 60 + m < 1) { $("#numErr").textContent = "Enter hours (0 to 20) and minutes (0 to 59)."; return; }
      $("#numErr").textContent = "";
      api("number", { which: $("#numBox").dataset.which, min: h * 60 + m }).then(function (j) { if (j.ok) render(j); else $("#numErr").textContent = j.error; });
    });
  }

  // ---------- settings ----------
  if (page === "settings") {
    var u = new URLSearchParams(location.search).get("u");
    if (u && /^[a-f0-9]{32}$/.test(u)) {
      $("#unsubBox").hidden = false;
      $("#unsubBtn").addEventListener("click", function () {
        fetch("/kept/api/unsub?k=" + u, { method: "POST" }).then(function () { $("#unsubBox").innerHTML = "<p><b>Done.</b> No more Kept emails. Your check-ins and calendar stay as they are.</p>"; });
      });
    }
    api("me").then(function (j) {
      if (!j.ok) { $("#signedOut").hidden = false; return; }
      $("#set").hidden = false;
      var f = $("#setForm");
      f.name.value = j.me.name; f.device.value = j.me.device;
      f.time.value = String(Math.floor(j.me.nudge / 60)).padStart(2, "0") + ":" + String(j.me.nudge % 60).padStart(2, "0");
      $("#setTz").textContent = j.me.tz + (j.me.tz !== tz ? " (this device says " + tz + ")" : "");
      $("#useTz").hidden = j.me.tz === tz;
      $("#setEmail").textContent = j.me.email;
      f.addEventListener("submit", function (e) {
        e.preventDefault();
        var t = f.time.value.split(":"), mins = +t[0] * 60 + +t[1];
        api("settings", { name: f.name.value, device: f.device.value, nudge: mins }).then(function (r) { $("#setMsg").textContent = r.ok ? "Saved. Your calendar updates within a few hours." : r.error; });
      });
      $("#useTz").addEventListener("click", function () { api("settings", { tz: tz }).then(function (r) { if (r.ok) { $("#setTz").textContent = tz; $("#useTz").hidden = true; } }); });
      $("#out").addEventListener("click", function () { api("signout").then(function () { location.href = "/kept/"; }); });
      $("#delForm").addEventListener("submit", function (e) {
        e.preventDefault();
        if ($("#delForm").confirm.value.trim().toLowerCase() !== "delete") { $("#delMsg").textContent = "Type delete to confirm."; return; }
        api("delete", { confirm: "delete" }).then(function (r) { if (r.ok) { $("#set").innerHTML = "<h2>Everything is deleted.</h2><p class='muted' style='margin-top:8px'>Your email, check-ins and numbers are gone. Remove the Kept calendar from your calendar app to clear the events.</p>"; } else $("#delMsg").textContent = r.error; });
      });
    });
  }

  // ---------- guides ----------
  if (page === "guide") {
    var steps = $$(".step"), bars = $$("#prog i"), key = "kept-guide-" + location.pathname;
    var saved = (store(key) || "").split(",");
    var sync = function () { bars.forEach(function (b, i) { b.classList.toggle("on", !!steps[i] && steps[i].classList.contains("done")); }); store(key, steps.map(function (s, i) { return s.classList.contains("done") ? i : ""; }).join(",")); };
    steps.forEach(function (st, i) {
      if (saved.indexOf(String(i)) > -1) { st.classList.add("done"); $(".done-btn", st).textContent = "Done. Undo"; }
      $(".done-btn", st).addEventListener("click", function () {
        st.classList.toggle("done");
        this.textContent = st.classList.contains("done") ? "Done. Undo" : "Done";
        sync();
        var next = steps[i + 1]; if (st.classList.contains("done") && next) next.scrollIntoView({ block: "center", behavior: "smooth" });
      });
    });
    sync();
    // 7-day average helper (Android shows days, not always an average)
    var avg = $("#avgForm");
    if (avg) {
      var parse = function (v) { v = String(v).trim().toLowerCase(); if (!v) return null; var m = v.match(/^(\d{1,2})\s*[h:.]\s*(\d{1,2})?\s*m?$/); if (m) return +m[1] * 60 + (+m[2] || 0); m = v.match(/^(\d{1,4})\s*m?$/); return m ? +m[1] : NaN; };
      var calc = function () {
        var vals = $$("input", avg).map(function (i) { return parse(i.value); }).filter(function (x) { return x !== null; });
        var badv = vals.some(function (x) { return isNaN(x); });
        $("#avgOut").textContent = badv ? "Type each day like 3h 20m, 3:20 or 200." : vals.length ? "Daily average: " + hm(Math.round(vals.reduce(function (a, b) { return a + b; }, 0) / vals.length)) + " over " + vals.length + (vals.length === 1 ? " day" : " days") : "";
      };
      $$("input", avg).forEach(function (i) { i.addEventListener("input", calc); });
    }
  }

  function guideUrl(device, g) { var d = device === "none" ? "paper" : device; return "/kept/guide/" + d + "/" + (g && g !== "average" ? g + "/" : ""); }
  function devName(d) { return { android: "Android", iphone: "iPhone", windows: "Windows", mac: "Mac", none: "paper" }[d] || "device"; }
})();
