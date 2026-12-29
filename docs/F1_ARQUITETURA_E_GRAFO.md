# F1 — Arquitetura, Engenharia de Grafos & Design System

Projeto: **`veritas-consultoria-b2b-ops`** (*Consultoria B2B fictícia **Veritas Gestão & Consultoria** — Nicho #3*)

A arquitetura foi especificada em **grafos textuais (Mermaid)** e contratos determinísticos antes da implementação visual, fechando a trinca comercial (Saúde + Imobiliário + Consultoria B2B) e conectando diretamente à narrativa de automação B2B (`FrotaLead Ops`).

---

## 1. Grafo de Jornada B2B, Calculadora de ROI, Captação & Pipeline

```mermaid
flowchart LR
    V["Decisor B2B (LinkedIn Ads / Google Ads / Organico / Direto)"] --> LP["Landing Page B2B (Mobile-First + SEO + LGPD)"]
    LP --> ROI["Calculadora de ROI Operacional (Payback e Economia 12m)"]
    LP --> UTM["Tracker de UTMs e Eventos (dataLayer / GA4 / Meta Pixel)"]
    ROI --> CTA_W["Botao WhatsApp (Resumo do ROI + UTM)"]
    ROI --> FORM["Formulario de Diagnostico Executivo LGPD"]
    CTA_W --> DEMO["Fallback Modo Demo (localStorage)"]
    FORM --> HOOK["Webhook Desacoplado (Google Sheets / n8n)"]
    FORM --> DEMO
    UTM --> DASH["Painel de Pipeline & Conversao B2B"]
    DEMO --> DASH
```

---

## 2. Grafo de Módulos e Dependências de Arquivos (F1–F5)

```mermaid
flowchart TD
    INDEX["site/index.html"] --> CSS["site/assets/css/styles.css"]
    INDEX --> CFG["site/assets/js/config.js"]
    INDEX --> ROIJS["site/assets/js/roi_calculator.js"]
    INDEX --> TRK["site/assets/js/tracker.js"]
    INDEX --> LFRM["site/assets/js/lead_form.js"]
    INDEX --> UI["site/assets/js/ui.js"]
    INDEX --> HERO["site/assets/img/hero-veritas-b2b.png"]
    PANEL["site/painel_conversao.html"] --> CSS
    PANEL --> CFG
    PANEL --> SYNDATA["site/assets/js/synthetic_data.js"]
    PANEL --> DASHJS["site/assets/js/dashboard.js"]
    LFRM --> ROIJS
    LFRM --> TRK
    LFRM --> CFG
    LFRM --> INT_GS["integrations/google_sheets_apps_script.gs"]
    LFRM --> INT_N8N["integrations/n8n_lead_capture_workflow.json"]
    INT_DOC["integrations/README_INTEGRACOES.md"] --> INT_GS
    INT_DOC --> INT_N8N
    PY_ROI["src/roi_engine.py"] --> T1["tests/test_f1_arquitetura_e_contratos.py"]
    PY_CON["src/contracts.py"] --> T1
    PY_SYN["src/synthetic_analytics.py"] --> RES["outputs/veritas_conversao_resumo.json"]
    PY_SYN --> SYNDATA
    PY_COV["src/generate_cover.py"] --> CAPA["outputs/capa_veritas_b2b_1280x769.png"]
    ENV[".env.example"] --> T1
    INDEX --> T2["tests/test_f2_landing_page.py"]
    ROIJS --> T3["tests/test_f3_calculadora_e_integracoes.py"]
    LFRM --> T3
    INT_GS --> T3
    INT_N8N --> T3
    DASHJS --> T4["tests/test_f4_painel_e_capa.py"]
    CAPA --> T4
    CI[".github/workflows/ci.yml"] --> T5["tests/test_f5_e2e_e_pages.py"]
    PAGES[".github/workflows/pages.yml"] --> T5
```

---

## 3. Wireframe das 9 Seções da Landing Page B2B

| # | Seção | Objetivo | Elementos Principais |
|---|-------|----------|----------------------|
| 1 | **Header Sticky** | Navegação executiva e contato | Marca `Veritas Gestão & Consultoria`, âncoras (`Trilhas`, `Calculadora ROI`, `Metodologia`, `FAQ`, `Diagnóstico`), botão WhatsApp |
| 2 | **Hero Executivo B2B** | Proposta de valor em até 5 s | Selo `Consultoria fictícia · Portfólio`, H1 direto para eficiência/margem, 2 CTAs (`Simular ROI operacional` + `Falar no WhatsApp`), foto editorial corporativa |
| 3 | **Faixa de Credibilidade Demo** | Ancoragem objetiva | `3 Trilhas B2B`, `Payback em meses`, `Automação + BI`, `Captação LGPD` |
| 4 | **Trilhas de Consultoria (`#trilhas`)** | Apresentar escopo e ticket de referência | **Diagnóstico & Governança Comercial** (R$ 12 mil), **Automação de Processos & CRM (n8n/IA)** (R$ 24 mil), **Reestruturação de Margem & BI Executivo** (R$ 42 mil) — cada card pré-carrega a calculadora |
| 5 | **Calculadora de ROI Operacional (`#calculadora-roi`)** | Qualificar urgência financeira real | Colaboradores (`2–200`), horas manuais/semana (`1–40`), custo/hora (`R$ 25–500`), ganho de eficiência (`10%–80%`), investimento (`R$ 5k–500k`), payback, economia 12m, ROI % e prioridade |
| 6 | **Metodologia em 4 Etapas (`#metodologia`)** | Conectar consultoria à automação | Mapeamento, Arquitetura & Grafo, Automação & BI (n8n/IA/SQL) e Governança Executiva |
| 7 | **FAQ Executivo (`#faq`)** | Responder objeções C-level | Premissas do cálculo de ROI, prazos de implantação, segurança/LGPD, entrega sem lock-in |
| 8 | **Solicitação de Diagnóstico LGPD (`#diagnostico`)** | Capturar lead B2B qualificado | Nome, cargo, empresa, WhatsApp, trilha, porte da empresa, resumo automático do ROI, **checkbox LGPD obrigatório** |
| 9 | **Footer LGPD & Transparência** | Conformidade e painel | Aviso de projeto fictício, resumo LGPD, link para `painel_conversao.html` |

---

## 4. Design System Executivo B2B

Projetado para se diferenciar visualmente da **Lumina Saúde Integrada** (verde-sálvia) e da **Horizonte Prime Imóveis** (azul-marinho e champagne):

- **Carvão Grafite (`--color-primary`):** `#1C1F26` (autoridade executiva, títulos e CTAs primários)
- **Cobre Executivo (`--color-accent`):** `#B85D3B` (acentos estratégicos, selos e barras de destaque)
- **Ardósia Quente (`--color-bg`):** `#F4F3F0` (fundo claro e editorial)
- **Branco (`--color-surface`):** `#FFFFFF` (cards, calculadora e formulário)
- **Tinta (`--color-ink`):** `#12151C` (texto de alto contraste)
- **Verde Confirmação (`--color-success`):** `#1F6F54` (badges positivos, payback e feedback válido)
- **Tipografia:** serif editorial para títulos + sans-serif limpa para leitura e números tabulares (`font-variant-numeric: tabular-nums`).
- **Breakpoints:** `375px` (mobile), `768px` (tablet) e `1024px`/`1440px` (desktop).

---

## 5. Variáveis de Configuração (`.env.example`)

- `SITE_ENV`
- `BRAND_NAME`
- `WHATSAPP_DEMO_NUMBER`
- `GOOGLE_SHEETS_WEBHOOK_URL`
- `N8N_WEBHOOK_URL`
- `GA4_MEASUREMENT_ID`
- `META_PIXEL_ID`
- `PRIVACY_SALT`
