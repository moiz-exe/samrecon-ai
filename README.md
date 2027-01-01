# SAMRECON.AI

A vulnerability scanner for websites and app packages (ZIP/APK) that you own or
have written permission to test. Built for a university cybersecurity course
by Team SAM — Syed Abubakr Kazmi and Muhammad Abdul Moiz.

**This tool does not find every flaw that exists, and it is not a substitute
for a professional security review.** It flags likely issues for a human to
confirm, and it only scans targets you are authorized to test. Scanning
systems without permission is illegal in most places.

## How it works

    Paste URL or upload ZIP/APK -> authorization check -> scanner
    -> known-CVE lookup -> AI explanation -> report

- **Website scan:** missing security headers, missing HTTPS, weak cookie
  flags, an exposed server version, a short list of commonly exposed paths
  (`.env`, `.git/config`, etc).
- **App package scan:** reads the ZIP/APK's files (nothing is ever executed)
  and flags a debuggable build, backups left enabled, exported components,
  and hardcoded secrets such as API keys or passwords.
- **CVE lookup:** matches a detected server version against a small sample
  list of known CVEs (`backend/cve_lookup.py`). Swap in a real NVD API call
  once you have internet access from wherever you run this.
- **AI explanation:** `backend/ai_explain.py` falls back to a plain template
  with no API key set, so the app works offline. Set `SAMRECON_AI_KEY` and
  fill in `call_model()` to use a real model.

## Live demo site (GitHub Pages)

The `docs/` folder is a separate, static-only site for GitHub Pages — it has
no Flask and no database, since Pages can't run Python. It shows how the
project works and includes an in-browser demo using a fixed set of sample
findings (clearly labeled, no real scan performed).

To publish it: push this repo to GitHub, then in **Settings → Pages**, set
the source to the `main` branch, `/docs` folder. GitHub gives you a link
like `https://YOUR-USERNAME.github.io/samrecon-ai/`. Update the "View on
GitHub" button in `docs/index.html` to point at your repo URL.

The real scanner — the part that checks an actual website or app package —
is the Flask app below, which you run on your own machine.

## Run on Windows

    py -m venv venv
    .\venv\Scripts\python -m pip install -r requirements.txt
    .\venv\Scripts\python -m backend.app

Open http://127.0.0.1:5000. Try the included `samples/sample-app.zip` (a
small test package with intentional flaws) or point the website scan at
your own test site, such as OWASP Juice Shop or your Metasploitable VM.

## Run on macOS/Linux

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python -m backend.app

## Test

    python -m unittest discover -s tests -t .

## Project structure

    samrecon-ai/
    ├── docs/                    # static GitHub Pages site (demo, how-it-works, team)
    │   ├── index.html
    │   ├── style.css
    │   ├── hero.js              # three.js network animation
    │   ├── demo.js              # scripted, client-side-only sample demo
    │   └── assets/logo.svg
    ├── backend/
    │   ├── app.py              # Flask routes
    │   ├── scanners/
    │   │   ├── web_scanner.py  # headers, HTTPS, cookies, exposed paths
    │   │   └── file_scanner.py # ZIP/APK manifest + secret scanning
    │   ├── cve_lookup.py       # known-version matching (sample data)
    │   ├── ai_explain.py       # plain-language write-ups
    │   ├── report.py           # severity ordering + risk score
    │   └── database/db.py      # SQLite storage for past scans
    ├── frontend/
    │   ├── templates/          # home.html (scan form + 3D hero), report.html
    │   └── static/             # style.css, hero.js (three.js), app.js
    ├── samples/sample-app.zip  # a deliberately flawed test package
    ├── tests/
    └── requirements.txt

## Agile roadmap

| Sprint | Deliverable |
|---|---|
| 1 | URL input, authorization checkbox, header/cookie/HTTPS checks |
| 2 | ZIP/APK upload and static checks |
| 3 | CVE lookup |
| 4 | AI explanations, styled report, 3D front page |
| Later | Real NVD API, real AI model, user accounts, PDF export |

## Limitations

- Sample CVE data only; needs a live NVD API call for real results.
- AI explanations are template-based until an API key is configured.
- APK manifest parsing here expects readable XML; a real shipped APK stores
  the manifest in binary AXML format, so add a decoder such as `androguard`
  for full manifest analysis.
- Not a substitute for manual review or a licensed penetration test.
