# Pandapé Webhook Receiver

Receiver local de webhooks para integração com o Pandapé, exposto via ngrok sem necessidade de deploy.

---

## Pré-requisitos

| Ferramenta | Como verificar |
|---|---|
| Python 3.x | `python --version` no terminal |
| Flask | já instalado (`pip install flask` foi executado uma vez) |
| ngrok | já instalado via npm |
| VS Code | extensão **Python** (ms-python.python) instalada |

---

## Estrutura do projeto

```
webhook_tester/
├── webhook_receiver.py   # aplicação principal
├── .bearer_token         # token gerado automaticamente (não commitar)
├── requirements.txt      # dependências Python
├── DOCUMENTATION.md      # este arquivo
└── .vscode/
    └── launch.json       # configuração do botão Play do VS Code
```

---

## Bearer Token

### Como funciona

O Bearer Token é a "senha" que o Pandapé precisa enviar em cada requisição para provar que é ele quem está mandando. Você cadastra esse token no frontend do Pandapé e o receiver verifica em toda requisição recebida.

### Geração automática

**Você não precisa criar o token manualmente.**

Na primeira vez que pressionar o Play no VS Code, o script:

1. Verifica se existe o arquivo `.bearer_token` na pasta do projeto
2. Se não existir, gera um token seguro automaticamente com 32 bytes aleatórios
3. Salva o token no arquivo `.bearer_token`
4. Usa esse mesmo token em todas as execuções seguintes

O token aparece no terminal assim que o servidor inicia:

```
============================================================
  Pandape Webhook Receiver
  Port        : 5000
  Endpoint    : POST /webhook
  Bearer token: xK9mP2vQrT8nL4jW...   <-- copie este valor
  Token source: C:\...\webhook_tester\.bearer_token
============================================================
```

### Onde encontrar o token depois

- **No terminal do VS Code** — exibido toda vez que o Play é pressionado
- **No arquivo `.bearer_token`** — abra com qualquer editor de texto

### Trocar o token (opcional)

Para usar um token customizado, basta deletar o arquivo `.bearer_token` e criar um novo:

1. Delete `.bearer_token`
2. Pressione Play — um novo token será gerado

Ou defina manualmente: abra `.bearer_token`, apague o conteúdo e escreva o token desejado.

---

## Rodando a aplicação

### Passo 1 — Abrir o projeto no VS Code

`File → Open Folder → C:\Users\Gabriel\Desktop\webhook_tester`

### Passo 2 — Pressionar Play (F5)

No canto superior esquerdo do VS Code, selecione a configuração **"Pandape Webhook Receiver"** e pressione o botão Play (ou `F5`).

O terminal integrado vai mostrar:

```
============================================================
  Pandape Webhook Receiver
  Port        : 5000
  Endpoint    : POST /webhook
  Bearer token: xK9mP2vQrT8nL4jW...
  Token source: C:\..\.bearer_token
============================================================

 * Running on http://0.0.0.0:5000

============================================================
  ngrok tunnel ready!

  Paste these in Pandape:
  URL  : https://xxxx.ngrok-free.app/webhook
  TOKEN: xK9mP2vQrT8nL4jW...
============================================================
```

### Passo 3 — Cadastrar no Pandapé

Acesse o frontend do Pandapé e localize a configuração de webhook. Preencha:

| Campo no Pandapé | Valor |
|---|---|
| URL do Webhook | `https://xxxx.ngrok-free.app/webhook` |
| Bearer Token | o token exibido no terminal |

> **Atenção:** a URL do ngrok muda toda vez que o servidor é reiniciado (plano gratuito).
> Sempre copie a URL nova do terminal após pressionar Play e atualize no Pandapé.

---

## O que aparece no terminal ao receber um webhook

Cada requisição recebida do Pandapé imprime no terminal do VS Code:

```
============================================================
[2026-04-19 10:30:00] WEBHOOK RECEIVED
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

Se o token enviado estiver errado ou ausente:

```
[2026-04-19 10:30:00] UNAUTHORIZED - invalid or missing Bearer token
```

---

## Testando manualmente (opcional)

Para simular uma requisição do Pandapé sem precisar do Pandapé, abra um segundo terminal e rode:

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d "{\"event\": \"test\", \"data\": {\"id\": 1}}"
```

Substitua `SEU_TOKEN_AQUI` pelo token exibido no terminal.

---

## Parando a aplicação

Pressione o botão **Stop** (quadrado vermelho) no VS Code ou `Shift+F5`.

Isso encerra o Flask. O processo do ngrok pode continuar rodando em background — feche pelo Gerenciador de Tarefas se necessário (processo `ngrok`).

---

## Perguntas frequentes

**O token muda quando reinicio?**
Não. O token fica salvo em `.bearer_token` e é reutilizado. Só muda se você deletar esse arquivo.

**A URL do ngrok muda quando reinicio?**
Sim, no plano gratuito do ngrok a URL muda a cada reinício. Sempre copie a URL nova do terminal e atualize no Pandapé.

**Posso usar um token que eu mesmo escolhi?**
Sim. Abra o arquivo `.bearer_token`, apague o conteúdo e escreva o token desejado. Salve e pressione Play.

**O que é o arquivo `.bearer_token`?**
É um arquivo de texto simples com uma linha contendo o token. Não deve ser versionado no git (adicione ao `.gitignore` se usar controle de versão).
