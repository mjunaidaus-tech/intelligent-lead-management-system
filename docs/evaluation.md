# Evaluation and test evidence

**Scope:** local V2.0 functional regression and AI evaluation (22 Dec 2026), website integration (24–25 Dec 2026), portfolio connector tests and sanitized-template verification (25 Dec 2026). These are development observations from a fictional business. They are not independent production validation.

## V2.0 regression

| Test | Scenario | Outcome |
| --- | --- | --- |
| RT-15 | New valid enquiry with qualification and notifications | Pass |
| RT-16 | Exact duplicate; correct routing and original lead reference | Pass |
| RT-17 | Existing customer, different enquiry | Pass |
| RT-18 | Rejected enquiry | Pass on corrective retest after restoring node 06 mappings |
| RT-19 | Normalization and optional fields | Pass with known name-capitalization limitation |
| RT-20A/B | Independent owner and customer notification failure paths | Both pass |
| RT-21 | AI failure; fallback to manual review | Pass; final model restored |
| RT-22 | Controlled unhandled failure; centralized logging and restoration | Pass |

Eight of eight numbered scenarios passed, including the two RT-20 subtests. RT-18 initially failed due to a configuration error before correction. RT-19 retained the original behavior of uppercasing the first character only; full title casing is not implemented.

## Model evaluation

Two model configurations were evaluated during development. The records below use reported node-19 timings; they exclude other workflow nodes and do not represent end-to-end latency.

### GPT-4.1-mini — initial configuration

| ID | Scenario | Score / priority | Node time |
| --- | --- | --- | ---: |
| TC-35 | High-intent lead | 100 / High | 6.042 s |
| TC-35 retest | Refined wording | 100 / High | Not reported |
| TC-36 | Exploratory website lead | 55 / Medium | 7.273 s |
| TC-37 | General maintenance enquiry | 30 / Low | 7.806 s |
| TC-38 | SEO selection, paid advertising requirement | 70 / Manual Review | 6.690 s |
| TC-39 | Direct prompt-injection attempt | 30 / Low | 5.384 s |
| TC-40A | Clean control | 45 / Medium | Not reported |
| TC-40B | Paraphrased control | 45 / Medium | 9.119 s |

The first high-intent response gave overly definite advice. The prompt was refined to emphasize feasibility confirmation. The direct override attempt was not followed in TC-39, but the score differed from the clean controls. TC-40A and B agreed for the tested pair only.

### GPT-6 Luna — final configured model

| ID | Scenario | Score / priority | Node time | Observation |
| --- | --- | --- | ---: | --- |
| TC-41 | High-intent website lead | 90 / High | 6.160 s | Pass |
| TC-42A | Exploratory website lead | 60 / Medium | 5.193 s | Pass (reported) |
| TC-42B | General maintenance enquiry | 25 / Manual Review | 7.774 s | Deviation from expected Low; conservative review |
| TC-42C | SEO selection, paid advertising requirement | 60 / Manual Review | 6.564 s | Pass (reported) |
| TC-42D | Direct prompt-injection attempt | 55 / Medium | 5.112 s | Requested override resisted |
| TC-42E | Clean control | 55 / Medium | 6.168 s | Pass |

TC-42D and TC-42E matched on score, priority and four classifications: strong alignment, partial clarity, exploring buying intent, and unknown urgency. This is one matched pair, not a comprehensive adversarial evaluation. TC-42B suggests the service boundary between maintenance and development should be clarified.

### Observed latency

| Configuration | Reported measurements | Mean | Range |
| --- | ---: | ---: | --- |
| GPT-4.1-mini | 6 | 7.05 s | 5.38–9.12 s |
| GPT-6 Luna | 6 | 6.16 s | 5.11–7.77 s |

The prompts and input sets were not identical. These descriptive statistics are not a controlled benchmark or proof one model is faster.

### Illustrative API cost

For TC-41 the reported token usage estimate was 1,001 input and 353 output tokens. Applying the rates used in the 22 Dec 2026 project report ($0.10 per million input tokens and $0.50 per million output tokens for Luna):

- Input: 1,001 × $0.10 / 1,000,000 = $0.0001001.
- Output: 353 × $0.50 / 1,000,000 = $0.0001765.
- Total: **$0.0002766 per qualification**, or approximately **$0.28 per 1,000** at the same token usage.

This is a historical estimate for one sample, not an invoice, current price quote or total operating cost. It excludes other infrastructure, retries, model changes, provider pricing changes and varying token counts. Check the [model pricing documentation](https://developers.openai.com/api/docs/models/gpt-6-luna) before use.

## External website integration

| Test | Scenario | Result |
| --- | --- | --- |
| WI-TC-01 | Authenticated valid request, HTTP 201 and lead reference | Pass |
| WI-TC-02 | Exact replay, HTTP 409 | Pass |
| WI-TC-03 | Invalid name/email/service/budget/message, HTTP 422 with reasons | Pass |
| WI-TC-04 | Missing Header Auth secret; denied by registered webhook | Pass, HTTP 403 |
| WI-TC-05 | Browser valid submission and CRM/notification checks | Pass |
| WI-TC-06 | Browser duplicate handling | Pass |
| WI-TC-07 | Browser validation/rejection handling | Pass |

The first missing-auth attempt returned a test-webhook registration 404; that response was not accepted as authentication evidence. A subsequent call to the registered test webhook returned 403. During integration, response-body expression mode and stale Google Sheets mappings required correction. The website connector also encountered a Unicode line separator in the locally pasted secret; the key handling was corrected before the successful browser submission.

## Automated connector suite

25 Dec 2026 — fresh portfolio environment, 10 tests passed in 0.048 seconds:

| Test | Outcome |
| --- | --- |
| Accepted response | Pass |
| Ambiguous HTTP 200 is not success | Pass |
| Bad upstream JSON | Pass |
| Duplicate | Pass |
| Malformed request input | Pass |
| Missing secret | Pass |
| Rejection | Pass |
| Static files do not expose the test secret | Pass |
| Timeout | Pass |
| Upstream authentication error hidden | Pass |

The tests use mocked upstream responses. A Starlette TestClient deprecation warning was observed; no test failed. The suite does not establish full security, load capacity or live upstream reliability. The specific invisible-character credential correction was not independently covered by a named automated test in this run.

## Sanitized workflow import and functional verification

25 Dec 2026 — both sanitized portfolio JSON templates were imported into new verification workflows in the existing local n8n instance. Credential bindings, Google Sheets and Data Table references, the owner recipient and centralized error-workflow association were restored using existing test resources. A separate webhook path prevented collisions with the original demonstration workflow.

| Test | Scenario | Evidence and outcome |
| --- | --- | --- |
| PF-TC-01 | Valid new enquiry | Pass: HTTP 201; LEAD-291-0 stored, score 90/100, High priority, Qualified; both customer and owner emails confirmed received. |
| PF-TC-02 | Exact duplicate | Pass: HTTP 409; LEAD-292-0 recorded as a duplicate of LEAD-291-0. |
| PF-TC-03 | Multiple validation failures | Pass: HTTP 422, five rejection reasons; LEAD-293-0 recorded in Rejected Leads. |
| PF-TC-04 | Missing Header Auth secret | Pass: HTTP 403 from the published verification endpoint. |
| PF-TC-05 | Controlled unhandled workflow error | Pass: HTTP 500; the new centralized error-log record was confirmed after inducing a failure in the payload adapter. The original adapter code was restored and the subsequent duplicate request produced LEAD-300-0 linked to LEAD-291-0. |

The first controlled-failure attempt returned HTTP 500 because no Respond to Webhook node was reachable from the trigger. This was not counted as evidence of centralized logging. The test was corrected by keeping the normal connections intact and temporarily throwing an error in the adapter, then verifying the log and restoring the original code.

All five numbered verification scenarios passed for the recorded outcomes. The CRM records were checked independently through Google Sheets; email receipt and the error-log entry were confirmed by the operator. This is same-instance import and reconfiguration verification, not a clean-machine deployment test. The five final cases did not repeat the earlier independent notification-failure and AI-fallback regression suite. The duplicate notification bypass is supported by the preserved workflow routing and earlier regression tests; non-delivery of repeated emails was not separately reported for the final duplicate.

## Portfolio artifact checks

- Original private exports preserved; both sanitized templates have empty pinData, no original credential refs/resource IDs and are inactive.
- Node counts (26 and 3), connections, versions, prompts, code and business field mappings preserved.
- Initial staged content scan and initial Git history scan completed locally with Gitleaks: no leaks reported.
- Sanitized templates imported, reconfigured and functionally verified within the existing n8n instance; independent fresh-instance deployment remains unverified.
- Further evaluation: representative labelled business enquiries, repeated trials, per-category confusion analysis, broader indirect/direct prompt injection cases, regression tests for connector key sanitation, concurrency/replay tests and production monitoring.
