"""Testes da Fase 1: grafos, .env.example, motor ROI, contratos LGPD e higiene."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from src.contracts import (
    EVENTOS_VALIDOS,
    PORTES_EMPRESA,
    TRILHAS_PIPELINE,
    anonimizar_contato_sha256,
    validar_lead_b2b,
    validar_tracking_event,
)
from src.roi_engine import (
    TRILHAS_CONSULTORIA,
    classificar_prioridade,
    simular_roi_operacional,
)

ROOT = Path(__file__).resolve().parent.parent
TEST_SALT = "salt-veritas-teste"


def test_documentacao_f1_grafos_e_contratos() -> None:
    arq_grafo = ROOT / "docs" / "F1_ARQUITETURA_E_GRAFO.md"
    arq_contratos = ROOT / "docs" / "F1_CONTRATOS_DADOS_E_SEGURANCA.md"

    txt_grafo = arq_grafo.read_text(encoding="utf-8")
    assert txt_grafo.count("```mermaid") >= 2
    assert "Veritas Gestão & Consultoria" in txt_grafo
    for trilha in TRILHAS_CONSULTORIA:
        assert trilha in txt_grafo

    txt_con = arq_contratos.read_text(encoding="utf-8")
    assert "SimulacaoRoiOperacional" in txt_con
    assert "LeadB2BPayload" in txt_con
    assert "TrackingEvent" in txt_con
    for ev in EVENTOS_VALIDOS:
        assert ev in txt_con


def test_paridade_env_example_com_docs() -> None:
    env_txt = (ROOT / ".env.example").read_text(encoding="utf-8")
    doc_txt = (ROOT / "docs" / "F1_ARQUITETURA_E_GRAFO.md").read_text(encoding="utf-8")
    chaves = [
        linha.split("=", 1)[0].strip()
        for linha in env_txt.splitlines()
        if linha.strip() and not linha.strip().startswith("#")
    ]
    assert len(chaves) == 8
    for chave in chaves:
        assert chave in doc_txt


def test_motor_roi_operacional_cenarios_e_prioridade() -> None:
    padrao = simular_roi_operacional(
        colaboradores=12,
        horas_manuais_semana=8,
        custo_hora_brl=65,
        ganho_eficiencia_pct=45,
        investimento_projeto_brl=24_000,
    )
    assert padrao["economia_mensal_brl"] == 12158.64
    assert padrao["payback_meses"] == 2.0
    assert padrao["roi_12m_pct"] == 507.9
    assert padrao["classificacao_prioridade"] == "Alta Prioridade"

    media = simular_roi_operacional(
        colaboradores=6,
        horas_manuais_semana=5,
        custo_hora_brl=50,
        ganho_eficiencia_pct=30,
        investimento_projeto_brl=12_000,
    )
    assert 4.0 < media["payback_meses"] <= 8.0
    assert media["classificacao_prioridade"] == "Prioridade Média"

    estrategica = simular_roi_operacional(
        colaboradores=4,
        horas_manuais_semana=4,
        custo_hora_brl=45,
        ganho_eficiencia_pct=25,
        investimento_projeto_brl=15_000,
    )
    assert estrategica["payback_meses"] > 8.0
    assert estrategica["classificacao_prioridade"] == "Avaliação Estratégica"
    assert classificar_prioridade(4.0) == "Alta Prioridade"
    assert classificar_prioridade(8.0) == "Prioridade Média"


def test_motor_roi_rejeita_faixas_invalidas_e_bool() -> None:
    with pytest.raises(ValueError, match="booleano"):
        simular_roi_operacional(True, 8, 65, 45, 24_000)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="booleano"):
        simular_roi_operacional(12, False, 65, 45, 24_000)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="colaboradores"):
        simular_roi_operacional(1, 8, 65, 45, 24_000)
    with pytest.raises(ValueError, match="horas_manuais_semana"):
        simular_roi_operacional(12, 45, 65, 45, 24_000)
    with pytest.raises(ValueError, match="custo_hora_brl"):
        simular_roi_operacional(12, 8, 10, 45, 24_000)
    with pytest.raises(ValueError, match="ganho_eficiencia_pct"):
        simular_roi_operacional(12, 8, 65, 90, 24_000)
    with pytest.raises(ValueError, match="investimento_projeto_brl"):
        simular_roi_operacional(12, 8, 65, 45, 1_000)


def test_validar_lead_b2b_valido_e_xss() -> None:
    bruto = "(61) 98765-4321"
    trilha = "Automação de Processos & CRM (n8n/IA)"
    res = validar_lead_b2b(
        {
            "nome": "<script>alert(1)</script><b>Henrique Salgado</b>",
            "cargo": "&lt;b&gt;Diretor&lt;/b&gt; Comercial",
            "empresa": "Alfa Serviços Demo",
            "whatsapp": bruto,
            "trilha": trilha,
            "porte_empresa": PORTES_EMPRESA[1],
            "mensagem": "Interesse em automação e painel executivo.",
            "consentimento_lgpd": True,
            "utm": {"utm_source": "LinkedIn Ads", "utm_medium": "CPC", "utm_campaign": "Q1 2027"},
        },
        salt=TEST_SALT,
    )
    assert res["nome"] == "Henrique Salgado"
    assert res["cargo"] == "Diretor Comercial"
    assert res["empresa"] == "Alfa Serviços Demo"
    assert res["pipeline_potencial_brl"] == TRILHAS_PIPELINE[trilha]
    assert res["whatsapp_mascarado"] == "(61) *****-4321"
    assert res["contato_hash_sha256"] == anonimizar_contato_sha256(bruto, TEST_SALT)
    assert res["utm_source"] == "linkedin_ads"
    assert res["utm_medium"] == "cpc"
    assert res["utm_campaign"] == "q1_2027"
    assert "987654321" not in str(res)
    assert "98765-4321" not in str(res)


def test_validar_lead_b2b_rejeicoes() -> None:
    base = {
        "nome": "Camila Demo",
        "cargo": "CFO",
        "empresa": "Beta Indústria",
        "whatsapp": "(61) 90000-0010",
        "trilha": "Diagnóstico & Governança Comercial",
        "porte_empresa": PORTES_EMPRESA[0],
        "consentimento_lgpd": True,
    }
    with pytest.raises(ValueError, match="LGPD"):
        validar_lead_b2b({**base, "consentimento_lgpd": False}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="LGPD"):
        validar_lead_b2b({**base, "consentimento_lgpd": "true"}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="Trilha"):
        validar_lead_b2b({**base, "trilha": "Outra"}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="Porte"):
        validar_lead_b2b({**base, "porte_empresa": "MEI"}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="cargo"):
        validar_lead_b2b({**base, "cargo": "A"}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="empresa"):
        validar_lead_b2b({**base, "empresa": ""}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="Telefone"):
        validar_lead_b2b({**base, "whatsapp": "123"}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="salt"):
        validar_lead_b2b(base, salt="  ")


def test_validar_tracking_event() -> None:
    ev = validar_tracking_event(
        {
            "event_name": "roi_calculation_run",
            "page_path": "/",
            "section": "calculadora-roi",
            "metadata": {"prioridade": "Alta Prioridade"},
        }
    )
    assert ev["event_name"] == "roi_calculation_run"
    assert ev["utm_source"] == "direto"

    with pytest.raises(ValueError, match="event_name"):
        validar_tracking_event({"event_name": "evento_invalido"})


def test_higiene_privacidade_no_repositorio() -> None:
    termos = (
        "996" + "88",
        "Bach" + "arelado",
        "PR" + "AF",
        "sk" + "-",
        "ghp" + "_",
        "AK" + "IA",
        "AI" + "za",
    )
    padrao_cpf = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
    padrao_email = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
    extensoes = {
        ".md",
        ".py",
        ".yml",
        ".yaml",
        ".toml",
        ".example",
        ".html",
        ".js",
        ".css",
        ".json",
        ".gs",
    }
    ignorar = {".git", ".pytest_cache", ".ruff_cache", "__pycache__", ".venv"}

    for caminho in ROOT.rglob("*"):
        if not caminho.is_file() or any(p in ignorar for p in caminho.parts):
            continue
        if caminho.suffix not in extensoes and caminho.name not in {".env.example", ".gitignore"}:
            continue
        txt = caminho.read_text(encoding="utf-8", errors="ignore")
        rel = caminho.relative_to(ROOT)
        for termo in termos:
            assert termo not in txt, f"Termo proibido em {rel}"
        assert not padrao_cpf.search(txt), f"Possível CPF em {rel}"
        assert not padrao_email.search(txt), f"Possível email em {rel}"
