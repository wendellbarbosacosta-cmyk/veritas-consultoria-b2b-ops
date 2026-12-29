# Guia de Integrações — Veritas Gestão & Consultoria (F3)

Estes templates foram desenhados para funcionar **sem credenciais fixas no código** e sem dependência da conta do autor.

## 1. Google Sheets via Apps Script

1. Crie uma planilha no Google Sheets e copie o `SPREADSHEET_ID`.
2. Abra **Extensões → Apps Script** e cole o conteúdo de `integrations/google_sheets_apps_script.gs`.
3. Em **Configurações do Projeto → Propriedades do Script**, adicione:
   - `SPREADSHEET_ID` (obrigatório)
   - `SHEET_NAME` (opcional, padrão `Leads_Veritas`)
   - `PRIVACY_SALT` (recomendado — ativa rehash SHA-256 server-side sobre `contato_hash_sha256`)
4. Implante como **App da Web** (`Executar como: Eu`, acesso restrito conforme política do cliente) e copie a URL `https://...` para `GOOGLE_SHEETS_WEBHOOK_URL` em `site/assets/js/config.js` (com `SITE_ENV: "production"`).

## 2. Automação via n8n

1. Importe `integrations/n8n_lead_capture_workflow.json` na sua instância n8n.
2. Configure as variáveis de ambiente:
   - `PRIVACY_SALT` (recomendado para rehash SHA-256 server-side)
   - `GOOGLE_SHEETS_SPREADSHEET_ID`
   - `CRM_WEBHOOK_URL` (recebe apenas metadados operacionais sem PII: `lead_id`, `trilha`, `pipeline_potencial_brl`, `porte_empresa`, `utm_source`)
3. Conecte sua própria credencial do Google Sheets no nó `Registrar Lead (Google Sheets)` e ative o fluxo.
4. Copie a URL HTTPS do webhook para `N8N_WEBHOOK_URL` em `site/assets/js/config.js`.

## Garantias de Segurança

- Consentimento LGPD booleano estrito (`consentimento_lgpd === true`).
- Sanitização anti-XSS e bloqueio de **Formula Injection** (`=`, `+`, `-`, `@`, `\t`, `\r`).
- Telefone bruto **nunca** é enviado ou armazenado: apenas `whatsapp_mascarado` e hash SHA-256.
- Timeout de `8.000 ms` com `AbortController` e fallback seguro em `localStorage`.
