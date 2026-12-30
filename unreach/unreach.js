/* Unreach page (L-929): type a line, hear it, send it. Speech is the browser's own voice, nothing is uploaded. */
(function () {
  "use strict";
  var STORE = "https://apps.apple.com/app/unreach/id6840123049?pt=129515335&ct=send&mt=12";
  var f = document.querySelector("[data-say]");
  var toast = document.querySelector(".toast"), tt;
  function ev(k) { try { if (window.tumEv) window.tumEv("unreach", k); } catch (e) {} }
  function say(t) { if (!toast) return; toast.textContent = t; toast.classList.add("is-on", "show"); clearTimeout(tt); tt = setTimeout(function () { toast.classList.remove("is-on", "show"); }, 2200); }
  function clean(s) { return String(s || "").replace(/https?:\S+|www\.\S+/gi, "").replace(/[<>]/g, "").replace(/\s+/g, " ").trim().slice(0, 80); }

  function share(d, copied, k) {
    ev(k);
    if (navigator.share) { navigator.share(d).catch(function () {}); return; }
    var t = d.url;
    if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () { say(copied); }, function () { say(t); });
    else say(t);
  }

  // Which channel sent this visit: /unreach/?utm_source=reel makes the App Store count it as "reel".
  try {
    var src = (new URLSearchParams(location.search).get("utm_source") || "").toLowerCase().replace(/[^a-z0-9-]/g, "").slice(0, 20);
    if (src) { STORE = STORE.replace("ct=send", "ct=" + src); document.querySelectorAll("[data-store]").forEach(function (x) { x.href = x.href.replace(/ct=[^&]+/, "ct=" + src); }); }
  } catch (e) {}

  // Unreach is a Mac app. On a phone or tablet the first button sends it to the Mac.
  var phone = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent) || (/Mac/.test(navigator.platform || "") && navigator.maxTouchPoints > 1);
  // The ready-made Shortcuts are for the Mac, so phones only see the steps.
  if (phone) document.documentElement.classList.add("ur-phone");
  document.querySelectorAll("[data-add]").forEach(function (x) { x.addEventListener("click", function () { ev("add-" + x.getAttribute("data-add")); }); });
  if (phone) {
    var s = document.querySelector("[data-send]"), a = document.querySelector("[data-store]"), n = document.querySelector("[data-note]");
    s.hidden = false; a.classList.add("btn--ghost"); a.firstChild.nodeValue = "See it on the App Store";
    a.parentNode.insertBefore(s, a);
    n.firstChild.nodeValue = "Unreach runs on your Mac. AirDrop or message yourself the link. ";
    s.addEventListener("click", function () { share({ title: "Unreach for Mac", url: STORE }, "Link copied. Open it on your Mac", "send"); });
  }

  // From here on: the main page only.
  if (!f) return;
  var inp = f.querySelector("input"), out = f.querySelector("[data-out]"), panel = document.querySelector("[data-panel]");

  // A friend's link opens with their line in the box: /unreach/?say=...
  try { var q = clean(new URLSearchParams(location.search).get("say")); if (q) inp.value = q; } catch (e) {}

  var run = 0, timer;
  function show(line) {
    out.textContent = "";
    return line.split(" ").map(function (w, i) { if (i) out.appendChild(document.createTextNode(" ")); var s = document.createElement("span"); s.textContent = w; out.appendChild(s); return s; });
  }
  function talk(line) {
    line = clean(line) || "Put it down.";
    var me = ++run, words = show(line), n = 0, live = false;
    function upto(k) { for (; n <= k && n < words.length; n++) words[n].classList.add("on"); }
    function stop() { if (me !== run) return; clearInterval(timer); upto(words.length - 1); f.classList.remove("is-talking"); }
    if (panel) { panel.classList.remove("is-caught"); void panel.offsetWidth; panel.classList.add("is-caught"); }
    f.classList.add("is-talking");
    clearInterval(timer);
    timer = setInterval(function () { if (!live) upto(n); if (n >= words.length && !("speechSynthesis" in window)) stop(); }, 260);
    if (!("speechSynthesis" in window)) return;
    try {
      speechSynthesis.cancel();
      var u = new SpeechSynthesisUtterance(line);
      u.lang = "en-US"; u.rate = 0.98;
      u.onboundary = function (e) { if (me !== run || (e.name && e.name !== "word")) return; live = true; upto(line.slice(0, e.charIndex).split(" ").length - 1); };
      u.onend = u.onerror = stop;
      speechSynthesis.speak(u);
      setTimeout(stop, 9000);
    } catch (e) { stop(); }
  }
  f.addEventListener("submit", function (e) { e.preventDefault(); inp.blur(); talk(inp.value); ev("say"); });
  f.querySelectorAll("[data-line]").forEach(function (b) {
    b.addEventListener("click", function () { inp.value = b.getAttribute("data-line"); talk(inp.value); ev("say-line"); });
  });

  // "Make your Mac say it" opens the Caught steps.
  f.querySelector("[data-how]").addEventListener("click", function () { var d = document.getElementById("caught"); if (d) d.open = true; ev("how"); });
  f.querySelector("[data-share]").addEventListener("click", function () {
    var l = clean(inp.value) || "Put it down.";
    share({ text: "My Mac says \u201c" + l + "\u201d when I pick up my iPhone. What should yours say?", url: "https://theusefulmedia.com/unreach/?s=share&say=" + encodeURIComponent(l) }, "Link copied", "share");
  });

})();
