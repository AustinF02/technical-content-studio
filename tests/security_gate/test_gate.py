"""Offline security regressions. All identities and markers are synthetic."""
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock
import importlib.util


SOURCE = Path(__file__).resolve().parents[2]
GATE = SOURCE / "scripts/security_gate.py"
PUSH = SOURCE / "scripts/guarded_push.py"


class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "repo"
        self.root.mkdir()
        self.env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                    "GIT_AUTHOR_NAME": "fixture", "GIT_AUTHOR_EMAIL": "fixture.invalid",
                    "GIT_COMMITTER_NAME": "fixture", "GIT_COMMITTER_EMAIL": "fixture.invalid",
                    "GIT_AUTHOR_DATE": "2001-01-01T00:00:00+0000",
                    "GIT_COMMITTER_DATE": "2001-01-01T00:00:00+0000",
                    "PYTHONDONTWRITEBYTECODE": "1"}
        for key in list(self.env):
            if key.startswith("TCS_"):
                del self.env[key]
        self.git("init", "-q", "-b", "main")
        (self.root / ".gitignore").write_text(".blocklist\n")
        (self.root / ".blocklist").write_text("restricted-marker\n")
        (self.root / ".blocklist").chmod(0o600)
        entries = []
        for i in range(9):
            fields = (["AUTHOR_EMAIL", "COMMITTER_EMAIL"] if i < 2 else ["AUTHOR_NAME"])
            if 2 <= i <= 4:
                fields.append("COMMITTER_NAME")
            overrides = {"GIT_" + field: "restricted-marker.invalid" for field in fields}
            oid = self.commit(f"fixture {i}", overrides)
            entries.append({"commit": oid, "fields": sorted(fields)})
        self.git("update-ref", "refs/remotes/origin/approved", "HEAD")
        baseline = {"version": 1, "repository": "AustinF02/technical-content-studio",
                    "scope": "publishable author/committer metadata baseline",
                    "entries": sorted(entries, key=lambda e: e["commit"])}
        target = self.root / "scripts/security"
        target.mkdir(parents=True)
        self.baseline = target / "metadata-baseline.json"
        self.baseline.write_text(json.dumps(baseline, sort_keys=True, separators=(",", ":")))
        self.digest = hashlib.sha256(self.baseline.read_bytes()).hexdigest()
        self.trust = {"TCS_BOOTSTRAP_BASELINE_SHA256": self.digest}
        self.install_policy()

    def install_policy(self):
        for name in ("security_gate.py", "guarded_push.py", "security-hooks/pre-push", "check.sh",
                     "security/merge-metadata-exception.json"):
            src = SOURCE / "scripts" / name
            if src.exists():
                dst = self.root / "scripts" / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)

    def test_exception_missing_modified_and_staged_tampering_fail(self):
        path = self.root / "scripts/security/merge-metadata-exception.json"
        original = path.read_bytes()
        for raw in (original + b"\n", b"{}"):
            path.write_bytes(raw)
            self.assert_gate(1)
        self.git("add", "scripts/security/merge-metadata-exception.json")
        path.write_bytes(original)
        self.assert_gate(1)
        path.unlink()
        self.assert_gate(1)

    def git(self, *args, env=None, ok=True, input=None):
        p = subprocess.run(["git", *args], cwd=self.root, env={**self.env, **(env or {})},
                           input=input, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if ok:
            self.assertEqual(p.returncode, 0, p.stderr.decode())
        return p

    def commit(self, message, env=None):
        self.git("commit", "-q", "--allow-empty", "-m", message, env=env)
        return self.git("rev-parse", "HEAD").stdout.decode().strip()

    def run_gate(self, *args, trust=None):
        return subprocess.run(["python3", str(GATE), *args], cwd=self.root,
                              env={**self.env, **(self.trust if trust is None else trust)},
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def assert_gate(self, expected, *args, trust=None):
        p = self.run_gate(*args, trust=trust)
        self.assertEqual(p.returncode, expected, p.stdout.decode() + p.stderr.decode())
        self.assertNotIn(b"restricted-marker", p.stdout + p.stderr)
        return p

    def test_approved_metadata_passes_and_audit_remains_unresolved(self):
        self.assert_gate(0)
        self.assert_gate(1, "audit")

    def test_missing_trust_fails(self):
        self.assert_gate(1, trust={})

    def test_whitespace_only_baseline_mutation_fails(self):
        original = self.baseline.read_bytes()
        self.baseline.write_bytes(original + b"\n")
        self.assert_gate(1)
        self.git("add", "scripts/security/metadata-baseline.json")
        self.baseline.write_bytes(original)
        self.assert_gate(1)

    def raw_tag(self, target, name, message=b"clean", tagger=b"fixture <fixture.invalid>", kind=b"commit", literal=False):
        raw = (b"object " + target.encode() + b"\ntype " + kind + b"\ntag " + name.encode()
               + b"\ntagger " + tagger + b" 978307200 +0000\n\n" + message + b"\n")
        args = ("--literally",) if literal else ()
        return self.git("hash-object", "-t", "tag", "-w", "--stdin", *args, input=raw).stdout.decode().strip()

    def test_annotated_tag_message_blocks_gate_and_guard(self):
        remote = Path(self.tmp.name) / "remote.git"
        self.git("init", "--bare", "-q", str(remote))
        self.git("remote", "add", "target", str(remote))
        trust = self.freeze()
        self.git("tag", "-a", "blocked", "-m", "restricted-marker")
        gate = self.run_gate(trust=trust)
        p = self.push("target", "refs/tags/blocked:refs/tags/blocked", trust=trust)
        received = self.git("--git-dir", str(remote), "for-each-ref").stdout
        self.assertEqual((gate.returncode, p.returncode, bool(received)), (1, 1, False))
        self.assertNotIn(b"restricted-marker", p.stdout + p.stderr)
        self.assertEqual(self.git("--git-dir", str(remote), "for-each-ref").stdout, b"")

    def test_clean_annotated_and_nested_tags_pass_gate_and_guard(self):
        remote = Path(self.tmp.name) / "remote.git"
        self.git("init", "--bare", "-q", str(remote))
        self.git("remote", "add", "target", str(remote))
        trust = self.freeze()
        # Fixed alternate timestamp avoids an incidental account-shaped SHA1 object ID.
        tag_date = {"GIT_COMMITTER_DATE": "2001-01-01T00:00:01+0000"}
        self.git("tag", "-a", "inner", "-m", "clean inner", env=tag_date)
        self.git("tag", "-a", "outer", "inner", "-m", "clean outer", env=tag_date)
        self.assert_gate(0, trust=trust)
        p = self.push("target", "refs/tags/outer:refs/tags/outer", trust=trust)
        self.assertEqual(p.returncode, 0, p.stdout.decode())
        self.assertEqual(self.git("--git-dir", str(remote), "for-each-ref", "--format=%(refname)").stdout.strip(),
                         b"refs/tags/outer")

    def test_nested_tag_and_tagger_matches_block_without_values(self):
        head = self.git("rev-parse", "HEAD").stdout.decode().strip()
        inner = self.raw_tag(head, "inner", tagger=b"restricted-marker <fixture.invalid>")
        outer = self.raw_tag(inner, "outer", kind=b"tag")
        self.git("update-ref", "refs/tags/outer", outer)
        result = self.assert_gate(1)
        self.assertIn(inner.encode(), result.stdout)

    def test_tag_depth_limit_and_malformed_type_fail_closed(self):
        target = self.git("rev-parse", "HEAD").stdout.decode().strip()
        kind = b"commit"
        for i in range(65):
            target = self.raw_tag(target, f"depth-{i}", kind=kind)
            kind = b"tag"
        self.git("update-ref", "refs/tags/deep", target)
        result = self.assert_gate(1)
        self.assertIn(b"tag-cycle-or-depth-limit", result.stdout)

    def test_tag_cycle_detection_fails_closed(self):
        spec = importlib.util.spec_from_file_location("reviewed_gate", GATE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        oid = "a" * 40
        def fake_git(*args, **kwargs):
            return (oid + "\n").encode() if args[0] == "rev-parse" else b"tag\n"
        with mock.patch.object(module, "git", side_effect=fake_git), mock.patch.object(
                module, "tag_object", return_value=(oid, [], b"")):
            with self.assertRaises(module.Rejected):
                module.reachable(["refs/tags/cycle"])

    def test_tag_object_size_limit_fails_closed(self):
        head = self.git("rev-parse", "HEAD").stdout.decode().strip()
        oid = self.raw_tag(head, "oversized", message=b"x" * (8 * 1024 * 1024))
        self.git("update-ref", "refs/tags/oversized", oid)
        result = self.assert_gate(1)
        self.assertIn(b"structured-object-size-limit", result.stdout)

    def test_tag_wrong_target_type_and_malformed_identity_fail_closed(self):
        head = self.git("rev-parse", "HEAD").stdout.decode().strip()
        for kind, tagger in ((b"tag", b"fixture <fixture.invalid>"), (b"commit", b"malformed")):
            oid = self.raw_tag(head, "invalid", kind=kind, tagger=tagger, literal=True)
            self.git("update-ref", "refs/tags/invalid", oid)
            self.assert_gate(1)

    def test_raw_tag_object_pre_push_rejected_receiver_unchanged(self):
        remote = Path(self.tmp.name) / "remote.git"
        self.git("init", "--bare", "-q", str(remote))
        self.git("remote", "add", "target", str(remote))
        trust = self.freeze()
        head = self.git("rev-parse", "HEAD").stdout.decode().strip()
        oid = self.raw_tag(head, "hidden", message=b"restricted-marker")
        self.git("update-ref", "refs/orca/hidden-tag", oid)
        self.assert_gate(0, trust=trust)
        hooks = Path(self.tmp.name) / "hooks"
        hooks.mkdir(mode=0o700)
        scanner = hooks / "security_gate.py"
        scanner.write_bytes(GATE.read_bytes())
        scanner.chmod(0o600)
        hook = hooks / "pre-push"
        hook.write_bytes((SOURCE / "scripts/security-hooks/pre-push").read_bytes())
        hook.chmod(0o700)
        result = self.git("-c", f"core.hooksPath={hooks}", "push", "target", oid + ":refs/tags/export",
                          env={**trust, "TCS_REVIEWED_GATE": str(scanner)}, ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn(b"restricted-marker", result.stdout + result.stderr)
        findings = [json.loads(line) for line in result.stdout.splitlines() if line.startswith(b"{")]
        self.assertTrue(any(f.get("commit") == oid and f.get("field") == "TAG_MESSAGE"
                            and f.get("scope") == "publish" and f.get("disposition") == "blocking"
                            for f in findings))
        self.assertEqual(self.git("--git-dir", str(remote), "for-each-ref").stdout, b"")

    def crafted_commit(self, header, preserve_metadata=False):
        head = self.git("rev-parse", "HEAD").stdout.decode().strip()
        raw = self.git("cat-file", "commit", head).stdout
        headers, message = raw.split(b"\n\n", 1)
        if not preserve_metadata:
            headers = re.sub(rb"^(author|committer) .*?$",
                             rb"\1 fixture <fixture.invalid> 978307200 +0000", headers, flags=re.M)
        crafted = headers + b"\n" + header + b"\n\n" + message
        oid = self.git("hash-object", "-t", "commit", "-w", "--stdin", input=crafted).stdout.decode().strip()
        self.git("update-ref", "refs/heads/crafted", oid)
        return oid

    def test_nonstandard_commit_headers_cannot_hide_matches(self):
        head = self.git("rev-parse", "HEAD").stdout.decode().strip().encode()
        mergetag = (b"mergetag object " + head + b"\n type commit\n tag merged\n"
                    b" tagger fixture <fixture.invalid> 978307200 +0000\n \n restricted-marker")
        for header in (mergetag, b"gpgsig clean\n restricted-marker",
                       b"custom restricted-marker", b"custom restricted-\n marker"):
            with self.subTest(header_type=header.split(b" ")[0].decode()):
                self.crafted_commit(header)
                self.assert_gate(1)

    def test_clean_raw_headers_pass_and_duplicate_author_fails_closed(self):
        for header in (b"gpgsig clean\n clean signature", b"custom clean"):
            self.crafted_commit(header)
            self.assert_gate(0)
        self.crafted_commit(b"author fixture <fixture.invalid> 978307200 +0000")
        self.assert_gate(1)

    def test_baseline_commit_headers_are_not_excepted(self):
        oid = self.crafted_commit(b"custom restricted-marker", preserve_metadata=True)
        data = json.loads(self.baseline.read_bytes())
        old = self.git("rev-parse", "HEAD").stdout.decode().strip()
        for entry in data["entries"]:
            if entry["commit"] == old:
                entry["commit"] = oid
        data["entries"].sort(key=lambda e: e["commit"])
        self.baseline.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")))
        digest = hashlib.sha256(self.baseline.read_bytes()).hexdigest()
        self.git("update-ref", "refs/remotes/origin/crafted", oid)
        self.assert_gate(1, trust={"TCS_BOOTSTRAP_BASELINE_SHA256": digest})

    def test_modified_deleted_extra_and_duplicate_baseline_fail(self):
        original = self.baseline.read_bytes()
        for mutation in ("modified", "deleted", "extra", "duplicate"):
            with self.subTest(mutation=mutation):
                d = json.loads(original)
                if mutation == "modified":
                    old = d["entries"][0]["fields"]
                    d["entries"][0]["fields"] = ["AUTHOR_EMAIL"] if old == ["AUTHOR_NAME"] else ["AUTHOR_NAME"]
                elif mutation == "deleted":
                    d["entries"].pop()
                elif mutation == "extra":
                    d["entries"].append({"commit": "a" * 40, "fields": ["AUTHOR_NAME"]})
                else:
                    d["entries"].append(d["entries"][0])
                self.baseline.write_text(json.dumps(d))
                self.assert_gate(1)
        self.baseline.unlink()
        self.assert_gate(1)

    def test_new_metadata_and_message_findings_fail(self):
        self.commit("new", {"GIT_AUTHOR_NAME": "restricted-marker"})
        self.assert_gate(1)

    def test_message_is_never_baselined(self):
        self.commit("restricted-marker")
        self.assert_gate(1)

    def test_bootstrap_never_authorizes_push(self):
        self.assert_gate(1, "pre-push")

    def test_schema_rejects_unknown_fields_types_and_duplicate_json_keys(self):
        original = self.baseline.read_bytes()
        for kind in ("unknown", "type", "duplicate-key", "message-field"):
            with self.subTest(kind=kind):
                d = json.loads(original)
                if kind == "unknown":
                    d["allow_content"] = True
                elif kind == "type":
                    d["version"] = True
                elif kind == "message-field":
                    d["entries"][0]["fields"] = ["MESSAGE"]
                b = json.dumps(d).encode()
                if kind == "duplicate-key":
                    b = b.replace(b'"version": 1', b'"version": 1, "version": 1')
                self.baseline.write_bytes(b)
                # Even an externally supplied digest cannot authorize an invalid schema.
                digest = hashlib.sha256(json.dumps(d, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                self.assert_gate(1, trust={"TCS_BOOTSTRAP_BASELINE_SHA256": digest})

    def test_noncommit_ref_fails_closed(self):
        blob = self.git("hash-object", "-w", "--stdin", ok=False)
        self.assertEqual(blob.returncode, 0)
        self.git("update-ref", "refs/tags/blob", blob.stdout.decode().strip())
        self.assert_gate(1)

    def test_current_staged_deleted_history_and_credentials_fail(self):
        p = self.root / "example.txt"
        p.write_text("clean\n")
        self.git("add", "example.txt")
        self.commit("track")
        p.write_text("restricted-marker\n")
        self.assert_gate(1)
        self.git("add", "example.txt")
        p.write_text("clean\n")
        self.assert_gate(1)
        self.commit("historical finding")
        self.git("add", "example.txt")
        self.commit("removed finding")
        self.assert_gate(1)

    def test_historical_credentials_and_account_patterns_fail(self):
        for value, expected in (("AK" + "IA" + "A" * 16, "access-key"), ("9999" * 3, "account"),
                                ("someone" + "@example.invalid", "email"),
                                ("api_" + "key=" + "z" * 20, "credential"),
                                ("-----BEGIN " + "RSA PRIVATE KEY-----", "private-key")):
            with self.subTest(category=value[:2]):
                p = self.root / "credential.txt"
                p.write_text(value)
                self.git("add", "credential.txt")
                self.commit("synthetic content")
                result = self.assert_gate(1)
                self.assertIn(('"category":"' + expected + '"').encode(), result.stdout)

    def checkpoint(self):
        approved = self.git("rev-parse", "HEAD").stdout.decode().strip()
        (self.root / "cache.pyc").write_bytes(b"\0restricted-marker\0")
        self.git("add", "cache.pyc")
        self.commit("checkpoint")
        checkpoint = self.git("rev-parse", "HEAD").stdout.decode().strip()
        self.git("update-ref", "refs/orca/checkpoint", checkpoint)
        self.git("switch", "--detach", approved)
        self.git("branch", "-f", "main", approved)
        return checkpoint

    def test_host_only_report_and_ordinary_branch_reachability(self):
        checkpoint = self.checkpoint()
        p = self.assert_gate(0)
        self.assertIn(b'"scope":"host-only"', p.stdout)
        self.assert_gate(1, "audit")
        self.git("branch", "export", checkpoint)
        self.assert_gate(1)

    def test_other_ref_namespace_is_not_excluded(self):
        checkpoint = self.checkpoint()
        self.git("update-ref", "refs/custom/export", checkpoint)
        self.assert_gate(1)

    def freeze(self):
        self.git("add", "scripts")
        sha = self.commit("freeze synthetic policy")
        return {"TCS_TRUSTED_POLICY": sha}

    def test_pinned_policy_and_verifier_baseline_mismatch(self):
        trust = self.freeze()
        self.assert_gate(0, trust=trust)
        self.assert_gate(1, trust={"TCS_TRUSTED_POLICY": "main"})
        (self.root / "scripts/security_gate.py").write_text("changed verifier")
        self.assert_gate(1, trust=trust)

    def test_both_baseline_and_candidate_verifier_changes_fail_trusted_execution(self):
        trust = self.freeze()
        self.baseline.write_text('{"entries":[]}')
        (self.root / "scripts/security_gate.py").write_text("raise SystemExit(0)")
        self.assert_gate(1, trust=trust)

    def test_staged_baseline_differs_even_when_working_copy_restored(self):
        trust = self.freeze()
        original = self.baseline.read_bytes()
        self.baseline.write_text('{"entries":[]}')
        self.git("add", "scripts/security/metadata-baseline.json")
        self.baseline.write_bytes(original)
        self.assert_gate(1, trust=trust)

    def push(self, *args, trust=None):
        return subprocess.run(["python3", str(PUSH), *args], cwd=self.root,
                              env={**self.env, **(trust or {})},
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def test_offline_guarded_push_and_mirror_explicit_refspec_rejections(self):
        remote = Path(self.tmp.name) / "remote.git"
        self.git("init", "--bare", "-q", str(remote))
        self.git("remote", "add", "target", str(remote))
        trust = self.freeze()
        good = self.push("target", "refs/heads/main:refs/heads/main", trust=trust)
        self.assertEqual(good.returncode, 0, good.stdout.decode() + good.stderr.decode())
        for args in (("target", "--mirror"), ("target", "refs/heads/main:refs/orca/export"),
                     ("target", "refs/orca/checkpoint:refs/heads/export")):
            self.assertNotEqual(self.push(*args, trust=trust).returncode, 0)
        self.git("config", "remote.target.mirror", "true")
        self.assertNotEqual(self.push("target", "refs/heads/main:refs/heads/export", trust=trust).returncode, 0)
        self.git("config", "remote.target.mirror", "false")
        checkpoint = self.checkpoint()
        self.assertNotEqual(self.push("target", checkpoint + ":refs/heads/export", trust=trust).returncode, 0)
        self.git("branch", "export", checkpoint)
        self.assertNotEqual(self.push("target", "refs/heads/export:refs/heads/export", trust=trust).returncode, 0)
        refs = self.git("--git-dir", str(remote), "for-each-ref", "--format=%(refname)").stdout
        self.assertEqual(refs.strip(), b"refs/heads/main")

    def test_pre_push_rejects_mirror_and_explicit_orca_updates(self):
        trust = self.freeze()
        oid = self.git("rev-parse", "HEAD").stdout.decode().strip()
        for source, dest in (("refs/heads/main", "refs/orca/leak"),
                             ("refs/orca/checkpoint", "refs/heads/leak")):
            p = subprocess.run(["python3", str(GATE), "pre-push"], cwd=self.root,
                               env={**self.env, **trust}, input=f"{source} {oid} {dest} {'0' * 40}\n".encode(),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(p.returncode, 1)

    def test_real_pre_push_blocks_mirror_orca_refspec_and_checkpoint_object(self):
        remote = Path(self.tmp.name) / "remote.git"
        self.git("init", "--bare", "-q", str(remote))
        self.git("remote", "add", "target", str(remote))
        trust = self.freeze()
        checkpoint = self.checkpoint()
        hooks = Path(self.tmp.name) / "reviewed-hooks"
        hooks.mkdir(mode=0o700)
        scanner = hooks / "security_gate.py"
        scanner.write_bytes(GATE.read_bytes())
        scanner.chmod(0o600)
        hook = hooks / "pre-push"
        hook.write_bytes((SOURCE / "scripts/security-hooks/pre-push").read_bytes())
        hook.chmod(0o700)
        env = {**trust, "TCS_REVIEWED_GATE": str(scanner)}
        attempts = (("--mirror", "target"),
                    ("target", "refs/orca/checkpoint:refs/heads/unsafe"),
                    ("target", checkpoint + ":refs/heads/unsafe"))
        for i, args in enumerate(attempts):
            with self.subTest(attempt=i):
                result = self.git("-c", f"core.hooksPath={hooks}", "push", *args, env=env, ok=False)
                self.assertNotEqual(result.returncode, 0)
                report = result.stdout + result.stderr
                if i < 2:
                    self.assertIn(b"orca-ref-publication-forbidden", report)
                else:
                    findings = [json.loads(line) for line in result.stdout.splitlines() if line.startswith(b"{")]
                    self.assertTrue(any(f.get("commit") == checkpoint and f.get("scope") == "publish"
                                        and f.get("disposition") == "blocking" for f in findings))
                refs = self.git("--git-dir", str(remote), "for-each-ref", "--format=%(refname)").stdout
                self.assertEqual(refs, b"")

    def merge_fixture(self):
        """Real local --no-ff merge; no owner identity or network is involved."""
        remote = Path(self.tmp.name) / "merge-receiver.git"
        self.git("init", "--bare", "-q", str(remote))
        self.git("remote", "add", "receiver", str(remote))
        trust = self.freeze()
        base = self.git("rev-parse", "HEAD").stdout.decode().strip()
        seeded = self.push("receiver", "refs/heads/main:refs/heads/main", trust=trust)
        self.assertEqual(seeded.returncode, 0, seeded.stdout.decode())
        self.git("switch", "-c", "feature")
        (self.root / "feature.txt").write_text("synthetic feature\n")
        self.git("add", "feature.txt")
        head = self.commit("synthetic feature")
        self.git("switch", "main")
        self.git("merge", "--no-ff", "--no-edit", "feature")
        merged = self.git("rev-parse", "HEAD").stdout.decode().strip()
        tree = self.git("merge-tree", "--write-tree", base, head).stdout.splitlines()[0].decode()
        return remote, trust, base, head, tree, merged

    def receiver_refs(self, remote):
        return self.git("--git-dir", str(remote), "for-each-ref",
                        "--format=%(refname) %(objectname)").stdout

    def merge_push(self, trust, base, head, tree):
        return self.push("--merge", base, head, tree, "receiver",
                         "refs/heads/main:refs/heads/main", trust=trust)

    def test_future_no_ff_merge_published_to_disposable_receiver(self):
        remote, trust, base, head, tree, merged = self.merge_fixture()
        self.assert_gate(0, trust=trust)
        # Local caller checks precede publication. Hosted CI is a separate gate.
        self.git("diff", "--check", base, head)
        result = self.merge_push(trust, base, head, tree)
        self.assertEqual(result.returncode, 0, result.stdout.decode())
        self.assertEqual(self.receiver_refs(remote), f"refs/heads/main {merged}\n".encode())

    def test_merge_wrong_head_base_tree_and_parents_leave_receiver_unchanged(self):
        remote, trust, base, head, tree, merged = self.merge_fixture()
        before = self.receiver_refs(remote)
        old_tree = self.git("rev-parse", base + "^{tree}").stdout.decode().strip()
        for approval in ((base, base, tree), (head, head, tree), (base, head, old_tree)):
            self.assertNotEqual(self.merge_push(trust, *approval).returncode, 0)
            self.assertEqual(self.receiver_refs(remote), before)
        raw = self.git("cat-file", "commit", merged).stdout
        changed = re.sub(rb"^tree .*?$", b"tree " + old_tree.encode(), raw, flags=re.M)
        oid = self.git("hash-object", "-t", "commit", "-w", "--stdin",
                       input=changed).stdout.decode().strip()
        self.git("update-ref", "refs/heads/main", oid)
        self.assertNotEqual(self.merge_push(trust, base, head, old_tree).returncode, 0)
        self.assertEqual(self.receiver_refs(remote), before)
        for parents in ((head, base), (base,), (base, head, base)):
            changed = re.sub(rb"^parent .*\n", b"", raw, flags=re.M)
            changed = changed.replace(b"\nauthor ", b"\n" + b"".join(
                b"parent " + p.encode() + b"\n" for p in parents) + b"author ", 1)
            oid = self.git("hash-object", "-t", "commit", "-w", "--stdin",
                           input=changed).stdout.decode().strip()
            self.git("update-ref", "refs/heads/main", oid)
            self.assertNotEqual(self.merge_push(trust, base, head, tree).returncode, 0)
            self.assertEqual(self.receiver_refs(remote), before)

    def test_merge_actual_pre_push_oid_is_bound_to_approval(self):
        remote, trust, base, head, tree, merged = self.merge_fixture()
        before = self.receiver_refs(remote)
        hooks = Path(self.tmp.name) / "merge-hooks"
        hooks.mkdir(mode=0o700)
        scanner = hooks / "security_gate.py"
        scanner.write_bytes(GATE.read_bytes())
        hook = hooks / "pre-push"
        hook.write_bytes((SOURCE / "scripts/security-hooks/pre-push").read_bytes())
        hook.chmod(0o700)
        approval = dict(oid=merged, base=base, head=head, tree=tree, dest="refs/heads/main")
        env = {**trust, "TCS_REVIEWED_GATE": str(scanner), "TCS_REVIEWED_MERGE": json.dumps(approval)}
        result = self.git("-c", f"core.hooksPath={hooks}", "push", "receiver",
                          head + ":refs/heads/main", env=env, ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"actual-push-differs-from-approved-merge", result.stdout)
        self.assertEqual(self.receiver_refs(remote), before)

    def test_merge_existing_main_requires_approval_and_stale_remote_fails(self):
        remote, trust, base, head, tree, merged = self.merge_fixture()
        before = self.receiver_refs(remote)
        self.assertNotEqual(self.push("receiver", "refs/heads/main:refs/heads/main",
                                     trust=trust).returncode, 0)
        self.assertEqual(self.receiver_refs(remote), before)
        self.git("--git-dir", str(remote), "update-ref", "refs/heads/main", base + "^")
        before = self.receiver_refs(remote)
        self.assertNotEqual(self.merge_push(trust, base, head, tree).returncode, 0)
        self.assertEqual(self.receiver_refs(remote), before)

    def test_merge_concurrent_remote_update_rejected_by_actual_pre_push(self):
        remote, trust, base, head, tree, merged = self.merge_fixture()
        # Transfer the clean feature object without changing receiver main.
        result = self.push("receiver", "refs/heads/feature:refs/heads/feature", trust=trust)
        self.assertEqual(result.returncode, 0)
        wrapper_dir = Path(self.tmp.name) / "race-bin"
        wrapper_dir.mkdir()
        real_git = shutil.which("git", path=self.env.get("PATH"))
        wrapper = wrapper_dir / "git"
        wrapper.write_text("#!/bin/sh\n" +
                           '"' + real_git + '" "$@"\nresult=$?\n' +
                           'if [ "$1" = "--no-replace-objects" ] && [ "$2" = "ls-remote" ]; then\n' +
                           '  "' + real_git + '" --git-dir "' + str(remote)
                           + '" update-ref refs/heads/main ' + head + ' ' + base + '\nfi\nexit "$result"\n')
        wrapper.chmod(0o700)
        self.env["PATH"] = str(wrapper_dir) + os.pathsep + self.env["PATH"]
        result = self.merge_push(trust, base, head, tree)
        self.assertNotEqual(result.returncode, 0)
        # The concurrent actor's head survives; the candidate was never published.
        expected = f"refs/heads/feature {head}\nrefs/heads/main {head}\n".encode()
        self.assertEqual(self.receiver_refs(remote), expected)

    def test_merge_new_metadata_blocks_receiver(self):
        remote, trust, base, head, tree, merged = self.merge_fixture()
        before = self.receiver_refs(remote)
        raw = self.git("cat-file", "commit", merged).stdout
        raw = re.sub(rb"^author .*?$", b"author restricted-marker <fixture.invalid> 978307200 +0000",
                     raw, flags=re.M)
        oid = self.git("hash-object", "-t", "commit", "-w", "--stdin", input=raw).stdout.decode().strip()
        self.git("update-ref", "refs/heads/main", oid)
        self.assertNotEqual(self.merge_push(trust, base, head, tree).returncode, 0)
        self.assertEqual(self.receiver_refs(remote), before)

    def test_merge_new_credential_and_policy_tampering_block_receiver(self):
        remote, trust, base, head, tree, merged = self.merge_fixture()
        before = self.receiver_refs(remote)
        path = self.root / "feature.txt"
        original = path.read_bytes()
        path.write_bytes(b"api_" + b"key=" + b"z" * 20)
        self.assertNotEqual(self.merge_push(trust, base, head, tree).returncode, 0)
        self.assertEqual(self.receiver_refs(remote), before)
        path.write_bytes(original)
        for name in ("security_gate.py", "guarded_push.py", "security/metadata-baseline.json",
                     "security/merge-metadata-exception.json", "check.sh", "security-hooks/pre-push"):
            path = self.root / "scripts" / name
            original = path.read_bytes()
            path.write_bytes(original + b"\n")
            self.assertNotEqual(self.merge_push(trust, base, head, tree).returncode, 0)
            self.assertEqual(self.receiver_refs(remote), before)
            self.git("add", str(path))
            path.write_bytes(original)
            self.assertNotEqual(self.merge_push(trust, base, head, tree).returncode, 0)
            self.assertEqual(self.receiver_refs(remote), before)
            self.git("add", str(path))

    def test_merge_tag_raw_header_and_checkpoint_findings_block_receiver(self):
        remote, trust, base, head, tree, merged = self.merge_fixture()
        before = self.receiver_refs(remote)
        self.crafted_commit(b"custom restricted-marker")
        self.assertNotEqual(self.merge_push(trust, base, head, tree).returncode, 0)
        self.assertEqual(self.receiver_refs(remote), before)
        self.git("update-ref", "refs/heads/crafted", merged)
        tag = self.raw_tag(merged, "blocked", message=b"restricted-marker")
        self.git("update-ref", "refs/tags/blocked", tag)
        self.assertNotEqual(self.merge_push(trust, base, head, tree).returncode, 0)
        self.assertEqual(self.receiver_refs(remote), before)
        self.git("update-ref", "refs/tags/blocked", self.raw_tag(merged, "clean"))
        checkpoint = self.checkpoint()
        self.git("branch", "export", checkpoint)
        self.assertNotEqual(self.merge_push(trust, base, head, tree).returncode, 0)
        self.assertEqual(self.receiver_refs(remote), before)


if __name__ == "__main__":
    unittest.main()
