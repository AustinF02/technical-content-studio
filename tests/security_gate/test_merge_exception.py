"""Exact owner-approved predicate, without reproducing private identity bytes."""
import hashlib
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("exception_gate", ROOT / "scripts/security_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class MergeExceptionTests(unittest.TestCase):
    def finding(self):
        return {"commit": "9fe3555febe7efd4f292dbd595c5a76d34b1f907",
                "field": "AUTHOR_NAME", "category": "blocklist",
                "fingerprint": "582c40e051e2748fa60b5f35a13a6ec5ab38ec290fc524ed70d2a3b8b77d1976"}

    def test_exact_predicate_and_no_reused_fingerprint(self):
        self.assertTrue(gate.owner_acknowledged(self.finding()))
        for key, value in (("commit", "a" * 40), ("field", "COMMITTER_NAME"),
                           ("category", "credential"), ("fingerprint", "b" * 64)):
            finding = self.finding()
            finding[key] = value
            self.assertFalse(gate.owner_acknowledged(finding))
        for key in self.finding():
            finding = self.finding()
            del finding[key]
            self.assertFalse(gate.owner_acknowledged(finding))

    def test_exact_control_bytes(self):
        raw = (ROOT / gate.MERGE_EXCEPTION).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), gate.MERGE_EXCEPTION_SHA256)
        gate.parse_merge_exception(raw)
        for raw in (raw + b"\n", b"{}", raw.replace(b"AUTHOR_NAME", b"COMMITTER_NAME"),
                    raw[:-1] + b',"extra":true}'):
            with self.assertRaises(gate.Rejected):
                gate.parse_merge_exception(raw)

    def test_credential_in_approved_field_is_separately_blocking(self):
        scanner = gate.Scanner.__new__(gate.Scanner)
        scanner.words = [b"restricted-marker"]
        # Predicate-only dictionaries do not forge a Git object with the real ID.
        findings = [dict(self.finding(), category=category) for category in
                    scanner.categories(b"restricted-marker api_key=" + b"z" * 20,
                                       metadata=True)]
        self.assertTrue(any(gate.owner_acknowledged(f) for f in findings))
        self.assertTrue(any(f["category"] == "credential" and not gate.owner_acknowledged(f)
                            for f in findings))


if __name__ == "__main__":
    unittest.main()
