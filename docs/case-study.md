# Case study — Intelligent Lead Management System

**Client scenario:** Northline Digital, a fictional digital services agency.

**Project:** CA-01, V2.0 with external website integration  
**Role:** Muhammad Junaid — design, implementation, testing and documentation  
**Status:** Local functional demonstration; not a paid client engagement or hosted production service.

## Business problem

Incoming enquiries can contain incomplete details, repeated submissions or a service request that does not match the customer's message. A small business may need to copy the information into a spreadsheet, acknowledge the customer, assess commercial intent and notify a team member. As submission volume grows, this manual process can delay follow-up and make lead records inconsistent.

The scenario illustrates a business process rather than a claim about an actual agency's operating data.

## Solution

The system accepts enquiries through a website, validates and normalizes them, records the allowed outcomes in a structured CRM and returns a clear result to the customer. Valid unique submissions generate an acknowledgement and an advisory AI assessment with service fit, specific requirements, buying intent, urgency, a summary, suggested next action and missing information.

Business-defined points are assigned in code rather than trusting an LLM-generated score. High, Medium and Low priorities help organize the owner's workload; mismatched or unclear service alignment and technical failures are directed to manual review. The owner retains decision-making authority.

## Development progression

| Release | Capability added |
| --- | --- |
| V1.0 | Lead capture, normalization, validation and recording |
| V1.1 | Exact duplicate detection, upserts, selected retries, centralized error handling and structured outcomes |
| V1.2 | HTML customer acknowledgement and business owner notification; independent notification failure logs |
| V2.0 | Structured AI classification, deterministic scoring, CRM enrichment and manual-review fallback |
| Website integration | External form, FastAPI connector, authenticated webhook and HTTP response contract |

## Engineering decisions

- **Bounded AI use:** the model is limited to analysis; deterministic code handles scoring and workflow decisions.
- **Initial persistence before assessment:** the lead is registered first, reducing dependence on a successful model call.
- **Separate handling of failures:** notification failures do not automatically invalidate a received enquiry; qualification failure results in manual review.
- **Reusable adapter:** a separate payload adapter maps a website request into the existing workflow's internal field names.
- **Credential separation:** server-side secret in the connector, no credential value in the browser, ignored local environment file, sanitized workflow templates.
- **Reproducibility:** project dependencies declared in pyproject.toml, locked with uv; public workflow configuration documented rather than embedded with private resource references.

## Evidence

The V2.0 release passed eight numbered regression scenarios after corrective retesting; the website integration passed seven development scenarios. A new local portfolio environment passed all ten mocked connector tests. The final model was tested on fictional clear, exploratory, mismatched and prompt-injection inputs. Initial Git content and history scans reported no leaks.

See [evaluation results](evaluation.md) for individual observations and caveats. Both sanitized workflow templates were imported into new workflows, reconfigured and functionally verified on 25 December 2026 using existing test resources within the same n8n instance. Five final verification scenarios covered acceptance and qualification, email delivery, duplicate and rejection routing, authentication, and centralized error logging and restoration. Independent testing on a clean n8n installation and production readiness validation remain outstanding.

## Business value and boundaries

The demonstration shows how a business can automate repetitive data entry, apply consistent first-pass triage, reduce repeated handling of exact duplicates and make failure records visible. These are intended benefits, not measured savings, conversion increases or realized revenue. Evaluation with a real business would require baseline handling times, representative enquiries, actual sales outcomes and operational requirements.

A real implementation would replace the fictional website, service catalog and Sheets-based CRM with the client's agreed interfaces and storage; configure approved credentials and data handling; calibrate priorities; and validate deployment, privacy, access controls, concurrency, recovery and monitoring. Proposals, budgets and delivery commitments remain human decisions.
