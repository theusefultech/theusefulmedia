/* Skypane Christmas price ($7/$12) ends 25 Dec; same cutoff as skypane/skypane.js */
(function(){ if (Date.now() >= Date.UTC(2026, 11, 26, 7, 59)) document.addEventListener('DOMContentLoaded', function(){ document.querySelectorAll('[data-after]').forEach(function(e){ e.innerHTML = e.getAttribute('data-after'); }); }); })();
(function () {
  "use strict";

  var GIFTS = {
    skypane: {
      title: "Skypane for Mac",
      price: (Date.now() >= Date.UTC(2026, 11, 26, 7, 59)) ? "$9 (1 Mac)" : "$7 (1 Mac)",
      redeem: "Check your email from Gumroad for your Skypane download link and license key."
    },
    challenge: {
      title: "The Useful Reading Challenge 2027",
      price: "$29 until Dec 31",
      redeem: "Open the forwarded Gumroad receipt and paste your key at theusefulmedia.com/library/challenge/tracker/."
    },
    planner: {
      title: "2027 Craft Life Planner",
      price: "$39 until Dec 31",
      redeem: "Open your Gumroad gift email and tap the Craft template link to duplicate it into your space."
    },
    everything: {
      title: "The Useful Tech Everything Bundle",
      price: "$149 (29 guides)",
      redeem: "Open your Gumroad gift email to access all 29 Apple, Craft, and Claude guides immediately."
    },
    setapp: {
      title: "Setapp Gift Card (250+ Mac & iOS Apps)",
      price: "1, 3, or 12 months",
      redeem: "Check your email from Setapp and tap Activate Membership to install 250+ Mac and iOS apps."
    }
  };

  var MATCH_MAP = {
    any: "skypane",
    mac: "setapp",
    reader: "challenge",
    power: "everything"
  };

  var toInput = document.getElementById("cardTo");
  var fromInput = document.getElementById("cardFrom");
  var giftSelect = document.getElementById("cardGift");
  var noteInput = document.getElementById("cardNote");

  var previewTo = document.getElementById("previewTo");
  var previewGift = document.getElementById("previewGift");
  var previewNote = document.getElementById("previewNote");
  var previewFrom = document.getElementById("previewFrom");

  var printTo = document.getElementById("printTo");
  var printFrom = document.getElementById("printFrom");
  var printGift = document.getElementById("printGift");
  var printNote = document.getElementById("printNote");
  var printRedeem = document.getElementById("printRedeem");

  var printBtn = document.getElementById("printCardBtn");
  var matchSeg = document.getElementById("matchSeg");
  var items = Array.prototype.slice.call(document.querySelectorAll("[data-gift-item]"));

  function updateCard() {
    var key = giftSelect ? giftSelect.value : "skypane";
    var g = GIFTS[key] || GIFTS.skypane;
    var toVal = toInput && toInput.value.trim() ? toInput.value.trim() : "Your favorite Apple fan";
    var fromVal = fromInput && fromInput.value.trim() ? fromInput.value.trim() : "You";
    var noteVal = noteInput && noteInput.value.trim()
      ? noteInput.value.trim()
      : "No shipping boxes this year. Open this today on your Mac or iPhone.";

    if (previewTo) previewTo.textContent = toVal;
    if (previewGift) previewGift.textContent = g.title;
    if (previewNote) previewNote.textContent = noteVal;
    if (previewFrom) previewFrom.textContent = "From " + fromVal;

    if (printTo) printTo.textContent = toVal;
    if (printFrom) printFrom.textContent = fromVal;
    if (printGift) printGift.textContent = g.title + " (" + g.price + ")";
    if (printNote) printNote.textContent = noteVal;
    if (printRedeem) printRedeem.textContent = g.redeem;
  }

  function highlightGift(key, shouldScroll) {
    items.forEach(function (el) {
      el.classList.toggle("is-match", el.getAttribute("data-gift-item") === key);
    });
    if (giftSelect && GIFTS[key]) {
      giftSelect.value = key;
      updateCard();
    }
    if (shouldScroll) {
      var target = document.querySelector('[data-gift-item="' + key + '"]');
      if (target) target.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }

  [toInput, fromInput, giftSelect, noteInput].forEach(function (el) {
    if (!el) return;
    el.addEventListener("input", updateCard);
    el.addEventListener("change", updateCard);
  });

  if (matchSeg) {
    matchSeg.addEventListener("click", function (e) {
      var btn = e.target.closest("button[data-match]");
      if (!btn) return;
      matchSeg.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b === btn));
      });
      var m = btn.getAttribute("data-match");
      highlightGift(MATCH_MAP[m] || "skypane", false);
    });
  }

  document.querySelectorAll("[data-load-card]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var key = btn.getAttribute("data-load-card");
      highlightGift(key, false);
      var studio = document.getElementById("cardStudio");
      if (studio) studio.scrollIntoView({ behavior: "smooth", block: "center" });
      if (toInput) toInput.focus();
    });
  });

  if (printBtn) {
    printBtn.addEventListener("click", function () {
      updateCard();
      window.print();
    });
  }

  updateCard();
})();
