/* Interações acessíveis da Landing Page B2B (F2) — somente DOM seguro, zero HTML dinâmico */
(function () {
  "use strict";

  const TRILHAS_CONFIG = {
    "Diagnóstico & Governança Comercial": {
      investimento: 12000,
      eficiencia: 30
    },
    "Automação de Processos & CRM (n8n/IA)": {
      investimento: 24000,
      eficiencia: 45
    },
    "Reestruturação de Margem & BI Executivo": {
      investimento: 42000,
      eficiencia: 55
    }
  };

  function initMenuMobile() {
    const toggle = document.querySelector(".menu-toggle");
    const nav = document.getElementById("nav-principal");
    if (!toggle || !nav) {
      return;
    }

    toggle.addEventListener("click", function () {
      const expanded = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!expanded));
      nav.classList.toggle("is-open", !expanded);
    });

    nav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
      });
    });
  }

  function initFaqAccordion() {
    document.querySelectorAll(".faq-trigger").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const expanded = btn.getAttribute("aria-expanded") === "true";
        const panelId = btn.getAttribute("aria-controls");
        const panel = panelId ? document.getElementById(panelId) : null;
        const icon = btn.querySelector(".faq-icon");

        btn.setAttribute("aria-expanded", String(!expanded));
        if (panel) {
          panel.hidden = expanded;
        }
        if (icon) {
          icon.textContent = expanded ? "+" : "−";
        }
      });
    });
  }

  function initTrilhaPreselect() {
    const roiTrilha = document.getElementById("roi-trilha");
    const roiInvestimento = document.getElementById("roi-investimento");
    const roiEficiencia = document.getElementById("roi-eficiencia");
    const leadTrilha = document.getElementById("lead-trilha");

    document.querySelectorAll("[data-select-trilha]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const chosen = btn.getAttribute("data-select-trilha") || "";
        const cfg = TRILHAS_CONFIG[chosen];
        if (!cfg) {
          return;
        }
        if (roiTrilha) {
          roiTrilha.value = chosen;
        }
        if (roiInvestimento) {
          roiInvestimento.value = String(cfg.investimento);
        }
        if (roiEficiencia) {
          roiEficiencia.value = String(cfg.eficiencia);
        }
        if (leadTrilha) {
          leadTrilha.value = chosen;
        }
        if (
          window.VeritasRoiCalculator &&
          typeof window.VeritasRoiCalculator.recalcular === "function"
        ) {
          window.VeritasRoiCalculator.recalcular(true);
        }
        const roiSection = document.getElementById("calculadora-roi");
        if (roiSection) {
          roiSection.scrollIntoView({ behavior: "smooth" });
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initMenuMobile();
    initFaqAccordion();
    initTrilhaPreselect();
  });
})();
