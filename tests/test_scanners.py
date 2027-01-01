import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from backend.scanners import file_scanner
from backend.cve_lookup import lookup
from backend.report import build

SAMPLE = Path(__file__).parent.parent / "samples" / "sample-app.zip"


class FileScannerTests(unittest.TestCase):
    def test_finds_manifest_and_secret_issues(self):
        kinds = {f["kind"] for f in file_scanner.scan(SAMPLE)}
        self.assertIn("Debuggable build", kinds)
        self.assertIn("Backup allowed", kinds)
        self.assertIn("Exported activity", kinds)
        self.assertIn("Exported provider", kinds)
        self.assertTrue(any("API key" in k for k in kinds))
        self.assertTrue(any("password" in k.lower() for k in kinds))

    def test_rejects_non_zip(self):
        bogus = Path(__file__).parent / "_not_a_zip.txt"
        bogus.write_text("hello")
        try:
            result = file_scanner.scan(bogus)
            self.assertEqual(result[0]["kind"], "Not a valid ZIP/APK")
        finally:
            bogus.unlink()


class CveLookupTests(unittest.TestCase):
    def test_known_version_matches(self):
        hits = lookup("Apache/2.4.49 (Unix)")
        self.assertTrue(any(h["id"] == "CVE-2021-41773" for h in hits))

    def test_unknown_version_returns_nothing(self):
        self.assertEqual(lookup("Apache/2.4.58"), [])


class ReportTests(unittest.TestCase):
    def test_risk_score_and_ordering(self):
        findings = [{"severity": "Low", "kind": "a", "detail": "x"},
                    {"severity": "Critical", "kind": "b", "detail": "y"}]
        report = build("demo", "website", findings)
        self.assertEqual(report["findings"][0]["severity"], "Critical")
        self.assertEqual(report["risk_score"], 11)
        self.assertEqual(report["counts"]["Critical"], 1)


if __name__ == "__main__":
    unittest.main()
