"""Synthetic digest/account lexical boundaries; no private artifact values."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("gate_lexing", Path(__file__).resolve().parents[2] / "scripts/security_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class AccountLexingTests(unittest.TestCase):
    def setUp(self):
        self.scanner = gate.Scanner.__new__(gate.Scanner)
        self.scanner.words = [b"restricted-marker"]
        self.account = b"987654" + b"321098"
        self.digest = b"a" * 20 + self.account + b"b" * 32

    def test_exact_typed_and_scalar_sha256(self):
        for digest in (self.digest, self.digest.upper()):
            for line in (digest, b'"' + digest + b'",', b'"sha256": "' + digest + b'",',
                         b'"rule_sha256": "' + digest + b'"', b"SHA256=" + digest):
                with self.subTest(form=line[:12]):
                    self.assertNotIn("account", self.scanner.categories(line))

    def test_accounts_and_ambiguous_hex_still_block(self):
        account = self.account
        cases = [account, b'"account": "' + account + b'"', b"arn:aws:iam::" + account + b":role/test",
                 b"prose/" + account + b";end", b"prefix-" + account + b"-suffix",
                 self.digest[:-1], self.digest + b"c", b"untyped=" + self.digest,
                 b'"account": "' + self.digest + b'"', b"x" + self.digest,
                 b'"sha256": "' + self.digest + b'x"']
        for line in cases:
            with self.subTest(length=len(line)):
                self.assertIn("account", self.scanner.categories(line))

    def test_hash_never_exempts_other_findings_on_line(self):
        prefix = b'"sha256": "' + self.digest + b'", '
        for suffix, kind in ((b'"account": "' + self.account + b'"', "account"),
                             (b"arn:aws:iam::" + self.account + b":root", "account"),
                             (b"restricted-marker", "blocklist"),
                             (b"api_" + b"key=" + b"z" * 20, "credential"),
                             (b"AK" + b"IA" + b"A" * 16, "access-key")):
            with self.subTest(category=kind):
                self.assertIn(kind, self.scanner.categories(prefix + suffix))


if __name__ == "__main__":
    unittest.main()
