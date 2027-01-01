import os
import uuid
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from backend.cve_lookup import lookup as cve_lookup
from backend.database import db
from backend.report import build
from backend.scanners import file_scanner, web_scanner

BASE = Path(__file__).parent.parent
DB_PATH = BASE / "samrecon.db"
UPLOAD_DIR = BASE / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
ALLOWED_EXTENSIONS = {".zip", ".apk"}
MAX_UPLOAD_MB = 50

app = Flask(__name__, template_folder="../frontend/templates", static_folder="../frontend/static")
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024


@app.route("/")
def index():
    return render_template("home.html", recent=db.recent(DB_PATH))


@app.route("/api/scan/url", methods=["POST"])
def scan_url():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    confirmed = data.get("authorized") is True
    if not url:
        return jsonify({"error": "Enter a URL to scan."}), 400
    if not confirmed:
        return jsonify({"error": "Confirm you own this site or have written permission to test it."}), 400

    findings = web_scanner.scan(url)
    for f in findings:
        if f.get("software"):
            for cve in cve_lookup(f["software"]):
                findings.append({"kind": f"Known flaw: {cve['id']}", "severity": cve["severity"],
                                  "detail": cve["summary"]})

    report = build(url, "website", findings)
    scan_id = db.save(DB_PATH, report)
    return jsonify({"scan_id": scan_id, **report})


@app.route("/api/scan/file", methods=["POST"])
def scan_file():
    confirmed = request.form.get("authorized") == "true"
    upload = request.files.get("file")
    if not upload or not upload.filename:
        return jsonify({"error": "Choose a ZIP or APK file to scan."}), 400
    if not confirmed:
        return jsonify({"error": "Confirm you own this app or have written permission to test it."}), 400
    ext = Path(upload.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "Only .zip and .apk files are accepted."}), 400

    safe_name = f"{uuid.uuid4().hex}{ext}"
    saved_path = UPLOAD_DIR / safe_name
    upload.save(saved_path)
    try:
        findings = file_scanner.scan(saved_path)
    finally:
        saved_path.unlink(missing_ok=True)  # never keep uploaded binaries around

    report = build(upload.filename, "app package", findings)
    scan_id = db.save(DB_PATH, report)
    return jsonify({"scan_id": scan_id, **report})


@app.route("/report/<int:scan_id>")
def report(scan_id):
    data = db.get(DB_PATH, scan_id)
    if not data:
        return render_template("home.html", recent=db.recent(DB_PATH), error="That report was not found."), 404
    return render_template("report.html", report=data)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
