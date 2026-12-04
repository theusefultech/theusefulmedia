/* Ink numbers (Raja, "A", 4 Dec 2026; replaces every count-up). A big number is drawn as an outline, filled, then
   underlined with a purple marker swipe, the first time it comes on screen. The real number is in the page from the
   first frame (screen readers and search read it from a hidden span); with Reduce Motion or no SVG it stays plain text.
   Use: put data-ink on the element that holds only the number, and load this file with defer.
   For numbers added later by script: UMInk(el) draws it, UMInk(el, true) draws it now without waiting for scroll. */
(function () {
  if (window.UMInk) return;
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var NS = "http://www.w3.org/2000/svg";
  var css = ".ink-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}" +
    ".ink-s{display:inline-block;vertical-align:-0.12em;overflow:visible}" +
    ".ink-s text{font-size:100px;fill:currentColor;stroke:currentColor;stroke-width:2.4;stroke-dasharray:900;stroke-dashoffset:0}" +
    ".ink-s .swipe{fill:none;stroke:var(--purple-strong,#7C5CFC);stroke-width:14;stroke-linecap:round;opacity:.28;stroke-dasharray:1;stroke-dashoffset:0}" +
    "[data-inked]:not(.ink-in) .ink-s text{fill:transparent;stroke-dashoffset:900}" +
    "[data-inked]:not(.ink-in) .ink-s .swipe{stroke-dashoffset:1}" +
    "[data-inked] .ink-s text{transition:stroke-dashoffset 1.5s cubic-bezier(.6,.1,.3,1),fill .5s ease 1.15s}" +
    "[data-inked] .ink-s .swipe{transition:stroke-dashoffset .6s cubic-bezier(.2,.8,.2,1) 1.5s}";
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  function draw(el) {
    if (el.hasAttribute("data-inked")) return true;
    var t = el.textContent.trim(); if (!t) return false;
    var cs = getComputedStyle(el), fs = parseFloat(cs.fontSize) || 16, ls = parseFloat(cs.letterSpacing) || 0;
    var svg = document.createElementNS(NS, "svg"), tx = document.createElementNS(NS, "text");
    svg.setAttribute("class", "ink-s"); svg.setAttribute("aria-hidden", "true");
    tx.setAttribute("font-family", cs.fontFamily); tx.setAttribute("font-weight", cs.fontWeight);
    if (ls) tx.setAttribute("letter-spacing", (ls / fs * 100).toFixed(2));
    tx.textContent = t; svg.appendChild(tx);
    var sr = document.createElement("span"); sr.className = "ink-sr"; sr.textContent = t;
    el.textContent = ""; el.appendChild(sr); el.appendChild(svg);
    var bb; try { bb = tx.getBBox(); } catch (e) { bb = null; }
    if (!bb || !bb.width) { el.textContent = t; return false; } // hidden or not laid out yet: keep the plain number
    svg.setAttribute("viewBox", (bb.x - 3) + " " + (bb.y - 3) + " " + (bb.width + 6) + " " + (bb.height + 6));
    svg.style.width = ((bb.width + 6) / 100) + "em"; svg.style.height = ((bb.height + 6) / 100) + "em";
    var sw = document.createElementNS(NS, "path"), y = bb.y + bb.height * .9;
    sw.setAttribute("class", "swipe"); sw.setAttribute("pathLength", "1");
    sw.setAttribute("d", "M" + (bb.x + 2) + " " + y + " C" + (bb.x + bb.width * .3) + " " + (y - 6) + " " + (bb.x + bb.width * .7) + " " + (y + 5) + " " + (bb.x + bb.width - 2) + " " + (y - 3));
    svg.insertBefore(sw, tx);
    el.setAttribute("data-inked", "");
    return true;
  }
  var io = "IntersectionObserver" in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("ink-in"); io.unobserve(e.target); } });
  }, { threshold: .5 }) : null;
  window.UMInk = function (el, now) {
    if (reduce || !el || !document.createElementNS) return;
    if (!draw(el)) return;
    if (now || !io) requestAnimationFrame(function () { requestAnimationFrame(function () { el.classList.add("ink-in"); }); });
    else io.observe(el);
  };
  function all() { document.querySelectorAll("[data-ink]").forEach(function (el) { window.UMInk(el); }); }
  // wait for web fonts so the outline matches the real glyphs
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(all); else all();
})();
