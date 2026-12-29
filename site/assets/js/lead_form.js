/* Formulário B2B LGPD, sanitização anti-XSS, SHA-256 (FIPS 180-4) e webhooks (F3) */
(function () {
  "use strict";

  const LEADS_STORAGE_KEY = "veritas_demo_leads_v1";
  const MAX_DEMO_LEADS = 200;
  const WEBHOOK_TIMEOUT_MS = 8000;
  const DEMO_SALT_FALLBACK = "veritas-demo-local-salt";

  const TRILHAS_PIPELINE = {
    "Diagnóstico & Governança Comercial": 12000,
    "Automação de Processos & CRM (n8n/IA)": 24000,
    "Reestruturação de Margem & BI Executivo": 42000
  };

  const PORTES_EMPRESA_VALIDOS = new Set([
    "10 a 30 colaboradores",
    "31 a 80 colaboradores",
    "81 a 200 colaboradores",
    "Acima de 200 colaboradores"
  ]);

  function sanitizarTexto(valor, maxLen) {
    if (typeof valor !== "string") {
      return "";
    }
    const limite = typeof maxLen === "number" ? maxLen : 500;
    return valor
      .replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>/gi, " ")
      .replace(/<[^>]+>/g, " ")
      .replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/g, "")
      .replace(/\s+/g, " ")
      .trim()
      .slice(0, limite);
  }

  function extrairDigitosTelefone(telefone) {
    if (typeof telefone !== "string") {
      return "";
    }
    let digitos = telefone.replace(/\D+/g, "");
    if ((digitos.length === 12 || digitos.length === 13) && digitos.startsWith("55")) {
      digitos = digitos.slice(2);
    }
    return digitos;
  }

  function mascararWhatsapp(telefone) {
    const digitos = extrairDigitosTelefone(telefone);
    if (digitos.length !== 10 && digitos.length !== 11) {
      throw new Error("Telefone BR inválido.");
    }
    const ddd = digitos.slice(0, 2);
    const sufixo = digitos.slice(-4);
    const mask = digitos.length === 11 ? "*****" : "****";
    return "(" + ddd + ") " + mask + "-" + sufixo;
  }

  function utf8Bytes(str) {
    if (typeof window.TextEncoder === "function") {
      return new window.TextEncoder().encode(str);
    }
    const encoded = unescape(encodeURIComponent(str));
    const bytes = new Uint8Array(encoded.length);
    for (let i = 0; i < encoded.length; i += 1) {
      bytes[i] = encoded.charCodeAt(i);
    }
    return bytes;
  }

  function sha256Fallback(texto) {
    const K = [
      0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
      0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
      0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
      0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
      0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
      0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
      0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
      0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
    ];
    const rotr = function (n, x) {
      return (x >>> n) | (x << (32 - n));
    };
    const bytes = utf8Bytes(texto);
    const bitLen = bytes.length * 8;
    const padLen = Math.ceil((bytes.length + 9) / 64) * 64;
    const buf = new Uint8Array(padLen);
    buf.set(bytes);
    buf[bytes.length] = 0x80;
    const view = new DataView(buf.buffer);
    view.setUint32(padLen - 8, Math.floor(bitLen / 0x100000000), false);
    view.setUint32(padLen - 4, bitLen >>> 0, false);

    let h0 = 0x6a09e667;
    let h1 = 0xbb67ae85;
    let h2 = 0x3c6ef372;
    let h3 = 0xa54ff53a;
    let h4 = 0x510e527f;
    let h5 = 0x9b05688c;
    let h6 = 0x1f83d9ab;
    let h7 = 0x5be0cd19;

    const w = new Uint32Array(64);
    for (let offset = 0; offset < padLen; offset += 64) {
      for (let i = 0; i < 16; i += 1) {
        w[i] = view.getUint32(offset + i * 4, false);
      }
      for (let i = 16; i < 64; i += 1) {
        const s0 = rotr(7, w[i - 15]) ^ rotr(18, w[i - 15]) ^ (w[i - 15] >>> 3);
        const s1 = rotr(17, w[i - 2]) ^ rotr(19, w[i - 2]) ^ (w[i - 2] >>> 10);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
      }
      let a = h0;
      let b = h1;
      let c = h2;
      let d = h3;
      let e = h4;
      let f = h5;
      let g = h6;
      let h = h7;

      for (let i = 0; i < 64; i += 1) {
        const S1 = rotr(6, e) ^ rotr(11, e) ^ rotr(25, e);
        const ch = (e & f) ^ (~e & g);
        const temp1 = (h + S1 + ch + K[i] + w[i]) >>> 0;
        const S0 = rotr(2, a) ^ rotr(13, a) ^ rotr(22, a);
        const maj = (a & b) ^ (a & c) ^ (b & c);
        const temp2 = (S0 + maj) >>> 0;
        h = g;
        g = f;
        f = e;
        e = (d + temp1) >>> 0;
        d = c;
        c = b;
        b = a;
        a = (temp1 + temp2) >>> 0;
      }
      h0 = (h0 + a) >>> 0;
      h1 = (h1 + b) >>> 0;
      h2 = (h2 + c) >>> 0;
      h3 = (h3 + d) >>> 0;
      h4 = (h4 + e) >>> 0;
      h5 = (h5 + f) >>> 0;
      h6 = (h6 + g) >>> 0;
      h7 = (h7 + h) >>> 0;
    }

    return [h0, h1, h2, h3, h4, h5, h6, h7]
      .map(function (v) {
        return v.toString(16).padStart(8, "0");
      })
      .join("");
  }

  async function anonimizarContatoSha256(digitos, salt) {
    const entrada = String(salt || DEMO_SALT_FALLBACK).trim() + ":" + digitos;
    if (
      window.crypto &&
      window.crypto.subtle &&
      typeof window.crypto.subtle.digest === "function"
    ) {
      const digest = await window.crypto.subtle.digest("SHA-256", utf8Bytes(entrada));
      return Array.from(new Uint8Array(digest))
        .map(function (b) {
          return b.toString(16).padStart(2, "0");
        })
        .join("");
    }
    return sha256Fallback(entrada);
  }

  function gerarLeadId() {
    const agora = Date.now().toString(36).toUpperCase();
    const rand = Math.floor(Math.random() * 1296)
      .toString(36)
      .toUpperCase()
      .padStart(2, "0");
    return "VER-" + agora.slice(-6) + rand;
  }

  function getLeadsDemo() {
    try {
      const bruto = window.localStorage.getItem(LEADS_STORAGE_KEY);
      const lista = bruto ? JSON.parse(bruto) : [];
      return Array.isArray(lista) ? lista : [];
    } catch (_err) {
      return [];
    }
  }

  function salvarLeadDemo(registro) {
    try {
      const lista = getLeadsDemo();
      lista.push(registro);
      if (lista.length > MAX_DEMO_LEADS) {
        lista.splice(0, lista.length - MAX_DEMO_LEADS);
      }
      window.localStorage.setItem(LEADS_STORAGE_KEY, JSON.stringify(lista));
    } catch (_err) {
      /* Storage indisponível. */
    }
  }

  function showFeedback(el, message, type) {
    if (!el) {
      return;
    }
    el.textContent = message;
    el.className = "form-feedback is-visible " + (type === "error" ? "is-error" : "is-success");
  }

  async function enviarWebhook(url, payload) {
    if (!url || typeof url !== "string" || !url.startsWith("https://")) {
      return false;
    }
    const controller =
      typeof window.AbortController === "function" ? new window.AbortController() : null;
    const timer = controller
      ? window.setTimeout(function () {
          controller.abort();
        }, WEBHOOK_TIMEOUT_MS)
      : null;

    try {
      const resposta = await window.fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
        signal: controller ? controller.signal : undefined
      });
      return Boolean(resposta && resposta.ok);
    } catch (_err) {
      return false;
    } finally {
      if (timer) {
        window.clearTimeout(timer);
      }
    }
  }

  async function handleSubmit(form, feedback) {
    const tracker = window.VeritasTracker;
    const cfg = window.VERITAS_CONFIG || {};
    const submitBtn = form.querySelector('button[type="submit"]');

    const nome = sanitizarTexto(form.nome.value || "", 100);
    const cargo = sanitizarTexto(form.cargo.value || "", 80);
    const empresa = sanitizarTexto(form.empresa.value || "", 100);
    const digitos = extrairDigitosTelefone(form.whatsapp.value || "");
    const trilha = form.trilha.value || "";
    const porte = form.porte_empresa.value || "";
    const mensagem = sanitizarTexto(form.mensagem.value || "", 500);
    const consentimentoLgpd = form.consentimento_lgpd.checked === true;

    if (nome.length < 2) {
      showFeedback(feedback, "Informe seu nome completo (mínimo 2 caracteres).", "error");
      if (tracker) tracker.track("lead_submit_error", { section: "diagnostico", metadata: { motivo: "nome_invalido" } });
      form.nome.focus();
      return;
    }
    if (cargo.length < 2) {
      showFeedback(feedback, "Informe seu cargo (mínimo 2 caracteres).", "error");
      if (tracker) tracker.track("lead_submit_error", { section: "diagnostico", metadata: { motivo: "cargo_invalido" } });
      form.cargo.focus();
      return;
    }
    if (empresa.length < 2) {
      showFeedback(feedback, "Informe o nome da empresa (mínimo 2 caracteres).", "error");
      if (tracker) tracker.track("lead_submit_error", { section: "diagnostico", metadata: { motivo: "empresa_invalida" } });
      form.empresa.focus();
      return;
    }
    if (digitos.length !== 10 && digitos.length !== 11) {
      showFeedback(feedback, "Informe um WhatsApp válido com DDD (10 ou 11 dígitos).", "error");
      if (tracker) tracker.track("lead_submit_error", { section: "diagnostico", metadata: { motivo: "telefone_invalido" } });
      form.whatsapp.focus();
      return;
    }
    if (!Object.prototype.hasOwnProperty.call(TRILHAS_PIPELINE, trilha)) {
      showFeedback(feedback, "Selecione uma trilha de consultoria válida.", "error");
      if (tracker) tracker.track("lead_submit_error", { section: "diagnostico", metadata: { motivo: "trilha_invalida" } });
      form.trilha.focus();
      return;
    }
    if (!PORTES_EMPRESA_VALIDOS.has(porte)) {
      showFeedback(feedback, "Selecione o porte da empresa.", "error");
      if (tracker) tracker.track("lead_submit_error", { section: "diagnostico", metadata: { motivo: "porte_invalido" } });
      form.porte_empresa.focus();
      return;
    }
    if (consentimentoLgpd !== true) {
      showFeedback(feedback, "Marque o consentimento LGPD para enviar sua solicitação.", "error");
      if (tracker) tracker.track("lead_submit_error", { section: "diagnostico", metadata: { motivo: "sem_lgpd" } });
      form.consentimento_lgpd.focus();
      return;
    }

    if (submitBtn) submitBtn.disabled = true;

    try {
      const utm = tracker
        ? tracker.getUtm()
        : { utm_source: "direto", utm_medium: "organico", utm_campaign: "diagnostico_b2b" };
      const leadId = gerarLeadId();
      const record = {
        lead_id: leadId,
        timestamp_iso: new Date().toISOString(),
        nome: nome,
        cargo: cargo,
        empresa: empresa,
        whatsapp_mascarado: mascararWhatsapp(digitos),
        contato_hash_sha256: await anonimizarContatoSha256(digitos, DEMO_SALT_FALLBACK),
        trilha: trilha,
        pipeline_potencial_brl: TRILHAS_PIPELINE[trilha],
        porte_empresa: porte,
        mensagem: mensagem,
        consentimento_lgpd: true,
        utm_source: utm.utm_source,
        utm_medium: utm.utm_medium,
        utm_campaign: utm.utm_campaign,
        modo_envio: "demo_local"
      };

      const webhookUrl = cfg.N8N_WEBHOOK_URL || cfg.GOOGLE_SHEETS_WEBHOOK_URL || "";
      if (cfg.SITE_ENV === "production" && webhookUrl) {
        const ok = await enviarWebhook(
          webhookUrl,
          Object.assign({}, record, { modo_envio: "webhook_ok" })
        );
        record.modo_envio = ok ? "webhook_ok" : "fallback_local";
      }

      salvarLeadDemo(record);
      if (tracker) {
        tracker.track("lead_submit_success", {
          section: "diagnostico",
          metadata: { trilha: trilha, modo_envio: record.modo_envio }
        });
      }

      const aviso =
        record.modo_envio === "webhook_ok"
          ? "Solicitação enviada para a equipe de diagnóstico."
          : "Registro salvo em modo demo (pronto para Google Sheets / n8n).";
      showFeedback(feedback, "Protocolo " + leadId + " (" + trilha + "): " + aviso, "success");
      form.reset();
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  }

  window.VeritasLeadForm = Object.freeze({
    LEADS_STORAGE_KEY: LEADS_STORAGE_KEY,
    sanitizarTexto: sanitizarTexto,
    extrairDigitosTelefone: extrairDigitosTelefone,
    mascararWhatsapp: mascararWhatsapp,
    anonimizarContatoSha256: anonimizarContatoSha256,
    getLeadsDemo: getLeadsDemo
  });

  document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("lead-form");
    const feedback = document.getElementById("form-feedback");
    if (!form || !feedback) return;
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      handleSubmit(form, feedback);
    });
  });
})();
