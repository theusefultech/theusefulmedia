// Book vs book pages, The Useful Library (10 Dec 2026): the 3-question picker and live Applied scores.
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // Applied scores for both books
  $$("[data-applied]").forEach(function (box) {
    var book = box.getAttribute("data-applied"), sc = $("[data-score]", box), sub = $("[data-sub]", box);
    fetch("/library/api/applied/stats", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ book: book }) })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.ok) { sc.textContent = "Not yet"; sub.textContent = "Tap a reaction on the book page to add yours."; return; }
        var c = d.counts || {}, taps = (c.applying || 0) + (c.changed || 0) + (c.summary || 0) + (c.reread || 0);
        if (d.pct != null) { sc.textContent = d.pct + "%"; sub.textContent = "of " + d.answers + " readers still apply it after 30 days"; box.classList.add("has"); }
        else { sc.textContent = "Not yet"; sub.textContent = (d.answers || 0) + " of " + (d.min || 10) + " day-30 answers so far" + (taps ? ", " + taps + " reader reactions" : ""); }
      })
      .catch(function () { sc.textContent = "Not yet"; sub.textContent = ""; });
  });

  // 3-question picker
  var wrap = $("[data-cv-quiz]"); if (!wrap) return;
  var D = JSON.parse($("[data-cv-data]", wrap).textContent), qs = $("[data-cv-qs]", wrap), res = $("[data-cv-result]", wrap);
  var ans = [];
  function render() {
    qs.innerHTML = "";
    D.q.forEach(function (q, i) {
      var row = document.createElement("div"); row.className = "cv-q";
      row.innerHTML = '<p><b>' + (i + 1) + '.</b> ' + q[0] + '</p><div class="cv-opts" role="group" aria-label="' + q[0].replace(/"/g, "") + '"></div>';
      [q[1], q[2]].forEach(function (o) {
        var b = document.createElement("button"); b.type = "button"; b.textContent = o[0];
        b.setAttribute("aria-pressed", String(ans[i] === o[1]));
        b.addEventListener("click", function () { ans[i] = o[1]; render(); done(); });
        $(".cv-opts", row).appendChild(b);
      });
      qs.appendChild(row);
    });
  }
  function done() {
    if (ans.filter(Boolean).length < D.q.length) return;
    var a = ans.filter(function (x) { return x === "a"; }).length, w = a >= 2 ? "a" : "b";
    var t = D[w], slug = D[w + "s"];
    res.innerHTML = '<p class="mono">Your pick</p><h3>' + t + '</h3><p>' + (Math.max(a, 3 - a) === 3 ? "All 3 of your answers point here." : "2 of your 3 answers point here.") + '</p><a class="btn btn-green" href="/library/books/' + slug + '/">See which chapters of ' + t + ' to read</a>';
    res.hidden = false;
    $$("[data-side]").forEach(function (s) { s.classList.toggle("win", s.getAttribute("data-side") === w); });
    try { localStorage.setItem("lib:cmp:" + D.as + ":" + D.bs, w); } catch (e) {}
  }
  render();
})();
