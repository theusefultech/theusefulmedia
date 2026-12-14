/* Light / dark / system toggle for pages that don't load site.js (work-with-me, studio).
   Same key ("tumc-theme"), same 3-step cycle and same circular reveal as site.js, so the choice follows the reader across the site. */
(function () {
  var btn = document.querySelector(".theme-toggle");
  if (!btn) return;
  var css = ".theme-toggle{position:relative;width:44px;height:44px;flex:none;border-radius:50%;cursor:pointer;border:1px solid color-mix(in srgb,currentColor 18%,transparent);background:transparent;color:var(--text,#17172B);padding:0;overflow:hidden;transition:transform 400ms cubic-bezier(.3,1.8,.4,1),background-color 250ms ease}" +
    ".theme-toggle:hover{background:color-mix(in srgb,var(--purple,#7C5CFC) 12%,transparent)}.theme-toggle:active{transform:scale(.88) rotate(-20deg)}" +
    ".theme-toggle svg{position:absolute;inset:11px;width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;opacity:0;transform:translateY(16px) rotate(-90deg) scale(.5);transition:opacity 300ms ease,transform 550ms cubic-bezier(.3,1.5,.4,1)}" +
    ".theme-toggle[data-mode=system] .t-system,.theme-toggle[data-mode=light] .t-light,.theme-toggle[data-mode=dark] .t-dark{opacity:1;transform:none}" +
    ".t-system .half{fill:currentColor;stroke:none}.t-dark path{fill:currentColor}.t-light .rays{transform-origin:12px 12px;transition:transform 700ms cubic-bezier(.3,1.5,.4,1)}" +
    ".theme-toggle:hover .t-light .rays{transform:rotate(45deg)}.theme-toggle:hover .t-dark{transform:rotate(-18deg)}" +
    ":root.theming::view-transition-old(root),:root.theming::view-transition-new(root){animation:none;mix-blend-mode:normal}" +
    "@media (max-width:480px){.theme-toggle{width:44px;height:44px}.theme-toggle svg{inset:11px}.tum-h-in{gap:8px}}";
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
  var root = document.documentElement, KEY = "tumc-theme", KEY2 = "tua-theme", saved = null;
  try { saved = localStorage.getItem(KEY) || localStorage.getItem(KEY2); } catch (e) {}
  var mode = saved === "light" || saved === "dark" ? saved : "system";
  var labels = { system: "Colour theme: match your device", light: "Colour theme: light", dark: "Colour theme: dark" };
  var mq = window.matchMedia("(prefers-color-scheme: dark)");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var paint = function () { btn.setAttribute("data-mode", mode); btn.setAttribute("aria-label", labels[mode]); };
  var apply = function () {
    if (mode === "system") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", mode);
    try { if (mode === "system") { localStorage.removeItem(KEY); localStorage.removeItem(KEY2); } else { localStorage.setItem(KEY, mode); localStorage.setItem(KEY2, mode); } } catch (e) {}
    paint();
  };
  paint();
  btn.addEventListener("click", function () {
    var order = ["system", "light", "dark"], next = order[(order.indexOf(mode) + 1) % 3];
    var eff = function (m) { return m === "system" ? (mq.matches ? "dark" : "light") : m; };
    var changes = eff(mode) !== eff(next);
    mode = next;
    var r = btn.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
    if (document.startViewTransition && !reduce && changes) {
      root.classList.add("theming");
      var vt = document.startViewTransition(apply);
      vt.ready.then(function () {
        var rad = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
        root.animate({ clipPath: ["circle(0px at " + x + "px " + y + "px)", "circle(" + rad + "px at " + x + "px " + y + "px)"] },
          { duration: 700, easing: "cubic-bezier(.4,0,.2,1)", pseudoElement: "::view-transition-new(root)" });
      });
      vt.finished.then(function () { root.classList.remove("theming"); });
    } else apply();
  });
})();
