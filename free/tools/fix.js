/* 2 Dec 2026 (Raja, "do everything", idea C): the iOS 27 checklist as a 2-tap tool.
   Pick your iPhone and AirPods, pick what bugs you, get only the settings that fix it,
   each with the exact path, the default and our verdict. Ticks are saved on this device.
   Data: /free/tools/ios27-settings.json. No Claude usage per reader, no network after load. */
(function () {
  var root = document.querySelector("[data-fx]");
  if (!root) return;
  var KEY = "tum-fx-ios27";
  var st = { phone: "new", pods: "none", bugs: [], done: {} };
  try { var s0 = JSON.parse(localStorage.getItem(KEY) || "null"); if (s0) st = Object.assign(st, s0); } catch (e) {}
  function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function fmt(d) { return new Date(d + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }); }
  var D = null;
  var out = root.querySelector("[data-fx-out]"), bugsEl = root.querySelector("[data-fx-bugs]");

  function chips(el, name, multi) {
    el.querySelectorAll("button[data-v]").forEach(function (b) {
      var v = b.getAttribute("data-v");
      b.setAttribute("aria-pressed", multi ? String(st[name].indexOf(v) > -1) : String(st[name] === v));
      b.addEventListener("click", function () {
        if (multi) {
          var i = st[name].indexOf(v);
          if (i > -1) st[name].splice(i, 1); else { st[name].push(v); if (st[name].length > 3) st[name].shift(); }
        } else st[name] = v;
        save(); sync(); render();
      });
    });
  }
  function sync() {
    root.querySelectorAll("[data-fx-group]").forEach(function (g) {
      var name = g.getAttribute("data-fx-group"), multi = name === "bugs";
      g.querySelectorAll("button[data-v]").forEach(function (b) {
        var v = b.getAttribute("data-v");
        b.setAttribute("aria-pressed", multi ? String(st.bugs.indexOf(v) > -1) : String(st[name] === v));
      });
    });
  }
  function fits(s) {
    // 3 Dec 2026: a setting our iOS 27.2 check could not find (ok false, no screenshot) is never recommended until a real iPhone confirms it
    if (s.ok === false && !s.img) return false;
    if (s.need === "ai" && st.phone === "old") return false;
    if (s.need === "h2" && st.pods !== "h2") return false;
    return true;
  }
  // Round robin across the picked problems so each one gets its best fixes, starred settings first within each.
  function pick() {
    var seen = {}, lists = st.bugs.map(function (id) {
      var b = D.bugs.filter(function (x) { return x.id === id; })[0]; if (!b) return [];
      return b.s.map(function (n) { return D.settings[n - 1]; }).filter(function (s) { return s && fits(s); })
        .sort(function (a, c) { return (c.star || 0) - (a.star || 0); });
    }), list = [];
    for (var round = 0; list.length < 6 && round < 6; round++)
      lists.forEach(function (l) { var s = l[round]; if (s && !seen[s.n] && list.length < 6) { seen[s.n] = 1; list.push(s); } });
    if (list.length < 6 && !seen[39]) list.push(D.settings[38]);
    return list;
  }
  function render() {
    if (!D) return;
    if (!st.bugs.length) { out.innerHTML = '<p class="fx-wait">Pick 1 to 3 above and your list appears here.</p>'; return; }
    var list = pick(), done = list.filter(function (s) { return st.done[s.n]; }).length;
    out.innerHTML =
      '<div class="fx-head"><h3>Your ' + list.length + ' changes</h3><p class="fx-count" aria-live="polite"><b>' + done + "</b> of " + list.length + " done</p></div>" +
      '<ol class="fx-list">' + list.map(function (s) {
        return '<li class="fx-row' + (st.done[s.n] ? " is-done" : "") + '">' +
          '<label class="fx-tick"><input type="checkbox" data-n="' + s.n + '"' + (st.done[s.n] ? " checked" : "") + '><span class="visually-hidden">Mark ' + esc(s.t) + " as done</span></label>" +
          '<div class="fx-body"><p class="fx-t">' + esc(s.t) + '<span class="fx-def">Now: ' + esc(s.d) + "</span></p>" +
          '<p class="fx-path">' + s.p.map(esc).join('<span aria-hidden="true"> › </span>') +
          (s.img ? ' <a class="fx-see" href="/free/tools/' + esc(s.img) + '" target="_blank" rel="noopener">See it<span class="visually-hidden">: screenshot of ' + esc(s.t) + "</span></a>" :
            // 3 Dec 2026 (job 127): rows confirmed by iOS 27.2's own strings or Apple's guide count as checked, with a link when the source is an Apple page
            s.ok === true && s.src ? ' <span class="fx-ok">Checked</span>' + (/^https:\/\/(support|www)\.apple\.com\//.test(s.src) ?
              ' <a class="fx-see" href="' + esc(s.src) + '" target="_blank" rel="noopener">' + (/\/guide\//.test(s.src) ? "Apple guide" : "Apple page") + '<span class="visually-hidden">: ' + esc(s.t) + "</span></a>" : "") :
            D.checked && s.ok === false ? ' <span class="fx-unv">Not found in our check</span>' :
            D.checked && s.ok == null ? ' <span class="fx-unv">Not checked yet</span>' : "") + "</p>" +
          '<p class="fx-v">' + esc(s.v) + "</p></div></li>";
      }).join("") + "</ol>" +
      (D.checked ? '<p class="fx-checked">Paths checked on ' + esc(D.checked.os) + ", " + fmt(D.checked.date) + (D.checked.how ? ", with " + esc(D.checked.how) : "") + ".</p>" : "") +
      '<p class="fx-src">Our verdicts, from the full checklist of ' + D.settings.length + ". Updated " + fmt(D.updated) + ".</p>";
    out.querySelectorAll("input[data-n]").forEach(function (c) {
      c.addEventListener("change", function () { var n = c.getAttribute("data-n"); if (c.checked) st.done[n] = 1; else delete st.done[n]; save(); render(); });
    });
  }
  fetch("/free/tools/ios27-settings.json").then(function (r) { return r.json(); }).then(function (j) {
    D = j;
    bugsEl.innerHTML = D.bugs.map(function (b) { return '<button type="button" class="fx-opt" data-v="' + esc(b.id) + '" aria-pressed="false">' + esc(b.t) + "</button>"; }).join("");
    root.querySelectorAll("[data-fx-group]").forEach(function (g) { var n = g.getAttribute("data-fx-group"); chips(g, n, n === "bugs"); });
    render();
  }).catch(function () { out.innerHTML = '<p class="fx-wait">The list did not load. Reload the page, or get the PDF above.</p>'; });
})();
