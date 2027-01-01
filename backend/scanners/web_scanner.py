"""Static checks on a website: no exploitation, just inspection of what is publicly visible."""
import re
import requests

SECURITY_HEADERS = {
    "Content-Security-Policy": "High",
    "Strict-Transport-Security": "High",
    "X-Frame-Options": "Medium",
    "X-Content-Type-Options": "Medium",
    "Referrer-Policy": "Low",
}

EXPOSED_PATHS = ["/.env", "/.git/config", "/admin", "/backup.zip", "/.DS_Store", "/wp-config.php.bak"]


def scan(url, timeout=6):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    findings = []

    try:
        resp = requests.get(url, timeout=timeout, allow_redirects=True)
    except requests.RequestException as e:
        return [{"kind": "Connection failed", "severity": "Info",
                  "detail": f"Could not reach {url}: {e}. Check the address and that the target is online."}]

    if url.startswith("http://"):
        findings.append({"kind": "No HTTPS", "severity": "High",
                          "detail": "The site is served over plain HTTP. Traffic, including any passwords, can be read or altered in transit. Add a TLS certificate and redirect HTTP to HTTPS."})

    for header, severity in SECURITY_HEADERS.items():
        if header not in resp.headers:
            findings.append({"kind": f"Missing {header}", "severity": severity,
                              "detail": f"The response has no '{header}' header. Add it to reduce the site's exposure to common browser-based attacks."})

    for cookie in resp.cookies:
        flags = []
        if not cookie.secure:
            flags.append("Secure")
        if not cookie.has_nonstandard_attr("HttpOnly"):
            flags.append("HttpOnly")
        if flags:
            findings.append({"kind": f"Weak cookie: {cookie.name}", "severity": "Medium",
                              "detail": f"Cookie '{cookie.name}' is missing the {' and '.join(flags)} flag(s). Without them it can be read by scripts or sent over an insecure connection."})

    server = resp.headers.get("Server") or resp.headers.get("X-Powered-By")
    if server:
        findings.append({"kind": f"Software version exposed: {server}", "severity": "Low",
                          "detail": f"The server reports '{server}' in its headers, which helps an attacker look up known flaws for that exact version. Suppress this header if possible.",
                          "software": server})

    for path in EXPOSED_PATHS:
        try:
            r = requests.get(url.rstrip("/") + path, timeout=timeout, allow_redirects=False)
            if r.status_code < 400:
                findings.append({"kind": f"Exposed path: {path}", "severity": "High",
                                  "detail": f"'{path}' returned status {r.status_code} and may be publicly readable. Remove it from the web root or restrict access."})
        except requests.RequestException:
            pass

    if not findings:
        findings.append({"kind": "No issues found", "severity": "Info",
                          "detail": "None of the checks in this scan found a problem. This does not mean the site is fully secure — only that these specific checks passed."})
    return findings
