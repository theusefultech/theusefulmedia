/* The Useful Media Co: newsletter picks after a new signup (SparkLoop Signup Flow, Raja "A", 10 Dec 2026).
   How it works:
   - Nothing loads until a NEW reader has already been added to Beehiiv by our useful-signup Worker.
   - Then the SparkLoop script for that list (tech or life) loads, and SL.trackSubscriber(email) opens the picks window.
   - The reader stays on the same page (SparkLoop setting: close the widget). Already-subscribed readers never see it.
   Fail-safes: script not ready in 6 s, or window not open within 4 s (no partner accepts the reader's country,
   budgets spent), or any error: the page carries on exactly as before. Hard stop after 15 minutes.
   Counts (no email, nothing personal): tumEv("upscribe", "<list>-<step>") for opened, picked, skipped, none. */
(function () {
  "use strict";
  // Filled from SparkLoop > Signup Flow > Install. Empty src = feature off for that list.
  var CONFIG = {
    tech: { src: "https://script.sparkloop.app/embed.js?publication_id=pub_b353b7614595" },
    life: { src: "https://script.sparkloop.app/embed.js?publication_id=pub_d33bf782a70f" }
  };
  var loaded = "";

  function ev(list, step) {
    try { if (window.tumEv) window.tumEv("upscribe", list + "-" + step); } catch (e) {}
  }

  function loadScript(src) {
    return new Promise(function (resolve) {
      if (window.SL && loaded === src) return resolve(true);
      if (loaded && loaded !== src) return resolve(false); // the other list's script is already on this page
      // Our own forms already went through the Worker: tell SparkLoop's script not to track them a 2nd time.
      try { Array.prototype.forEach.call(document.querySelectorAll("form"), function (f) { f.setAttribute("data-sparkloop-form-ignore", ""); }); } catch (e) {}
      var s = document.createElement("script");
      s.src = src; s.async = true; s.setAttribute("data-sparkloop", "");
      var t = setTimeout(function () { resolve(false); }, 6000); // SparkLoop waits 800 ms, then fetches its settings
      s.onload = function () {
        loaded = src;
        // SL can attach a moment after onload
        var n = 0, iv = setInterval(function () {
          if (window.SL && typeof window.SL.trackSubscriber === "function") { clearInterval(iv); clearTimeout(t); resolve(true); }
          else if (++n > 50) { clearInterval(iv); clearTimeout(t); resolve(false); }
        }, 100);
      };
      s.onerror = function () { clearTimeout(t); resolve(false); };
      document.head.appendChild(s);
    });
  }

  // Always resolves. Resolves when the window closes, or right away when it will not show.
  function run(list, email, existing) {
    list = list === "life" ? "life" : "tech";
    var cfg = CONFIG[list];
    if (existing || !email || !cfg || !cfg.src) return Promise.resolve(false);
    try { if (sessionStorage.getItem("tum-upscribe-" + list)) return Promise.resolve(false); } catch (e) {}
    return loadScript(cfg.src).then(function (ok) {
      if (!ok) { ev(list, "noscript"); return false; }
      return new Promise(function (resolve) {
        var opened = false, done = false;
        function finish(v) {
          if (done) return; done = true;
          ["sl:signup-flow-opened", "sl:signup-flow-closed", "sl:signup-flow-recommendations-submitted", "sl:signup-flow-recommendations-skipped"]
            .forEach(function (n) { document.removeEventListener(n, on); });
          resolve(v);
        }
        function on(e) {
          if (e.type === "sl:signup-flow-opened") { opened = true; ev(list, "opened"); }
          else if (e.type === "sl:signup-flow-recommendations-submitted") {
            var n = 0; try { n = (e.detail.subscribed || []).length; } catch (x) {}
            ev(list, n ? "picked" : "skipped");
          }
          else if (e.type === "sl:signup-flow-recommendations-skipped") ev(list, "skipped");
          else if (e.type === "sl:signup-flow-closed") finish(true);
        }
        ["sl:signup-flow-opened", "sl:signup-flow-closed", "sl:signup-flow-recommendations-submitted", "sl:signup-flow-recommendations-skipped"]
          .forEach(function (n) { document.addEventListener(n, on); });
        try { sessionStorage.setItem("tum-upscribe-" + list, "1"); } catch (e) {}
        try { window.SL.trackSubscriber(email); } catch (e) { ev(list, "error"); return finish(false); }
        setTimeout(function () { if (!opened) { ev(list, "none"); finish(false); } }, 4000);
        setTimeout(function () { finish(opened); }, 15 * 60 * 1000);
      });
    }).catch(function () { return false; });
  }

  window.TUMUpscribe = { run: run, config: CONFIG };
})();
