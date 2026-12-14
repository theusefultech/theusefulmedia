/* Skypane Christmas price ($7/$12) ends 25 Dec; same cutoff as skypane/skypane.js */
(function () {
  "use strict";

  var AFTER_XMAS = Date.now() >= Date.UTC(2026, 11, 26, 7, 59);
  if (AFTER_XMAS) {
    document.addEventListener("DOMContentLoaded", function () {
      document.querySelectorAll("[data-after]").forEach(function (el) {
        el.innerHTML = el.getAttribute("data-after");
      });
    });
  }

  var GIFTS = {
    skypane: {
      title: "Skypane for Mac",
      price: AFTER_XMAS ? "$9" : "$7",
      url: "https://theusefultech.gumroad.com/l/dztpx?wanted=true",
      hintLine: "Live rain and snow on my Mac desktop. Takes 30 seconds to send.",
      redeem: "Check your email from Gumroad for your Skypane download link and license key."
    },
    challenge: {
      title: "The Useful Reading Challenge 2027",
      price: "$29",
      url: "https://theusefultech.gumroad.com/l/reading-challenge-2027/EARLYBIRD?wanted=true",
      hintLine: "12 monthly problems, 36 nonfiction books, and an interactive 2027 tracker ($29 before Jan 1).",
      redeem: "Open the Gumroad receipt and paste your key at theusefulmedia.com/library/challenge/tracker/."
    },
    planner: {
      title: "2027 Craft Life Planner",
      price: "$39",
      url: "https://theusefultech.gumroad.com/l/2027-life-planner?wanted=true",
      hintLine: "A complete 2027 life and habit system built natively for Craft ($39 before Jan 1).",
      redeem: "Open your Gumroad gift email and tap the Craft link to duplicate it into your space."
    },
    everything: {
      title: "The Useful Tech Everything Bundle",
      price: "$149",
      url: "https://theusefultech.gumroad.com/l/bdezhud?wanted=true",
      hintLine: "All 29 Mac, iPhone, Craft, and Claude playbooks in 1 instant download.",
      redeem: "Open your Gumroad gift email to access all 29 guides and templates right away."
    },
    setapp: {
      title: "Setapp Gift Card (250+ Mac & iOS Apps)",
      price: "1, 3, or 12 mo",
      url: "https://setapp.sjv.io/KjB53v?u=https%3A%2F%2Fsetapp.com%2Fgift-cards",
      hintLine: "250+ Mac and iOS apps (CleanShot X, Bartender, Paste, Yoink) on 1 gift card.",
      redeem: "Check your email from Setapp and tap Activate Membership to install 250+ Mac and iOS apps."
    }
  };

  /* Pause autoplay video when user prefers reduced motion */
  var videoEl = document.getElementById("skypaneVideo");
  if (videoEl && window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    videoEl.removeAttribute("autoplay");
    videoEl.pause();
  }

  /* Studio controls */
  var mode = "wrap";
  var tabWrap = document.getElementById("tabWrap");
  var tabHint = document.getElementById("tabHint");
  var wrapControls = document.getElementById("wrapControls");
  var hintControls = document.getElementById("hintControls");
  var studioStatus = document.getElementById("studioStatus");

  var toInput = document.getElementById("cardTo");
  var fromInput = document.getElementById("cardFrom");
  var giftSelect = document.getElementById("cardGift");
  var noteInput = document.getElementById("cardNote");

  var hintName = document.getElementById("hintName");
  var hintGift = document.getElementById("hintGift");

  var previewEdition = document.getElementById("previewEdition");
  var previewForWrap = document.getElementById("previewForWrap");
  var previewGift = document.getElementById("previewGift");
  var previewNote = document.getElementById("previewNote");
  var previewFrom = document.getElementById("previewFrom");

  var printTo = document.getElementById("printTo");
  var printFrom = document.getElementById("printFrom");
  var printGift = document.getElementById("printGift");
  var printNote = document.getElementById("printNote");
  var printRedeem = document.getElementById("printRedeem");

  function setStatus(msg) {
    if (!studioStatus) return;
    studioStatus.textContent = msg;
    clearTimeout(setStatus._t);
    setStatus._t = setTimeout(function () { studioStatus.textContent = ""; }, 3500);
  }

  function markDone(btn) {
    if (!btn || !btn.classList || !btn.classList.contains("gp-btn")) return;
    var label = btn.getAttribute("data-label") || btn.textContent;
    btn.setAttribute("data-label", label);
    btn.textContent = "Copied";
    btn.classList.add("is-done");
    clearTimeout(btn._done);
    btn._done = setTimeout(function () { btn.textContent = label; btn.classList.remove("is-done"); }, 1600);
  }

  function copyText(str, okMsg, btn) {
    btn = btn || document.activeElement;
    var done = function () { setStatus(okMsg); markDone(btn); };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(str).then(done, function () {
        fallbackCopy(str, done);
      });
    } else {
      fallbackCopy(str, done);
    }
  }

  function fallbackCopy(str, done) {
    var ta = document.createElement("textarea");
    ta.value = str;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); done(); } catch (e) { setStatus("Ready to share."); }
    document.body.removeChild(ta);
  }

  function encodePayload(obj) {
    var bytes = new TextEncoder().encode(JSON.stringify(obj));
    var bin = "";
    bytes.forEach(function (b) { bin += String.fromCharCode(b); });
    return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }

  function decodePayload(str) {
    try {
      var b64 = str.replace(/-/g, "+").replace(/_/g, "/");
      while (b64.length % 4) b64 += "=";
      var bin = atob(b64);
      var bytes = new Uint8Array(bin.length);
      for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      return JSON.parse(new TextDecoder().decode(bytes));
    } catch (e) {
      return null;
    }
  }

  function updateCard() {
    if (mode === "hint") {
      var hk = hintGift ? hintGift.value : "skypane";
      var hg = GIFTS[hk] || GIFTS.skypane;
      var who = hintName && hintName.value.trim() ? hintName.value.trim() : "Alex";
      if (previewEdition) previewEdition.textContent = "Subtle Hint";
      if (previewForWrap) previewForWrap.innerHTML = "From <b>" + escapeHtml(who) + "</b>";
      if (previewGift) previewGift.textContent = hg.title + " (" + hg.price + ")";
      if (previewNote) previewNote.textContent = hg.hintLine;
      if (previewFrom) previewFrom.textContent = "No shipping needed";
      return;
    }

    var key = giftSelect ? giftSelect.value : "skypane";
    var g = GIFTS[key] || GIFTS.skypane;
    var toVal = toInput && toInput.value.trim() ? toInput.value.trim() : "Your favorite Apple fan";
    var fromVal = fromInput && fromInput.value.trim() ? fromInput.value.trim() : "You";
    var noteVal = noteInput && noteInput.value.trim()
      ? noteInput.value.trim()
      : "No shipping boxes this year. Open this today on your Mac or iPhone.";

    inkPass();
    if (previewEdition) previewEdition.textContent = "Instant Gift Pass";
    if (previewForWrap) previewForWrap.innerHTML = "For <b>" + escapeHtml(toVal) + "</b>";
    if (previewGift) previewGift.textContent = g.title;
    if (previewNote) previewNote.textContent = noteVal;
    if (previewFrom) previewFrom.textContent = "From " + fromVal;

    if (printTo) printTo.textContent = toVal;
    if (printFrom) printFrom.textContent = fromVal;
    if (printGift) printGift.textContent = g.title + " (" + g.price + ")";
    if (printNote) printNote.textContent = noteVal;
    if (printRedeem) printRedeem.textContent = g.redeem;
  }

  function inkPass() {
    var pass = document.querySelector(".gp-pass");
    if (!pass || !inkPass.ready) return;
    pass.classList.remove("is-ink"); void pass.offsetWidth; pass.classList.add("is-ink");
  }
  setTimeout(function () { inkPass.ready = true; }, 600);

  /* Pass card tilts toward the pointer (mouse only) */
  var passEl = document.querySelector(".gp-pass");
  if (passEl && window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)").matches) {
    passEl.addEventListener("pointermove", function (e) {
      var r = passEl.getBoundingClientRect();
      passEl.style.setProperty("--ry", (((e.clientX - r.left) / r.width - 0.5) * 6).toFixed(2) + "deg");
      passEl.style.setProperty("--rx", ((0.5 - (e.clientY - r.top) / r.height) * 6).toFixed(2) + "deg");
    });
    passEl.addEventListener("pointerleave", function () { passEl.style.setProperty("--rx", "0deg"); passEl.style.setProperty("--ry", "0deg"); });
  }

  function escapeHtml(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function switchMode(nextMode, giftKey) {
    mode = nextMode;
    if (tabWrap) tabWrap.setAttribute("aria-selected", String(mode === "wrap"));
    if (tabHint) tabHint.setAttribute("aria-selected", String(mode === "hint"));
    if (wrapControls) wrapControls.hidden = mode !== "wrap";
    if (hintControls) hintControls.hidden = mode !== "hint";
    if (giftKey && GIFTS[giftKey]) {
      if (giftSelect) giftSelect.value = giftKey;
      if (hintGift) hintGift.value = giftKey;
    }
    updateCard();
  }

  if (tabWrap) tabWrap.addEventListener("click", function () { switchMode("wrap"); });
  if (tabHint) tabHint.addEventListener("click", function () { switchMode("hint"); });

  [toInput, fromInput, giftSelect, noteInput, hintName, hintGift].forEach(function (el) {
    if (!el) return;
    el.addEventListener("input", updateCard);
    el.addEventListener("change", updateCard);
  });

  document.querySelectorAll("[data-open-hint]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var key = btn.getAttribute("data-open-hint") || "skypane";
      switchMode("hint", key);
      var studio = document.getElementById("cardStudio");
      if (studio) studio.scrollIntoView({ behavior: "smooth", block: "center" });
      if (hintName) hintName.focus();
    });
  });

  /* Action 1: Copy Tap-to-Unwrap Link */
  var copyUnwrapBtn = document.getElementById("copyUnwrapBtn");
  if (copyUnwrapBtn) {
    copyUnwrapBtn.addEventListener("click", function () {
      var key = giftSelect ? giftSelect.value : "skypane";
      var payload = {
        g: key,
        t: toInput && toInput.value.trim() ? toInput.value.trim().slice(0, 40) : "You",
        f: fromInput && fromInput.value.trim() ? fromInput.value.trim().slice(0, 40) : "A friend",
        n: noteInput && noteInput.value.trim() ? noteInput.value.trim().slice(0, 120) : "Open this today on your Apple setup."
      };
      var url = "https://theusefulmedia.com/gift/#unwrap=" + encodePayload(payload);
      copyText(url, "Copied live Tap-to-Unwrap link. Paste it in iMessage or WhatsApp.", copyUnwrapBtn);
    });
  }

  /* Action 2: Download Retina PNG Gift Pass for iMessage / WhatsApp */
  var savePngBtn = document.getElementById("savePngBtn");
  if (savePngBtn) {
    savePngBtn.addEventListener("click", function () {
      var key = giftSelect ? giftSelect.value : "skypane";
      var g = GIFTS[key] || GIFTS.skypane;
      var toVal = toInput && toInput.value.trim() ? toInput.value.trim() : "Your favorite Apple fan";
      var fromVal = fromInput && fromInput.value.trim() ? fromInput.value.trim() : "You";
      var noteVal = noteInput && noteInput.value.trim()
        ? noteInput.value.trim()
        : "No shipping boxes this year. Open this today on your Mac or iPhone.";

      var c = document.createElement("canvas");
      c.width = 1200;
      c.height = 675;
      var ctx = c.getContext("2d");

      ctx.fillStyle = "#111116";
      ctx.fillRect(0, 0, 1200, 675);

      ctx.strokeStyle = "rgba(255,255,255,0.14)";
      ctx.lineWidth = 3;
      ctx.strokeRect(36, 36, 1128, 603);

      ctx.fillStyle = "#5638E6";
      ctx.fillRect(88, 84, 44, 44);
      ctx.fillStyle = "#FFFFFF";
      ctx.font = "700 26px -apple-system, BlinkMacSystemFont, sans-serif";
      ctx.fillText("The Useful Media Co", 150, 115);

      ctx.fillStyle = "#C4B5FF";
      ctx.font = "700 22px -apple-system, BlinkMacSystemFont, sans-serif";
      ctx.textAlign = "right";
      ctx.fillText("Instant Digital Gift", 1112, 114);
      ctx.textAlign = "left";

      ctx.fillStyle = "#A9A8BF";
      ctx.font = "400 26px -apple-system, BlinkMacSystemFont, sans-serif";
      ctx.fillText("For " + toVal, 88, 224);

      ctx.fillStyle = "#FFFFFF";
      ctx.font = "700 54px -apple-system, BlinkMacSystemFont, sans-serif";
      ctx.fillText(g.title, 88, 302);

      ctx.fillStyle = "#D2D1E3";
      ctx.font = "400 28px -apple-system, BlinkMacSystemFont, sans-serif";
      wrapCanvasText(ctx, noteVal, 88, 376, 1020, 40);

      ctx.strokeStyle = "rgba(255,255,255,0.14)";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(88, 534);
      ctx.lineTo(1112, 534);
      ctx.stroke();

      ctx.fillStyle = "#FFFFFF";
      ctx.font = "700 24px -apple-system, BlinkMacSystemFont, sans-serif";
      ctx.fillText("From " + fromVal, 88, 584);

      ctx.fillStyle = "#A9A8BF";
      ctx.font = "400 22px -apple-system, BlinkMacSystemFont, sans-serif";
      ctx.textAlign = "right";
      ctx.fillText("theusefulmedia.com/gift", 1112, 584);

      var a = document.createElement("a");
      a.download = "apple-gift-pass.png";
      a.href = c.toDataURL("image/png");
      a.click();
      setStatus("Saved iMessage gift card PNG.");
    });
  }

  function wrapCanvasText(ctx, text, x, y, maxW, lineH) {
    var words = text.split(/\s+/);
    var line = "";
    var row = 0;
    for (var i = 0; i < words.length; i++) {
      var test = line ? line + " " + words[i] : words[i];
      if (ctx.measureText(test).width > maxW && line) {
        ctx.fillText(line, x, y + row * lineH);
        line = words[i];
        row++;
        if (row >= 3) break;
      } else {
        line = test;
      }
    }
    if (line && row < 3) ctx.fillText(line, x, y + row * lineH);
  }

  /* Action 3: Print personalized card */
  var printBtn = document.getElementById("printCardBtn");
  if (printBtn) {
    printBtn.addEventListener("click", function () {
      switchMode("wrap");
      window.print();
    });
  }

  /* Action 4: Copy Subtle Hint Link + Message */
  var copyHintBtn = document.getElementById("copyHintBtn");
  if (copyHintBtn) {
    copyHintBtn.addEventListener("click", function () {
      var hk = hintGift ? hintGift.value : "skypane";
      var hg = GIFTS[hk] || GIFTS.skypane;
      var who = hintName && hintName.value.trim() ? hintName.value.trim().slice(0, 32) : "";
      var url = "https://theusefulmedia.com/gift/?hint=" + encodeURIComponent(hk) + (who ? "&from=" + encodeURIComponent(who) : "");
      var msg = "Zero shipping needed, just dropping a subtle hint for my Apple setup (" + hg.title + ", " + hg.price + "): " + url;
      copyText(msg, "Copied hint message + personal link. Paste it in any chat.", copyHintBtn);
    });
  }

  /* Render incoming Viral Spotlight (?hint=... or #unwrap=...) */
  var spotlight = document.getElementById("viralSpotlight");
  var spotLabel = document.getElementById("spotLabel");
  var spotTitle = document.getElementById("spotTitle");
  var spotSub = document.getElementById("spotSub");
  var spotActs = document.getElementById("spotActs");
  var unwrapBox = document.getElementById("unwrapBox");

  function initIncomingMode() {
    if (!spotlight) return;
    var hash = window.location.hash || "";
    if (hash.indexOf("#unwrap=") === 0) {
      var data = decodePayload(hash.slice(8));
      if (data && GIFTS[data.g]) {
        var ug = GIFTS[data.g];
        spotlight.hidden = false;
        spotLabel.textContent = "Instant Digital Gift · From " + (data.f || "a friend");
        spotTitle.textContent = "Hi " + (data.t || "there") + ", you have a gift waiting.";
        spotSub.textContent = "Tap the button below to reveal what " + (data.f || "they") + " picked for your Apple setup.";
        spotActs.innerHTML = '<button class="gp-btn primary" type="button" id="openUnwrapBtn">Tap to unwrap your gift</button>';
        var openBtn = document.getElementById("openUnwrapBtn");
        openBtn.addEventListener("click", function () {
          openBtn.hidden = true;
          unwrapBox.hidden = false;
          unwrapBox.innerHTML =
            "<h3>" + escapeHtml(ug.title) + "</h3>" +
            "<p>" + escapeHtml(data.n || "") + "</p>" +
            "<p><b>How to open it:</b> " + escapeHtml(ug.redeem) + "</p>";
        });
        return;
      }
    }

    var params = new URLSearchParams(window.location.search);
    var hintKey = params.get("hint");
    var fromWho = (params.get("from") || "").trim().slice(0, 32);
    if (hintKey && GIFTS[hintKey]) {
      var hg = GIFTS[hintKey];
      spotlight.hidden = false;
      spotLabel.textContent = "Subtle Gift Hint";
      spotTitle.textContent = (fromWho ? fromWho + " hinted they want " : "Someone hinted they want ") + hg.title + ".";
      spotSub.textContent = hg.hintLine + " Instant email delivery, zero shipping wait.";
      var isPartner = hintKey === "setapp";
      spotActs.innerHTML =
        '<a class="gp-btn primary" href="' + hg.url + '" target="_blank" rel="' + (isPartner ? "noopener sponsored" : "noopener") + '">Gift ' + escapeHtml(hg.title) + " (" + escapeHtml(hg.price) + ')</a>' +
        '<a class="gp-btn dark-ghost" href="#gifts">See all 5 gifts</a>';
      var card = document.querySelector('[data-gift-item="' + hintKey + '"]');
      if (card) card.classList.add("is-match");
    }
  }

  updateCard();
  initIncomingMode();
})();
