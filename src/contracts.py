"""Contratos de dados, sanitização anti-XSS e anonimização LGPD (Veritas B2B)."""

from __future__ import annotations

import hashlib
import html
import re
from typing import Any

TRILHAS_PIPELINE: dict[str, float] = {
    "Diagnóstico & Governança Comercial": 12000.0,
    "Automação de Processos & CRM (n8n/IA)": 24000.0,
    "Reestruturação de Margem & BI Executivo": 42000.0,
}

PORTES_EMPRESA: tuple[str, ...] = (
    "10 a 30 colaboradores",
    "31 a 80 colaboradores",
    "81 a 200 colaboradores",
    "Acima de 200 colaboradores",
)

EVENTOS_VALIDOS: tuple[str, ...] = (
    "page_view",
    "section_view",
    "roi_calculation_run",
    "cta_whatsapp_click",
    "form_start",
    "lead_submit_success",
    "lead_submit_error",
)

_RE_BLOCO_SCRIPT_STYLE = re.compile(
    r"<(script|style)\b[^>]*>[\s\S]*?</\1>",
    flags=re.IGNORECASE,
)
_RE_TAG_HTML = re.compile(r"<[^>]+>")
_RE_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_RE_ESPACOS = re.compile(r"\s+")
_RE_UTM = re.compile(r"[^a-z0-9_-]+")


def sanitizar_texto(valor: Any, max_len: int = 500) -> str:
    """Decodifica entidades HTML, remove scripts/tags/controle e limita tamanho."""
    if not isinstance(valor, str):
        return ""
    texto = html.unescape(valor)
    texto = _RE_BLOCO_SCRIPT_STYLE.sub(" ", texto)
    texto = _RE_TAG_HTML.sub(" ", texto)
    texto = _RE_CTRL.sub("", texto)
    texto = _RE_ESPACOS.sub(" ", texto).strip()
    return texto[:max_len]


def extrair_digitos_telefone(telefone: Any) -> str:
    """Extrai apenas dígitos, removendo prefixo brasileiro 55 quando presente."""
    if not isinstance(telefone, str):
        return ""
    digitos = re.sub(r"\D+", "", telefone)
    if len(digitos) in (12, 13) and digitos.startswith("55"):
        digitos = digitos[2:]
    return digitos


def mascarar_whatsapp(telefone: str) -> str:
    """Aplica máscara LGPD mantendo apenas DDD e 4 últimos dígitos."""
    digitos = extrair_digitos_telefone(telefone)
    if len(digitos) not in (10, 11):
        raise ValueError("Telefone BR inválido. Informe DDD + número (10 ou 11 dígitos).")
    ddd = digitos[:2]
    sufixo = digitos[-4:]
    mascara = "*****" if len(digitos) == 11 else "****"
    return f"({ddd}) {mascara}-{sufixo}"


def anonimizar_contato_sha256(telefone: str, salt: str) -> str:
    """Gera hash SHA-256 com salt obrigatório sobre os dígitos do telefone."""
    if not isinstance(salt, str) or not salt.strip():
        raise ValueError("salt obrigatório para anonimização SHA-256.")
    digitos = extrair_digitos_telefone(telefone)
    if len(digitos) not in (10, 11):
        raise ValueError("Telefone BR inválido. Informe DDD + número (10 ou 11 dígitos).")
    entrada = f"{salt.strip()}:{digitos}".encode("utf-8")
    return hashlib.sha256(entrada).hexdigest()


def normalizar_utm(valor: Any, padrao: str) -> str:
    """Normaliza parâmetros UTM para slug minúsculo seguro."""
    if not isinstance(valor, str) or not valor.strip():
        return padrao
    norm = _RE_UTM.sub("_", valor.strip().lower()).strip("_")
    return (norm or padrao)[:64]


def validar_lead_b2b(payload: dict[str, Any], salt: str) -> dict[str, Any]:
    """Valida, sanitiza e anonimiza um lead B2B de diagnóstico executivo."""
    if not isinstance(payload, dict):
        raise ValueError("Payload do lead deve ser um dicionário.")
    if payload.get("consentimento_lgpd") is not True:
        raise ValueError("Consentimento LGPD obrigatório (booleano True).")

    nome = sanitizar_texto(payload.get("nome", ""), 100)
    cargo = sanitizar_texto(payload.get("cargo", ""), 80)
    empresa = sanitizar_texto(payload.get("empresa", ""), 100)
    trilha = sanitizar_texto(payload.get("trilha", ""), 80)
    porte = sanitizar_texto(payload.get("porte_empresa", ""), 40)
    mensagem = sanitizar_texto(payload.get("mensagem", ""), 500)

    if len(nome) < 2:
        raise ValueError("Informe o nome completo (mínimo 2 caracteres).")
    if len(cargo) < 2:
        raise ValueError("Informe o cargo (mínimo 2 caracteres).")
    if len(empresa) < 2:
        raise ValueError("Informe o nome da empresa (mínimo 2 caracteres).")
    if trilha not in TRILHAS_PIPELINE:
        raise ValueError("Trilha de consultoria inválida.")
    if porte not in PORTES_EMPRESA:
        raise ValueError("Porte da empresa inválido.")

    whatsapp_bruto = str(payload.get("whatsapp", ""))
    mascara = mascarar_whatsapp(whatsapp_bruto)
    contato_hash = anonimizar_contato_sha256(whatsapp_bruto, salt)

    utm_raw = payload.get("utm") if isinstance(payload.get("utm"), dict) else payload
    return {
        "nome": nome,
        "cargo": cargo,
        "empresa": empresa,
        "whatsapp_mascarado": mascara,
        "contato_hash_sha256": contato_hash,
        "trilha": trilha,
        "pipeline_potencial_brl": TRILHAS_PIPELINE[trilha],
        "porte_empresa": porte,
        "mensagem": mensagem,
        "consentimento_lgpd": True,
        "utm_source": normalizar_utm(utm_raw.get("utm_source"), "direto"),
        "utm_medium": normalizar_utm(utm_raw.get("utm_medium"), "organico"),
        "utm_campaign": normalizar_utm(utm_raw.get("utm_campaign"), "diagnostico_b2b"),
    }


def validar_tracking_event(payload: dict[str, Any]) -> dict[str, Any]:
    """Valida um evento de telemetria e normaliza UTMs e metadados."""
    if not isinstance(payload, dict):
        raise ValueError("Payload do evento deve ser um dicionário.")
    event_name = payload.get("event_name")
    if event_name not in EVENTOS_VALIDOS:
        raise ValueError(f"event_name inválido: {event_name!r}.")

    page_path = sanitizar_texto(payload.get("page_path", "/"), 120) or "/"
    if not page_path.startswith("/"):
        page_path = f"/{page_path}"

    section = sanitizar_texto(payload.get("section", "global"), 40) or "global"
    raw_meta = payload.get("metadata") if isinstance(payload.get("metadata"), dict) else {}
    metadata = {
        sanitizar_texto(str(k), 40): sanitizar_texto(str(v), 120)
        for k, v in raw_meta.items()
        if sanitizar_texto(str(k), 40)
    }

    return {
        "event_name": event_name,
        "page_path": page_path,
        "section": section,
        "utm_source": normalizar_utm(payload.get("utm_source"), "direto"),
        "utm_medium": normalizar_utm(payload.get("utm_medium"), "organico"),
        "utm_campaign": normalizar_utm(payload.get("utm_campaign"), "diagnostico_b2b"),
        "metadata": metadata,
    }
