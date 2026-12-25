"""Local website-to-n8n connector for the CA-01 portfolio demonstration."""
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

import httpx
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

BASE = Path(__file__).resolve().parent
DEFAULT_WEBHOOK_URL = "http://localhost:5678/webhook/ca01-website-demo"

class Enquiry(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    full_name: str = Field(default="", max_length=120)
    email: str = Field(default="", max_length=254)
    phone: str = Field(default="", max_length=60)
    company_name: str = Field(default="", max_length=180)
    service_required: str = Field(default="", max_length=100)
    budget: str = Field(default="", max_length=60)
    message: str = Field(default="", max_length=5000)

def reply(code: int, status: str, message: str, **extra):
    return JSONResponse(status_code=code, content={
        "status": status, "message": message, **extra
    }, headers={"Cache-Control": "no-store"})

def create_app(*, webhook_url=None, webhook_key=None, transport=None):
    """The optional transport allows testing without a running n8n instance."""
    url = webhook_url if webhook_url is not None else os.getenv(
        "CA01_WEBHOOK_URL", DEFAULT_WEBHOOK_URL
    )
    key = (
        webhook_key
        if webhook_key is not None
        else os.getenv("CA01_WEBHOOK_KEY", "")
    ).strip()
    app = FastAPI(title="CA-01 Website Integration Demo", docs_url=None, redoc_url=None)
    app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

    @app.get("/", include_in_schema=False)
    async def home():
        return FileResponse(BASE / "static" / "index.html", headers={"Cache-Control": "no-store"})

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_request: Request, _error: RequestValidationError):
        # Do not reflect raw input or internal error details to the browser.
        return reply(422, "rejected", "Please check the form fields and their lengths.")

    @app.post("/api/enquiries")
    async def submit(enquiry: Enquiry):
        if not key or not url or not all(33 <= ord(c) <= 126 for c in key):
            return reply(503, "unavailable", "The demonstration connector is not configured.")
        try:
            async with httpx.AsyncClient(
                timeout=60.0, follow_redirects=False, trust_env=False, transport=transport
            ) as client:
                response = await client.post(
                    url,
                    json=enquiry.model_dump(),
                    headers={"X-CA01-Webhook-Key": key},
                )
        except httpx.TimeoutException:
            return reply(504, "unavailable",
                         "No confirmation was received. The enquiry may already be recorded. Check the workflow before retrying.")
        except httpx.RequestError:
            return reply(502, "unavailable",
                         "The enquiry service could not be reached. Please check the demo connection.")

        # Only accept the agreed response contract. Never proxy raw provider errors.
        expected = {201: "accepted", 409: "duplicate", 422: "rejected"}
        outcome = expected.get(response.status_code)
        if not outcome:
            return reply(502, "unavailable",
                         "The enquiry service did not return a valid confirmation. Check the workflow before retrying.")
        try:
            data = response.json()
        except ValueError:
            return reply(502, "unavailable", "The enquiry service returned an invalid response.")
        if not isinstance(data, dict) or data.get("status") != outcome:
            return reply(502, "unavailable", "The enquiry service returned an unexpected response.")
        if outcome == "accepted":
            reference = data.get("lead_id")
            if not isinstance(reference, str) or not reference.strip() or len(reference) > 100:
                return reply(502, "unavailable",
                             "The enquiry service did not provide a lead reference. Check the workflow before retrying.")
            return reply(201, "accepted", "Your enquiry has been received successfully.", lead_id=reference)
        if outcome == "duplicate":
            return reply(409, "duplicate", "This enquiry appears to have already been submitted.")
        reason = data.get("rejection_reason")
        details = reason[:600] if isinstance(reason, str) else ""
        return reply(422, "rejected", "Please correct the enquiry details.", rejection_reason=details)

    return app

app = create_app()
