/* The Useful Media Co: newsletter picks after a new signup (Raja "A", 10 Dec 2026).
   30 Dec 2026 (L-101): Tech shows Beehiiv's own picks window, because its paying partners are live and SparkLoop has none yet.
   Life stays on SparkLoop (its Beehiiv site has no embeddable window). To put Tech back on SparkLoop: delete CONFIG.tech.embed.
   Beehiiv window: an iframe of /recommendations/embed on our newsletter domain (it allows any site to frame it).
   It posts beehiiv:recommendations:submitted {count} and :closed. A Close button of ours appears after 20 s, so a page that
   fails inside the frame can never trap a reader. Counts: tech-bh-opened, -picked, -skipped, -none.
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
    tech: { embed: "https://newsletter.theusefultech.com/recommendations/embed", src: "https://script.sparkloop.app/embed.js?publication_id=pub_b353b7614595" },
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

  // Beehiiv's window. Resolves true when it closed after showing, false when it could not show.
  function runEmbed(list, url, email) {
    return new Promise(function (resolve) {
      var origin = new URL(url).origin, picked = 0, shown = false, done = false, root = document.documentElement;
      var oldOverflow = root.style.overflow, back = document.activeElement;
      var box = document.createElement("div");
      box.setAttribute("role", "dialog");
      box.setAttribute("aria-modal", "true");
      box.setAttribute("aria-label", "Other free newsletters");
      box.style.cssText = "position:fixed;inset:0;z-index:2147483000;opacity:0;pointer-events:none;transition:opacity .2s ease";
      var fr = document.createElement("iframe");
      fr.title = "Other free newsletters";
      fr.referrerPolicy = "strict-origin";
      fr.style.cssText = "position:absolute;inset:0;width:100%;height:100%;border:0;background:transparent;color-scheme:light";
      var x = document.createElement("button");
      x.type = "button";
      x.textContent = "Close";
      x.hidden = true;
      x.style.cssText = "position:absolute;bottom:calc(4px + env(safe-area-inset-bottom, 0px));left:50%;transform:translateX(-50%);min-height:40px;padding:0 20px;border:0;border-radius:20px;background:#17172B;color:#FAFAF8;font:600 15px/1 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;cursor:pointer";
      function finish(why) {
        if (done) return; done = true;
        clearTimeout(tLoad); clearTimeout(tClose); clearTimeout(tHard);
        window.removeEventListener("message", onMsg);
        document.removeEventListener("keydown", onKey);
        if (shown) root.style.overflow = oldOverflow;
        ev(list, "bh-" + (!shown ? "none" : picked ? "picked" : why || "skipped"));
        if (box.parentNode) box.parentNode.removeChild(box);
        try { if (shown && back && back.focus) back.focus({ preventScroll: true }); } catch (e) {}
        resolve(shown);
      }
      function onMsg(e) {
        if (e.origin !== origin || e.source !== fr.contentWindow || !e.data) return;
        if (e.data.type === "beehiiv:recommendations:submitted") picked += Number(e.data.count) || 1;
        else if (e.data.type === "beehiiv:recommendations:closed") finish();
      }
      function onKey(e) { if (e.key === "Escape") finish(); }
      var tLoad = setTimeout(function () { if (!shown) finish(); }, 8000), tClose, tHard;
      fr.onload = function () {
        if (done || shown) return;
        shown = true;
        clearTimeout(tLoad);
        root.style.overflow = "hidden";
        box.style.opacity = "1";
        box.style.pointerEvents = "auto";
        ev(list, "bh-opened");
        try { fr.focus({ preventScroll: true }); } catch (e) {}
        tClose = setTimeout(function () { x.hidden = false; }, 20000);
        tHard = setTimeout(function () { finish(); }, 15 * 60 * 1000);
      };
      x.onclick = function () { finish(); };
      window.addEventListener("message", onMsg);
      document.addEventListener("keydown", onKey);
      fr.src = url + "?email=" + encodeURIComponent(email);
      box.appendChild(fr);
      box.appendChild(x);
      document.body.appendChild(box);
    });
  }

  // Always resolves. Resolves when the window closes, or right away when it will not show.
  function run(list, email, existing) {
    list = list === "life" ? "life" : "tech";
    var cfg = CONFIG[list];
    if (existing || !email || !cfg || !(cfg.src || cfg.embed)) return Promise.resolve(false);
    try { if (sessionStorage.getItem("tum-upscribe-" + list)) return Promise.resolve(false); } catch (e) {}
    if (cfg.embed) {
      try { sessionStorage.setItem("tum-upscribe-" + list, "1"); } catch (e) {}
      return runEmbed(list, cfg.embed, email).catch(function () { return false; });
    }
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
