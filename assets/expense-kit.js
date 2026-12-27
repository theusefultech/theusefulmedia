(function () {
  "use strict";

  var ITEMS = {
    "everything-bundle": {
      name: "The Useful Tech Everything Bundle",
      price: "$149 one-time",
      url: "https://theusefulmedia.com/products/",
      category: "AI workflow training & Mac productivity library (39 guides)",
      outcome: "covers Claude Code, Claude Cowork automations, Mac power-user workflows, and prompt systems I can apply immediately in daily work"
    },
    "useful-studio": {
      name: "Useful Studio",
      price: "$79 one-time",
      url: "https://theusefulmedia.com/studio/",
      category: "Video production software license for Mac",
      outcome: "renders branded product demos, launch clips, and explainers locally in minutes with zero monthly per-video fees"
    },
    "useful-studio-pro": {
      name: "Useful Studio Pro",
      price: "$349 one-time",
      url: "https://theusefulmedia.com/studio/#pricing",
      category: "Commercial video production software license for Mac",
      outcome: "includes commercial rights, App Store preview videos, and blog-to-video pipelines with zero ongoing subscription fees"
    },
    "team-5": {
      name: "Claude at Work: Team Kit (up to 5 seats)",
      price: "$149 per year",
      url: "https://theusefulmedia.com/team/",
      category: "Team AI training & rollout license (5 people)",
      outcome: "gives our team of up to 5 a 5-day rollout plan, 3 Claude playbooks, 10 ready automations, and shared workflow templates so everyone ships automations by Friday"
    },
    "team-15": {
      name: "Claude at Work: Team Kit (up to 15 seats)",
      price: "$349 per year",
      url: "https://theusefulmedia.com/team/",
      category: "Team AI training & rollout license (15 people)",
      outcome: "equips up to 15 people with a 5-day Claude rollout plan, 3 playbooks, 10 ready automations, and shared workflow templates (~$23 per person a year)"
    },
    "team-50": {
      name: "Claude at Work: Team Kit (up to 50 seats)",
      price: "$799 per year",
      url: "https://theusefulmedia.com/team/",
      category: "Company-wide AI training & rollout license (50 people)",
      outcome: "equips up to 50 people with a 5-day Claude rollout plan, 3 playbooks, 10 ready automations, and shared workflow templates (~$16 per person a year)"
    },
    "claude-code-playbook": {
      name: "The Claude Code Playbook for Non-Developers",
      price: "$49 one-time",
      url: "https://theusefultech.gumroad.com/l/claude-code-playbook",
      category: "Professional AI workflow guide",
      outcome: "shows step-by-step how to build internal dashboards, reports, and automated workflows in Claude Code without engineering help"
    },
    "claude-app-playbook": {
      name: "The Claude App Playbook",
      price: "$49 one-time",
      url: "https://theusefultech.gumroad.com/l/claude-app-playbook",
      category: "Professional iOS & AI prototyping guide",
      outcome: "provides a repeatable workflow for building and shipping working Apple prototypes and internal tools with Claude"
    },
    "claude-automations": {
      name: "Claude Automations Starter Pack",
      price: "$29 one-time",
      url: "https://theusefultech.gumroad.com/l/lyezli",
      category: "Ready-to-run AI workflow pack (10 automations)",
      outcome: "includes 10 tested Mac and cloud automations for inbox triage, summaries, and weekly reporting"
    },
    "creator-pulse-single": {
      name: "Apple Creator Pulse (Issue #01 Single Dossier)",
      price: "$199 one-time",
      url: "https://theusefulmedia.com/creator-pulse/",
      category: "Creator & sponsorship market intelligence report",
      outcome: "maps 317 Apple creators, 40 active Q4 sponsorships, and Q1 flat-rate ceilings in 1 offline dashboard, PDF, and 4 CSVs for Q1 campaign planning"
    },
    "creator-pulse-monthly": {
      name: "Apple Creator Pulse (Founding Monthly Seat)",
      price: "$299 per month",
      url: "https://theusefulmedia.com/creator-pulse/#pricing",
      category: "Monthly creator & sponsor intelligence subscription",
      outcome: "delivers refreshed Apple creator setups, active sponsor deals, and Q1 outreach data every month for our growth team"
    }
  };

  function buildEmail(key) {
    var item = ITEMS[key] || ITEMS["everything-bundle"];
    var subject = "Approval request: " + item.name + " (" + item.price + ") via learning/software budget";
    var body = [
      "Hi [Manager name],",
      "",
      "I would like to expense " + item.name + " (" + item.price + ") using my learning and software stipend.",
      "",
      "Why it helps my work: it is a " + item.category + " that " + item.outcome + ".",
      "",
      "Details: " + item.url,
      "Receipt: Checkout provides an instant itemized PDF business receipt from The Useful Media Co (with a field for our company name and tax/VAT ID), or a formal PayPal invoice if finance prefers.",
      "",
      "Does this look good to expense?",
      "",
      "Thanks,",
      "Your name"
    ].join("\n");
    return { subject: subject, body: body, full: "Subject: " + subject + "\n\n" + body };
  }

  function copyText(text, onDone) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { onDone(true); }).catch(function () { fallbackCopy(text, onDone); });
    } else {
      fallbackCopy(text, onDone);
    }
  }

  function fallbackCopy(text, onDone) {
    try {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      onDone(true);
    } catch (e) {
      onDone(false);
    }
  }

  function showToast(msg) {
    var toast = document.querySelector(".toast");
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add("is-on");
    clearTimeout(window.__exToastTimer);
    window.__exToastTimer = setTimeout(function () { toast.classList.remove("is-on"); }, 2600);
  }

  function initWidget(root) {
    var select = root.querySelector("[data-ex-select]");
    var copyBtn = root.querySelector("[data-ex-copy]");
    var toggleBtn = root.querySelector("[data-ex-toggle]");
    var preview = root.querySelector("[data-ex-preview]");
    var subEl = root.querySelector("[data-ex-subject]");
    var bodyEl = root.querySelector("[data-ex-body]");

    function currentKey() {
      if (select) return select.value;
      return root.getAttribute("data-ex-key") || "everything-bundle";
    }

    function render() {
      var em = buildEmail(currentKey());
      if (subEl) subEl.textContent = "Subject: " + em.subject;
      if (bodyEl) bodyEl.textContent = em.body;
    }

    if (select) {
      select.addEventListener("change", render);
    }

    // Sync automatically with /team/ seat tier switcher if present
    if (root.hasAttribute("data-ex-sync-team")) {
      document.querySelectorAll(".seg button[data-tier]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var map = { team: "team-5", studio: "team-15", company: "team-50" };
          var next = map[btn.getAttribute("data-tier")] || "team-5";
          root.setAttribute("data-ex-key", next);
          render();
        });
      });
    }

    if (copyBtn) {
      copyBtn.addEventListener("click", function () {
        var em = buildEmail(currentKey());
        var original = copyBtn.getAttribute("data-label") || copyBtn.textContent;
        copyBtn.setAttribute("data-label", original);
        copyText(em.full, function (ok) {
          copyBtn.textContent = ok ? "Copied manager email" : "Preview opened below";
          if (!ok && preview) preview.hidden = false;
          showToast("Manager approval email copied");
          setTimeout(function () { copyBtn.textContent = original; }, 2200);
        });
      });
    }

    if (toggleBtn && preview) {
      toggleBtn.addEventListener("click", function () {
        var open = !preview.hidden;
        preview.hidden = open;
        toggleBtn.setAttribute("aria-expanded", String(!open));
        toggleBtn.textContent = open ? "Preview email" : "Hide email";
      });
    }

    render();
  }

  window.UsefulExpenseKit = { buildEmail: buildEmail, items: ITEMS };

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-expense-widget]").forEach(initWidget);
  });
})();
