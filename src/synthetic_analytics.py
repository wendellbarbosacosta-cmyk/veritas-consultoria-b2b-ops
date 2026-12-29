"""Gerador sintético determinístico (seed=42) de leads e pipeline B2B — Veritas."""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from src.contracts import PORTES_EMPRESA, TRILHAS_PIPELINE, validar_lead_b2b

ROOT = Path(__file__).resolve().parent.parent
JSON_OUT = ROOT / "outputs" / "veritas_conversao_resumo.json"
JS_OUT = ROOT / "site" / "assets" / "js" / "synthetic_data.js"
SEED_PADRAO = 42
SALT_SINTETICO = "veritas-sintetico-seed42"

CANAIS_CONFIG: tuple[dict[str, Any], ...] = (
    {
        "utm_source": "linkedin_ads",
        "utm_medium": "cpc",
        "utm_campaign": "diagnostico_b2b",
        "visitas": 520,
        "calculos_roi": 154,
        "leads": 31,
        "pesos_trilha": (0.25, 0.50, 0.25),
    },
    {
        "utm_source": "google_ads",
        "utm_medium": "cpc",
        "utm_campaign": "consultoria_eficiencia",
        "visitas": 410,
        "calculos_roi": 118,
        "leads": 24,
        "pesos_trilha": (0.35, 0.45, 0.20),
    },
    {
        "utm_source": "organico",
        "utm_medium": "busca",
        "utm_campaign": "seo_b2b",
        "visitas": 260,
        "calculos_roi": 62,
        "leads": 12,
        "pesos_trilha": (0.30, 0.35, 0.35),
    },
    {
        "utm_source": "direto",
        "utm_medium": "direto",
        "utm_campaign": "indicacao_b2b",
        "visitas": 160,
        "calculos_roi": 36,
        "leads": 9,
        "pesos_trilha": (0.20, 0.40, 0.40),
    },
)

NOMES_DEMO: tuple[str, ...] = (
    "Henrique Salgado Demo",
    "Mariana Lopes Demo",
    "Rafael Teixeira Demo",
    "Camila Ribeiro Demo",
    "Eduardo Nunes Demo",
    "Patrícia Monteiro Demo",
    "Gustavo Azevedo Demo",
    "Fernanda Duarte Demo",
    "Thiago Cardoso Demo",
    "Beatriz Almeida Demo",
)

CARGOS_DEMO: tuple[str, ...] = (
    "Diretor de Operações",
    "Head de Receita",
    "CFO",
    "Gerente Comercial",
    "Sócio-Diretor",
)

EMPRESAS_DEMO: tuple[str, ...] = (
    "Alfa Logística Demo",
    "Norte Industrial Demo",
    "Prisma Saúde Corp Demo",
    "Atlas Distribuição Demo",
    "Vértice Engenharia Demo",
    "Sigma Serviços B2B Demo",
)


def gerar_leads_completos(seed: int = SEED_PADRAO) -> list[dict[str, Any]]:
    """Gera exatamente os 76 leads sintéticos validados por validar_lead_b2b."""
    rng = random.Random(seed)
    trilhas = list(TRILHAS_PIPELINE.keys())
    base_dt = datetime(2026, 12, 29, 10, 0, tzinfo=timezone.utc)
    leads: list[dict[str, Any]] = []
    idx = 1

    for canal in CANAIS_CONFIG:
        for _ in range(canal["leads"]):
            trilha = rng.choices(trilhas, weights=canal["pesos_trilha"], k=1)[0]
            porte = rng.choice(PORTES_EMPRESA)
            nome = rng.choice(NOMES_DEMO)
            cargo = rng.choice(CARGOS_DEMO)
            empresa = rng.choice(EMPRESAS_DEMO)
            dias_atras = rng.randint(0, 29)
            horas_atras = rng.randint(1, 20)
            minutos_atras = rng.randint(0, 59)
            ts = (
                base_dt - timedelta(days=dias_atras, hours=horas_atras, minutes=minutos_atras)
            ).isoformat()
            sufixo = 3000 + idx
            telefone_ficticio = f"(61) 90000-{sufixo:04d}"

            validado = validar_lead_b2b(
                {
                    "nome": nome,
                    "cargo": cargo,
                    "empresa": empresa,
                    "whatsapp": telefone_ficticio,
                    "trilha": trilha,
                    "porte_empresa": porte,
                    "mensagem": "Interesse em diagnóstico executivo e estimativa de ROI.",
                    "consentimento_lgpd": True,
                    "utm_source": canal["utm_source"],
                    "utm_medium": canal["utm_medium"],
                    "utm_campaign": canal["utm_campaign"],
                },
                salt=SALT_SINTETICO,
            )

            leads.append(
                {
                    "lead_id": f"VER-SYN-{idx:04d}",
                    "timestamp_iso": ts,
                    "modo_envio": "sintetico",
                    **validado,
                }
            )
            idx += 1

    return leads


def gerar_resumo_sintetico(seed: int = SEED_PADRAO) -> dict[str, Any]:
    """Consolida KPIs, desempenho por canal e por_trilha exato (total e por canal)."""
    leads = gerar_leads_completos(seed=seed)
    trilhas = list(TRILHAS_PIPELINE.keys())

    por_trilha_total: dict[str, dict[str, float | int]] = {
        t: {"leads": 0, "pipeline": 0.0} for t in trilhas
    }
    canais_out: list[dict[str, Any]] = []
    total_visitas = 0
    total_calculos = 0
    total_pipeline = 0.0

    for cfg in CANAIS_CONFIG:
        src = cfg["utm_source"]
        leads_canal = [item for item in leads if item["utm_source"] == src]
        por_trilha_canal: dict[str, dict[str, float | int]] = {
            t: {"leads": 0, "pipeline": 0.0} for t in trilhas
        }
        pipeline_canal = 0.0

        for item in leads_canal:
            trilha = item["trilha"]
            valor = float(item["pipeline_potencial_brl"])
            por_trilha_canal[trilha]["leads"] += 1
            por_trilha_canal[trilha]["pipeline"] += valor
            por_trilha_total[trilha]["leads"] += 1
            por_trilha_total[trilha]["pipeline"] += valor
            pipeline_canal += valor

        visitas = int(cfg["visitas"])
        calculos = int(cfg["calculos_roi"])
        qtd_leads = len(leads_canal)
        total_visitas += visitas
        total_calculos += calculos
        total_pipeline += pipeline_canal

        canais_out.append(
            {
                "utm_source": src,
                "utm_medium": cfg["utm_medium"],
                "utm_campaign": cfg["utm_campaign"],
                "visitas": visitas,
                "calculos_roi": calculos,
                "leads": qtd_leads,
                "pipeline_potencial_brl": round(pipeline_canal, 2),
                "taxa_conversao_pct": round((qtd_leads / visitas) * 100.0, 1),
                "por_trilha": por_trilha_canal,
            }
        )

    leads_ordenados = sorted(leads, key=lambda x: x["timestamp_iso"], reverse=True)
    return {
        "marca": "Veritas Gestão & Consultoria",
        "periodo_dias": 30,
        "seed": seed,
        "aviso_dados": "Dados 100% sintéticos de demonstração — zero telefones brutos.",
        "kpis": {
            "visitas": total_visitas,
            "calculos_roi": total_calculos,
            "leads_lgpd": len(leads),
            "taxa_conversao_pct": round((len(leads) / total_visitas) * 100.0, 1),
            "pipeline_potencial_brl": round(total_pipeline, 2),
            "telefones_brutos_expostos": 0,
        },
        "canais": canais_out,
        "por_trilha": por_trilha_total,
        "leads_recentes": leads_ordenados[:24],
    }


def exportar_arquivos(seed: int = SEED_PADRAO) -> dict[str, Any]:
    """Exporta JSON e módulo JS estático com conteúdo exatamente idêntico."""
    resumo = gerar_resumo_sintetico(seed=seed)
    payload_json = json.dumps(resumo, ensure_ascii=False, indent=2)
    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    JS_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(payload_json + "\n", encoding="utf-8")
    JS_OUT.write_text(
        "/* Base sintética determinística (seed=42) — Veritas Gestão & Consultoria */\n"
        f"window.VERITAS_SYNTHETIC_DATA = Object.freeze({payload_json});\n",
        encoding="utf-8",
    )
    return resumo


if __name__ == "__main__":
    dados = exportar_arquivos(seed=SEED_PADRAO)
    print(json.dumps(dados["kpis"], ensure_ascii=False))
