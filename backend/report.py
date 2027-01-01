"""Builds the data a report template needs: severity order, counts, a score."""
ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3, "Info": 4}
WEIGHT = {"Critical": 10, "High": 6, "Medium": 3, "Low": 1, "Info": 0}


def build(target, kind, findings):
    for f in findings:
        f.setdefault("severity", "Info")
    findings = sorted(findings, key=lambda f: ORDER.get(f["severity"], 5))
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in ORDER}
    score = sum(WEIGHT[f["severity"]] for f in findings)
    return {"target": target, "type": kind, "findings": findings, "counts": counts, "risk_score": score}
