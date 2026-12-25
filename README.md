# Intelligent Lead Management System

**AI-assisted lead intake, qualification and business follow-up for service businesses.**

CA-01 is an end-to-end automation portfolio project developed by Muhammad Junaid. It demonstrates how a digital agency or professional services business can capture website enquiries, validate them, prevent repeated processing of exact duplicates, organize a CRM and assist a human representative with lead prioritization.

The project uses a fictional agency, Northline Digital, and synthetic enquiries. It is a locally tested demonstration, not a live client deployment.

## What it does

- Receives website submissions through a FastAPI connector and authenticated n8n webhook.
- Normalizes and validates enquiry fields, recording rejected and duplicate requests separately.
- Registers valid leads in Google Sheets and returns an intake reference.
- Uses structured LLM output to summarize and classify the enquiry; deterministic JavaScript rules calculate the score and priority.
- Updates the lead with the assessment and an advisory next action.
- Sends HTML customer acknowledgements and enriched owner notifications through Gmail.
- Routes AI/scoring failures to manual review, records email delivery failures independently, and logs unhandled workflow errors through a shared error handler.

## Architecture

```mermaid
flowchart TD
    A[Website enquiry] --> B[FastAPI connector]
    B --> C[Authenticated n8n webhook]
    C --> D[Adapt, normalize and validate]
    D -->|Invalid| E[Rejected Leads]
    E --> F[HTTP 422]
    D -->|Valid| G{Exact duplicate?}
    G -->|Yes| H[Duplicate Leads]
    H --> I[HTTP 409]
    G -->|No| J[Register lead in Sheets]
    J --> K[HTTP 201 with reference]
    J --> L[Customer acknowledgement]
    J --> M[Structured AI assessment]
    M --> N[Deterministic scoring]
    M -->|Failure| O[Manual review]
    N -->|Failure| O
    N --> P[Update CRM]
    O --> P
    P --> Q[Owner notification]
    L -. Email failure .-> R[Notification failure log]
    Q -. Email failure .-> R
```

The branches are logical dependencies, not a promise of parallel execution or response timing. HTTP 201 confirms registration, not final delivery of email or completion of the AI assessment. The separate SYS-01 workflow logs unhandled execution failures when configured.

[Detailed architecture and scoring rules](docs/architecture.md)

## Technology

| Layer | Technologies |
| --- | --- |
| Website | HTML, CSS, JavaScript |
| Backend connector | Python 3.12+, FastAPI, HTTPX, Uvicorn, uv |
| Orchestration | n8n, webhooks, JavaScript Code nodes |
| Classification | OpenAI Chat Model, structured output parser |
| Business storage | Google Sheets; n8n Data Tables for failure logs |
| Communications | Gmail OAuth2 |
| Engineering | Validation, deterministic scoring, retries, functional/regression testing, secret scanning, Git |

The LLM is a bounded classification and summarization component. This is **AI-assisted workflow automation, not an autonomous agent**: it does not select or execute arbitrary tools or make binding commercial decisions.

## Demonstrated results

| Verification layer | Recorded result |
| --- | --- |
| V2.0 regression testing | 8/8 numbered scenarios passed, including both email failure subtests; one mapping correction and a known name-formatting limitation |
| External website integration | 7/7 scenarios passed in the original local demo, including authentication, accepted/duplicate/rejected enquiries and browser submissions |
| Connector unit tests | 10/10 mocked tests passed in the new portfolio environment (25 Dec 2026) |
| Model assessment | Both models evaluated on a small fictional test set; the final configured model was GPT-6 Luna |
| Initial portfolio security scan | Staged diff and first Git commit scanned with Gitleaks; no leaks reported (25 Dec 2026) |
| Sanitized workflow verification | 5/5 scenarios passed after import and reconfiguration within an existing n8n instance |

In the recorded six Luna timing measurements, the mean observed node latency was 6.16 seconds. This is a small development sample, not a performance guarantee. The model resisted the direct override attempt in the tested pair, but one maintenance enquiry was conservatively classified as Manual Review rather than the expected Low priority. No accuracy or security guarantee is inferred.

[Evaluation methodology and results](docs/evaluation.md) · [Business case study](docs/case-study.md)

### Sanitized Workflow Verification

On 25 December 2026, both sanitized workflow templates were successfully imported, configured and functionally verified within an existing n8n instance.

Verification covered:

- Valid enquiry registration and CRM recording
- AI qualification and deterministic lead scoring
- Customer acknowledgement and business owner notification
- Duplicate detection and rejection handling
- Webhook authentication
- Centralized error logging
- Successful workflow restoration following controlled failure

**Verification status:** Passed.

**Limitation:** This verification does not constitute independent deployment testing in a fresh environment or production readiness validation.


## Run locally

1. Prepare a compatible n8n instance, a test Google Sheets workbook, two n8n Data Tables and credentials for Header Auth, Google Sheets, Gmail and OpenAI.
2. Import both workflow templates into new workflows and configure them according to [the workflow configuration guide](docs/workflow-configuration.md). Do not overwrite an existing workflow.
3. Configure the website connector with the new production webhook URL and secret.
4. Run the application and submit fictional enquiries using email addresses you control.

From the repository root:

```bash
cd website
uv sync --locked
cp .env.example .env
# Edit .env locally with your webhook URL and private key.
uv run --locked --env-file .env uvicorn app:app --host 127.0.0.1 --port 8001
```

Open http://127.0.0.1:8001/ after configuring and enabling your isolated n8n demo. Never commit the real `.env`.

For the detailed [website setup and API contract](website/README.md), see the website directory. [Example enquiries](examples/README.md) are available for testing.

Run the mocked connector tests from `website/`:

```bash
uv run --locked python -m unittest discover -s tests -v
```

## Demonstration

The following demonstration uses fictional business
enquiries and an isolated test CRM.

### Website lead capture

![Website enquiry form](docs/images/01-website-form.png)

### Workflow implementation

![n8n workflow](docs/images/03-workflow-architecture.png)

### AI qualification

![Qualified lead](docs/images/04-qualified-lead.png)

### Additional demonstration evidence

- [Successful enquiry](docs/images/02-enquiry-accepted.png)
- [Business owner notification](docs/images/05-owner-notification.png)
- [Customer acknowledgement](docs/images/06-customer-acknowledgement.png)
- [Duplicate handling](docs/images/07-duplicate-handling.png)

## Repository layout

```text
website/     FastAPI connector, static website, tests and uv dependency files
workflows/   Sanitized n8n workflow templates
docs/        Architecture, configuration, evaluation and case study
examples/    Fictional request data and test instructions
```

## Limitations and production considerations

This release is a bounded portfolio demonstration. Exact duplicate detection is not transactional idempotency; Google Sheets is not a concurrency-safe production CRM. The application is not publicly hosted, and does not yet provide rate limiting, a production identity or access model, comprehensive privacy/retention controls, load testing, operational SLAs or automated replay of failed qualification.

AI scores are heuristic triage signals, not probabilities of conversion. Human review is required for proposals, deadlines, budgets and client communications based on recommendations. The prompt is evaluated only on a small test set; prompt injection resistance and model output quality need broader evaluation. Name normalization does not implement full title casing. Production deployment also requires a review of spreadsheet formula injection, secret management, monitoring and personal data in free-text enquiries.

## Author

**Muhammad Junaid** — AI Engineering & Business Automation

Project built as a practical engineering portfolio demonstration; no real client outcomes or revenue claims are made.
