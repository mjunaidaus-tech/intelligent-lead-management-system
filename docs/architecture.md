# System architecture

CA-01 V2.0 — Intelligent Lead Management System with a website integration connector.

## Component boundaries

| Component | Responsibility |
| --- | --- |
| Browser | Collects enquiry fields and presents the response; never receives the shared n8n secret |
| FastAPI connector | Same-origin HTTP API, request validation, bounded upstream timeout, server-side Header Auth and response contract handling |
| n8n workflow | Adaptation, business validation, exact duplicate routing, CRM registration, notification and qualification orchestration |
| OpenAI structured classification | Four classification labels and six narrative/list assessment fields, using service, budget and enquiry text |
| Deterministic scoring code | Validates allowed categories, computes weighted score, applies priority rules and prepares CRM output |
| Google Sheets | Leads, Rejected Leads and Duplicate Leads tabs |
| Gmail | Customer acknowledgement and enriched owner notification |
| n8n Data Tables | Separate notification failure and centralized workflow error logs |
| Human owner | Reviews assessments, clarifies requirements and makes commercial decisions |

Contact identity fields are not included in the explicit model prompt. Free-text requirements can nonetheless contain personal information, so this does not establish anonymization or privacy compliance.

## Workflow topology

```mermaid
flowchart TB
    W[01 Website Webhook] --> A[01A Adapt Website Payload]
    A --> N[02 Normalize Lead Data]
    N --> V{03 Validate Lead}
    V -->|False| R[05 Handle Invalid]
    R --> R2[06 Record Rejected]
    R2 --> R3[13 HTTP 422]
    V -->|True| S[07 Search Existing Leads]
    S --> C[08 Compare Enquiries]
    C --> DUP{09 Is Duplicate}
    DUP -->|True| H[10 Handle Duplicate]
    H --> H2[11 Record Duplicate]
    H2 --> H3[14 HTTP 409]
    DUP -->|False| L[04 Record Valid Lead]
    L --> ACK[16 Customer Acknowledgement]
    ACK -. Error .-> ACERR[18 Log Customer Email Failure]
    L --> RESP[12 HTTP 201]
    L --> AI[19 AI Qualify Lead]
    MODEL[OpenAI Chat Model] -. Model .-> AI
    PARSER[Structured Output Parser] -. Schema .-> AI
    AI -->|Success| SCORE[20 Calculate Lead Score]
    AI -->|Error| MAN[23 Prepare Manual Review]
    SCORE -->|Error| MAN
    SCORE -->|Success| UPDATE[21 Update Lead Qualification]
    MAN --> UPDATE
    UPDATE --> BUILD[22 Build Owner Notification]
    BUILD --> EMAIL[15 Notify Business Owner]
    EMAIL -. Error .-> EMERR[17 Log Owner Email Failure]
```

The diagram represents logical connections in the exported workflow, not guaranteed concurrent execution. The valid record is first created with qualification status Pending; node 21 updates it after scoring or fallback.

Unhandled execution errors are routed via n8n workflow settings, not through a normal visible main-workflow edge:

```mermaid
flowchart LR
    F[Unhandled execution failure] --> E[SYS-01 Error Trigger]
    E --> N[Normalize Error Data]
    N --> D[Workflow Error Log]
```

Independent notification failures are handled via their own node error outputs instead.

## Validation and duplicate policy

The adapter accepts a JSON object, handles missing/null fields and rejects non-text values. It validates service and budget choices; optional budget may be blank. Business rules require a name of at least two characters, a basic email pattern, a supported service and a message of at least ten characters. Data is normalized before the search.

The duplicate search first retrieves existing records for the normalized email, and compares the service and enquiry message. An existing email with a new requirement can become a separate new lead. Duplicates are recorded separately; ordinary acknowledgement and AI qualification are bypassed. This mechanism is not atomic under concurrent submissions.

## AI qualification

The model produces `service_alignment`, `requirements_clarity`, `buying_intent`, `urgency`, `lead_summary`, `business_problem`, `recommended_solution`, `recommended_next_action`, `missing_information` and `assessment_rationale`.

The model does not directly assign the score. Node 20 checks the allowed categorical values and adds the points below:

| Dimension | Categories and points | Maximum |
| --- | --- | ---: |
| Service alignment | strong 30; partial 15; unclear/mismatched 0 | 30 |
| Requirements clarity | clear 25; partial 15; vague 5 | 25 |
| Buying intent | explicit 20; exploring 10; unclear 0 | 20 |
| Urgency | time_sensitive 10; flexible 5; unknown 0 | 10 |
| Budget readiness | contains digits 15; otherwise 0 | 15 |
| **Total** | | **100** |

Priority is assigned in this order:

1. Unclear or mismatched alignment: **Manual Review**, regardless of score.
2. Score at least 75 with strong alignment: **High**.
3. Score at least 45: **Medium**.
4. Otherwise: **Low**.

For technical AI/scoring failures, node 23 preserves the original lead, assigns Manual Review and leaves the score and qualification timestamp blank; it records a generic qualification error and recommends human assessment.

The scoring weights are illustrative business rules. They need calibration to a real client's service catalog and business outcomes; they are not trained or calibrated conversion probabilities. A status of Qualified means the assessment completed, not that a customer has agreed to buy.

## Reliability and response contract

The Sheets nodes use row matching by lead ID for registration/upserts and qualification updates; selected operations have retry settings. There is a separate centralized error handler for unhandled execution failures. The website backend accepts only the expected status-and-payload combination from the webhook, rather than forwarding raw errors.

HTTP 201 with a lead reference confirms registration only. HTTP 409 indicates a duplicate, and HTTP 422 indicates rejection. Connector failures or ambiguous confirmations are represented separately (502/503/504).

## Configuration and extensions

See [workflow configuration](workflow-configuration.md) for the exact spreadsheet and Data Table schemas. Public templates omit the original credential bindings, instance IDs, owner email and original resource IDs, with activation disabled. Before a live client deployment, replace the fictional service catalog and priorities with agreed business requirements, connect the client's backend/CRM and implement the production controls listed in the [root README](../README.md).
