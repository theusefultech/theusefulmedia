// Books like X, The Useful Library (10 Dec 2026): the "I've read it" switch and "Break this one down" votes.
// Applied scores load from /library/compare/compare.js.
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var root = $("[data-bl]"); if (!root) return;

  // "I've read it" switch: greys out chapters the reader already met in the book they finished
  var sw = $("[data-bl-read]");
  function setRead(on) {
    sw.setAttribute("aria-pressed", String(on));
    root.classList.toggle("bl-off", !on);
    $$(".cv-n[data-nall]").forEach(function (p) {
      var t = on ? p.getAttribute("data-nnew") : p.getAttribute("data-nall"), i = t.indexOf(",");
      p.innerHTML = "<b>" + (i > 0 ? t.slice(0, i) : t) + "</b>" + (i > 0 ? t.slice(i) : "");
    });
  }
  if (sw) sw.addEventListener("click", function () { setRead(sw.getAttribute("aria-pressed") !== "true"); });

  // Best-of pages: situation chips jump to the matching pick and light it up
  $$("[data-go]").forEach(function (c) {
    c.addEventListener("click", function () {
      var el = document.getElementById(c.getAttribute("data-go")); if (!el) return;
      $$("[data-go]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === c)); });
      $$(".bb-pick.hit").forEach(function (x) { x.classList.remove("hit"); });
      el.classList.add("in"); el.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
      void el.offsetWidth; el.classList.add("hit");
    });
  });

  // Device id for votes (random, stays in this browser)
  function dev() {
    var k = "lib:dev", v = null;
    try { v = localStorage.getItem(k); } catch (e) {}
    if (!v) {
      var a = new Uint8Array(16); (window.crypto || window.msCrypto).getRandomValues(a);
      v = Array.prototype.map.call(a, function (x) { return ("0" + x.toString(16)).slice(-2); }).join("");
      try { localStorage.setItem(k, v); } catch (e) {}
    }
    return v;
  }
  function mine(k, set) {
    try { if (set) localStorage.setItem("lib:want:" + k, "1"); return localStorage.getItem("lib:want:" + k) === "1"; } catch (e) { return false; }
  }
  function post(p, body) {
    return fetch("/library/api/want/" + p, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
  }
  function show(btn, n) {
    var on = mine(btn.getAttribute("data-want"));
    btn.setAttribute("aria-pressed", String(on));
    $("span", btn).textContent = on ? "You asked for it" : "Break this one down";
    $("[data-wn]", btn).textContent = n ? n : "";
    btn.setAttribute("aria-label", (on ? "You asked for a breakdown" : "Ask for a chapter-by-chapter breakdown") + (n ? ", " + n + " readers asked" : ""));
  }
  var btns = $$("[data-want]");
  btns.forEach(function (b) { show(b, 0); });
  post("counts", { books: btns.map(function (b) { return b.getAttribute("data-want"); }) }).then(function (d) {
    if (!d || !d.counts) return;
    btns.forEach(function (b) { show(b, d.counts[b.getAttribute("data-want")] || 0); });
  });
  btns.forEach(function (b) {
    b.addEventListener("click", function () {
      var k = b.getAttribute("data-want");
      if (mine(k)) return;
      mine(k, true); b.classList.remove("pop"); void b.offsetWidth; b.classList.add("pop");
      var n = parseInt($("[data-wn]", b).textContent, 10) || 0; show(b, n + 1);
      post("add", { book: k, dev: dev(), page: location.pathname }).then(function (d) {
        if (d && d.counts && d.counts[k]) show(b, d.counts[k]);
      });
    });
  });
})();
