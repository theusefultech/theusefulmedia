// Dock or Delete pages: sort and filter the price sheet, row reveal, sign-up message.
(function () {
  var list = document.querySelector(".ad-list");
  if (list) {
    var rows = Array.prototype.slice.call(list.querySelectorAll(".ad-row"));
    var state = { sort: "usd-desc", show: "all" };
    function apply() {
      var key = state.sort === "per1k" ? "per1k" : "usd";
      var dir = state.sort === "usd-asc" || state.sort === "per1k" ? 1 : -1;
      rows.sort(function (a, b) { return dir * (Number(a.dataset[key]) - Number(b.dataset[key])); });
      var shown = 0;
      rows.forEach(function (r) {
        r.hidden = state.show !== "all" && r.dataset.reach !== state.show;
        if (!r.hidden) shown++;
        list.appendChild(r);
      });
      var st = document.getElementById("sort-status");
      var lab = { "usd-desc": "price, high to low", "usd-asc": "price, low to high", per1k: "price per 1,000" }[state.sort];
      if (st) st.textContent = "Sorted by " + lab + ". " + shown + " shown.";
    }
    document.querySelectorAll(".dod-ctrl button").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var k = btn.dataset.sort ? "sort" : "show";
        state[k] = btn.dataset[k];
        btn.parentNode.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", b === btn ? "true" : "false"); });
        apply();
      });
    });
    apply();
  }

  // Reveal rows as they scroll in (skipped when the reader asks for less motion)
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduce && "IntersectionObserver" in window) {
    var items = document.querySelectorAll(".ad-row, .dod-parts li");
    document.documentElement.classList.add("js-reveal");
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.remove("pre"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    items.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.top > window.innerHeight) { el.classList.add("pre"); io.observe(el); }
    });
  }

  // Sign-up: tech.js handles the request; this shows the Dock or Delete message.
  document.addEventListener("signup:done", function (e) {
    var form = e.target;
    if (!form || form.getAttribute("data-list") !== "dockside") return;
    var msg = form.parentNode.querySelector(".signup-msg");
    if (!msg) return;
    msg.className = "signup-msg is-ok";
    msg.textContent = e.detail && e.detail.existing ? "You're already on the list. See you Monday." : "You're in. Dock or Delete arrives every Monday, starting 14 Dec.";
  });
})();
