"""
Looks up software names/versions against known CVEs.

This ships with a small offline sample list so the app works without
internet access. With internet access, replace SAMPLE_CVES with a call to
the real NVD API, for example:

    import requests
    def lookup(product):
        r = requests.get("https://services.nvd.nist.gov/rest/json/cves/2.0",
                          params={"keywordSearch": product}, timeout=10)
        return r.json().get("vulnerabilities", [])
"""

SAMPLE_CVES = [
    {"product": "apache", "match": "apache/2.4.49", "id": "CVE-2021-41773", "severity": "Critical",
     "summary": "A path traversal flaw in Apache HTTP Server 2.4.49 lets an attacker read files outside the web root, and in some configurations execute commands."},
    {"product": "apache", "match": "apache/2.4.50", "id": "CVE-2021-42013", "severity": "Critical",
     "summary": "An incomplete fix for CVE-2021-41773 in Apache 2.4.50 still allows path traversal and remote code execution in some setups."},
    {"product": "nginx", "match": "nginx/1.20", "id": "CVE-2021-23017", "severity": "High",
     "summary": "A resolver off-by-one flaw in nginx versions before 1.20.1 can lead to memory corruption."},
    {"product": "php", "match": "php/7.4", "id": "CVE-2021-21703", "severity": "Medium",
     "summary": "A local privilege escalation flaw affects PHP-FPM process handling in several PHP 7.x versions."},
    {"product": "openssl", "match": "openssl/1.0.1", "id": "CVE-2014-0160", "severity": "Critical",
     "summary": "The Heartbleed bug lets an attacker read server memory, potentially exposing private keys and passwords."},
]


def lookup(server_header):
    if not server_header:
        return []
    header = server_header.lower()
    return [
        {"id": c["id"], "severity": c["severity"], "summary": c["summary"]}
        for c in SAMPLE_CVES if c["match"] in header
    ]
