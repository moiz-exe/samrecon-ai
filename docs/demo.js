// A scripted, client-side-only demo. No network request is made and no real
// target is scanned — this exists purely to show what a report looks like.
// The real scanner (backend/) does the actual work, against real content.

const SAMPLE_FINDINGS = [
  { kind: "No HTTPS", severity: "High",
    detail: "The site would be served over plain HTTP. Traffic, including any passwords, can be read or altered in transit. Add a TLS certificate and redirect HTTP to HTTPS." },
  { kind: "Missing Content-Security-Policy", severity: "High",
    detail: "No 'Content-Security-Policy' header. Without it, the site has less protection against cross-site scripting attacks." },
  { kind: "Weak cookie: session_id", severity: "Medium",
    detail: "Cookie 'session_id' is missing the HttpOnly flag. Without it, the cookie can be read by scripts run on the page." },
  { kind: "Software version exposed: Apache/2.4.49", severity: "Low",
    detail: "The server reports its exact software version, which helps an attacker look up known flaws for it." },
  { kind: "Known flaw: CVE-2021-41773", severity: "Critical",
    detail: "A path traversal flaw in Apache HTTP Server 2.4.49 lets an attacker read files outside the web root, and in some configurations execute commands." },
];

const ORDER = { Critical: 0, High: 1, Medium: 2, Low: 3, Info: 4 };
const $ = sel => document.querySelector(sel);

function renderResults(target) {
  const findings = [...SAMPLE_FINDINGS].sort((a, b) => ORDER[a.severity] - ORDER[b.severity]);
  const counts = { Critical: 0, High: 0, Medium: 0, Low: 0, Info: 0 };
  findings.forEach(f => counts[f.severity]++);

  $("#demo-counts").replaceChildren(...Object.entries(counts).map(([sev, n]) => {
    const div = document.createElement("div");
    div.className = `count ${sev}`;
    div.innerHTML = `<span>${n}</span>`;
    div.append(sev);
    return div;
  }));

  $("#demo-findings").replaceChildren(...findings.map(f => {
    const art = document.createElement("div");
    art.className = `finding ${f.severity}`;
    const h4 = document.createElement("h4");
    h4.append(f.kind + " ");
    const badge = document.createElement("span");
    badge.className = "badge";
    badge.textContent = f.severity;
    h4.append(badge);
    const p = document.createElement("p");
    p.textContent = f.detail;
    art.append(h4, p);
    return art;
  }));

  $("#demo-status").textContent = `Sample report for "${target}" (demo data, not a real scan)`;
  $("#demo-results").hidden = false;
}

$("#demo-run").addEventListener("click", () => {
  const target = $("#demo-target").value.trim() || "example.com";
  $("#demo-status").textContent = "Scanning (demo)…";
  $("#demo-results").hidden = true;
  setTimeout(() => renderResults(target), 700); // brief delay so it reads as a real scan step
});
