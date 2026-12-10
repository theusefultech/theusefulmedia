// Is there a book for that?, The Useful Library (10 Dec 2026): send a reader's own question to /library/api/want/ask.
(function () {
  "use strict";
  function dev() {
    var k = "lib:dev", v = null;
    try { v = localStorage.getItem(k); } catch (e) {}
    if (!v) { var a = new Uint8Array(16); crypto.getRandomValues(a); v = Array.prototype.map.call(a, function (x) { return ("0" + x.toString(16)).slice(-2); }).join(""); try { localStorage.setItem(k, v); } catch (e) {} }
    return v;
  }
  Array.prototype.forEach.call(document.querySelectorAll("[data-ask]"), function (f) {
    var ta = f.querySelector("textarea"), msg = f.querySelector(".ak-msg"), btn = f.querySelector("button");
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var q = (ta.value || "").trim();
      msg.className = "ak-msg";
      if (q.length < 8) { msg.textContent = "Write a little more so we can find the right book."; msg.classList.add("err"); ta.focus(); return; }
      btn.disabled = true; msg.textContent = "Sending";
      fetch("/library/api/want/ask", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ q: q, dev: dev(), page: location.pathname }) })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (d) { return { ok: r.ok && d.ok, d: d }; }); })
        .then(function (x) {
          btn.disabled = false;
          if (x.ok) { msg.textContent = "Got it. If a book we've broken down fits, it gets an answer here."; msg.classList.add("ok"); ta.value = ""; }
          else { msg.textContent = (x.d && x.d.error) || "That didn't send. Try again in a minute."; msg.classList.add("err"); }
        })
        .catch(function () { btn.disabled = false; msg.textContent = "That didn't send. Check your connection and try again."; msg.classList.add("err"); });
    });
  });
})();
