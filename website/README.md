# CA-01 website integration demo

Northline Digital is a fictional website for demonstrating the Intelligent Lead Management System. The browser posts JSON to a local FastAPI endpoint; the backend forwards seven enquiry fields to the authenticated n8n webhook. The shared secret stays on the server.

## Prerequisites

- Python 3.12+ and uv.
- Configured isolated n8n Website Integration Demo and SYS-01 Error Handler workflows; see [workflow configuration](../docs/workflow-configuration.md).
- Google Sheets, Gmail, OpenAI and header-auth credentials configured in n8n.
- A controlled test mailbox and fictional submissions.

## Start the local server

From the repository root:

```bash
cd website
uv sync --locked
cp .env.example .env
```

Edit `.env` locally. The example file contains configuration names and a placeholder only.

| Environment variable | Purpose |
| --- | --- |
| `CA01_WEBHOOK_URL` | The configured n8n production webhook URL, such as `http://localhost:5678/webhook/ca01-website-demo` |
| `CA01_WEBHOOK_KEY` | Your newly generated private Header Auth secret, for header `X-CA01-Webhook-Key` |

Ensure the URL matches the published test/demo workflow. Use an ASCII secret without invisible whitespace or control characters. Do not put the key in JavaScript, Git, logs, screenshots or shell history.

```bash
uv run --locked --env-file .env uvicorn app:app --host 127.0.0.1 --port 8001
```

Open http://127.0.0.1:8001/ and submit a fictional enquiry with an email you control. The browser retains form data to make exact duplicate testing easier. Stop Uvicorn with Ctrl-C.

The explicit `--env-file` option passes dotenv configuration to the application process. See [uv CLI reference](https://docs.astral.sh/uv/reference/cli/) and [locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/).

## Interface

Browser endpoint: `POST /api/enquiries`

JSON fields: `full_name`, `email`, `phone`, `company_name`, `service_required`, `budget` and `message`. Name, email, service and message are validated by the workflow; phone, company and budget are optional. The connector also enforces text types and field lengths.

| HTTP status | JSON status | Meaning |
| --- | --- | --- |
| 201 | accepted | Lead registered; includes `lead_id` |
| 409 | duplicate | Matching enquiry already exists |
| 422 | rejected | Invalid enquiry or request; a workflow rejection can include `rejection_reason` |
| 502 | unavailable | Upstream unreachable, invalid confirmation or other unexpected response |
| 503 | unavailable | Local connector configuration missing or invalid |
| 504 | unavailable | Upstream confirmation timed out |

A 201 response confirms intake, not completion of qualification or email delivery. If the response times out, the lead may already have been stored; inspect the workflow and CRM before retrying. Raw provider errors are not returned by the connector.

## Automated tests

From `website/`:

```bash
uv run --locked python -m unittest discover -s tests -v
```

The suite uses mocked upstream responses and does not need a real webhook secret, running n8n instance, Google account or OpenAI key. Ten tests passed on 25 Dec 2026. A Starlette TestClient deprecation warning was observed, without test failure. Live integration must be checked separately.

## Scope and security

The local server is bound to loopback. The demo has not been hardened for a public deployment. Use controlled test accounts and isolated resources. Do not publish the original private n8n exports or execution records. Configure production HTTPS, authentication, rate limits, abuse prevention, persistence and privacy controls before external use.

