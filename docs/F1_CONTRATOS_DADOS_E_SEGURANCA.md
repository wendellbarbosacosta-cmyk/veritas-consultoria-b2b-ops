# F1 — Contratos de Dados, ROI Operacional, Segurança e LGPD

Projeto: **`veritas-consultoria-b2b-ops`** (*Veritas Gestão & Consultoria — Dados 100% Sintéticos*)

---

## 1. Contrato `SimulacaoRoiOperacional`

Saída determinística produzida por `src/roi_engine.py` (`simular_roi_operacional`) e espelhada em JavaScript na Fase 3 (`site/assets/js/roi_calculator.js`).

```json
{
  "colaboradores": 12,
  "horas_manuais_semana": 8.0,
  "custo_hora_brl": 65.0,
  "ganho_eficiencia_pct": 45.0,
  "investimento_projeto_brl": 24000.0,
  "horas_manuais_mes": 415.7,
  "horas_recuperadas_mes": 187.1,
  "economia_mensal_brl": 12158.64,
  "economia_anual_brl": 145903.68,
  "ganho_liquido_12m_brl": 121903.68,
  "roi_12m_pct": 507.9,
  "payback_meses": 2.0,
  "classificacao_prioridade": "Alta Prioridade"
}
```

### Regras de validação
- Nenhum parâmetro numérico aceita valores booleanos (`True`/`False`).
- `colaboradores`: inteiro entre `2` e `200`.
- `horas_manuais_semana`: entre `1.0` e `40.0` horas por colaborador.
- `custo_hora_brl`: entre `25.0` e `500.0`.
- `ganho_eficiencia_pct`: entre `10.0` e `80.0`.
- `investimento_projeto_brl`: entre `5.000,00` e `500.000,00`.
- `SEMANAS_POR_MES = 4.33`.
- Classificação de prioridade pelo payback (sem arredondamento prematuro):
  - `<= 4.0` meses: **`Alta Prioridade`**
  - `<= 8.0` meses: **`Prioridade Média`**
  - `> 8.0` meses: **`Avaliação Estratégica`**

---

## 2. Contrato `LeadB2BPayload`

Validado por `src/contracts.py` (`validar_lead_b2b`) e, nas fases seguintes, pelo formulário frontend e pelos templates de webhook (Google Sheets e n8n).

```json
{
  "nome": "Henrique Salgado",
  "cargo": "Diretor de Operações",
  "empresa": "Alfa Logística Demo",
  "whatsapp_mascarado": "(61) *****-4321",
  "contato_hash_sha256": "<64-hex-sha256>",
  "trilha": "Automação de Processos & CRM (n8n/IA)",
  "pipeline_potencial_brl": 24000.0,
  "porte_empresa": "31 a 80 colaboradores",
  "mensagem": "Queremos automatizar triagem comercial e dashboards.",
  "consentimento_lgpd": true,
  "utm_source": "linkedin_ads",
  "utm_medium": "cpc",
  "utm_campaign": "diagnostico_b2b"
}
```

### Regras obrigatórias
- `nome`, `cargo` e `empresa` sanitizados (mínimo `2` caracteres cada).
- `trilha` deve pertencer exatamente às 3 trilhas oficiais:
  - `Diagnóstico & Governança Comercial` (`R$ 12.000,00`)
  - `Automação de Processos & CRM (n8n/IA)` (`R$ 24.000,00`)
  - `Reestruturação de Margem & BI Executivo` (`R$ 42.000,00`)
- `porte_empresa` deve pertencer às 4 faixas:
  - `10 a 30 colaboradores`
  - `31 a 80 colaboradores`
  - `81 a 200 colaboradores`
  - `Acima de 200 colaboradores`
- `consentimento_lgpd` deve ser estritamente booleano `true` (`=== true` / `is True`).
- Telefone brasileiro válido (`10` ou `11` dígitos sem DDI, aceitando prefixo `55`). **O telefone bruto nunca é persistido ou enviado** — apenas `whatsapp_mascarado` (`(DD) *****-XXXX` ou `(DD) ****-XXXX`) e `contato_hash_sha256`.

---

## 3. Contrato `TrackingEvent`

Eventos aceitos (`EVENTOS_VALIDOS`):

1. `page_view`
2. `section_view`
3. `roi_calculation_run`
4. `cta_whatsapp_click`
5. `form_start`
6. `lead_submit_success`
7. `lead_submit_error`

```json
{
  "event_name": "roi_calculation_run",
  "page_path": "/index.html",
  "section": "calculadora-roi",
  "utm_source": "linkedin_ads",
  "utm_medium": "cpc",
  "utm_campaign": "diagnostico_b2b",
  "metadata": {
    "prioridade": "Alta Prioridade",
    "payback_meses": "2.0"
  }
}
```

---

## 4. Política de Segurança & LGPD

- **CSP estrita** nas páginas HTML da F2–F4:
  `default-src 'self'; img-src 'self' data: https:; style-src 'self'; script-src 'self'; connect-src 'self' https:; form-action 'self'; base-uri 'self'; object-src 'none'`
- **Zero código inseguro:** proibido `<script>`/`<style>` inline (exceto `application/ld+json`), handlers `on*=`, `.innerHTML`, `.outerHTML`, `eval`, `new Function`, `document.write`, `insertAdjacentHTML` e `.style.`.
- **Sanitização anti-XSS:** decodificação de entidades HTML (backend), remoção de blocos `<script>`/`<style>`, tags e caracteres de controle.
- **Proteção contra Formula Injection (F3):** prefixar `'` em células iniciadas por `=`, `+`, `-`, `@`, `\t` ou `\r` no Google Apps Script e no n8n.
- **Rehash server-side com `PRIVACY_SALT` (F3):** no cliente é gerado `contato_hash_sha256` (`SHA-256` em hex de 64 chars) sem expor telefone bruto; nos webhooks (Apps Script e n8n), quando `PRIVACY_SALT` estiver configurado no ambiente do servidor, aplica-se `SHA256(PRIVACY_SALT + ":" + client_hash)`.
- **Segredos:** nenhuma credencial, token ou URL real de webhook é versionada no repositório.
