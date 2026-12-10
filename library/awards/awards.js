// The Useful Library Awards (parity row 7, 10 Dec 2026): tap a cover to vote, see the count after your vote.
(function () {
  "use strict";
  var root = document.querySelector("[data-awards]");
  if (!root) return;
  var API = "/library/api/want/", closeAt = Date.parse(root.getAttribute("data-close")), final = root.getAttribute("data-final") === "1";
  var cats = [].slice.call(root.querySelectorAll("[data-cat]")), state = { mine: {}, counts: {}, totals: {} }, busy = {};
  function dev() {
    var k = "lib:dev", v = null;
    try { v = localStorage.getItem(k); } catch (e) {}
    if (!v || !/^[a-f0-9]{32}$/.test(v)) { var a = new Uint8Array(16); crypto.getRandomValues(a); v = Array.prototype.map.call(a, function (x) { return ("0" + x.toString(16)).slice(-2); }).join(""); try { localStorage.setItem(k, v); } catch (e) {} }
    return v;
  }
  function post(p, body) {
    return fetch(API + p, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (d) { if (!r.ok || !d.ok) throw new Error(d.error || "That didn't save. Try again in a minute."); return d; }); });
  }
  function title(s) { var t = root.querySelector('[data-book="' + s + '"] b'); return t ? t.textContent : s; }
  function paint() {
    var voted = 0;
    cats.forEach(function (sec) {
      var k = sec.getAttribute("data-cat"), mine = state.mine[k], c = state.counts[k], st = sec.querySelector("[data-state]");
      if (mine) voted++;
      var tot = 0; if (c) for (var b in c) tot += c[b];
      [].forEach.call(sec.querySelectorAll("[data-book]"), function (btn) {
        var s = btn.getAttribute("data-book"), n = (c && c[s]) || 0, pc = tot ? Math.round(100 * n / tot) : 0;
        btn.setAttribute("aria-pressed", mine === s ? "true" : "false");
        btn.querySelector(".aw-bar i").style.width = c ? pc + "%" : "0";
        btn.querySelector("[data-pc]").textContent = c ? pc + "%" : "";
        btn.setAttribute("aria-label", title(s) + (c ? ", " + pc + "% of votes" : "") + (mine === s ? ", your vote" : ""));
      });
      sec.classList.toggle("shown", !!c);
      if (busy[k]) return;
      st.className = "aw-st";
      if (state.closed || final) st.textContent = "Voting closed";
      else if (mine) { st.textContent = "Your vote: " + title(mine) + ". " + tot + " vote" + (tot === 1 ? "" : "s") + " so far. Tap another to change it."; st.classList.add("ok"); }
      else st.textContent = "Tap the book that helped you most";
    });
    var prog = root.querySelector("[data-prog]");
    if (!state.closed && !final && voted) { prog.hidden = false; prog.textContent = voted === cats.length ? "You've voted in all " + cats.length + ". Thank you." : "You've voted in " + voted + " of " + cats.length + "."; }
    var sh = root.querySelector("[data-share]");
    if (sh && voted && !state.closed && !final) { sh.hidden = false; sh.querySelector("[data-share-t]").textContent = state.mine.year ? "Your Book of the Year: " + title(state.mine.year) + ". See if your friends agree." : "Every vote counts the same. Voting closes 31 Dec."; }
  }
  function left() {
    var el = root.querySelector("[data-left]"); if (!el || final) return;
    var d = Math.ceil((closeAt - Date.now()) / 864e5);
    el.textContent = d > 1 ? d + " days left." : d === 1 ? "Last day to vote." : "";
  }
  cats.forEach(function (sec) {
    var k = sec.getAttribute("data-cat");
    sec.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-book]"); if (!btn || final || state.closed || busy[k]) return;
      var s = btn.getAttribute("data-book"); if (state.mine[k] === s) return;
      var was = state.mine[k], st = sec.querySelector("[data-state]");
      state.mine[k] = s; busy[k] = 1; paint(); st.className = "aw-st"; st.textContent = "Saving your vote";
      post("vote", { cat: k, book: s, dev: dev() }).then(function (d) {
        busy[k] = 0; if (!d.skipped) { state = d; } paint();
      }).catch(function (err) {
        busy[k] = 0; state.mine[k] = was; paint(); st.className = "aw-st err"; st.textContent = err.message || "That didn't save. Try again.";
      });
    });
  });
  var sb = root.querySelector("[data-share-btn]");
  if (sb) sb.addEventListener("click", function () {
    var url = location.origin + location.pathname + "?utm_source=share", text = state.mine.year ? "My Book of the Year: " + title(state.mine.year) + ". Vote for yours" : "Vote for the book that helped you most this year";
    if (navigator.share) { navigator.share({ title: document.title, text: text, url: url }).catch(function () {}); return; }
    (navigator.clipboard ? navigator.clipboard.writeText(text + ": " + url) : Promise.reject()).then(function () { sb.textContent = "Link copied"; }, function () { sb.textContent = url; });
  });
  left(); paint();
  post("tally", { dev: dev() }).then(function (d) { state = d; paint(); }).catch(function () {});
})();
