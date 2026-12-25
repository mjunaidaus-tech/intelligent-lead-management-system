import json
import unittest
import httpx
from fastapi.testclient import TestClient
from app import create_app

PAYLOAD = {
    "full_name": "Fictional Test",
    "email": "test@example.com",
    "phone": "",
    "company_name": "Demo Company",
    "service_required": "Website Development",
    "budget": "£500 - £1,000",
    "message": "A fictional request for a website.",
}

class ConnectorTests(unittest.TestCase):
    def client(self, handler, key="mock-only-secret"):
        return TestClient(create_app(
            webhook_url="http://localhost:5678/webhook/ca01-website-demo",
            webhook_key=key,
            transport=httpx.MockTransport(handler),
        ))

    def test_accepted(self):
        def upstream(req):
            self.assertEqual(req.headers["X-CA01-Webhook-Key"], "mock-only-secret")
            self.assertEqual(req.method, "POST")
            self.assertEqual(json.loads(req.content), PAYLOAD)
            return httpx.Response(201, json={"status": "accepted", "lead_id": "LEAD-MOCK-0"})
        res = self.client(upstream).post("/api/enquiries", json=PAYLOAD)
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json()["lead_id"], "LEAD-MOCK-0")

    def test_duplicate(self):
        res = self.client(lambda req: httpx.Response(409, json={"status": "duplicate"})).post("/api/enquiries", json=PAYLOAD)
        self.assertEqual(res.status_code, 409)
        self.assertEqual(res.json()["status"], "duplicate")
        self.assertNotIn("lead_id", res.json())

    def test_rejection(self):
        res = self.client(lambda req: httpx.Response(422, json={"status": "rejected", "rejection_reason": "Unsupported service"})).post("/api/enquiries", json=PAYLOAD)
        self.assertEqual(res.status_code, 422)
        self.assertEqual(res.json()["rejection_reason"], "Unsupported service")

    def test_upstream_auth_error_hidden(self):
        res = self.client(lambda req: httpx.Response(403, text="Internal authentication error")).post("/api/enquiries", json=PAYLOAD)
        self.assertEqual(res.status_code, 502)
        self.assertNotIn("Internal authentication error", res.text)

    def test_ambiguous_200_is_not_success(self):
        res = self.client(lambda req: httpx.Response(200, json={"status": "accepted"})).post("/api/enquiries", json=PAYLOAD)
        self.assertEqual(res.status_code, 502)

    def test_bad_json(self):
        res = self.client(lambda req: httpx.Response(201, text="not JSON")).post("/api/enquiries", json=PAYLOAD)
        self.assertEqual(res.status_code, 502)

    def test_malformed_input(self):
        def upstream(_): self.fail("Must not call upstream for wrong input type")
        res = self.client(upstream).post("/api/enquiries", json={**PAYLOAD, "phone": 123})
        self.assertEqual(res.status_code, 422)
        self.assertEqual(res.json()["status"], "rejected")

    def test_timeout(self):
        def upstream(req): raise httpx.ReadTimeout("mock timeout", request=req)
        res = self.client(upstream).post("/api/enquiries", json=PAYLOAD)
        self.assertEqual(res.status_code, 504)
        self.assertIn("may already be recorded", res.json()["message"])

    def test_missing_secret(self):
        def upstream(_): self.fail("Must not call upstream without key")
        res = self.client(upstream, key="").post("/api/enquiries", json=PAYLOAD)
        self.assertEqual(res.status_code, 503)

    def test_static_does_not_expose_secret(self):
        client = self.client(lambda req: self.fail("GET must not call upstream"))
        for path in ["/", "/static/app.js", "/static/styles.css"]:
            res = client.get(path)
            self.assertEqual(res.status_code, 200)
            self.assertNotIn("mock-only-secret", res.text)
            self.assertNotIn("X-CA01-Webhook-Key", res.text)

if __name__ == "__main__":
    unittest.main()
