"""Motor determinístico de ROI Operacional para a Veritas Gestão & Consultoria."""

from __future__ import annotations

from typing import Any

SEMANAS_POR_MES = 4.33

TRILHAS_CONSULTORIA: dict[str, dict[str, float]] = {
    "Diagnóstico & Governança Comercial": {
        "ticket_referencia_brl": 12000.0,
        "eficiencia_padrao_pct": 30.0,
    },
    "Automação de Processos & CRM (n8n/IA)": {
        "ticket_referencia_brl": 24000.0,
        "eficiencia_padrao_pct": 45.0,
    },
    "Reestruturação de Margem & BI Executivo": {
        "ticket_referencia_brl": 42000.0,
        "eficiencia_padrao_pct": 55.0,
    },
}


def _validar_numero(
    valor: int | float,
    nome: str,
    minimo: float,
    maximo: float,
    *,
    inteiro: bool = False,
) -> float:
    if isinstance(valor, bool):
        raise ValueError(f"{nome} não pode ser booleano.")
    if inteiro:
        if not isinstance(valor, int):
            raise ValueError(f"{nome} deve ser um número inteiro.")
    elif not isinstance(valor, (int, float)):
        raise ValueError(f"{nome} deve ser numérico.")

    num = float(valor)
    if num < minimo or num > maximo:
        raise ValueError(f"{nome} deve estar entre {minimo:g} e {maximo:g}.")
    return num


def classificar_prioridade(payback_meses: float) -> str:
    """Classifica prioridade executiva com base no payback estimado em meses."""
    if isinstance(payback_meses, bool) or not isinstance(payback_meses, (int, float)):
        raise ValueError("payback_meses deve ser numérico.")
    if payback_meses <= 0:
        raise ValueError("payback_meses deve ser maior que zero.")
    if payback_meses <= 4.0:
        return "Alta Prioridade"
    if payback_meses <= 8.0:
        return "Prioridade Média"
    return "Avaliação Estratégica"


def simular_roi_operacional(
    colaboradores: int,
    horas_manuais_semana: float,
    custo_hora_brl: float,
    ganho_eficiencia_pct: float,
    investimento_projeto_brl: float,
) -> dict[str, Any]:
    """Calcula horas recuperadas, economia mensal/anual, ROI 12m e payback operacional."""
    colab = int(_validar_numero(colaboradores, "colaboradores", 2, 200, inteiro=True))
    horas_sem = _validar_numero(horas_manuais_semana, "horas_manuais_semana", 1.0, 40.0)
    custo_hora = _validar_numero(custo_hora_brl, "custo_hora_brl", 25.0, 500.0)
    eficiencia = _validar_numero(ganho_eficiencia_pct, "ganho_eficiencia_pct", 10.0, 80.0)
    investimento = _validar_numero(
        investimento_projeto_brl,
        "investimento_projeto_brl",
        5000.0,
        500000.0,
    )

    horas_manuais_mes = colab * horas_sem * SEMANAS_POR_MES
    horas_recuperadas_mes = horas_manuais_mes * (eficiencia / 100.0)
    economia_mensal_brl = horas_recuperadas_mes * custo_hora
    economia_anual_brl = economia_mensal_brl * 12.0
    ganho_liquido_12m_brl = economia_anual_brl - investimento
    roi_12m_pct = (ganho_liquido_12m_brl / investimento) * 100.0
    payback_meses = investimento / economia_mensal_brl

    return {
        "colaboradores": colab,
        "horas_manuais_semana": round(horas_sem, 1),
        "custo_hora_brl": round(custo_hora, 2),
        "ganho_eficiencia_pct": round(eficiencia, 1),
        "investimento_projeto_brl": round(investimento, 2),
        "horas_manuais_mes": round(horas_manuais_mes, 1),
        "horas_recuperadas_mes": round(horas_recuperadas_mes, 1),
        "economia_mensal_brl": round(economia_mensal_brl, 2),
        "economia_anual_brl": round(economia_anual_brl, 2),
        "ganho_liquido_12m_brl": round(ganho_liquido_12m_brl, 2),
        "roi_12m_pct": round(roi_12m_pct, 1),
        "payback_meses": round(payback_meses, 1),
        "classificacao_prioridade": classificar_prioridade(payback_meses),
    }
