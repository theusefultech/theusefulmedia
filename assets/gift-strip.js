/* Gift strip (L-171, Raja 15 Dec 2026): 1 thin bar at the top of every page on theusefulmedia.com, The Useful Apps included.
   Loaded by /apps/hit.js, which every page carries. Shows 15 Dec 00:00 IST to 26 Dec 07:59 UTC (end of 25 Dec US Pacific,
   the Skypane $7 Christmas price cutoff), then does nothing. Hidden on /gift/, /unreach/ (L-929, its own sales page), Usefuls nominee pages and redirect stubs.
   Icon: Fluent UI System Icons gift-24-regular (MIT). No number counting (SB-05).
   After that (Raja, 22 Dec 2026: sell the 2027 planner everywhere) the same bar shows the 2027 Life Planner until
   18 Jan 18:30 UTC, the day before The Unlock opens. It has its own hide key. */
(function () {
  "use strict";
  if (window.__tumGiftStrip) return;
  window.__tumGiftStrip = 1;
  var now = Date.now();
  var START = Date.UTC(2026, 11, 14, 18, 30), END = Date.UTC(2026, 11, 26, 7, 59);
  var PLAN_END = Date.UTC(2027, 0, 18, 18, 30), planner = now >= END;
  if (now < START || now >= PLAN_END) return;
  var p = location.pathname;
  if (/^\/(gift|unreach)(\/|$)/.test(p) || /^\/apps\/usefuls\/\d{4}\//.test(p)) return;
  if (planner && /^\/(products|links|skypane|privacy|terms)(\/|$)/.test(p)) return;
  var KEY = planner ? "tumc-plannerstrip-2027" : "tumc-giftstrip-2026";
  try { if (localStorage.getItem(KEY)) return; } catch (e) {}

  function run() {
    if (document.querySelector('meta[http-equiv="refresh" i]') || !document.body || document.querySelector(".gift-strip")) return;
    var cssLink = document.querySelector('link[href^="/assets/gift-strip.css"]');
    var cssReady = !!(cssLink && cssLink.sheet);
    if (!cssLink) {
      cssLink = document.createElement("link");
      cssLink.rel = "stylesheet"; cssLink.href = "/assets/gift-strip.css?v=2";
      document.head.appendChild(cssLink);
    }
    var d = new Date(), day = d.getMonth() === 11 ? d.getDate() : 0;
    var long = day >= 26 ? "Last hours of Christmas pricing. <b>Instant Apple gifts, no shipping.</b>"
      : day >= 25 ? "It's Christmas. <b>Send an Apple gift in 60 seconds.</b>"
      : day >= 18 ? "Missed shipping? <b>Apple gifts that land in 60 seconds.</b>"
      : "Christmas gifts with <b>no shipping wait.</b>";
    var short = day >= 26 ? "Last hours at $7" : day >= 25 ? "Instant gifts today" : day >= 18 ? "Missed shipping?" : "No-shipping gifts";
    var href = "/gift/?ref=strip", cta = "Skypane $7", label = "Instant Christmas gifts", hide = "Hide gift offer";
    if (planner) {
      long = "Set your 2027 goals once. <b>Get reminded all year in Craft.</b>";
      short = "Plan 2027 in Craft";
      href = "https://theusefultech.gumroad.com/l/2027-life-planner?utm_source=site&utm_medium=strip&utm_campaign=planner27";
      cta = "Planner $19"; label = "2027 Life Planner for Craft"; hide = "Hide planner offer";
    }
    var strip = document.createElement("div");
    strip.className = "gift-strip";
    strip.style.display = "none";
    strip.setAttribute("role", "region");
    strip.setAttribute("aria-label", label);
    strip.innerHTML =
      '<div class="gift-strip-in"><div class="gift-strip-row">' +
      '<a class="gift-strip-link" href="' + href + '">' +
      (planner ? '<svg class="gift-strip-box" width="18" height="18" viewBox="0 0 24 24" style="fill:none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.5 9.5h17M8 3v3.5M16 3v3.5M8.5 14.5l2.5 2.3 4.5-4.6"/></svg>' : '<svg class="gift-strip-box" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 2a3.25 3.25 0 0 1 2.739 5h2.511c.69 0 1.25.56 1.25 1.25v3.5a1.25 1.25 0 0 1-1 1.225v5.775a3.25 3.25 0 0 1-3.066 3.245L16.75 22h-9.5a3.25 3.25 0 0 1-3.245-3.066L4 18.75v-5.775c-.57-.116-1-.62-1-1.225v-3.5C3 7.56 3.56 7 4.25 7h2.511a3.25 3.25 0 0 1 5.24-3.827A3.24 3.24 0 0 1 14.5 2m-3.25 10.999H5.5v5.751a1.75 1.75 0 0 0 1.606 1.744l.144.006h4zm7.25 0h-5.75V20.5h4a1.75 1.75 0 0 0 1.744-1.607l.006-.143zM11.25 8.5H4.5v3l6.75-.001zm8.25 3v-3h-6.75v2.999zm-5-8a1.75 1.75 0 0 0-1.75 1.75v1.749h1.774l.12-.005A1.75 1.75 0 0 0 14.5 3.5m-5 0a1.75 1.75 0 0 0-.144 3.494l.12.005h1.774V5.25l-.006-.144A1.75 1.75 0 0 0 9.5 3.5"/></svg>') +
      '<span class="gift-strip-msg"><span class="gs-long">' + long + '</span><span class="gs-short">' + short + '</span></span>' +
      '<span class="gift-strip-cta">' + cta + '<svg width="14" height="14" viewBox="0 0 20 20" aria-hidden="true"><path d="M7.5 4.5 13 10l-5.5 5.5"/></svg></span>' +
      '</a>' +
      '<button class="gift-strip-x" type="button" aria-label="' + hide + '"><svg width="14" height="14" viewBox="0 0 20 20" aria-hidden="true"><path d="M5.5 5.5l9 9M14.5 5.5l-9 9"/></svg></button>' +
      '</div></div>';
    var body = document.body, first = body.firstElementChild;
    var skip = first && first.classList && first.classList.contains("skip") ? first.nextElementSibling : first;
    body.insertBefore(strip, skip || null);
    var shown = false;
    function reveal() {
      if (shown) return;
      shown = true;
      strip.style.display = "";
      requestAnimationFrame(function () { requestAnimationFrame(function () { strip.classList.add("is-on"); }); });
    }
    if (cssReady) reveal();
    else {
      cssLink.addEventListener("load", reveal, { once: true });
      setTimeout(function () { if (cssLink.sheet) reveal(); }, 1500);
    }
    strip.querySelector(".gift-strip-x").addEventListener("click", function () {
      try { localStorage.setItem(KEY, "1"); } catch (e) {}
      strip.classList.remove("is-on");
      strip.classList.add("is-gone");
      setTimeout(function () { if (strip.parentNode) strip.parentNode.removeChild(strip); }, 420);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run); else run();
})();
