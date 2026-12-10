/* Horizontal rows work with mouse, drag and arrow keys, not only touch (rulebook SB-04, Raja 18 Nov 2026; L-103 10 Dec 2026).
   Finds every sideways-scrolling flex or grid row on the page and adds: arrow keys when it has focus, and click-drag with a mouse.
   Touch is untouched (the browser already handles it). No visual change except a focus ring for keyboard users. */
(function () {
  function isRow(el) {
    var s = getComputedStyle(el);
    if (!/auto|scroll/.test(s.overflowX)) return false;
    if (!/flex|grid/.test(s.display)) return false;
    return el.scrollWidth > el.clientWidth + 4;
  }
  function wire(el) {
    if (el.dataset.rowWired) return;
    el.dataset.rowWired = "1";
    if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "0");
    el.addEventListener("keydown", function (e) {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      e.preventDefault();
      el.scrollBy({ left: (e.key === "ArrowRight" ? 1 : -1) * el.clientWidth * 0.8, behavior: "smooth" });
    });
    var down = false, moved = false, x0 = 0, l0 = 0;
    el.addEventListener("pointerdown", function (e) {
      if (e.pointerType !== "mouse" || e.button !== 0) return;
      down = true; moved = false; x0 = e.clientX; l0 = el.scrollLeft;
    });
    window.addEventListener("pointermove", function (e) {
      if (!down) return;
      var dx = e.clientX - x0;
      if (Math.abs(dx) > 4) { moved = true; el.style.cursor = "grabbing"; el.style.userSelect = "none"; }
      if (moved) el.scrollLeft = l0 - dx;
    });
    window.addEventListener("pointerup", function () {
      if (!down) return;
      down = false; el.style.cursor = ""; el.style.userSelect = "";
    });
    el.addEventListener("click", function (e) { if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; } }, true);
  }
  function scan() { var all = document.querySelectorAll("body *"); for (var i = 0; i < all.length; i++) if (isRow(all[i])) wire(all[i]); }
  var st = document.createElement("style");
  st.textContent = "[data-row-wired]:focus{outline:none}[data-row-wired]:focus-visible{outline:2px solid #7C5CFC;outline-offset:2px}";
  document.head.appendChild(st);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", scan); else scan();
  window.addEventListener("load", scan);
  window.addEventListener("resize", function () { clearTimeout(scan.t); scan.t = setTimeout(scan, 300); });
})();
