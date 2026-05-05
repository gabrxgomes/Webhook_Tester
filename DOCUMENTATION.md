# Pandapé Webhook Receiver

Webhook receiver for Pandapé integrations, hosted on Render with a permanent public URL — no ngrok, no local machine required.

---

## Architecture

```
Pandapé  →  Render (permanent public URL)  →  logs on Render dashboard
```

The project runs on the cloud via [Render](https://render.com). ngrok has been completely removed.

---

## Project structure

```
Webhook_Tester/
├── webhook_receiver.py   # main application (Flask)
├── requirements.txt      # Python dependencies (flask + gunicorn)
├── render.yaml           # Render deployment configuration
├── start.sh              # script to run locally (development only)
├── DOCUMENTATION.md      # this file
└── .bearer_token         # auto-generated local token (do not commit)
```

---

## URL and Token

### Public URL (Render)

```
https://webhook-tester-thut.onrender.com/webhook
```

This URL is permanent — it does not change when the service restarts.

### Bearer Token

The token is defined in the `WEBHOOK_BEARER_TOKEN` environment variable on Render.

**To view or change the token:**

Render dashboard → your service → **Environment** → `WEBHOOK_BEARER_TOKEN`

Pandapé must send the token in every request as:

```
Authorization: Bearer YOUR_TOKEN_HERE
```

---

## Setting up in Pandapé

| Field in Pandapé | Value |
|---|---|
| Webhook URL | `https://webhook-tester-thut.onrender.com/webhook` |
| Bearer Token | value of `WEBHOOK_BEARER_TOKEN` on Render |

---

## Viewing received webhooks

Render dashboard → your service → **Logs** tab

Each received request is printed like this:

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
      "name": "John Smith",
      "email": "john@company.com"
    }
  }
============================================================
```

If the token is wrong or missing:

```
[2026-05-05 10:30:00] UNAUTHORIZED - invalid or missing Bearer token
```

---

## Testing manually with curl

```bash
curl -X POST https://webhook-tester-thut.onrender.com/webhook \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{"event": "test", "name": "Gabriel"}'
```

Expected response:

```json
{"status": "received"}
```

---

## UptimeRobot (prevent sleep on free tier)

Render's free tier puts the service to sleep after 15 minutes of inactivity. UptimeRobot pings the `/health` endpoint every 5 minutes to keep the service alive.

**Configuration:**

| Field | Value |
|---|---|
| Monitor Type | `HTTP(s)` |
| URL | `https://webhook-tester-thut.onrender.com/health` |
| Interval | `5 minutes` |

---

## Running locally (development)

```bash
WEBHOOK_BEARER_TOKEN=your-token ./start.sh
```

The server starts at `http://localhost:5000`. To test locally:

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"event": "test", "name": "Gabriel"}'
```

---

## Deploying updates

Any push to the `main` branch on GitHub triggers an automatic redeploy on Render.

```bash
git add .
git commit -m "your message"
git push origin main
```

---

## FAQ

**Does the URL change when the service restarts?**
No. The Render URL is permanent. Unlike ngrok, there is no need to update Pandapé after every restart.

**Does the token change when the service restarts?**
No, as long as `WEBHOOK_BEARER_TOKEN` is set on Render. The value is stored in the service environment variables and persists across restarts.

**What happens if the service is sleeping?**
The first request wakes it up (takes ~30 seconds). With UptimeRobot configured this will not happen during normal usage hours.

**How do I change the token?**
Render dashboard → Environment → edit `WEBHOOK_BEARER_TOKEN` → save. The service restarts automatically with the new token. Remember to update it in Pandapé as well.
