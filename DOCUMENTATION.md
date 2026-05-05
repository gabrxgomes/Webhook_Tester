# Pandapé Webhook Receiver

Receiver de webhooks do Pandapé hospedado no Render — URL pública permanente, sem ngrok, sem precisar de máquina local ligada.

---

## Arquitetura

```
Pandapé  →  Render (URL pública permanente)  →  logs no dashboard do Render
```

O projeto roda na nuvem via [Render](https://render.com). O ngrok foi removido completamente.

---

## Estrutura do projeto

```
Webhook_Tester/
├── webhook_receiver.py   # aplicação principal (Flask)
├── requirements.txt      # dependências Python (flask + gunicorn)
├── render.yaml           # configuração de deploy no Render
├── start.sh              # script para rodar localmente (desenvolvimento)
├── DOCUMENTATION.md      # este arquivo
└── .bearer_token         # token local gerado automaticamente (não commitar)
```

---

## URL e Token

### URL pública (Render)

```
https://webhook-tester-thut.onrender.com/webhook
```

Essa URL é permanente — não muda quando o serviço reinicia.

### Bearer Token

O token é definido na variável de ambiente `WEBHOOK_BEARER_TOKEN` no Render.

**Para consultar ou alterar o token:**

Render dashboard → seu serviço → **Environment** → `WEBHOOK_BEARER_TOKEN`

O Pandapé deve enviar o token assim:

```
Authorization: Bearer SEU_TOKEN_AQUI
```

---

## Cadastrando no Pandapé

| Campo no Pandapé | Valor |
|---|---|
| URL do Webhook | `https://webhook-tester-thut.onrender.com/webhook` |
| Bearer Token | valor de `WEBHOOK_BEARER_TOKEN` no Render |

---

## Vendo os webhooks recebidos

Render dashboard → seu serviço → aba **Logs**

Cada requisição recebida aparece assim:

```
============================================================
[2026-05-05 10:30:00] WEBHOOK RECEIVED
  Method      : POST
  Content-Type: application/json

  --- Body (JSON) ---
  {
    "event": "employee.created",
    "data": {
      "id": 123,
      "name": "João Silva",
      "email": "joao@empresa.com"
    }
  }
============================================================
```

Se o token estiver errado ou ausente:

```
[2026-05-05 10:30:00] UNAUTHORIZED - invalid or missing Bearer token
```

---

## Testando manualmente com curl

```bash
curl -X POST https://webhook-tester-thut.onrender.com/webhook \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{"event": "test", "name": "Gabriel"}'
```

Resposta esperada:

```json
{"status": "received"}
```

---

## UptimeRobot (evitar sleep no plano gratuito)

O Render no plano gratuito coloca o serviço para dormir após 15 minutos sem requisições. O UptimeRobot pinga o endpoint `/health` a cada 5 minutos para manter o serviço ativo.

**Configuração:**

| Campo | Valor |
|---|---|
| Monitor Type | `HTTP(s)` |
| URL | `https://webhook-tester-thut.onrender.com/health` |
| Interval | `5 minutes` |

---

## Rodando localmente (desenvolvimento)

```bash
WEBHOOK_BEARER_TOKEN=seu-token ./start.sh
```

O servidor sobe em `http://localhost:5000`. Para testar localmente:

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Authorization: Bearer seu-token" \
  -H "Content-Type: application/json" \
  -d '{"event": "test", "name": "Gabriel"}'
```

---

## Deploy / atualizações

Qualquer push para a branch `main` no GitHub dispara um novo deploy automático no Render.

```bash
git add .
git commit -m "sua mensagem"
git push origin main
```

---

## Perguntas frequentes

**A URL muda quando o serviço reinicia?**
Não. A URL do Render é permanente. Diferente do ngrok, não precisa atualizar o Pandapé a cada reinício.

**O token muda quando o serviço reinicia?**
Não, desde que `WEBHOOK_BEARER_TOKEN` esteja definido no Render. O valor fica salvo nas variáveis de ambiente do serviço.

**O que acontece se o serviço estiver dormindo?**
A primeira requisição acorda o serviço (leva ~30 segundos). Com o UptimeRobot configurado isso não acontece durante o horário de uso.

**Posso trocar o token?**
Sim. Render dashboard → Environment → edite `WEBHOOK_BEARER_TOKEN` → salve. O serviço reinicia automaticamente com o novo token. Atualize também no Pandapé.
