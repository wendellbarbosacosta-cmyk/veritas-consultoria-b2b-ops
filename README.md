# Veritas Gestão & Consultoria — Landing Page B2B, Calculadora de ROI & Pipeline

> Projeto autoral de portfólio **100% com dados sintéticos** para a consultoria B2B fictícia **Veritas Gestão & Consultoria** (Nicho #3 da trilha de Sites/Landing Pages Comerciais com IA, Dados e Automação).

## Objetivo

Fechar a trinca de nichos comerciais (Saúde + Imobiliário + Consultoria B2B) com uma **Landing Page executiva orientada a diagnóstico e ROI**, conectando diretamente à narrativa de automação B2B (`FrotaLead Ops`):

1. **Vitrine consultiva B2B** (mobile-first, paleta carvão grafite `#1C1F26`, cobre executivo `#B85D3B` e ardósia quente `#F4F3F0`) com 3 trilhas fictícias: *Diagnóstico & Governança Comercial*, *Automação de Processos & CRM (n8n/IA)* e *Reestruturação de Margem & BI Executivo*.
2. **Calculadora interativa de ROI Operacional:** estima na hora horas recuperadas/mês, economia mensal e anual, ganho líquido em 12 meses, ROI (%) e payback em meses — classificando a prioridade executiva.
3. **Captação qualificada LGPD + Painel de Pipeline:** captura UTMs (`LinkedIn Ads`, `Google Ads`, `Orgânico`, `Direto`), valida consentimento explícito LGPD, anonimiza contatos com máscara + SHA-256 (com rehash server-side), oferece templates exportáveis (**Google Sheets** e **n8n**) e consolida pipeline potencial no painel de conversão.

## Roadmap em Fases (F1–F5)

- **F1: (Concluída)** Arquitetura em grafos (Mermaid em texto), Design System executivo B2B, contratos JSON/LGPD/segurança, motor matemático de **ROI Operacional** (`src/roi_engine.py`), validadores (`src/contracts.py`), testes e CI.
- **F2: (Planejada)** Landing Page completa (`375 px` / `1440 px`) + foto editorial executiva + arte editável no Canva + SEO/JSON-LD/CSP.
- **F3: (Planejada)** Calculadora interativa (`roi_calculator.js`), tracker UTM/eventos (`tracker.js`), formulário de diagnóstico (`lead_form.js`) e templates Sheets/n8n endurecidos.
- **F4: (Planejada)** Gerador sintético de leads e pipeline (`seed=42`), Painel de Conversão (`painel_conversao.html`) e capa `1280×769`.
- **F5: (Planejada)** Testes E2E ponta a ponta (Node VM + navegador real), auditoria independente e deploy automatizado no GitHub Pages.

## Documentação da F1

- [Arquitetura e Engenharia de Grafos](docs/F1_ARQUITETURA_E_GRAFO.md)
- [Contratos de Dados, ROI Operacional, Segurança e LGPD](docs/F1_CONTRATOS_DADOS_E_SEGURANCA.md)

## Como executar lint e testes

```bash
ruff check src tests
python -m pytest -v
```

## Privacidade & Uso de Dados

- Nenhum dado pessoal real ou empresa real é utilizado neste repositório.
- O número de WhatsApp padrão (`5561900000000`) é exclusivamente fictício.
- Segredos e webhooks reais ficam fora do Git via `.env` (consulte `.env.example`).

---

**Autor:** Wendell Barbosa Costa · Tecnólogo em Ciência de Dados e Inteligência Artificial (Instituto Infnet)
