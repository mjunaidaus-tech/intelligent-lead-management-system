const form = document.querySelector("#enquiry-form");
const button = document.querySelector("#submit-button");
const result = document.querySelector("#result");

const headings = {
  accepted: "Enquiry received",
  duplicate: "Enquiry already submitted",
  rejected: "Please review your details",
  unavailable: "Confirmation unavailable",
};

function showResult(data) {
  const status = Object.hasOwn(headings, data.status) ? data.status : "unavailable";
  result.dataset.status = status;
  result.replaceChildren();
  const title = document.createElement("strong");
  title.textContent = headings[status];
  const message = document.createElement("p");
  message.textContent = data.message || "Please check the demonstration connection.";
  result.append(title, message);
  if (typeof data.lead_id === "string" && status === "accepted") {
    const reference = document.createElement("p");
    reference.textContent = "Reference: " + data.lead_id;
    result.append(reference);
  }
  if (typeof data.rejection_reason === "string" && data.rejection_reason) {
    const reasons = document.createElement("p");
    reasons.textContent = data.rejection_reason;
    result.append(reasons);
  }
  result.hidden = false;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (button.disabled) return;
  button.disabled = true;
  button.textContent = "Sending enquiry…";
  form.setAttribute("aria-busy", "true");
  result.hidden = true;
  try {
    const payload = Object.fromEntries(new FormData(form));
    const response = await fetch("/api/enquiries", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    showResult(data);
  } catch {
    showResult({
      status: "unavailable",
      message: "No confirmation was received. Check the workflow before retrying."
    });
  } finally {
    button.disabled = false;
    button.innerHTML = 'Submit enquiry <span aria-hidden="true">→</span>';
    form.removeAttribute("aria-busy");
  }
});
