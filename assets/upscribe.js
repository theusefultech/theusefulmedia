/* The Useful Media Co: newsletter picks after a new signup (Raja "A", 10 Dec 2026).
   1 Jan 2027 (L-101, Raja "A" 16:24 IST): SparkLoop is closed. Tech shows Beehiiv's own picks window. Life shows none
   (its Beehiiv site has no embeddable window). An empty list entry means no window and nothing else changes.
   Beehiiv window: an iframe of /recommendations/embed on our newsletter domain (it allows any site to frame it).
   It posts beehiiv:recommendations:submitted {count} and :closed. A Close button of ours appears after 20 s, so a page that
   fails inside the frame can never trap a reader. Counts: tech-bh-opened, -picked, -skipped, -none.
   How it works:
   - Nothing loads until a NEW reader has already been added to Beehiiv by our useful-signup Worker.
   - Then Beehiiv's window opens over the page. The reader stays on the same page. Already-subscribed readers never see it.
   Fail-safes: window not loaded in 8 s, or any error: the page carries on exactly as before. Hard stop after 15 minutes.
   Counts (no email, nothing personal): tumEv("upscribe", "<list>-<step>"). */
(function () {
  "use strict";
  var CONFIG = {
    tech: { embed: "https://newsletter.theusefultech.com/recommendations/embed" }
  };

  function ev(list, step) {
    try { if (window.tumEv) window.tumEv("upscribe", list + "-" + step); } catch (e) {}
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
    if (existing || !email || !cfg || !cfg.embed) return Promise.resolve(false);
    try { if (sessionStorage.getItem("tum-upscribe-" + list)) return Promise.resolve(false); } catch (e) {}
    try { sessionStorage.setItem("tum-upscribe-" + list, "1"); } catch (e) {}
    return runEmbed(list, cfg.embed, email).catch(function () { return false; });
  }

  window.TUMUpscribe = { run: run, config: CONFIG };
})();
