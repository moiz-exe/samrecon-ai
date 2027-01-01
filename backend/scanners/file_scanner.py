"""Static checks on an uploaded APK or ZIP. Nothing here is ever executed."""
import re
import zipfile
from pathlib import Path

SECRET_PATTERNS = {
    "AWS access key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "Generic API key": re.compile(r"(?i)(api[_-]?key|secret|token)[\"'\s:=]{1,6}[A-Za-z0-9_\-]{16,}"),
    "Private key block": re.compile(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----"),
    "Hardcoded password": re.compile(r"(?i)password[\"'\s:=]{1,6}[^\s\"'<>]{4,}"),
}

TEXT_EXTENSIONS = {".xml", ".java", ".kt", ".smali", ".js", ".json", ".txt", ".properties", ".env", ".py"}
MAX_FILES_SCANNED = 3000


def _scan_manifest(text, findings):
    if re.search(r'android:debuggable\s*=\s*"true"', text):
        findings.append({"kind": "Debuggable build", "severity": "High",
                          "detail": "AndroidManifest.xml has android:debuggable=\"true\". A released app with this set lets anyone attach a debugger and inspect or change its behavior. Set it to false for release builds."})
    if re.search(r'android:allowBackup\s*=\s*"true"', text):
        findings.append({"kind": "Backup allowed", "severity": "Medium",
                          "detail": "android:allowBackup=\"true\" lets app data be extracted via adb backup on a connected device. Set it to false unless backups are required, and encrypt sensitive data either way."})
    for tag in ("activity", "service", "receiver", "provider"):
        for m in re.finditer(rf'<{tag}[^>]*android:exported\s*=\s*"true"[^>]*>', text):
            name = re.search(r'android:name\s*=\s*"([^"]+)"', m.group())
            findings.append({"kind": f"Exported {tag}", "severity": "Medium",
                              "detail": f"{tag.capitalize()} '{name.group(1) if name else '?'}' is exported, so other apps on the device can launch or query it. Confirm this is intentional and add permission checks if not."})


def scan(path):
    path = Path(path)
    findings = []
    seen_secret_kinds = set()

    if not zipfile.is_zipfile(path):
        return [{"kind": "Not a valid ZIP/APK", "severity": "Info",
                  "detail": "The uploaded file is not a readable ZIP or APK archive."}]

    with zipfile.ZipFile(path) as z:
        names = z.namelist()[:MAX_FILES_SCANNED]
        for name in names:
            if name.endswith("AndroidManifest.xml"):
                try:
                    raw = z.read(name)
                    text = raw.decode("utf-8", errors="ignore")
                    if "<manifest" not in text and b"<manifest" not in raw:
                        continue  # binary AXML in a real APK; a decoded manifest would go here
                    _scan_manifest(text, findings)
                except (KeyError, UnicodeDecodeError):
                    pass

        for name in names:
            if Path(name).suffix.lower() not in TEXT_EXTENSIONS:
                continue
            try:
                text = z.read(name).decode("utf-8", errors="ignore")
            except (KeyError, UnicodeDecodeError):
                continue
            for kind, pattern in SECRET_PATTERNS.items():
                if kind not in seen_secret_kinds and pattern.search(text):
                    seen_secret_kinds.add(kind)
                    findings.append({"kind": kind, "severity": "Critical",
                                      "detail": f"A string matching '{kind}' was found in {name}. Hardcoded credentials in an app package can be extracted by anyone. Move secrets to a secure backend and rotate this one."})

    if not findings:
        findings.append({"kind": "No issues found", "severity": "Info",
                          "detail": "None of the checks in this scan found a problem in the archive's readable files. A real APK's manifest is binary-encoded (AXML); add a decoder such as androguard for full manifest analysis."})
    return findings
