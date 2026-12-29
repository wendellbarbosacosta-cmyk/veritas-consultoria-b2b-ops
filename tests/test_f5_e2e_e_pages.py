"""Testes da Fase 5: workflow GitHub Pages, README final e fluxo E2E completo em Node VM."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGES_YML = ROOT / ".github" / "workflows" / "pages.yml"
README = ROOT / "README.md"


def test_workflow_github_pages_valido() -> None:
    assert PAGES_YML.exists()
    conteudo = PAGES_YML.read_text(encoding="utf-8")
    assert "pages: write" in conteudo
    assert "id-token: write" in conteudo
    assert "actions/upload-pages-artifact@v3" in conteudo
    assert "path: site" in conteudo
    assert "actions/deploy-pages@v4" in conteudo


def test_readme_final_documenta_fases_kpis_e_pages() -> None:
    texto = README.read_text(encoding="utf-8")
    for marcador in (
        "F1:",
        "F2:",
        "F3:",
        "F4:",
        "F5:",
        "1.350",
        "370",
        "76",
        "5,6%",
        "1.872.000",
        "https://wendellbarbosacosta-cmyk.github.io/veritas-consultoria-b2b-ops/",
        "painel_conversao.html",
        "canva.link/audd9r8ddni3g9z",
        "integrations/README_INTEGRACOES.md",
    ):
        assert marcador in texto, f"Marcador ausente no README.md: {marcador}"


def test_e2e_fluxo_completo_roi_lead_form_e_dashboard() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível no ambiente")

    script_node = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

function makeStorage() {
  const data = new Map();
  return {
    getItem: (k) => (data.has(k) ? data.get(k) : null),
    setItem: (k, v) => data.set(k, String(v)),
    removeItem: (k) => data.delete(k),
    clear: () => data.clear()
  };
}

function makeElement(tag = "div") {
  const listeners = {};
  const attrs = {};
  return {
    tagName: tag.toUpperCase(),
    id: "",
    className: "",
    textContent: "",
    value: "",
    checked: false,
    disabled: false,
    colSpan: 1,
    max: 1,
    children: [],
    get options() { return this.children; },
    get firstChild() { return this.children[0] || null; },
    appendChild(child) { this.children.push(child); return child; },
    removeChild(child) {
      const idx = this.children.indexOf(child);
      if (idx >= 0) this.children.splice(idx, 1);
      return child;
    },
    addEventListener(ev, fn) { listeners[ev] = listeners[ev] || []; listeners[ev].push(fn); },
    async dispatch(ev, evtObj) {
      for (const fn of (listeners[ev] || [])) {
        await fn(evtObj || { preventDefault() {} });
      }
    },
    setAttribute(k, v) { attrs[k] = String(v); },
    getAttribute(k) { return attrs[k] || null; },
    querySelector(sel) {
      if (sel === 'button[type="submit"]') return submitBtn;
      return null;
    },
    querySelectorAll() { return []; },
    closest() { return { id: "hero" }; },
    focus() {},
    reset() {
      this.nome.value = "";
      this.cargo.value = "";
      this.empresa.value = "";
      this.whatsapp.value = "";
      this.trilha.value = "";
      this.porte_empresa.value = "";
      this.mensagem.value = "";
      this.consentimento_lgpd.checked = false;
    }
  };
}

const submitBtn = makeElement("button");
const form = makeElement("form");
form.nome = makeElement("input");
form.cargo = makeElement("input");
form.empresa = makeElement("input");
form.whatsapp = makeElement("input");
form.trilha = makeElement("select");
form.porte_empresa = makeElement("select");
form.mensagem = makeElement("textarea");
form.consentimento_lgpd = makeElement("input");
const feedback = makeElement("div");

const roiTrilha = Object.assign(makeElement("select"), {
  value: "Reestruturação de Margem & BI Executivo"
});
const roiColab = Object.assign(makeElement("input"), { value: "18" });
const roiHoras = Object.assign(makeElement("input"), { value: "8" });
const roiCusto = Object.assign(makeElement("input"), { value: "65" });
const roiEfic = Object.assign(makeElement("input"), { value: "55" });
const roiInv = Object.assign(makeElement("input"), { value: "42000" });
const btnCalcular = makeElement("button");
const btnLevar = makeElement("button");

const elementsById = {
  "lead-form": form,
  "form-feedback": feedback,
  "lead-trilha": form.trilha,
  "lead-mensagem": form.mensagem,
  "roi-trilha": roiTrilha,
  "roi-colaboradores": roiColab,
  "roi-horas": roiHoras,
  "roi-custo-hora": roiCusto,
  "roi-eficiencia": roiEfic,
  "roi-investimento": roiInv,
  "roi-feedback": makeElement("div"),
  "btn-calcular-roi": btnCalcular,
  "btn-levar-roi": btnLevar,
  "res-economia-anual": makeElement("strong"),
  "res-prioridade-label": makeElement("span"),
  "res-economia-mensal": makeElement("span"),
  "res-horas-mes": makeElement("span"),
  "res-ganho-liquido": makeElement("span"),
  "res-roi-pct": makeElement("span"),
  "res-payback": makeElement("span"),
  "filter-canal": Object.assign(makeElement("select"), { value: "todos" }),
  "btn-clear-demo": makeElement("button"),
  "kpi-visitas": makeElement("strong"),
  "kpi-calculos": makeElement("strong"),
  "kpi-leads": makeElement("strong"),
  "kpi-conversao": makeElement("span"),
  "kpi-pipeline": makeElement("strong"),
  "demo-counter": makeElement("span"),
  "table-count": makeElement("span"),
  "chart-canais": makeElement("div"),
  "chart-trilhas": makeElement("div"),
  "leads-tbody": makeElement("tbody")
};

const domListeners = [];
const localStorage = makeStorage();
const sessionStorage = makeStorage();

const sandbox = {
  window: {
    location: {
      search: "?utm_source=linkedin_ads&utm_medium=cpc&utm_campaign=e2e_veritas",
      pathname: "/index.html"
    },
    localStorage,
    sessionStorage,
    dataLayer: [],
    setTimeout,
    clearTimeout
  },
  document: {
    addEventListener(ev, fn) { if (ev === "DOMContentLoaded") domListeners.push(fn); },
    getElementById(id) { return elementsById[id] || null; },
    querySelectorAll() { return []; },
    createElement(tag) { return makeElement(tag); }
  },
  URLSearchParams,
  TextEncoder,
  Uint8Array, Uint32Array, DataView, Math, Date, Object, Array, Set, JSON, String, Boolean,
  Error, Number, parseInt, parseFloat, unescape, encodeURIComponent, console
};
sandbox.window.window = sandbox.window;
sandbox.window.document = sandbox.document;

for (const file of [
  "site/assets/js/config.js",
  "site/assets/js/tracker.js",
  "site/assets/js/roi_calculator.js",
  "site/assets/js/lead_form.js",
  "site/assets/js/synthetic_data.js",
  "site/assets/js/dashboard.js"
]) {
  vm.runInNewContext(fs.readFileSync(file, "utf8"), sandbox);
}

(async () => {
  for (const fn of domListeners) fn();

  const utm = sandbox.window.VeritasTracker.getUtm();
  assert.strictEqual(utm.utm_source, "linkedin_ads");
  assert.strictEqual(utm.utm_medium, "cpc");
  assert.strictEqual(utm.utm_campaign, "e2e_veritas");

  // 1. Executa cálculo de ROI (dispara roi_calculation_run)
  await btnCalcular.dispatch("click");
  const roi = sandbox.window.VeritasRoiCalculator.getUltimaSimulacao();
  assert.strictEqual(roi.classificacao_prioridade, "Alta Prioridade");
  assert.ok(roi.economia_mensal_brl > 20000);

  // 2. Submissão sem LGPD deve ser rejeitada
  form.nome.value = "Teste Sem LGPD";
  form.cargo.value = "Diretor";
  form.empresa.value = "Norte Demo";
  form.whatsapp.value = "(61) 90000-1111";
  form.trilha.value = "Reestruturação de Margem & BI Executivo";
  form.porte_empresa.value = "81 a 200 colaboradores";
  form.consentimento_lgpd.checked = false;
  await form.dispatch("submit");
  assert.ok(feedback.className.includes("is-error"));
  assert.strictEqual(sandbox.window.VeritasLeadForm.getLeadsDemo().length, 0);

  // 3. Submissão válida com payload XSS deve sanitizar, mascarar e somar pipeline
  form.nome.value = "<script>alert(1)</script>Eduardo Demo";
  form.cargo.value = "Diretor";
  form.empresa.value = "Norte Demo";
  form.whatsapp.value = "(61) 90000-7788";
  form.trilha.value = "Reestruturação de Margem & BI Executivo";
  form.porte_empresa.value = "81 a 200 colaboradores";
  form.mensagem.value = "Foco em <b>margem</b> e BI";
  form.consentimento_lgpd.checked = true;
  await form.dispatch("submit");

  await new Promise((r) => setTimeout(r, 30));

  const leads = sandbox.window.VeritasLeadForm.getLeadsDemo();
  assert.strictEqual(leads.length, 1);
  assert.strictEqual(leads[0].nome, "Eduardo Demo");
  assert.strictEqual(leads[0].whatsapp_mascarado, "(61) *****-7788");
  assert.strictEqual(leads[0].contato_hash_sha256.length, 64);
  assert.strictEqual(leads[0].pipeline_potencial_brl, 42000);
  assert.strictEqual(leads[0].utm_source, "linkedin_ads");
  assert.strictEqual(leads[0].modo_envio, "demo_local");
  assert.ok(!JSON.stringify(leads[0]).includes("90000-7788"));

  const eventos = sandbox.window.VeritasTracker.getEvents().map((e) => e.event_name);
  assert.ok(eventos.includes("page_view"));
  assert.ok(eventos.includes("roi_calculation_run"));
  assert.ok(eventos.includes("lead_submit_error"));
  assert.ok(eventos.includes("lead_submit_success"));

  // 4. Atualiza dashboard e valida KPIs consolidados, filtro e canal dinâmico
  await elementsById["filter-canal"].dispatch("change");
  const preVisitas = elementsById["kpi-visitas"].textContent;
  const preCalculos = elementsById["kpi-calculos"].textContent;
  const preLeads = elementsById["kpi-leads"].textContent;
  const prePipeline = elementsById["kpi-pipeline"].textContent;
  const firstRow = elementsById["leads-tbody"].children[0];
  const firstRowText = firstRow.children.map((td) => td.textContent);

  elementsById["filter-canal"].value = "linkedin_ads";
  await elementsById["filter-canal"].dispatch("change");
  const liLeads = elementsById["kpi-leads"].textContent;

  const demoArr = JSON.parse(localStorage.getItem("veritas_demo_leads_v1"));
  demoArr.push({
    lead_id: "VER-META-01",
    timestamp_iso: new Date().toISOString(),
    nome: "Paula Canal Novo",
    empresa: "Zeta Corp",
    whatsapp_mascarado: "(61) *****-9900",
    trilha: "Diagnóstico & Governança Comercial",
    pipeline_potencial_brl: 12000,
    utm_source: "meta_ads",
    modo_envio: "webhook_ok"
  });
  localStorage.setItem("veritas_demo_leads_v1", JSON.stringify(demoArr));
  elementsById["filter-canal"].value = "todos";
  await elementsById["filter-canal"].dispatch("change");
  const hasMetaOpt = elementsById["filter-canal"].options.some(
    (o) => o.value === "meta_ads"
  );
  const badgeWebhook = elementsById["leads-tbody"].children[0].children[7].children[0].textContent;

  await elementsById["btn-clear-demo"].dispatch("click");
  console.log(JSON.stringify({
    preVisitas,
    preCalculos,
    preLeads,
    prePipeline,
    liLeads,
    hasMetaOpt,
    badgeWebhook,
    visitas: elementsById["kpi-visitas"].textContent,
    calculos: elementsById["kpi-calculos"].textContent,
    leads: elementsById["kpi-leads"].textContent,
    pipeline: elementsById["kpi-pipeline"].textContent,
    firstRowNomeEmp: firstRowText[2],
    firstRowMask: firstRowText[3],
    firstRowBadge: firstRow.children[7].children[0].textContent
  }));
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
    res = subprocess.run(
        ["node", "-e", script_node],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(res.stdout.strip())
    assert out["preVisitas"] in ("1.351", "1,351")
    assert out["preCalculos"] == "371"
    assert out["preLeads"] == "77"
    assert out["prePipeline"] == "R$ 1,91M"
    assert out["liLeads"] == "32"
    assert out["hasMetaOpt"] is True
    assert out["badgeWebhook"] == "Webhook OK"
    assert out["visitas"] in ("1.350", "1,350")
    assert out["calculos"] == "370"
    assert out["leads"] == "76"
    assert out["pipeline"] == "R$ 1,87M"
    assert out["firstRowNomeEmp"] == "Eduardo Demo · Norte Demo"
    assert out["firstRowMask"] == "(61) *****-7788"
    assert out["firstRowBadge"] == "Demo ao vivo"
