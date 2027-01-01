// Wires up the tab switcher and the two scan forms. textContent is used
// throughout so nothing in a finding's text can run as HTML.
const $ = sel => document.querySelector(sel);
const status = $("#status");

document.querySelectorAll(".tab").forEach(tab => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach(t => t.classList.toggle("active", t === tab));
    document.querySelectorAll(".tab-panel").forEach(p =>
      p.classList.toggle("active", p.id === `${tab.dataset.tab}-form`));
    status.textContent = "";
    status.className = "";
  });
});

function showError(message) {
  status.textContent = message;
  status.className = "error";
}

async function submitScan(endpoint, options) {
  status.className = "";
  status.textContent = "Scanning…";
  try {
    const res = await fetch(endpoint, options);
    const data = await res.json();
    if (!res.ok) return showError(data.error || "Something went wrong.");
    location.href = `/report/${data.scan_id}`;
  } catch {
    showError("Could not reach the server. Is app.py running?");
  }
}

$("#url-form").addEventListener("submit", e => {
  e.preventDefault();
  const url = $("#url").value.trim();
  const authorized = $("#url-authorized").checked;
  if (!url) return showError("Enter a URL to scan.");
  if (!authorized) return showError("Confirm you own this site or have written permission to test it.");
  submitScan("/api/scan/url", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url, authorized }),
  });
});

$("#file-form").addEventListener("submit", e => {
  e.preventDefault();
  const file = $("#file").files[0];
  const authorized = $("#file-authorized").checked;
  if (!file) return showError("Choose a ZIP or APK file to scan.");
  if (!authorized) return showError("Confirm you own this app or have written permission to test it.");
  const form = new FormData();
  form.append("file", file);
  form.append("authorized", "true");
  submitScan("/api/scan/file", { method: "POST", body: form });
});
