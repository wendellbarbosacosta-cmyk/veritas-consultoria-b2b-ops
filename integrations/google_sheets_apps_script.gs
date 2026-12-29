/**
 * Template Google Apps Script — Diagnóstico B2B Veritas Gestão & Consultoria (F3)
 *
 * Configure nas Propriedades do Script:
 *   - SPREADSHEET_ID: ID da planilha do cliente (nunca hardcode no código).
 *   - SHEET_NAME (opcional): padrão "Leads_Veritas".
 *   - PRIVACY_SALT (recomendado): salt secreto para rehash SHA-256 server-side
 *     sobre o hash do cliente (telefone bruto nunca sai do navegador).
 */

var TRILHAS_VALIDAS = [
  "Diagnóstico & Governança Comercial",
  "Automação de Processos & CRM (n8n/IA)",
  "Reestruturação de Margem & BI Executivo"
];

var PORTES_VALIDOS = [
  "10 a 30 colaboradores",
  "31 a 80 colaboradores",
  "81 a 200 colaboradores",
  "Acima de 200 colaboradores"
];

var CABECALHO_PADRAO = [
  "lead_id",
  "timestamp_iso",
  "nome",
  "cargo",
  "empresa",
  "whatsapp_mascarado",
  "contato_hash_sha256",
  "trilha",
  "pipeline_potencial_brl",
  "porte_empresa",
  "mensagem",
  "consentimento_lgpd",
  "utm_source",
  "utm_medium",
  "utm_campaign",
  "modo_envio"
];

function sanitizarCelula(valor, maxLen) {
  var limite = typeof maxLen === "number" ? maxLen : 500;
  var texto = String(valor || "")
    .replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, limite);

  if (/^[=+\-@\t\r]/.test(texto)) {
    return "'" + texto;
  }
  return texto;
}

function sha256Hex(texto) {
  var bytes = Utilities.computeDigest(
    Utilities.DigestAlgorithm.SHA_256,
    texto,
    Utilities.Charset.UTF_8
  );
  return bytes
    .map(function (b) {
      var v = (b < 0 ? b + 256 : b).toString(16);
      return v.length === 1 ? "0" + v : v;
    })
    .join("");
}

function responderJson(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(10000)) {
    return responderJson({ ok: false, error: "Servidor ocupado. Tente novamente." });
  }

  try {
    if (!e || !e.postData || !e.postData.contents) {
      return responderJson({ ok: false, error: "Corpo JSON ausente." });
    }

    var payload = JSON.parse(e.postData.contents);
    if (payload.consentimento_lgpd !== true) {
      return responderJson({ ok: false, error: "Consentimento LGPD obrigatório." });
    }

    var nome = sanitizarCelula(payload.nome, 100);
    var cargo = sanitizarCelula(payload.cargo, 80);
    var empresa = sanitizarCelula(payload.empresa, 100);
    var mascara = sanitizarCelula(payload.whatsapp_mascarado, 30);
    var trilha = sanitizarCelula(payload.trilha, 80);
    var porte = sanitizarCelula(payload.porte_empresa, 40);
    var clientHash = String(payload.contato_hash_sha256 || "").trim().toLowerCase();

    if (nome.length < 2 || cargo.length < 2 || empresa.length < 2) {
      return responderJson({ ok: false, error: "Nome, cargo e empresa são obrigatórios." });
    }
    if (!mascara) {
      return responderJson({ ok: false, error: "WhatsApp mascarado ausente." });
    }
    if (TRILHAS_VALIDAS.indexOf(trilha) === -1) {
      return responderJson({ ok: false, error: "Trilha inválida." });
    }
    if (PORTES_VALIDOS.indexOf(porte) === -1) {
      return responderJson({ ok: false, error: "Porte da empresa inválido." });
    }
    if (!/^[a-f0-9]{64}$/.test(clientHash)) {
      return responderJson({ ok: false, error: "Hash de contato inválido." });
    }

    var props = PropertiesService.getScriptProperties();
    var spreadsheetId = props.getProperty("SPREADSHEET_ID");
    var sheetName = props.getProperty("SHEET_NAME") || "Leads_Veritas";
    var serverSalt = props.getProperty("PRIVACY_SALT") || "";
    if (!spreadsheetId) {
      return responderJson({ ok: false, error: "SPREADSHEET_ID não configurado." });
    }

    var hashFinal = serverSalt ? sha256Hex(serverSalt + ":" + clientHash) : clientHash;

    var ss = SpreadsheetApp.openById(spreadsheetId);
    var sheet = ss.getSheetByName(sheetName) || ss.insertSheet(sheetName);
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(CABECALHO_PADRAO);
    }

    var leadId = sanitizarCelula(payload.lead_id || "VER-" + Date.now(), 40);
    sheet.appendRow([
      leadId,
      sanitizarCelula(payload.timestamp_iso || new Date().toISOString(), 40),
      nome,
      cargo,
      empresa,
      mascara,
      hashFinal,
      trilha,
      Number(payload.pipeline_potencial_brl || 0),
      porte,
      sanitizarCelula(payload.mensagem, 500),
      true,
      sanitizarCelula(payload.utm_source || "direto", 64),
      sanitizarCelula(payload.utm_medium || "organico", 64),
      sanitizarCelula(payload.utm_campaign || "diagnostico_b2b", 64),
      sanitizarCelula(payload.modo_envio || "webhook_ok", 30)
    ]);

    return responderJson({ ok: true, lead_id: leadId });
  } catch (err) {
    return responderJson({ ok: false, error: "Falha ao processar lead." });
  } finally {
    lock.releaseLock();
  }
}
