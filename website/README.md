# CA-01 website integration demo

Northline Digital is a fictional website for demonstrating CA-01 Intelligent Lead Management V2.0. The original V2.0 is unchanged. The demo uses a separate n8n webhook workflow and CRM workbook.

## Architecture

Browser → local FastAPI endpoint `POST /api/enquiries` → authenticated n8n webhook → lead validation, duplicate detection, CRM and AI qualification → HTTP response.

The browser sends JSON to the local backend. Only the backend knows the n8n URL and header-auth secret. It forwards the seven intake fields to n8n. Customer-facing responses expose only the agreed outcome and current lead reference.

## Run locally (macOS, Python 3.11+, uv)

1. Publish the **Website Integration Demo** workflow in your isolated n8n instance. Copy its **Production URL**, not the test URL. Confirm that it uses Header Auth under `X-CA01-Webhook-Key`.
2. In the extracted project folder:

```bash
uv venv
uv pip install -r requirements.txt
export CA01_WEBHOOK_URL='http://localhost:5678/webhook/ca01-website-demo'
# If the key is already in your current shell, just export it.
# Otherwise enter the private key at this hidden-input prompt (zsh):
read -s "CA01_WEBHOOK_KEY?Enter webhook key: "
echo
export CA01_WEBHOOK_KEY
.venv/bin/python -m uvicorn app:app --host 127.0.0.1 --port 8001
```

Change the URL if n8n displays a different Production URL. Open http://127.0.0.1:8001/ and use fictional lead names with a test email address that belongs to you. The browser intentionally retains the form data so you can submit the identical request again to demonstrate duplicate handling.

Stop the local server with Ctrl-C and clear your shell variable with `unset CA01_WEBHOOK_KEY` when no longer needed. Do not put the secret in JavaScript, commit it to Git, or share raw webhook header screenshots.

## Response contract

| HTTP | JSON status | Meaning |
|---|---|---|
| 201 | accepted | Lead recorded; reference provided |
| 409 | duplicate | Matching enquiry exists; no repeated qualification |
| 422 | rejected | Invalid input |
| 502/503/504 | unavailable | Connector or upstream confirmation failure |

A 201 response confirms intake, not guaranteed AI or email completion. If the connection times out, a lead may have been recorded; inspect n8n execution before retrying.

## Mock connector tests

```bash
.venv/bin/python -m unittest discover -s tests -v
```

These tests use a simulated upstream; real workflow integration must be tested separately.

## Demonstration limitations

This is a local, single-user demo, not production deployment. Production requires HTTPS, server-side secret management and rotation, a reverse proxy with request limits, abuse prevention, client-specific data processing and privacy controls, operational monitoring, load and concurrency testing, and a reviewed persistence/replay strategy. Browser-side constraints support usability; the n8n workflow remains responsible for its business validation and allowed values.
