# Workflow configuration

CA-01 — Intelligent Lead Management System | V2.0 website integration

These are sanitized **configuration templates**, not a turnkey hosted system. They retain the original workflow logic, node versions, field mappings, response codes and connections, but do not contain the author's credential references, spreadsheet IDs, table IDs, email address, pinned data or instance metadata. Both templates are exported inactive. The original local workflows were tested. On 25 December 2026, both sanitized copies were imported into new verification workflows, reconfigured using existing test credentials and resources, and functionally tested within the same n8n instance. See [evaluation results](evaluation.md) for the five verification scenarios. Each new operator must still configure and test the templates in their own environment; independent fresh-instance deployment has not been verified.

## 1. Prepare the CRM spreadsheet

Create a Google Sheets workbook with the following three tabs. Paste the respective comma-separated header row into row 1 (or split text into columns). Keep the exact field names. Do not add duplicate-related columns to Leads unless you also update the node mappings deliberately. Store phone numbers and IDs as text where practical.

**Leads — 27 columns**
```csv
lead_id,submitted_at,full_name,email,phone,company_name,service_required,budget,message,status,source,service_alignment,requirements_clarity,buying_intent,urgency,lead_summary,business_problem,recommended_solution,recommended_next_action,missing_information,assessment_rationale,budget_readiness,qualification_score,lead_priority,qualification_status,qualified_at,qualification_error
```

**Rejected Leads — 12 columns**
```csv
lead_id,submitted_at,full_name,email,phone,company_name,service_required,budget,message,status,source,rejection_reason
```

**Duplicate Leads — 15 columns**
```csv
lead_id,submitted_at,full_name,email,phone,company_name,service_required,budget,message,status,source,is_duplicate,duplicate_of,duplicate_reason,detected_at
```

The exported sheet nodes use the same workbook. Nodes 04, 06, 07, 11 and 21 must all point to your new workbook. The required tabs are selected by name. Maintain the existing mappings and `lead_id` matching column when refreshing the schema; node 21 updates the qualification fields after the initial registration. Node 07 looks up existing email addresses.

## 2. Prepare n8n Data Tables

In the target n8n project create two tables, with the following user-defined string columns:

**CA-01_Notification_Failure_Log — 9 columns**

```csv
notification_id,lead_id,notification_type,workflow_name,execution_id,failed_node,error_message,occurred_at,status
```

**SYS-01_Workflow_Error_Log — 11 columns**

```csv
error_id,occurred_at,workflow_name,workflow_id,execution_id,failed_node,error_message,execution_url,retry_of,execution_mode,status
```

Do not recreate n8n's automatically generated system columns. Keep the tables in the same project as the workflows (or otherwise make them accessible to the workflows). Replace the data table placeholders with the IDs of the new tables, or select the corresponding tables from the node dropdown. Check the column mapping after reconnecting.

## 3. Import and reconnect

Import the JSON files into separate **new** workflows. Do not overwrite production workflows. Keep them inactive until configuration and tests are complete.

| Workflow / node | Required action |
|---|---|
| SYS-01 node 03 | Replace `YOUR_WORKFLOW_ERROR_TABLE_ID`; verify its column mappings. |
| CA-01 nodes 04, 06, 07, 11, 21 | Attach Google Sheets OAuth2 credentials; replace `YOUR_GOOGLE_SHEET_ID` in each. Verify tab and mapping. |
| CA-01 node 01 | Create/select Header Auth credentials. Header name: `X-CA01-Webhook-Key`. Generate a new secret; never commit it. Keep the webhook's authentication enabled. |
| CA-01 nodes 15 and 16 | Attach Gmail OAuth2 credentials. Replace `owner@example.com` in node 15 with your controlled test mailbox. Node 16 uses the submitted customer address, so test only with addresses you control. |
| CA-01 nodes 17 and 18 | Replace `YOUR_NOTIFICATION_FAILURE_TABLE_ID` in both with the same notification log table. |
| CA-01 OpenAI Chat Model | Attach your OpenAI credential. The exported model is `gpt-6-luna`; verify availability. If changing the model, repeat the qualification and manual-review evaluations. |
| CA-01 workflow settings | Select the newly imported SYS-01 error workflow and save. The old instance-specific workflow ID was removed. |

Keep the structured output parser, scoring code and manual-review branches intact. The owner and customer email failure branches are separate from the centralized unhandled-error workflow.

## 4. Connect the website locally

Use the setup instructions in the `website/` directory. Configure its ignored `.env` with the production webhook URL for the configured local n8n instance and the same new Header Auth secret. Do not place these values in frontend JavaScript, public screenshots, or Git.

The template retains the POST path `ca01-website-demo`. If your existing workflow already uses that path, use a different path for the test import and update the website connector URL accordingly. Do not publish two workflows on the same HTTP method/path.

For a fresh local n8n instance the intended production endpoint is `http://localhost:5678/webhook/ca01-website-demo` (adjust the port/path for your setup). Use the test endpoint while listening for a test event; use the production endpoint only after publishing/enabling the configured workflow. No public deployment is supplied.

## 5. Verify before publishing/enabling for a demo

- [ ] Both workflows import into new workflows without changing the originals.
- [ ] New credential bindings and resource IDs selected; header authentication stays enabled.
- [ ] SYS-01 selected in CA-01 workflow settings.
- [ ] Test workbook and both Data Tables have the required fields.
- [ ] Valid fictional enquiry returns HTTP 201 with a lead reference; CRM row, qualification, owner notification and customer acknowledgement are separately verified.
- [ ] Exact duplicate returns HTTP 409 and records the duplicate without a new valid-lead row.
- [ ] Invalid enquiry returns HTTP 422 with rejection reason and records a rejected lead.
- [ ] Missing/invalid webhook secret is denied before normal processing.
- [ ] AI failure reaches manual review; email failures go to their logs; unhandled production execution error reaches SYS-01.
- [ ] Restore original test settings after fault injection; keep real customer addresses out of testing.

A 201 response confirms acceptance/registration, not that AI processing or email delivery has finished. Verify those separately. These tests do not establish readiness for a public production deployment; consider rate limiting, persistent transactional storage, privacy/retention, concurrency, idempotency, spreadsheet formula injection, operational monitoring and model evaluation before deployment.

## References

- n8n workflow export/import: https://docs.n8n.io/workflows/export-import/
- Google Sheets sheet operations: https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.googlesheets/sheet-operations/
- n8n Data Table operations: https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.datatable/rows/
- n8n error workflow setup: https://docs.n8n.io/flow-logic/error-handling/
