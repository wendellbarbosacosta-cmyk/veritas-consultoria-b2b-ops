/* Tracker de UTMs e eventos B2B (F3) — dataLayer, GA4 (gtag), Meta Pixel (fbq) e modo demo */
(function () {
  "use strict";

  const UTM_STORAGE_KEY = "veritas_utm_v1";
  const EVENTS_STORAGE_KEY = "veritas_demo_events_v1";
  const MAX_DEMO_EVENTS = 500;

  const EVENTOS_VALIDOS = new Set([
    "page_view",
    "section_view",
    "roi_calculation_run",
    "cta_whatsapp_click",
    "form_start",
    "lead_submit_success",
    "lead_submit_error"
  ]);

  const DEFAULT_UTM = {
    utm_source: "direto",
    utm_medium: "organico",
    utm_campaign: "diagnostico_b2b"
  };

  function limparTexto(valor, maxLen) {
    if (typeof valor !== "string") {
      return "";
    }
    return valor
      .replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>/gi, " ")
      .replace(/<[^>]+>/g, " ")
      .replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/g, "")
      .replace(/\s+/g, " ")
      .trim()
      .slice(0, maxLen);
  }

  function limparUtmValor(valor, padrao) {
    if (typeof valor !== "string" || !valor.trim()) {
      return padrao;
    }
    const norm = valor
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9_-]+/g, "_")
      .replace(/^_+|_+$/g, "");
    return (norm || padrao).slice(0, 64);
  }

  function lerStorage(storage, chave, fallback) {
    try {
      const bruto = storage.getItem(chave);
      return bruto ? JSON.parse(bruto) : fallback;
    } catch (_err) {
      return fallback;
    }
  }

  function gravarStorage(storage, chave, valor) {
    try {
      storage.setItem(chave, JSON.stringify(valor));
    } catch (_err) {
      /* Storage indisponível: segue sem bloquear a navegação. */
    }
  }

  function getUtm() {
    const salvo = lerStorage(window.sessionStorage, UTM_STORAGE_KEY, null);
    const params = new URLSearchParams(window.location.search || "");
    const temQuery =
      params.has("utm_source") || params.has("utm_medium") || params.has("utm_campaign");

    if (!temQuery && salvo && typeof salvo === "object") {
      return {
        utm_source: limparUtmValor(salvo.utm_source, DEFAULT_UTM.utm_source),
        utm_medium: limparUtmValor(salvo.utm_medium, DEFAULT_UTM.utm_medium),
        utm_campaign: limparUtmValor(salvo.utm_campaign, DEFAULT_UTM.utm_campaign)
      };
    }

    const utm = {
      utm_source: limparUtmValor(params.get("utm_source"), DEFAULT_UTM.utm_source),
      utm_medium: limparUtmValor(params.get("utm_medium"), DEFAULT_UTM.utm_medium),
      utm_campaign: limparUtmValor(params.get("utm_campaign"), DEFAULT_UTM.utm_campaign)
    };
    gravarStorage(window.sessionStorage, UTM_STORAGE_KEY, utm);
    return utm;
  }

  function getEvents() {
    const lista = lerStorage(window.localStorage, EVENTS_STORAGE_KEY, []);
    return Array.isArray(lista) ? lista : [];
  }

  function sanitizarMetadata(metadata) {
    const limpo = {};
    if (!metadata || typeof metadata !== "object") {
      return limpo;
    }
    Object.keys(metadata).forEach(function (chave) {
      const k = limparTexto(String(chave), 40);
      if (k) {
        limpo[k] = limparTexto(String(metadata[chave]), 120);
      }
    });
    return limpo;
  }

  function track(eventName, payload) {
    if (!EVENTOS_VALIDOS.has(eventName)) {
      return null;
    }
    const dados = payload && typeof payload === "object" ? payload : {};
    const utm = getUtm();
    const cfg = window.VERITAS_CONFIG || {};
    const pagePath = limparTexto(window.location.pathname || "/", 120) || "/";

    const evento = {
      event_name: eventName,
      timestamp_iso: new Date().toISOString(),
      page_path: pagePath.startsWith("/") ? pagePath : "/" + pagePath,
      section: limparTexto(dados.section || "global", 40) || "global",
      utm_source: utm.utm_source,
      utm_medium: utm.utm_medium,
      utm_campaign: utm.utm_campaign,
      metadata: sanitizarMetadata(dados.metadata)
    };

    window.dataLayer = Array.isArray(window.dataLayer) ? window.dataLayer : [];
    window.dataLayer.push(Object.assign({ event: eventName }, evento));

    if (cfg.GA4_MEASUREMENT_ID && typeof window.gtag === "function") {
      window.gtag("event", eventName, {
        section: evento.section,
        utm_source: evento.utm_source,
        utm_campaign: evento.utm_campaign
      });
    }

    if (cfg.META_PIXEL_ID && typeof window.fbq === "function") {
      window.fbq("trackCustom", eventName, {
        section: evento.section,
        utm_source: evento.utm_source,
        utm_campaign: evento.utm_campaign
      });
    }

    const historico = getEvents();
    historico.push(evento);
    if (historico.length > MAX_DEMO_EVENTS) {
      historico.splice(0, historico.length - MAX_DEMO_EVENTS);
    }
    gravarStorage(window.localStorage, EVENTS_STORAGE_KEY, historico);
    return evento;
  }

  function initObservers() {
    const secoes = ["trilhas", "calculadora-roi", "metodologia", "faq", "diagnostico"];
    if (typeof window.IntersectionObserver === "function") {
      const vistas = new Set();
      const observer = new window.IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            const id = entry.target.id;
            if (entry.isIntersecting && id && !vistas.has(id)) {
              vistas.add(id);
              track("section_view", { section: id });
            }
          });
        },
        { threshold: 0.25 }
      );
      secoes.forEach(function (id) {
        const el = document.getElementById(id);
        if (el) {
          observer.observe(el);
        }
      });
    }

    document.querySelectorAll("[data-cta]").forEach(function (el) {
      el.addEventListener("click", function () {
        const ctaId = el.getAttribute("data-cta") || "cta";
        if (ctaId.indexOf("whatsapp") !== -1) {
          const sec = el.closest("section");
          track("cta_whatsapp_click", {
            section: sec && sec.id ? sec.id : "header",
            metadata: { cta: ctaId }
          });
        }
      });
    });

    const form = document.getElementById("lead-form");
    if (form) {
      let iniciado = false;
      form.addEventListener("focusin", function () {
        if (!iniciado) {
          iniciado = true;
          track("form_start", { section: "diagnostico" });
        }
      });
    }
  }

  window.VeritasTracker = Object.freeze({
    EVENTOS_VALIDOS: Array.from(EVENTOS_VALIDOS),
    UTM_STORAGE_KEY: UTM_STORAGE_KEY,
    EVENTS_STORAGE_KEY: EVENTS_STORAGE_KEY,
    getUtm: getUtm,
    getEvents: getEvents,
    track: track
  });

  document.addEventListener("DOMContentLoaded", function () {
    getUtm();
    track("page_view", { section: "hero" });
    initObservers();
  });
})();
