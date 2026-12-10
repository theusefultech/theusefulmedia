// Idea pages and Idea of the Day, The Useful Library (10 Dec 2026): tick off today's steps (saved on this device).
(function () {
  "use strict";
  var day = new Date().toISOString().slice(0, 10);
  Array.prototype.forEach.call(document.querySelectorAll("[data-try]"), function (box) {
    var key = "lib:try:" + box.getAttribute("data-try") + ":" + day, got = {};
    try { got = JSON.parse(localStorage.getItem(key) || "{}"); } catch (e) {}
    var btns = box.querySelectorAll("[data-step]"), done = box.querySelector("[data-done]");
    function paint() {
      var n = 0;
      Array.prototype.forEach.call(btns, function (b) { var on = !!got[b.getAttribute("data-step")]; b.setAttribute("aria-pressed", String(on)); if (on) n++; });
      done.hidden = n < btns.length;
    }
    Array.prototype.forEach.call(btns, function (b) {
      b.addEventListener("click", function () {
        var k = b.getAttribute("data-step"); got[k] = !got[k];
        try { localStorage.setItem(key, JSON.stringify(got)); } catch (e) {}
        paint();
      });
    });
    paint();
  });
})();
