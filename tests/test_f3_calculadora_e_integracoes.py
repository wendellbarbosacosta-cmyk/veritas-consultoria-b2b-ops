"""Testes da Fase 3: calculadora ROI (paridade JS/Python), tracker, LGPD e webhooks."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from src.contracts import (
    EVENTOS_VALIDOS,
    PORTES_EMPRESA,
    TRILHAS_PIPELINE,
    anonimizar_contato_sha256,
    mascarar_whatsapp,
    sanitizar_texto,
)
from src.roi_engine import simular_roi_operacional

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
INDEX_HTML = SITE_DIR / "index.html"
TRACKER_JS = SITE_DIR / "assets" / "js" / "tracker.js"
ROI_JS = SITE_DIR / "assets" / "js" / "roi_calculator.js"
LEAD_FORM_JS = SITE_DIR / "assets" / "js" / "lead_form.js"
INT_DIR = ROOT / "integrations"
APPS_SCRIPT = INT_DIR / "google_sheets_apps_script.gs"
N8N_JSON = INT_DIR / "n8n_lead_capture_workflow.json"
INT_README = INT_DIR / "README_INTEGRACOES.md"


def test_arquivos_f3_e_ordem_scripts() -> None:
    for arq in (TRACKER_JS, ROI_JS, LEAD_FORM_JS, APPS_SCRIPT, N8N_JSON, INT_README):
        assert arq.exists(), f"Ausente: {arq.relative_to(ROOT)}"

    html = INDEX_HTML.read_text(encoding="utf-8")
    scripts = re.findall(r'<script\s+src="([^"]+)"\s*></script>', html)
    assert scripts == [
        "assets/js/config.js",
        "assets/js/tracker.js",
        "assets/js/roi_calculator.js",
        "assets/js/lead_form.js",
        "assets/js/ui.js",
    ]


def test_contratos_tracker_e_lead_form() -> None:
    trk = TRACKER_JS.read_text(encoding="utf-8")
    for ev in EVENTOS_VALIDOS:
        assert f'"{ev}"' in trk
    assert "window.gtag" in trk
    assert "window.fbq" in trk

    lf = LEAD_FORM_JS.read_text(encoding="utf-8")
    for trilha in TRILHAS_PIPELINE:
        assert f'"{trilha}"' in lf
    for porte in PORTES_EMPRESA:
        assert f'"{porte}"' in lf
    assert "AbortController" in lf
    assert "veritas_demo_leads_v1" in lf


def test_n8n_e_apps_script_hardened_e_executaveis() -> None:
    raw_n8n = N8N_JSON.read_text(encoding="utf-8")
    wf = json.loads(raw_n8n)
    assert wf["meta"]["templateCredsSetupCompleted"] is False
    assert "$env.PRIVACY_SALT" in raw_n8n
    assert "$env.GOOGLE_SHEETS_SPREADSHEET_ID" in raw_n8n
    assert "$env.CRM_WEBHOOK_URL" in raw_n8n

    gs = APPS_SCRIPT.read_text(encoding="utf-8")
    assert "LockService.getScriptLock()" in gs
    assert "PropertiesService.getScriptProperties()" in gs
    assert 'props.getProperty("PRIVACY_SALT")' in gs
    assert "PORTES_VALIDOS" in gs
    assert "payload.consentimento_lgpd !== true" in gs
    assert "/^[=+\\-@\\t\\r]/" in gs

    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível")

    node_code = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");
const crypto = require("crypto");

const wf = JSON.parse(fs.readFileSync("integrations/n8n_lead_capture_workflow.json", "utf8"));
const jsCode = wf.nodes.find((n) => n.id === "node-validate-veritas").parameters.jsCode;
const clientHash = crypto.createHash("sha256").update("salt:61900001234").digest("hex");

function runN8n(body, salt = "server-secret") {
  const fn = new Function("require", "$json", "$env", jsCode);
  return fn(require, { body }, { PRIVACY_SALT: salt })[0].json;
}

const ok = runN8n({
  nome: "=CMD|' /C calc'!A0",
  cargo: "Diretor",
  empresa: "Alfa B2B",
  whatsapp_mascarado: "(61) *****-1234",
  contato_hash_sha256: clientHash,
  trilha: "Automação de Processos & CRM (n8n/IA)",
  porte_empresa: "31 a 80 colaboradores",
  mensagem: "+SUM(A1:A2)",
  consentimento_lgpd: true,
  utm_source: "LinkedIn Ads"
});
assert.strictEqual(ok.valido, true);
assert.ok(ok.nome.startsWith("'="));
assert.ok(ok.mensagem.startsWith("'+"));
assert.strictEqual(ok.utm_source, "linkedin_ads");
assert.strictEqual(ok.pipeline_potencial_brl, 24000);
const expectedRehash = crypto
  .createHash("sha256")
  .update(`server-secret:${clientHash}`)
  .digest("hex");
assert.strictEqual(ok.contato_hash_sha256, expectedRehash);

// Rejeições obrigatórias
const base = {
  nome: "Ana", cargo: "CFO", empresa: "Beta SA",
  whatsapp_mascarado: "(61) *****-1234", contato_hash_sha256: clientHash,
  trilha: "Diagnóstico & Governança Comercial",
  porte_empresa: "10 a 30 colaboradores", consentimento_lgpd: true
};
assert.strictEqual(runN8n({ ...base, consentimento_lgpd: false }).valido, false);
assert.strictEqual(runN8n({ ...base, porte_empresa: "MEI" }).valido, false);
assert.strictEqual(runN8n({ ...base, cargo: "X" }).valido, false);
assert.strictEqual(runN8n({ ...base, contato_hash_sha256: "invalido" }).valido, false);
assert.strictEqual(runN8n({ ...base, whatsapp_mascarado: "(61) 98765-4321" }).valido, false);

// Executa sanitizarCelula e doPost real do Apps Script com mocks
const gs = fs.readFileSync("integrations/google_sheets_apps_script.gs", "utf8");
const appendedRows = [];
const gsCtx = {
  LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock: () => {} }) },
  PropertiesService: {
    getScriptProperties: () => ({
      getProperty: (k) => ({
        SPREADSHEET_ID: "sheet-demo",
        SHEET_NAME: "Leads_Veritas",
        PRIVACY_SALT: "server-secret"
      })[k] || ""
    })
  },
  Utilities: {
    DigestAlgorithm: { SHA_256: "SHA_256" },
    Charset: { UTF_8: "UTF_8" },
    computeDigest: (_alg, txt) => Array.from(crypto.createHash("sha256").update(txt).digest())
  },
  ContentService: {
    MimeType: { JSON: "JSON" },
    createTextOutput: (txt) => ({ setMimeType: () => JSON.parse(txt) })
  },
  SpreadsheetApp: {
    openById: () => ({
      getSheetByName: () => ({
        getLastRow: () => 1,
        appendRow: (row) => appendedRows.push(row)
      })
    })
  }
};
vm.runInNewContext(gs, gsCtx);
assert.strictEqual(gsCtx.sanitizarCelula("=1+1"), "'=1+1");
assert.strictEqual(gsCtx.sanitizarCelula("<b>-2</b>"), "'-2");
assert.strictEqual(gsCtx.sanitizarCelula("@cmd"), "'@cmd");
assert.strictEqual(gsCtx.sanitizarCelula("a\u0000b"), "ab");

// Rejeita telefone bruto disfarçado de máscara
const rejRaw = gsCtx.doPost({
  postData: { contents: JSON.stringify({ ...base, whatsapp_mascarado: "(61) 98765-4321" }) }
});
assert.strictEqual(rejRaw.ok, false);

// Ignora pipeline adulterado, normaliza UTM, força webhook_ok e aplica rehash
const okGs = gsCtx.doPost({
  postData: {
    contents: JSON.stringify({
      ...base,
      pipeline_potencial_brl: 999999999,
      utm_source: "LinkedIn Ads",
      modo_envio: "demo_local"
    })
  }
});
assert.strictEqual(okGs.ok, true);
assert.strictEqual(appendedRows.length, 1);
assert.strictEqual(appendedRows[0][6], expectedRehash);
assert.strictEqual(appendedRows[0][8], 12000);
assert.strictEqual(appendedRows[0][12], "linkedin_ads");
assert.strictEqual(appendedRows[0][15], "webhook_ok");
console.log("OK");
"""
    res = subprocess.run(
        ["node", "-e", node_code],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert res.stdout.strip() == "OK"


def test_paridade_exata_js_vs_python_roi_e_lgpd() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível")

    py_alta = simular_roi_operacional(12, 8, 65, 45, 24_000)
    py_media = simular_roi_operacional(6, 5, 50, 30, 12_000)
    py_estrat = simular_roi_operacional(4, 4, 45, 25, 15_000)
    py_hash = anonimizar_contato_sha256("(61) 90000-2233", "veritas-demo-local-salt")
    py_mask = mascarar_whatsapp("(61) 90000-2233")
    py_clean = sanitizar_texto("<script>alert(1)</script><b>Henrique</b>")

    node_code = r"""
const fs = require("fs");
const vm = require("vm");
const sandbox = {
  window: {},
  document: { addEventListener: () => {} },
  TextEncoder, Uint8Array, Uint32Array, DataView, Math, Date, Object, Array, Set, JSON,
  String, Boolean, Error, Number, unescape, encodeURIComponent, console
};
vm.runInNewContext(fs.readFileSync("site/assets/js/roi_calculator.js", "utf8"), sandbox);
vm.runInNewContext(fs.readFileSync("site/assets/js/lead_form.js", "utf8"), sandbox);
const roi = sandbox.window.VeritasRoiCalculator;
const lf = sandbox.window.VeritasLeadForm;
Promise.resolve(lf.anonimizarContatoSha256("61900002233", "veritas-demo-local-salt")).then(h => {
  console.log(JSON.stringify({
    alta: roi.simularRoiOperacional(12, 8, 65, 45, 24000),
    media: roi.simularRoiOperacional(6, 5, 50, 30, 12000),
    estrat: roi.simularRoiOperacional(4, 4, 45, 25, 15000),
    clean: lf.sanitizarTexto("<script>alert(1)</script><b>Henrique</b>"),
    mask: lf.mascararWhatsapp("(61) 90000-2233"),
    hash: h
  }));
});
"""
    res = subprocess.run(
        ["node", "-e", node_code],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(res.stdout.strip())

    assert out["alta"] == py_alta
    assert out["media"] == py_media
    assert out["estrat"] == py_estrat
    assert out["clean"] == py_clean
    assert out["mask"] == py_mask
    assert out["hash"] == py_hash
