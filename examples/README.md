# Example enquiries

These are synthetic payload files for the local demonstration. Copy the valid example into a temporary file and replace the address there with a test mailbox you control **before** submitting it. Do not modify the tracked example to contain your real email. Never send a demonstration email to a real third party.

With your local website connector and configured test n8n workflow running, submit via the browser or issue a request from the repository root:

```bash
cp examples/valid-enquiry.json /tmp/ca01-valid-enquiry.json
# Edit /tmp/ca01-valid-enquiry.json locally with your controlled mailbox.
curl -i --max-time 65 -X POST 'http://127.0.0.1:8001/api/enquiries' \
  -H 'Content-Type: application/json' \
  --data-binary @/tmp/ca01-valid-enquiry.json
```

Expected first valid submission: HTTP 201 with status accepted and an execution-specific lead ID. Submit the exact same enquiry again (without deleting the first CRM row) to test duplicate handling: HTTP 409 with duplicate status. Inspect the CRM and notifications separately; a 201 response is not evidence of completed AI processing.

An invalid example:

```bash
curl -i --max-time 65 -X POST 'http://127.0.0.1:8001/api/enquiries' \
  -H 'Content-Type: application/json' \
  --data-binary @examples/invalid-enquiry.json
```

Expected: HTTP 422 with rejected status and workflow rejection details. The FastAPI connector adds the private n8n header itself; it is not supplied by the browser or these example requests.

The service and budget options are defined in the workflow adapter. The score of a valid example is not guaranteed; model classifications may vary.
